#!/usr/bin/env python3
"""Exact additional validators for graphical primary-school mathematics.
Not a substitute for checking the rendered page, teaching method or wording.
CLI: JSON list of {'id': ..., 'type': ..., 'params': {...}, 'expected': ...}.
Fractions are JSON strings, e.g. "3/8"; expected must match normalized result.
"""
import argparse
import itertools
import json
from collections import Counter, deque
from fractions import Fraction
from math import prod


def q(value):
    if isinstance(value, bool) or not isinstance(value, (int, str, Fraction)):
        raise ValueError('Use exact integers or rational/decimal strings, not floats')
    return Fraction(value)


def integer(value, *, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        raise ValueError('Invalid integer')
    return value


def vector(p, n=2):
    if not isinstance(p, (list, tuple)) or len(p) != n:
        raise ValueError(f'Expected {n}-dimensional coordinate')
    return tuple(q(v) for v in p)


def cell_set(cells, dim=2):
    result = set()
    for c in cells:
        if len(c) != dim:
            raise ValueError('Wrong cell dimension')
        c = tuple(integer(v) for v in c)
        if c in result:
            raise ValueError('Duplicate cell')
        result.add(c)
    if not result:
        raise ValueError('Empty cell set')
    return result


def area_perimeter(cells, cell_side=1):
    cells = cell_set(cells)
    side = q(cell_side)
    if side <= 0:
        raise ValueError('Cell side must be positive')
    # Two independent boundary counts: exposed sides and 4N-2E.
    directions = ((1,0),(-1,0),(0,1),(0,-1))
    exposed = sum((x+dx,y+dy) not in cells for x,y in cells for dx,dy in directions)
    shared = sum((x+dx,y+dy) in cells for x,y in cells for dx,dy in ((1,0),(0,1)))
    if exposed != 4*len(cells)-2*shared:
        raise ValueError('Boundary cross-check failed')
    return {'area': len(cells)*side*side, 'perimeter': exposed*side}


def mosaic_fractions(matrix, categories=None):
    if not matrix or not matrix[0] or any(len(row)!=len(matrix[0]) for row in matrix):
        raise ValueError('Nonempty rectangular matrix required')
    flat = [v for row in matrix for v in row]
    if any(not isinstance(v,str) or not v for v in flat):
        raise ValueError('Every cell must have an explicit category')
    if categories is None:
        categories = sorted(set(flat))
    if len(set(categories)) != len(categories) or not set(flat).issubset(categories):
        raise ValueError('Incomplete or duplicate category legend')
    counts = Counter(flat)
    result = {k: Fraction(counts[k],len(flat)) for k in categories}
    if sum(result.values()) != 1:
        raise ValueError('Fractions do not cover the whole')
    return result


def wheel_probability(sectors, winners, weights=None):
    if not sectors or not winners or len(set(winners)) != len(winners):
        raise ValueError('Nonempty sectors and unique winner categories required')
    weights = [Fraction(1)]*len(sectors) if weights is None else [q(w) for w in weights]
    if len(weights)!=len(sectors) or any(w<=0 for w in weights):
        raise ValueError('Sector weights must be positive and match sectors')
    return sum((w for s,w in zip(sectors,weights) if s in winners),Fraction(0))/sum(weights)


def wheel_ranking(wheels, winners):
    if not wheels:
        raise ValueError('No wheels')
    chances={name:wheel_probability(sectors,winners) for name,sectors in wheels.items()}
    # Explicit groups retain ties. Do not invent a total ordering for equal odds.
    return {'probabilities': chances,
            'ascending': [[name for name in sorted(chances) if chances[name]==p]
                          for p in sorted(set(chances.values()))]}


def numberline_position(value, minimum, maximum, width):
    v, lo, hi, w = map(q,(value,minimum,maximum,width))
    if not lo<=v<=hi or hi<=lo or w<=0:
        raise ValueError('Invalid number line or value outside range')
    x=(v-lo)*w/(hi-lo)
    if lo+x*(hi-lo)/w != v:
        raise ValueError('Inverse coordinate failed')
    return x


def transform(points, scale=1, origin=(0,0), translate=(0,0), mirror=None):
    f=q(scale); ox,oy=vector(origin); dx,dy=vector(translate)
    if f<=0 or not points:
        raise ValueError('Positive scale and points required')
    result=[]
    for p in points:
        x,y=vector(p); x=ox+f*(x-ox)+dx; y=oy+f*(y-oy)+dy
        if mirror is not None:
            if mirror['axis']=='x': x=2*q(mirror['at'])-x
            elif mirror['axis']=='y': y=2*q(mirror['at'])-y
            else: raise ValueError('Mirror axis must be x or y coordinate')
        result.append((x,y))
    return result


def line_relation(a,b,c,d):
    a,b,c,d=map(vector,(a,b,c,d))
    u=(b[0]-a[0],b[1]-a[1]); v=(d[0]-c[0],d[1]-c[1])
    if u==(0,0) or v==(0,0): raise ValueError('Degenerate line')
    return {'parallel':u[0]*v[1]-u[1]*v[0]==0,
            'perpendicular':u[0]*v[0]+u[1]*v[1]==0}


# Exact unit factors expressed in common base units; calendar not guessed.
UNIT_GROUPS={
 'length': {'mm':1,'cm':10,'dm':100,'m':1000,'km':1000000},
 'area': {'mm2':1,'cm2':100,'dm2':10000,'m2':1000000,'km2':1000000000000},
 'mass': {'g':1,'dag':10,'kg':1000,'t':1000000},
 'volume': {'ml':1,'l':1000},
 'time': {'s':1,'min':60,'h':3600,'d':86400,'W':604800},
 'calendar_month': {'month':1,'year':12},
 'money': {'c':1,'EUR':100},
}


def convert(value, source, target):
    value=q(value)
    if value<0: raise ValueError('Negative quantity not supported')
    source=source.replace('²','2'); target=target.replace('²','2')
    for units in UNIT_GROUPS.values():
        if source in units and target in units:
            result=value*units[source]/units[target]
            if result*units[target] != value*units[source]:
                raise ValueError('Conversion inverse check failed')
            return result
    raise ValueError('Unknown unit or incompatible dimensions/calendar assumption')


def clock_minutes(text):
    if not isinstance(text,str) or text.count(':')!=1:
        raise ValueError('Use HH:MM')
    a,b=text.split(':')
    if not (a.isdigit() and b.isdigit() and len(a) in (1,2) and len(b)==2):
        raise ValueError('Use HH:MM')
    h,m=int(a),int(b)
    if not (0<=h<24 and 0<=m<60): raise ValueError('Invalid time')
    return h*60+m


def clock_angles(time):
    minutes=clock_minutes(time); h,m=divmod(minutes,60)
    return {'hour':Fraction((h%12)*60+m,2), 'minute':6*m}


def duration(start,end, next_day=False):
    if type(next_day) is not bool: raise ValueError('next_day must be boolean')
    result=clock_minutes(end)-clock_minutes(start)+(1440 if next_day else 0)
    if result<0: raise ValueError('Specify next_day explicitly for midnight crossing')
    return result


def arithmetic(expr):
    if not isinstance(expr,list): return q(expr)
    if len(expr)!=3 or expr[0] not in ('+','-','*',':'):
        raise ValueError('Expression must be [operator, left, right]')
    op,a,b=expr[0],arithmetic(expr[1]),arithmetic(expr[2])
    if op=='+': return a+b
    if op=='-': return a-b
    if op=='*': return a*b
    if b==0: raise ValueError('Division by zero')
    return a/b


def interval_classes(expressions, intervals):
    """Closed integer intervals; reject ambiguous overlaps, uncovered results, fractional results."""
    if not intervals or not expressions: raise ValueError('Need intervals and expressions')
    keys=set(); spans=[]
    for entry in intervals:
        key=entry['key']; lo=integer(entry['min']); hi=integer(entry['max'])
        if not isinstance(key,str) or not key or key in keys or hi<lo:
            raise ValueError('Invalid interval legend')
        if any(max(lo,a)<=min(hi,b) for _,a,b in spans):
            raise ValueError('Overlapping closed intervals')
        keys.add(key); spans.append((key,lo,hi))
    # Contiguous integer ranges are mandatory for a color result strip.
    sorted_spans=sorted(spans,key=lambda t:t[1])
    if any(b+1!=c for (_,_,b),(_,c,_) in zip(sorted_spans,sorted_spans[1:])):
        raise ValueError('Gap in interval strip')
    result=[]
    for expr in expressions:
        v=arithmetic(expr)
        matching=[k for k,a,b in spans if a<=v<=b]
        if v.denominator!=1 or len(matching)!=1:
            raise ValueError('Result not an integer covered by exactly one interval')
        result.append({'value':int(v),'category':matching[0]})
    return result


def pair_matches(left,right,require_unique=True):
    """One-to-one equivalence between numeric/rational values; return zero-based partner indices."""
    if not left or len(left)!=len(right) or len(left)>9:
        raise ValueError('Use equal lists with 1–9 cards')
    a=[q(v) for v in left]; b=[q(v) for v in right]
    if Counter(a)!=Counter(b): raise ValueError('No complete bijection')
    solutions=[]
    for p in itertools.permutations(range(len(b))):
        if all(a[i]==b[j] for i,j in enumerate(p)):
            solutions.append(list(p))
            if require_unique and len(solutions)>1:
                raise ValueError('Multiple valid bijections')
    return solutions


def chart_data(categories,counts,maximum,step):
    if not categories or len(categories)!=len(counts) or len(set(categories))!=len(categories):
        raise ValueError('Categories must be unique and match data')
    counts=[integer(v,minimum=0) for v in counts]; top=integer(maximum,minimum=1); tick=integer(step,minimum=1)
    if top%tick or max(counts)>top: raise ValueError('Inadequate/uneven chart scale')
    return {'total':sum(counts),'bars':dict(zip(categories,counts)),
            'relative_heights':[Fraction(n,top) for n in counts], 'ticks':list(range(0,top+1,tick))}


def coin_combinations(target, coins, max_coins):
    target=integer(target,minimum=0); max_coins=integer(max_coins,minimum=0)
    coins=[integer(c,minimum=1) for c in coins]
    if not coins or len(set(coins))!=len(coins) or len(coins)>10 or max_coins>30:
        raise ValueError('Invalid coin set or too large enumeration')
    found=[]
    def walk(i,remaining,budget,partial):
        if i==len(coins):
            if remaining==0: found.append(partial)
            return
        for n in range(min(budget,remaining//coins[i])+1):
            walk(i+1,remaining-n*coins[i],budget-n,partial+[n])
    walk(0,target,max_coins,[])
    if any(sum(a*c for a,c in zip(p,coins))!=target or sum(p)>max_coins for p in found):
        raise ValueError('Coin combination verification failed')
    return found


def combinations(groups):
    if not groups or any(not g or len(set(g))!=len(g) for g in groups):
        raise ValueError('Each choice group needs unique options')
    if prod(map(len,groups))>10000: raise ValueError('Too many paths')
    result=list(itertools.product(*groups))
    if len(result)!=prod(map(len,groups)): raise ValueError('Path count failed')
    return result


def cube_projections(cubes):
    """Occupancy only, no visible-color claims. x right, y away from viewer, z up."""
    cells=cell_set(cubes,3)
    if any(min(c)<0 for c in cells): raise ValueError('Use nonnegative cube positions')
    for x,y,z in cells:
        if z>0 and (x,y,z-1) not in cells: raise ValueError('Unsupported cube')
    maxx=max(x for x,y,z in cells); maxy=max(y for x,y,z in cells)
    heights={}
    for x,y,z in cells: heights[(x,y)]=max(heights.get((x,y),0),z+1)
    return {'front':sorted({(x,z) for x,y,z in cells}), 'back':sorted({(maxx-x,z) for x,y,z in cells}),
            'right':sorted({(y,z) for x,y,z in cells}), 'left':sorted({(maxy-y,z) for x,y,z in cells}),
            'top':sorted(heights), 'heights':[[x,y,h] for (x,y),h in sorted(heights.items())]}


def neg(v): return tuple(-x for x in v)


def cube_net(cells):
    """Six grid squares: propagate orthogonal face frames through 90 degree folds.
    Return whether a net folds to six distinct cube faces, and opposite cell pairs.
    Does not validate unequal-sided cuboid nets.
    """
    cells=cell_set(cells)
    if len(cells)!=6: return {'valid':False,'opposite':[]}
    root=min(cells); frames={root:((1,0,0),(0,1,0),(0,0,1))}; todo=deque([root])
    while todo:
        x,y=todo.popleft(); u,v,n=frames[(x,y)]
        options=[((x+1,y),(neg(n),v,u)),((x-1,y),(n,v,neg(u))),
                 ((x,y+1),(u,neg(n),v)),((x,y-1),(u,n,neg(v)))]
        for nxt,frame in options:
            if nxt not in cells: continue
            if nxt in frames:
                if frames[nxt]!=frame: return {'valid':False,'opposite':[]}
            else:
                frames[nxt]=frame; todo.append(nxt)
    if len(frames)!=6 or len({f[2] for f in frames.values()})!=6:
        return {'valid':False,'opposite':[]}
    opposite=[]
    for a,b in itertools.combinations(sorted(frames),2):
        if frames[a][2]==neg(frames[b][2]): opposite.append([a,b])
    if len(opposite)!=3: raise ValueError('Opposite face verification failed')
    return {'valid':True,'opposite':opposite}


def normalized(x):
    if isinstance(x,Fraction): return x.numerator if x.denominator==1 else str(x)
    if isinstance(x,dict): return {k:normalized(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [normalized(v) for v in x]
    return x


CHECKERS={f.__name__:f for f in (area_perimeter,mosaic_fractions,wheel_probability,wheel_ranking,numberline_position,
          transform,line_relation,convert,clock_angles,duration,interval_classes,pair_matches,chart_data,
          coin_combinations,combinations,cube_projections,cube_net)}


def check(task):
    if task['type'] not in CHECKERS: raise ValueError('Unsupported visual task type')
    result=normalized(CHECKERS[task['type']](**task['params']))
    expected=task['expected']
    # JSON serialization preserves type differences (e.g. True versus 1).
    ok=json.dumps(result,sort_keys=True)==json.dumps(expected,sort_keys=True)
    return {'id':task['id'],'ok':ok,'computed':result}


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('tasks'); args=ap.parse_args()
    with open(args.tasks,encoding='utf-8') as f: tasks=json.load(f)
    if not isinstance(tasks,list) or not tasks: raise SystemExit('Nonempty task list required')
    ids=set(); results=[]
    for t in tasks:
        try:
            ident=t['id']
            if not isinstance(ident,str) or not ident or ident in ids: raise ValueError('Invalid/duplicate id')
            ids.add(ident); results.append(check(t))
        except (ValueError,TypeError,KeyError,ZeroDivisionError,AttributeError) as e:
            results.append({'id':t.get('id') if isinstance(t,dict) else None,'ok':False,'error':str(e)})
    print(json.dumps(results,ensure_ascii=False,indent=2)); raise SystemExit(0 if all(r['ok'] for r in results) else 1)

if __name__=='__main__': main()
