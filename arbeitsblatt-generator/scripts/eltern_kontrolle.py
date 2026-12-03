#!/usr/bin/env python3
"""Optional adult control sheets, one A4 page per training day (not a grading rubric)."""
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from serien_pdf import text, wrapped
from serienplanung import analyze,require


def make_parent_sheet(model,path):
    report=analyze(model); require(report['ok'],'Plan must pass before generating parent sheets')
    c=canvas.Canvas(str(path),pagesize=A4); x=15*mm; w=180*mm
    for day in report['days']:
        text(c,x,278*mm,'Eltern-Kontrollblatt',18,True)
        text(c,x,269*mm,day['date']+'  |  Nur zur gemeinsamen Lernbesprechung',12)
        y=wrapped(c,x,259*mm,w,'Geschätzte aktive Übung: '+str(day['estimated_active_min']).replace('.',',')+' Min.  |  Pause: '+str(day['break_min']).replace('.',',')+' Min.  |  Besprechung: '+str(day['review_min']).replace('.',',')+' Min.',11,17)
        text(c,x,y-5*mm,'Tatsächliche aktive Übungszeit (freiwillig): __________________ Min.',12); y-=17*mm
        y=wrapped(c,x,y,w,'Was gelingt schon? Wo hilft ein weiterer kleiner Übungsschritt? Nicht bearbeitete Aufgaben sind keine Fehler.',12,18)-3*mm
        # More topics than available rows use a second page; no squeeze.
        topics=day['topics']; chunks=[topics[i:i+10] for i in range(0,len(topics),10)] or [[]]
        for k,chunk in enumerate(chunks):
            if k:
                text(c,x,278*mm,'Eltern-Kontrollblatt (Fortsetzung)',18,True); text(c,x,269*mm,day['date'],12); y=254*mm
            widths=[79,32,35,34]; heads=['Thema','Gelingt','Noch üben','Offen']
            yy=y-10*mm; xx=x; c.setStrokeGray(0); c.setLineWidth(.6)
            for i,(wd,h) in enumerate(zip(widths,heads)):
                c.rect(xx,yy,wd*mm,10*mm); text(c,xx+2*mm,yy+3*mm,h,11,True); xx+=wd*mm
            for topic in chunk:
                yy-=11*mm; xx=x; c.rect(xx,yy,widths[0]*mm,11*mm)
                remaining=wrapped(c,xx+2*mm,yy+10*mm,(widths[0]-4)*mm,topic,11,12)
                require(remaining>=yy+1*mm,'Topic requires a taller table row; use a shorter equivalent label or an adapted layout')
                xx+=widths[0]*mm
                for wd in widths[1:]:
                    c.rect(xx,yy,wd*mm,11*mm); c.rect(xx+(wd/2-2)*mm,yy+3*mm,4*mm,4*mm); xx+=wd*mm
            note_top=yy-10*mm
            require(note_top-43*mm>15*mm,'Parent sheet exceeds page')
            text(c,x,note_top,'Beobachteter Rechenweg / konkrete Stolperstelle:',12,True)
            for j in (1,2): c.line(x,note_top-j*9*mm,x+w,note_top-j*9*mm)
            text(c,x,note_top-28*mm,'Nächster kleiner Übungsschritt:',12,True); c.line(x,note_top-37*mm,x+w,note_top-37*mm)
            text(c,x,14*mm,'Keine Note, keine Rangliste. Pausen und freiwillige Reserve bleiben freiwillig.',10)
            c.showPage()
    c.save()
