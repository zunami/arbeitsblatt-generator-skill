#!/usr/bin/env python3
"""Independent vector-component test with a small symmetry and cube example."""
import argparse
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from muster_wuerfel import pattern, mirror_closure, validate_seed_side, draw_pattern, building, draw_cube_building, draw_plan
from druckprofile import choose_profile

GIVEN=pattern(6, [(0,1,'all','black'), (1,3,'N','black'), (2,4,'W','black')])
validate_seed_side(6,GIVEN,'vertical',-1)
SOLUTION=mirror_closure(6,GIVEN,['vertical'])
assert len(SOLUTION)==2*len(GIVEN)
HEIGHTS=[[1,2,1]]
assert building(HEIGHTS)[1]==4

def make_pdf(path,profile,solved):
    c=canvas.Canvas(str(path),pagesize=A4,invariant=1)
    c.setTitle('Vektormodelle: technische Beispiele')
    c.setFont('Helvetica-Bold',17); c.drawString(20*mm,275*mm,'Spiegelachse und Würfelplan')
    c.setFont('Helvetica',12); c.drawString(20*mm,263*mm,'Lösungsbeispiel' if solved else 'Technisches Übungsbeispiel')
    c.drawString(20*mm,245*mm,'Ergänze das Muster an der senkrechten Achse.')
    draw_pattern(c,20*mm,165*mm,6,11*mm,SOLUTION if solved else GIVEN,profile,['vertical'])
    c.setFillGray(0); c.setFont('Helvetica',12); c.drawString(20*mm,142*mm,'Trage die Stapelhöhen in den Bauplan ein.')
    draw_cube_building(c,25*mm,93*mm,HEIGHTS,12*mm,profile)
    draw_plan(c,25*mm,58*mm,HEIGHTS,12*mm,profile,solution=solved)
    c.setFillGray(0); c.setFont('Helvetica',10); c.drawString(20*mm,16*mm,'Eigenständig erstellte Vektorbeispiele.')
    c.showPage(); c.save()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out-dir',required=True,type=Path);p.add_argument('--profile',default='alle');a=p.parse_args();a.out_dir.mkdir(parents=True,exist_ok=True)
    for profile in ('sw','grau','farbe') if a.profile=='alle' else (choose_profile(a.profile),):
        for solved,name in [(False,'Arbeitsblatt'),(True,'Loesungen')]:
            make_pdf(a.out_dir/f'{name}-{profile}.pdf',profile,solved)
if __name__=='__main__': main()
