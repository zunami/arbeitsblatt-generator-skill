#!/usr/bin/env python3
"""Exact discrete school geometry and reusable vector graphics, units in PDF pt.
No external images. Grid coordinates x right/y up; plan rows back to front.
"""
from collections import defaultdict, deque
from fractions import Fraction
from itertools import permutations
from druckprofile import choose_profile, draw_region, draw_rect, check_geometry
from mathe_grafikbausteine import grid
from visual_math_quality_gate import q

SIDES = ('N', 'E', 'S', 'W')
AXES = ('vertical', 'horizontal', 'rising', 'falling')


def _int(v, minimum=0):
    if type(v) is not int or v < minimum:
        raise ValueError('Ganzzahl ausserhalb des erlaubten Bereichs')
    return v


def _triangle(x, y, side):
    """Doubled integer lattice: four equal-area wedges per cell."""
    corners = ((2*x,2*y),(2*x+2,2*y),(2*x+2,2*y+2),(2*x,2*y+2))
    a,b = {'N':(3,2), 'E':(2,1), 'S':(1,0), 'W':(0,3)}[side]
    return frozenset((corners[a], corners[b], (2*x+1,2*y+1)))


def _key(n, x, y, side):
    _int(n,1); _int(x); _int(y)
    if x>=n or y>=n or side not in SIDES:
        raise ValueError('Dreieck liegt ausserhalb des Rasters oder Seite unbekannt')
    return x,y,side


def pattern(n, regions):
    """Regions: (x,y,side,category); 'all' fills cell. 'black' means solid black.
    Omitted regions are white. Conflicting and duplicate explicit fills rejected.
    """
    _int(n,1); result={}
    for x,y,side,color in regions:
        if color not in ('black','red','blue','green','yellow','orange','purple'):
            raise ValueError('Ungueltige Musterfarbe')
        for s in SIDES if side=='all' else (side,):
            k=_key(n,x,y,s)
            if k in result: raise ValueError('Doppelt belegtes Dreieck')
            result[k]=color
    return result


def reflect_key(n, key, axis):
    x,y,s=_key(n,*key)
    if axis=='vertical': return n-1-x,y,{'N':'N','S':'S','E':'W','W':'E'}[s]
    if axis=='horizontal': return x,n-1-y,{'N':'S','S':'N','E':'E','W':'W'}[s]
    if axis=='rising': return y,x,{'N':'E','E':'N','S':'W','W':'S'}[s]
    if axis=='falling': return n-1-y,n-1-x,{'N':'W','W':'N','S':'E','E':'S'}[s]
    raise ValueError('Unbekannte Spiegelachse')


def mirror_closure(n, given, axes):
    if not axes or len(set(axes))!=len(axes) or any(a not in AXES for a in axes):
        raise ValueError('Eindeutige Spiegelachsen erforderlich')
    result=pattern(n,[(x,y,s,color) for (x,y,s),color in given.items()]); queue=deque(result)
    while queue:
        k=queue.popleft(); color=result[k]
        for axis in axes:
            target=reflect_key(n,k,axis)
            if target in result:
                if result[target]!=color: raise ValueError('Widerspruechliche Spiegelfarben')
            else:
                result[target]=color; queue.append(target)
    return result


def validate_seed_side(n, given, axis, side):
    """Every given triangle lies entirely in one closed half-plane; no answer leaks.
    side is -1 or +1 for signed distance expression below.
    """
    if side not in (-1,1) or axis not in AXES: raise ValueError('Seite/Achse ungueltig')
    for key in given:
        for x,y in _triangle(*_key(n,*key)):
            d={'vertical':x-n,'horizontal':y-n,'rising':y-x,'falling':x+y-2*n}[axis]
            if d*side<0: raise ValueError('Vorgegebene Flaeche ragt in Antwortbereich')
    return True


def _poly(c, vertices, profile, category=None):
    p=c.beginPath(); p.moveTo(*vertices[0])
    for xy in vertices[1:]: p.lineTo(*xy)
    p.close()
    if category=='black':
        c.saveState(); c.setFillGray(0); c.setStrokeGray(0); c.setLineWidth(.3)
        c.drawPath(p,stroke=1,fill=1); c.restoreState(); return
    xs,ys=zip(*vertices)
    draw_region(c,p,(min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys)),profile,category,stroke_width=.35)


