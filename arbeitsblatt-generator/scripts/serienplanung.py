#!/usr/bin/env python3
"""Plan and audit mixed, multi-day worksheet series. Standard library only.
See references/schularbeitstraining.md for the JSON contract and limits.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from math import ceil, isfinite
from pathlib import Path


RATES = dict(items=20, steps=25, written_chars=2, drawing_actions=25)
STATES = {'required', 'optional', 'excluded', 'unreadable'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def unique_index(rows, key):
    result = {}
    for row in rows:
        k = row[key]
        require(isinstance(k, str) and k.strip() and k not in result, f'Invalid/duplicate {key}: {k!r}')
        result[k] = row
    return result


def nonnegative(value, label):
    require(type(value) in (int, float) and isfinite(value) and value >= 0, f'Invalid {label}')
    return value


def estimate(task, rates=None, pace=1.0):
    """Heuristic, not a measured time; counts must be authored from actual work."""
    rates = RATES if rates is None else rates
    require(set(rates) == set(RATES), 'Incomplete timing rates')
    work = task['work']
    require(set(work) == set(RATES), 'Incomplete work counts')
    require(type(pace) in (int, float) and isfinite(pace) and pace > 0, 'Invalid pace')
    seconds = 0
    for k in RATES:
        require(type(work[k]) is int and work[k] >= 0, f'Invalid work count {k}')
        require(nonnegative(rates[k], k) > 0, f'Zero rate {k}')
        seconds += work[k] * rates[k]
    require(seconds > 0, 'Task has no estimated work')
    return ceil(seconds * pace)


def calibrate(samples):
    """Use a median observed/estimated ratio from at least 3 comparable active-time observations.
    No extrapolation from pauses, uncompleted tasks or individual children across sessions.
    """
    from statistics import median
    ratios=[]
    for s in samples:
        if s.get('comparable') is True and s.get('completed') is True:
            a=nonnegative(s['active_seconds'],'measured active seconds'); b=nonnegative(s['estimated_seconds'],'estimated seconds')
            require(a>0 and b>0,'Timing samples must be positive'); ratios.append(a/b)
    require(len(ratios)>=3,'Need at least three comparable completed timing samples')
    return dict(pace=median(ratios), sample_count=len(ratios), observed_ratio_range=[min(ratios),max(ratios)],
                limitation='Local rough calibration, not a normative time or forced-completion rule')


def budget(day):
    target = nonnegative(day['target_minutes'], 'target_minutes') * 60
    pause = nonnegative(day.get('break_minutes', 0), 'break_minutes') * 60
    review = nonnegative(day.get('review_minutes', 0), 'review_minutes') * 60
    basis = day['time_basis']
    require(basis in ('active', 'total'), 'Specify active or total time')
    active = target if basis == 'active' else target - pause - review
    require(active > 0, 'No active practice time')
    return active, pause, review


def _index(model):
    reqs = unique_index(model['requirements'], 'id')
    tasks = unique_index(model['tasks'], 'id')
    days = unique_index(model['days'], 'date')
    require(bool(days) and bool(tasks) and bool(reqs), 'Empty series')
    dates = [date.fromisoformat(d) for d in days]
    require(dates == sorted(dates), 'Days not chronological')
    if model.get('exam_date'):
        require(all(d < date.fromisoformat(model['exam_date']) for d in dates), 'Training on/after exam date')
    mode=model.get('mode','training')
    require(mode in ('training','simulation'),'Unknown series mode')
    if mode=='simulation':
        require(len(days)==1,'A simulation is a separate single session')
        require(all(d['time_basis']=='active' and not d.get('reserve') and not d.get('reserve_count',0) and not d.get('break_minutes',0) and not d.get('review_minutes',0) and len(d.get('blocks',[[]]))==1 and d.get('block_count',1)==1 for d in days.values()),'Simulation must be one active block; review and breaks outside it unless school instructions explicitly differ')
    topics = set()
    for r in reqs.values():
        require(r['status'] in STATES and r['topic'], f'Bad requirement {r["id"]}')
        if r['status'] == 'required': topics.add(r['topic'])
        else: require(bool(r.get('reason')), f'Missing disposition reason: {r["id"]}')
    require(set(model.get('daily_topics', [])) <= topics, 'Daily topic outside required scope')
    for t in tasks.values():
        for k in ('topic', 'family', 'form', 'instruction', 'semantic_key'):
            require(isinstance(t[k], str) and bool(t[k].strip()), f'{t["id"]}: missing {k}')
        require('problem' in t and 'solution' in t, f'{t["id"]}: missing problem/solution')
        require(bool(t['source_ids']) and len(t['source_ids']) == len(set(t['source_ids'])), f'{t["id"]}: invalid source links')
        for s in t['source_ids']:
            require(s in reqs and reqs[s]['status'] in ('required', 'optional') and reqs[s]['topic'] == t['topic'], f'{t["id"]}: invalid/out-of-scope link {s}')
        estimate(t, model.get('rates'), model.get('pace', 1))
    for d in days.values(): budget(d)
    return reqs, tasks, days


def analyze(model):
    """Hard failures + advisory warnings; never certify didactic equivalence or measured time."""
    reqs, tasks, days = _index(model)
    coverage = defaultdict(list); reserve_coverage = defaultdict(list)
    used = set(); keys = set(); problems = set(); forms = defaultdict(set); daily = []; errors = []; warnings = []
    prior_forms = {}
    rates, pace = model.get('rates'), model.get('pace', 1)
    for d in days.values():
        active, pause, review = budget(d)
        blocks = d.get('blocks', [])
        require(isinstance(blocks, list) and bool(blocks) and all(isinstance(b, list) and b for b in blocks), f'{d["date"]}: empty blocks')
        main = [i for b in blocks for i in b]; reserve = d.get('reserve', [])
        actual_topics = set(); day_keys=set(); day_problems=set(); day_forms = defaultdict(set); times = []
        for role, ids in [('main', main), ('reserve', reserve)]:
            for i in ids:
                require(i in tasks, f'Unknown task {i}')
                t = tasks[i]
                # Explicit same-task retry is allowed only with an explanation and not in the same day.
                fingerprint=digest([t['topic'],t['problem']])
                if model.get('mode')=='simulation' and t.get('hint',False): errors.append(f'Simulation contains unapproved hint: {i}')
                if i in used or t['semantic_key'] in keys or fingerprint in problems:
                    if not t.get('repeat_reason') or t['semantic_key'] in day_keys or fingerprint in day_problems or main.count(i) + reserve.count(i) > 1:
                        errors.append(f'Unexplained duplicate task/semantic key: {i}')
                    else: warnings.append(f'Intentional repeat: {i}: {t["repeat_reason"]}')
                used.add(i); keys.add(t['semantic_key']); problems.add(fingerprint); day_keys.add(t['semantic_key']); day_problems.add(fingerprint)
                for s in t['source_ids']:
                    (coverage if role == 'main' else reserve_coverage)[s].append({'date': d['date'], 'task': i})
                if role == 'main':
                    actual_topics.add(t['topic']); day_forms[t['family']].add(t['form']); forms[t['family']].add(t['form'])
        missing = sorted(set(model.get('daily_topics', [])) - actual_topics)
        if missing: errors.append(f'{d["date"]}: missing daily topics {missing}')
        for family, fs in day_forms.items():
            if family in prior_forms and prior_forms[family] == fs:
                warnings.append(f'{d["date"]}: same forms as previous use of {family}: {sorted(fs)}')
            prior_forms[family] = fs
        for block in blocks:
            sec = sum(estimate(tasks[i], rates, pace) for i in block); times.append(sec)
        total = sum(times); extra = sum(estimate(tasks[i], rates, pace) for i in reserve)
        # Tolerance covers a heuristic, not a fixed school workload obligation.
        if total > active * 1.15: errors.append(f'{d["date"]}: estimated mandatory practice exceeds budget by >15%')
        if total < active * .75: warnings.append(f'{d["date"]}: estimated active practice below 75% of target')
        daily.append(dict(date=d['date'], active_target_min=round(active/60,1), estimated_active_min=round(total/60,1),
                          estimated_block_min=[round(s/60,1) for s in times], break_min=pause/60, review_min=review/60,
                          estimated_total_min=round((total+pause+review)/60,1), reserve_min=round(extra/60,1), topics=sorted(actual_topics)))
    for r in reqs.values():
        if r['status'] == 'required' and not coverage[r['id']]:
            errors.append(f'Required source not covered in mandatory tasks: {r["id"]}')
    # Model-authored minimum distinct forms per family; require attainable thresholds from source analysis.
    for f, n in model.get('minimum_forms', {}).items():
        require(type(n) is int and n >= 1, 'Invalid minimum forms')
        if len(forms[f]) < n: errors.append(f'Insufficient form variety for {f}: {len(forms[f])}/{n}')
    matrix = [dict(id=r['id'], topic=r['topic'], status=r['status'], reason=r.get('reason'),
                   mandatory=coverage[r['id']], reserve=reserve_coverage[r['id']]) for r in reqs.values()]
    return dict(ok=not errors, errors=errors, warnings=warnings, days=daily, coverage=matrix,
                forms={f:sorted(v) for f,v in forms.items()}, model_sha256=digest(model),
                timing='Uncalibrated heuristic unless measured rates/pace supplied; no forced completion.')


def plan(model):
    """Deterministic greedy selection; report infeasibility, do not claim optimality.
    The authored task pool includes multiple independent variants. No tasks invented here.
    """
    model = json.loads(canonical(model)); reqs, tasks, days = _index(model)
    used=set(); used_keys=set(); used_problems=set(); covered=set(); forms=defaultdict(set); last_forms=defaultdict(set)
    rates, pace = model.get('rates'), model.get('pace',1)
    daily_topics = list(dict.fromkeys(model.get('daily_topics',[])))
    required={s for s,r in reqs.items() if r['status']=='required'}
    needs=model.get('focus_weights',{})
    for day in days.values():
        cap, _, _=budget(day); selected=[]; spent=0; today=defaultdict(set)
        future_count=sum(d>day['date'] for d in days)
        def pick(topic=None):
            options=[]
            for i,t in tasks.items():
                if i in used or t['semantic_key'] in used_keys or digest([t['topic'],t['problem']]) in used_problems or (topic and t['topic']!=topic) or (model.get('mode')=='simulation' and t.get('hint',False)): continue
                if t['topic'] in daily_topics and future_count:
                    # Do not consume the last distinct candidates needed for later mandatory days.
                    pool={digest([u['topic'],u['problem']]) for j,u in tasks.items() if j!=i and j not in used and u['semantic_key'] not in used_keys and u['semantic_key']!=t['semantic_key'] and u['topic']==t['topic'] and digest([u['topic'],u['problem']]) not in used_problems and digest([u['topic'],u['problem']])!=digest([t['topic'],t['problem']])}
                    if len(pool)<future_count: continue
                sec=estimate(t,rates,pace)
                if spent+sec>cap*1.10: continue
                new=len((set(t['source_ids']) & required)-covered)
                novel=t['form'] not in forms[t['family']]
                different=t['form'] not in last_forms[t['family']]
                score=(new*8 + novel*5 + different*2 + float(needs.get(t['family'],0))
                       - 3*(t['form'] in today[t['family']]))
                options.append((score, sec, i))
            return max(options)[2] if options else None
        def add(i):
            nonlocal spent
            t=tasks[i]; selected.append(i); used.add(i); used_keys.add(t['semantic_key']); used_problems.add(digest([t['topic'],t['problem']])); covered.update(t['source_ids']);
            forms[t['family']].add(t['form']); today[t['family']].add(t['form']); spent+=estimate(t,rates,pace)
        # Rotate daily topics (chronology retained); prefer tasks covering multiple source IDs.
        shift=len([d for d in days if d<day['date']]) % max(1,len(daily_topics))
        for topic in daily_topics[shift:]+daily_topics[:shift]:
            i=pick(topic)
            if i is not None: add(i)
        while spent < cap*.95:
            i=pick()
            if i is None: break
            add(i)
        require(bool(selected), f'No tasks fit {day["date"]}')
        # Avoid splitting a task between blocks; allocate sequentially near equal estimated time.
        count=day.get('block_count',1 if model.get('mode')=='simulation' else 2); require(type(count) is int and count>0, 'Invalid block count')
        n=min(count,len(selected)); blocks=[[]]; elapsed=0
        for i in selected:
            if len(blocks)<n and blocks[-1] and elapsed>=spent*len(blocks)/n:
                blocks.append([])
            blocks[-1].append(i); elapsed+=estimate(tasks[i],rates,pace)
        day['blocks']=blocks; day['reserve']=[]
        last_forms=today
    # Add optional reserve only after mandatory selection to avoid stealing later coverage.
    for day in days.values():
        limit=day.get('reserve_count',0); require(type(limit) is int and limit>=0, 'Invalid reserve count')
        for i,t in tasks.items():
            if len(day['reserve'])>=limit: break
            if i not in used and t['semantic_key'] not in used_keys and digest([t['topic'],t['problem']]) not in used_problems:
                day['reserve'].append(i); used.add(i); used_keys.add(t['semantic_key']); used_problems.add(digest([t['topic'],t['problem']]))
    return model, analyze(model)


def main():
    p=argparse.ArgumentParser(); p.add_argument('model'); p.add_argument('--plan',action='store_true'); p.add_argument('--out-plan'); p.add_argument('--report'); a=p.parse_args()
    try:
        m=json.loads(Path(a.model).read_text()); m, r=plan(m) if a.plan else (m,analyze(m))
        if a.out_plan: Path(a.out_plan).write_text(json.dumps(m,ensure_ascii=False,indent=2))
    except (ValueError, KeyError, TypeError) as e: r={'ok':False,'errors':[str(e)]}
    s=json.dumps(r,ensure_ascii=False,indent=2)
    if a.report: Path(a.report).write_text(s)
    else: print(s)
    return 0 if r['ok'] else 1

if __name__=='__main__': raise SystemExit(main())
