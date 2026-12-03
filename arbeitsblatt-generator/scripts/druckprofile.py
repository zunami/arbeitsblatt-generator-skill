#!/usr/bin/env python3
"""Deterministic ReportLab color/pattern primitives, no task answers inferred.
All coordinates are PDF points; use reportlab.lib.units.mm for physical lengths.
Semantic category keys remain unchanged across profiles. Gray/SW use DeviceGray.
"""
from dataclasses import dataclass
from math import cos, sin, radians, isfinite
from reportlab.lib.units import mm

PROFILES = ('sw', 'grau', 'farbe')

@dataclass(frozen=True)
class Category:
    name: str
    code: str
    rgb: tuple
    gray: float
    pattern: str

# Palette is an original design, not a reconstruction of photographed ink.
CATEGORIES = {
    'red':    Category('Rot',    'R', (0.94, 0.63, 0.60), 0.68, 'diag'),
    'blue':   Category('Blau',   'B', (0.53, 0.72, 0.92), 0.47, 'backdiag'),
    'green':  Category('Grün',   'Gr', (0.64, 0.82, 0.57), 0.82, 'horizontal'),
    'yellow': Category('Gelb',   'Ge', (0.98, 0.87, 0.43), 0.94, 'dots'),
    'orange': Category('Orange', 'O', (0.98, 0.76, 0.46), 0.75, 'vertical'),
    'purple': Category('Violett','V', (0.75, 0.65, 0.89), 0.57, 'cross'),
}


def choose_profile(requested=None, *, color_semantic=False, neutral_visual=False):
    """Explicit choice wins. Caller must separately check learning-goal equivalence."""
    if requested is not None:
        aliases = {'sw': 'sw', 's/w': 'sw', 'schwarz-weiß': 'sw', 'schwarz-weiss': 'sw',
                   'schwarzweiß': 'sw', 'schwarzweiss': 'sw', 'schwarz/weiß': 'sw', 'schwarz/weiss': 'sw', 'grau': 'grau',
                   'graustufen': 'grau', 'farbe': 'farbe', 'farbdruck': 'farbe'}
        if not isinstance(requested, str) or requested.strip().lower() not in aliases:
            raise ValueError('Unbekanntes Druckprofil: sw, grau oder farbe wählen')
        return aliases[requested.strip().lower()]
    return 'farbe' if color_semantic else 'grau' if neutral_visual else 'sw'


def category(key):
    if key not in CATEGORIES:
        raise ValueError(f'Unbekannte Farbkategorie: {key}')
    return CATEGORIES[key]


def check_geometry(*values):
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and isfinite(v) for v in values):
        raise ValueError('Koordinaten müssen endlich sein')


def set_ink(c, profile, *, gray=0.0):
    """Neutral line/text color. SW never uses gray ink other than black/white."""
    profile = choose_profile(profile)
    if not 0 <= gray <= 1:
        raise ValueError('Grauwert außerhalb 0..1')
    if profile == 'sw' and gray not in (0, 1):
        raise ValueError('SW erlaubt nur Schwarz und Weiß')
    c.setFillGray(gray)
    c.setStrokeGray(gray)


def _paint(c, key, profile):
    cat = category(key)
    if profile == 'farbe':
        c.setFillColorRGB(*cat.rgb)
    elif profile == 'grau':
        c.setFillGray(cat.gray)
    else:
        c.setFillGray(1)


def _pattern(c, bounds, pattern, step=2.8 * mm):
    """Draw original hatch pattern within caller's clipping path."""
    x, y, w, h = bounds
    c.setStrokeGray(0)
    c.setFillGray(0)
    c.setLineWidth(0.35)
    n = int((w+h)/step)+3
    if pattern in ('diag', 'backdiag'):
        for i in range(-n, n+1):
            sx = x+i*step
            if pattern == 'diag':
                c.line(sx, y, sx+h, y+h)
            else:
                c.line(sx, y+h, sx+h, y)
    if pattern in ('horizontal', 'cross'):
        for i in range(1, int(h/step)+1):
            c.line(x, y+i*step, x+w, y+i*step)
    if pattern in ('vertical', 'cross'):
        for i in range(1, int(w/step)+1):
            c.line(x+i*step, y, x+i*step, y+h)
    if pattern == 'dots':
        for i in range(int(w/step)+1):
            for j in range(int(h/step)+1):
                c.circle(x+(i+.5)*step, y+(j+.5)*step, 0.6, stroke=0, fill=1)