def draw_pattern(c,x,y,n,cell,regions,profile,axes=()):
    """regions only includes actually visible colors. No answers inferred by renderer."""
    profile=choose_profile(profile); check_geometry(x,y,cell); _int(n,1)
    if cell<=0: raise ValueError('Positive Kaestchenweite erforderlich')
    regions=pattern(n,[(a,b,s,k) for (a,b,s),k in regions.items()])
    # Merge adjacent wedges of the same color. Do not invent internal diagonal
    # lines inside a solid square or triangle. Keep separate opposite wedges.
    by_cell=defaultdict(dict)
    for (a,b,s),color in regions.items(): by_cell[(a,b)][s]=color
    for (a,b),wedges in by_cell.items():
        corner=((a,b+1),(a+1,b+1),(a+1,b),(a,b))  # N/E/S/W clockwise
        center=(a+.5,b+.5)
        for color in sorted(set(wedges.values())):
            indices={i for i,s in enumerate(SIDES) if wedges.get(s)==color}
            if len(indices)==4: polys=[corner]
            else:
                polys=[]
                for i in sorted(indices):
                    if (i-1)%4 in indices: continue
                    k=i; points=[corner[k]]
                    while k%4 in indices:
                        points.append(corner[(k+1)%4]); k+=1
                    # Two adjacent wedges form a triangle with no internal line.
                    polys.append(points+[center] if len(points)!=3 else points)
            for poly in polys:
                _poly(c,[(x+px*cell,y+py*cell) for px,py in poly],profile,color)
    grid(c,x,y,n,n,cell,profile)
    c.saveState(); c.setStrokeGray(0); c.setLineWidth(1.45); c.setDash(4,2)
    for a in axes:
        mid=n*cell/2; size=n*cell
        p={'vertical':(x+mid,y,x+mid,y+size),'horizontal':(x,y+mid,x+size,y+mid),
           'rising':(x,y,x+size,y+size),'falling':(x,y+size,x+size,y)}[a]
        c.line(*p)
    c.restoreState()
    return x,y,n*cell,n*cell


def pentomino_strip(shape, step, count, cols, rows):
    """Simple repeated translation. Return non-overlapping cell sets, reject bad shapes."""
    points=[tuple(p) for p in shape]
    if len(points)!=5 or len(set(points))!=5 or any(len(p)!=2 or any(type(v) is not int for v in p) for p in points):
        raise ValueError('Pentomino braucht genau fuenf verschiedene Ganzzahlzellen')
    _int(count,1); _int(cols,1); _int(rows,1)
    base=set(points); reached={points[0]}; queue=deque(reached)
    while queue:
        x,y=queue.popleft()
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in base and p not in reached: reached.add(p); queue.append(p)
    if reached!=base: raise ValueError('Pentomino nicht kantenverbunden')
    if len(step)!=2 or any(type(v) is not int for v in step) or tuple(step)==(0,0):
        raise ValueError('Ungueltiger Wiederholungsschritt')
    seen=set(); result=[]
    for i in range(count):
        group={(x+i*step[0],y+i*step[1]) for x,y in base}
        if any(not (0<=x<cols and 0<=y<rows) for x,y in group) or seen&group:
            raise ValueError('Muster ueberlappt oder passt nicht ins Raster')
        result.append(group); seen|=group
    return result


def draw_strip(c,x,y,cols,rows,cell,groups,profile,category='blue'):
    profile=choose_profile(profile)
    seen=set()
    for group in groups:
        if len(group)!=5 or seen&group or any(not(0<=a<cols and 0<=b<rows) for a,b in group):
            raise ValueError('Ungueltige sichtbare Mustergruppe')
        seen|=group
        for a,b in group: draw_rect(c,x+a*cell,y+b*cell,cell,cell,profile,category)
    grid(c,x,y,cols,rows,cell,profile)
    c.saveState(); c.setStrokeGray(0); c.setLineWidth(1.3)
    for group in groups:
        for a,b in group:
            for da,db,edge in ((0,-1,(a,b,a+1,b)),(1,0,(a+1,b,a+1,b+1)),
                               (0,1,(a,b+1,a+1,b+1)),(-1,0,(a,b,a,b+1))):
                if (a+da,b+db) not in group:
                    ax,ay,bx,by=edge; c.line(x+ax*cell,y+ay*cell,x+bx*cell,y+by*cell)
    c.restoreState()


def building(heights):
    if not heights or not heights[0] or any(len(row)!=len(heights[0]) for row in heights):
        raise ValueError('Rechteckiger Bauplan erforderlich')
    nr=len(heights); voxels=set(); total=0
    for r,row in enumerate(heights):
        for x,h in enumerate(row):
            _int(h); total+=h
            voxels.update((x,nr-1-r,z) for z in range(h))
    if not total or len(voxels)!=total: raise ValueError('Leeres oder inkonsistentes Gebaeude')
    return voxels,total


