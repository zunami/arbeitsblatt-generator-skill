#!/usr/bin/env python3
"""Independent print-profile component demonstration; no worksheet collection."""
import argparse
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from druckprofile import choose_profile, draw_rect, draw_legend, draw_mosaic
from visual_math_quality_gate import mosaic_fractions
from fractions import Fraction

MATRIX = [['blue', 'green', 'blue'], ['green', 'blue', 'blue']]
KEYS = ['blue', 'green']

def make_pdf(path, profile, solved):
    answers = mosaic_fractions(MATRIX, KEYS)
    assert answers == {'blue': Fraction(2, 3), 'green': Fraction(1, 3)}
    c = canvas.Canvas(str(path), pagesize=A4, invariant=1)
    c.setTitle('Druckprofil: technisches Beispiel')
    c.setFont('Helvetica-Bold', 17); c.drawString(20*mm, 275*mm, 'Farb- und Mustercode')
    c.setFont('Helvetica', 12); c.drawString(20*mm, 263*mm, 'Lösungsbeispiel' if solved else 'Technisches Übungsbeispiel')
    draw_legend(c, 20*mm, 244*mm, KEYS, profile)
    draw_mosaic(c, 20*mm, 190*mm, MATRIX, 15*mm, profile, labels=True)
    c.setFillGray(0); c.setFont('Helvetica', 12)
    c.drawString(20*mm, 173*mm, 'Gib den Anteil jeder Kategorie an.')
    for i, key in enumerate(KEYS):
        y = (152-i*15)*mm
        draw_rect(c, 20*mm, y, 10*mm, 10*mm, profile, key, label=True)
        c.setFillGray(0); c.setStrokeGray(0); c.line(40*mm, y, 100*mm, y)
        if solved: c.drawString(43*mm, y+3*mm, str(answers[key]))
    c.setFillGray(0); c.setFont('Helvetica', 10); c.drawString(20*mm, 16*mm, 'Ein eigenständig erstelltes Komponentenbeispiel.')
    c.showPage(); c.save()

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--out-dir', required=True, type=Path); p.add_argument('--profile', default='alle'); a=p.parse_args()
    a.out_dir.mkdir(parents=True, exist_ok=True)
    for profile in ('sw','grau','farbe') if a.profile=='alle' else (choose_profile(a.profile),):
        for solved, name in [(False,'Arbeitsblatt'), (True,'Loesungen')]:
            make_pdf(a.out_dir/f'{name}-{profile}.pdf',profile,solved)
if __name__=='__main__': main()
