#!/usr/bin/env python3
"""Small synthetic paired regression: two days, distinct rounding and arithmetic forms."""
import argparse
import json
from pathlib import Path
from serienplanung import analyze
from serien_pdf import make_pages,preflight,package_days
from serien_aufgaben import RENDERERS,rounded
from fehlertraining import simulate
from schriftliche_division import solution


def sample_model():
    reqs=[{'id':'SYN-R1','topic':'Runden','status':'required'}, {'id':'SYN-R2','topic':'Runden','status':'required'},
          {'id':'SYN-A1','topic':'Rechnen','status':'required'}, {'id':'SYN-A2','topic':'Rechnen','status':'required'},
          {'id':'SYN-X','topic':'Brüche','status':'excluded','reason':'Nicht im Beispielstoff'}]
    def make(i,topic,family,form,source,p,answer,renderer,h,work,instruction):
        return dict(id=i,topic=topic,family=family,form=form,source_ids=[source],problem=p,solution=answer,
                    semantic_key=topic+':'+json.dumps(p,sort_keys=True),renderer=renderer,height_mm=h,
                    work=dict(zip(('items','steps','written_chars','drawing_actions'),work)),instruction=instruction)
    n=[3648,7955,6499]; b=[10,100,1000]
    e=simulate('add_missing_carry',287,546); q,r,_=solution(8048,4)
    tasks=[make('T1','Runden','Runden','Tabelle','SYN-R1',dict(numbers=n,bases=b),[[rounded(v,k) for k in b] for v in n],
                'rounding_table',75,(9,9,36,0),'Runde die Zahlen. Trage die Ergebnisse in die Tabelle ein.'),
           make('T2','Rechnen','Rechnen','Fehlerdetektiv','SYN-A1',dict(kind=e['kind'],operands=e['operands'],wrong=e['wrong']),e['correct'],
                'error_task',145,(1,4,50,0),'Finde den Fehler. Rechne richtig und erkläre, was verbessert werden muss.'),
           make('T3','Runden','Runden','Zahlenstrahl','SYN-R2',dict(number=3460,base=100),rounded(3460,100),
                'rounding_numberline',80,(1,2,4,1),'Runde die angegebene Zahl mithilfe des Zahlenstrahls.'),
           make('T4','Rechnen','Rechnen','Schriftliche Division','SYN-A2',dict(dividend=8048,divisor=4),dict(quotient=q,remainder=r),
                'written_division',85,(1,12,20,0),'Dividiere schriftlich. Schreibe alle Zwischenschritte in die Kästchen.')]
    days=[dict(date='2026-01-01',target_minutes=13,time_basis='active',break_minutes=3,review_minutes=2,blocks=[['T1','T2']],reserve=[]),
          dict(date='2026-01-02',target_minutes=9,time_basis='active',break_minutes=3,review_minutes=2,blocks=[['T4','T3']],reserve=[])]
    return dict(requirements=reqs,tasks=tasks,days=days,exam_date='2026-01-03',daily_topics=['Runden','Rechnen'],minimum_forms={'Runden':2,'Rechnen':2})


def main():
    p=argparse.ArgumentParser(); p.add_argument('--out-dir',required=True); p.add_argument('--profile',default='alle'); a=p.parse_args()
    model=sample_model(); assert analyze(model)['ok'],analyze(model)
    for profile in (('sw','grau','farbe') if a.profile=='alle' else (a.profile,)):
        out=Path(a.out_dir)/profile; m=make_pages(model,RENDERERS,profile,out)
        (out/'model.json').write_text(json.dumps(model,ensure_ascii=False,indent=2)); report=preflight(model,m,out,render_dir=out/'rendered')
        (out/'pruefung.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)); print(profile,report['automatic_ok'],report['findings'],report['visual_expected'])
        if not report['automatic_ok']: raise SystemExit(1)

if __name__=='__main__': main()
