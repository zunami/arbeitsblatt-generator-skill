#!/usr/bin/env python3
"""Synthetic, verified error tasks and privacy-minimising practice priorities.
A matching numerical answer alone never proves a child's error mechanism.
"""
from collections import defaultdict
from datetime import date
import argparse
import json
from pathlib import Path
from serienplanung import require


def _natural(n):
    require(type(n) is int and n >= 0, 'Nonnegative integer required')
    return n


def simulate(kind, a, b, maximum=10000):
    """Return correct and intentionally wrong values, with an explicit synthetic mechanism.
    Raises if the selected operands do not actually trigger the error or exceed scope.
    The wrong intermediate procedure must be printed to make error identification fair.
    """
    a,b,maximum=map(_natural,(a,b,maximum))
    require(a<=maximum and b<=maximum, 'Operands outside range')
    steps=[]
    if kind in ('add_missing_carry','subtract_no_borrow'):
        width=max(len(str(a)),len(str(b)))
        x,y=str(a).zfill(width),str(b).zfill(width)
        digits=[]
        for place,(u,v) in enumerate(zip(reversed(x),reversed(y))):
            u,v=int(u),int(v)
            if kind=='add_missing_carry': raw=u+v; wrong=raw%10
            else: raw=u-v; wrong=abs(raw)
            digits.append(wrong); steps.append(dict(place=place,a=u,b=v,raw=raw,written=wrong))
        bad=sum(n*10**i for i,n in enumerate(digits))
        if kind=='add_missing_carry': correct=a+b; op='+'; reason='Überträge in die nächste Stelle wurden weggelassen.'
        else:
            require(a>=b,'Negative correct difference outside this profile')
            correct=a-b; op='-'; reason='Statt zu entbündeln, wurde stellenweise die kleinere Ziffer von der größeren abgezogen.'
    elif kind=='multiply_missing_carry':
        require(2<=b<=9,'Single digit multiplier required')
        digits=[]
        for place,u in enumerate(reversed(str(a))):
            raw=int(u)*b; wrong=raw%10; digits.append(wrong)
            steps.append(dict(place=place,a=int(u),b=b,raw=raw,written=wrong))
        bad=sum(n*10**i for i,n in enumerate(digits)); correct=a*b; op='*'; reason='Überträge bei der Multiplikation wurden weggelassen.'
    elif kind=='division_omit_zero':
        require(2<=b<=9,'Single digit divisor required')
        from schriftliche_division import solution
        q,r,rows=solution(a,b); require('0' in str(q)[1:], 'No quotient zero to omit')
        bad_q=int(str(q).replace('0','')); bad={'quotient':bad_q,'remainder':r}; correct={'quotient':q,'remainder':r}; op=':'
        steps=[dict(partial=s.partial,quotient_digit=s.quotient_digit,product=s.product,remainder=s.remainder) for s in rows]
        require(q*b+r==a and bad_q*b+r!=a and 0<=r<b, 'Invalid division example')
        reason='Eine Null im Quotienten wurde nicht angeschrieben.'
    else: raise ValueError(f'Unsupported error mechanism: {kind}')
    require(bad!=correct,'Operands do not trigger selected error')
    if isinstance(correct,int):
        require(0<=bad<=maximum and 0<=correct<=maximum,'Result outside scope')
        # Independent inverse countercheck.
        if op=='+': assert correct-b==a and bad-b!=a
        elif op=='-': assert correct+b==a and bad+b!=a
        else: assert correct//b==a and correct%b==0 and bad!=a*b
    return dict(kind=kind, operands=[a,b], operator=op, wrong=bad, correct=correct, synthetic_steps=steps,
                explanation=reason, synthetic=True, instruction='Finde den Fehler. Rechne richtig und erkläre, was verbessert werden muss.')


def adaptive_priorities(observations, allowed_families):
    """Observed work only. Unclear/blank entries do not count as errors.
    Explicit confirmed mechanism requires visible work/evidence; no names or images persisted.
    """
    allowed=set(allowed_families); tallies=defaultdict(lambda:dict(correct=0,incorrect=0,unclear=0,not_attempted=0,confirmed_mechanisms=defaultdict(int)))
    ids=set()
    for o in observations:
        key=o['observation_id']; require(isinstance(key,str) and key and key not in ids,'Duplicate/missing observation ID'); ids.add(key)
        family=o['family']; require(family in allowed,'Observation outside current training scope')
        status=o['status']; require(status in ('correct','incorrect','unclear','not_attempted'),'Invalid observation status')
        count=tallies[family]; count[status]+=1
        mechanism=o.get('confirmed_mechanism')
        if mechanism:
            require(status=='incorrect' and o.get('evidence_kind')=='visible_steps' and bool(o.get('evidence')), 'Mechanism requires readable process evidence')
            require(mechanism in ('add_missing_carry','subtract_no_borrow','multiply_missing_carry','division_omit_zero','place_value','rounding_boundary','unit_conversion','other_observed'), 'Unsupported confirmed mechanism')
            count['confirmed_mechanisms'][mechanism]+=1
    report={}; weights={}
    for f,c in tallies.items():
        valid=c['correct']+c['incorrect']; mistakes=c['incorrect'];
        # One observed error warrants a check, not a diagnosis. Never crowd out required topics.
        weights[f]=min(4, mistakes*2) if mistakes else 0
        report[f]={**c,'confirmed_mechanisms':dict(c['confirmed_mechanisms']), 'observed_attempts':valid,
                   'next_step':('Kurze gezielte Wiederholung, danach neue Variante.' if mistakes else 'Bei Bedarf mit neuer Variante prüfen.'),
                   'interpretation':'Beobachtung, keine Diagnose; unklare/leere Aufgaben nicht als Fehler gewertet.'}
    return dict(focus_weights=weights, observations=report)


def main():
    p=argparse.ArgumentParser(); p.add_argument('kind',choices=['add_missing_carry','subtract_no_borrow','multiply_missing_carry','division_omit_zero']); p.add_argument('a',type=int); p.add_argument('b',type=int); p.add_argument('--maximum',type=int,default=10000); a=p.parse_args()
    print(json.dumps(simulate(a.kind,a.a,a.b,a.maximum),ensure_ascii=False,indent=2))

if __name__=='__main__': main()