def visible_faces(heights):
    """Exposed camera-facing faces. Painter order far-to-near, consistent with projection.
    This validates model geometry, not unique recoverability of a hidden column.
    """
    voxels,_=building(heights); faces=[]
    for x,y,z in sorted(voxels,key=lambda v:(v[0]-v[1]+v[2],v)):
        for side,neighbor,pts in (
            ('front',(x,y-1,z),[(x,y,z),(x+1,y,z),(x+1,y,z+1),(x,y,z+1)]),
            ('right',(x+1,y,z),[(x+1,y,z),(x+1,y+1,z),(x+1,y+1,z+1),(x+1,y,z+1)]),
            ('top',(x,y,z+1),[(x,y,z+1),(x+1,y,z+1),(x+1,y+1,z+1),(x,y+1,z+1)])):
            if neighbor not in voxels: faces.append((side,pts))
    return faces


def draw_cube_building(c,x,y,heights,edge,profile):
    profile=choose_profile(profile); check_geometry(x,y,edge)
    if edge<=0: raise ValueError('Positive Wuerfelkante erforderlich')
    faces=visible_faces(heights)
    def project(p):
        a,b,d=p; return x+edge*(a+.48*b),y+edge*(d+.36*b)
    tones={'front':(.97,.89,.60),'right':(.86,.74,.43),'top':(1,.96,.78)}
    grays={'front':.9,'right':.72,'top':.98}
    c.saveState(); c.setStrokeGray(0); c.setLineWidth(.65)
    for side,pts in faces:
        xy=[project(p) for p in pts]; p=c.beginPath(); p.moveTo(*xy[0])
        for pp in xy[1:]: p.lineTo(*pp)
        p.close()
        if profile=='farbe': c.setFillColorRGB(*tones[side])
        else: c.setFillGray(1 if profile=='sw' else grays[side])
        c.drawPath(p,stroke=1,fill=1)
    c.restoreState()
    coords=[project(p) for _,pts in faces for p in pts]
    return min(a for a,b in coords),min(b for a,b in coords),max(a for a,b in coords)-min(a for a,b in coords),max(b for a,b in coords)-min(b for a,b in coords)


def draw_plan(c,x,y,heights,cell,profile,*,solution=False,footprint=True):
    building(heights); profile=choose_profile(profile); check_geometry(x,y,cell)
    if cell<=0: raise ValueError('Positive Kaestchenweite erforderlich')
    rows=len(heights); cols=len(heights[0]); c.saveState(); c.setStrokeGray(0); c.setFillGray(0)
    c.setLineWidth(.65); c.setFont('Helvetica',min(13,cell*.5))
    for r,row in enumerate(heights):
        for a,h in enumerate(row):
            xx=x+a*cell; yy=y+(rows-1-r)*cell
            if h or not footprint: c.rect(xx,yy,cell,cell,stroke=1,fill=0)
            if solution and h: c.drawCentredString(xx+cell/2,yy+cell*.34,str(h))
    c.setFont('Helvetica',10); c.drawCentredString(x+cols*cell/2,y-13,'vorne')
    c.restoreState()


def equivalence_groups(values):
    """Keys are card IDs. Values normalized exactly to a common unit beforehand."""
    if not values: raise ValueError('Keine Karten')
    groups=defaultdict(list)
    for key,value in values.items():
        if not isinstance(key,str) or not key: raise ValueError('Karten-ID fehlt')
        groups[q(value)].append(key)
    return [sorted(v) for _,v in sorted(groups.items())]


def digit_candidates(digits, *, minimum=None, maximum=None, parity=None):
    if not digits or len(digits)>8 or any(type(d) is not int or not 0<=d<=9 for d in digits):
        raise ValueError('1 bis 8 Ziffernkarten erforderlich')
    if parity not in (None,'even','odd'): raise ValueError('Unbekannte Paritaet')
    result=set()
    for seq in set(permutations(digits)):
        if len(seq)>1 and seq[0]==0: continue
        n=int(''.join(map(str,seq)))
        if minimum is not None and n<minimum or maximum is not None and n>maximum: continue
        if parity is not None and n%2!=(parity=='odd'): continue
        result.add(n)
    return sorted(result)


def closest_numbers(numbers,target):
    if not numbers: raise ValueError('Keine gueltigen Kandidaten')
    d=min(abs(n-target) for n in numbers)
    return sorted(set(n for n in numbers if abs(n-target)==d))


def chain_steps(start, delta, end):
    if any(type(n) is not int for n in (start,delta,end)) or delta==0:
        raise ValueError('Ganzzahlige Kette mit Schritt ungleich Null erforderlich')
    k,r=divmod(end-start,delta)
    if r or k<=0: raise ValueError('Ziel nicht durch positive ganze Schrittzahl erreichbar')
    return k