def draw_region(c, path, bounds, profile, key=None, *, stroke_width=0.7):
    """Fill an arbitrary vector path. key=None is intentionally blank, never a solution."""
    profile = choose_profile(profile)
    x, y, w, h = bounds
    check_geometry(x, y, w, h, stroke_width)
    if min(w, h, stroke_width) <= 0:
        raise ValueError('Positive Grafikmaße erforderlich')
    c.saveState()
    c.setStrokeGray(0)
    c.setLineWidth(stroke_width)
    if key is None:
        c.setFillGray(1)
    else:
        _paint(c, key, profile)
    c.drawPath(path, stroke=0, fill=1)
    if key is not None and profile in ('sw', 'grau'):
        # Gray patterns supplement gray values; this avoids tone-only categories.
        c.saveState()
        c.clipPath(path, stroke=0, fill=0)
        _pattern(c, bounds, category(key).pattern)
        c.restoreState()
    c.drawPath(path, stroke=1, fill=0)
    c.restoreState()


def draw_label(c, x, y, text, *, size=9):
    """Black text in a white island; x,y are the island's center."""
    c.saveState()
    c.setFont('Helvetica-Bold', size)
    w = c.stringWidth(str(text), 'Helvetica-Bold', size) + 4
    c.setFillGray(1)
    c.rect(x-w/2, y-size*.54, w, size*1.12, fill=1, stroke=0)
    c.setFillGray(0)
    c.drawCentredString(x, y-size*.34, str(text))
    c.restoreState()


def draw_rect(c, x, y, w, h, profile, key=None, *, label=False):
    p = c.beginPath()
    p.rect(x, y, w, h)
    draw_region(c, p, (x, y, w, h), profile, key)
    if label and key is not None:
        if min(w, h) < 4.5*mm:
            raise ValueError('Fläche zu klein für Kennung; externe Legende verwenden')
        draw_label(c, x+w/2, y+h/2, category(key).code)


def draw_mosaic(c, x, y, matrix, cell, profile, *, labels=False):
    """Rows top-to-bottom. None cells stay white. Returns the physical bounding box."""
    if not matrix or not matrix[0] or any(len(row)!=len(matrix[0]) for row in matrix):
        raise ValueError('Rechteckige, nichtleere Matrix erforderlich')
    check_geometry(x, y, cell)
    if cell <= 0:
        raise ValueError('Positive Kästchenweite erforderlich')
    nr, nc = len(matrix), len(matrix[0])
    for r, row in enumerate(matrix):
        for col, key in enumerate(row):
            draw_rect(c, x+col*cell, y+(nr-1-r)*cell, cell, cell, profile, key, label=labels)
    return x, y, nc*cell, nr*cell


def draw_wheel(c, x, y, radius, sectors, profile, *, labels=True):
    """Equal sectors. Index 0 starts at 12 o'clock, then clockwise."""
    check_geometry(x, y, radius)
    if radius <= 0 or not 2 <= len(sectors) <= 12:
        raise ValueError('Radius positiv, 2–12 Sektoren erforderlich')
    n = len(sectors)
    a = 360/n
    bounds = (x-radius, y-radius, 2*radius, 2*radius)
    for i, key in enumerate(sectors):
        start = 90-(i+1)*a  # ReportLab angles are counterclockwise from +x.
        p = c.beginPath()
        p.moveTo(x, y)
        p.arcTo(x-radius, y-radius, x+radius, y+radius, start, a)
        p.close()
        draw_region(c, p, bounds, profile, key)
    # Add labels AFTER all sectors to keep later sector paints from obscuring them.
    if labels:
        if radius*0.68*sin(radians(a/2)) < 4.2*mm:
            raise ValueError('Glücksrad zu klein für Sektorkennungen')
        for i, key in enumerate(sectors):
            if key is not None:
                angle = radians(90-(i+.5)*a)
                draw_label(c, x+radius*.68*cos(angle), y+radius*.68*sin(angle), category(key).code, size=8)
    return bounds


def draw_legend(c, x, y, keys, profile, *, swatch=6*mm, gap=4*mm, show_name=True):
    """Legend with stable category code. Returns end x; caller checks available width."""
    if len(set(keys)) != len(keys):
        raise ValueError('Legende enthält doppelte Kategorien')
    c.saveState()
    c.setFont('Helvetica', 10)
    for key in keys:
        cat = category(key)
        draw_rect(c, x, y, swatch, swatch, profile, key)
        c.setFillGray(0)
        label = f'{cat.code} = {cat.name}' if show_name else cat.code
        c.drawString(x+swatch+2*mm, y+swatch/2-3, label)
        x += swatch+2*mm+c.stringWidth(label, 'Helvetica', 10)+gap
    c.restoreState()
    return x
