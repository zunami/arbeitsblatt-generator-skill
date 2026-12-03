#!/usr/bin/env python3
"""Vector graphics for school worksheets. Positions and dimensions are PDF points.
Keep inputs and computed values in the shared task model. No implicit answer drawing.
"""
from fractions import Fraction
from math import cos, sin, radians, atan2, pi
from reportlab.lib.units import mm
from druckprofile import choose_profile, draw_rect, draw_mosaic, set_ink, check_geometry
from visual_math_quality_gate import q, clock_angles, chart_data, numberline_position, cell_set


def grid(c, x,y,cols,rows,cell,profile='sw', *, strong_every=None):
    check_geometry(x,y,cell)
    if type(cols) is not int or type(rows) is not int or min(cols,rows,cell)<=0:
        raise ValueError('Positive grid dimensions required')
    profile=choose_profile(profile)
    c.saveState(); set_ink(c,profile,gray=0 if profile=='sw' else 0.62)
    for i in range(cols+1):
        c.setLineWidth(0.7 if i in (0,cols) or strong_every and i%strong_every==0 else 0.25)
        c.line(x+i*cell,y,x+i*cell,y+rows*cell)
    for j in range(rows+1):
        c.setLineWidth(0.7 if j in (0,rows) or strong_every and j%strong_every==0 else 0.25)
        c.line(x,y+j*cell,x+cols*cell,y+j*cell)
    c.restoreState()
    return x,y,cols*cell,rows*cell


def numberline(c,x,y,width,minimum,maximum,step,profile='sw', *, label_every=1,marked=(),blank_labels=()):
    """Linear integer/rational ticks; explicit blank_labels retain tick, hide label."""
    check_geometry(x,y,width)
    lo,hi,st=map(q,(minimum,maximum,step))
    if hi<=lo or st<=0 or width<=0 or (hi-lo)%st:
        raise ValueError('Uniform ticks must fit line')
    n=int((hi-lo)/st)
    if n>100 or type(label_every) is not int or label_every<=0:
        raise ValueError('Excessive ticks or invalid label spacing')
    blanks={q(v) for v in blank_labels}
    if any(v<lo or v>hi or (v-lo)%st for v in blanks):
        raise ValueError('Blank labels must lie on ticks')
    profile=choose_profile(profile)
    c.saveState(); set_ink(c,profile); c.setLineWidth(.9); c.line(x,y,x+width,y)
    c.setFont('Helvetica',10)
    previous_right=None
    for i in range(n+1):
        val=lo+i*st; px=x+float(numberline_position(val,lo,hi,str(width)))
        major=(i%label_every==0 or i==n)
        c.line(px,y-(3 if major else 1.5)*mm,px,y+(3 if major else 1.5)*mm)
        if major and val not in blanks:
            label=str(val.numerator) if val.denominator==1 else str(val)
            half=c.stringWidth(label,'Helvetica',10)/2
            if previous_right is not None and px-half<previous_right+1.5*mm:
                c.restoreState(); raise ValueError('Number line tick labels overlap')
            c.drawCentredString(px,y-6*mm,label); previous_right=px+half
    for value in marked:
        px=x+float(numberline_position(value,lo,hi,str(width)))
        if profile=='farbe': c.setFillColorRGB(.7,.12,.13)
        else: c.setFillGray(0)
        c.circle(px,y+4.4*mm,1.3*mm,stroke=0,fill=1)
    c.restoreState(); return x,y-8*mm,width,14*mm


def bar_chart(c,x,y,width,height,labels,counts,maximum,step,profile='sw', *, show_bars=True, unit='Anzahl', keys=None, horizontal=False):
    """Counts and scale from exact model. x,y are the lower-left of plot area.
    Caller reserves margins for labels and unit. show_bars=False is a blank chart.
    """
    check_geometry(x,y,width,height)
    if min(width,height)<=0: raise ValueError('Positive chart size required')
    data=chart_data(labels,counts,maximum,step)
    if keys is not None and len(keys)!=len(labels): raise ValueError('Category keys do not match data')
    profile=choose_profile(profile); c.saveState(); c.setFont('Helvetica',10); set_ink(c,profile)
    c.drawString(x,y+height+3*mm,unit)
    n=len(labels)
    if horizontal:
        band=height/n
        if band<9*mm: raise ValueError('Not enough row height')
        for tick in data['ticks']:
            px=x+width*tick/maximum
            set_ink(c,profile,gray=0 if profile=='sw' else .65); c.setLineWidth(.25); c.line(px,y,px,y+height)
            set_ink(c,profile); c.drawCentredString(px,y-4*mm,str(tick))
        for i,(label,nval) in enumerate(zip(labels,counts)):
            py=y+height-(i+.5)*band
            c.drawRightString(x-2*mm,py-3,str(label))
            if show_bars and nval:
                draw_rect(c,x,py-band*.28,width*nval/maximum,band*.56,profile,keys[i] if keys else None)
    else:
        band=width/n
        if band<12*mm: raise ValueError('Not enough column width')
        for tick in data['ticks']:
            py=y+height*tick/maximum
            set_ink(c,profile,gray=0 if profile=='sw' else .65); c.setLineWidth(.25); c.line(x,py,x+width,py)
            set_ink(c,profile); c.drawRightString(x-2*mm,py-3,str(tick))
        for i,(label,nval) in enumerate(zip(labels,counts)):
            px=x+(i+.5)*band
            if c.stringWidth(str(label),'Helvetica',10)>band-2*mm:
                c.restoreState(); raise ValueError('Chart label needs wider band or wrap')
            c.drawCentredString(px,y-4*mm,str(label))
            if show_bars and nval:
                draw_rect(c,px-band*.28,y,band*.56,height*nval/maximum,profile,keys[i] if keys else None)
    set_ink(c,profile); c.setLineWidth(.9); c.line(x,y,x+width,y); c.line(x,y,x,y+height)
    c.restoreState(); return data


def clock(c,x,y,radius,profile='sw', *, time=None):
    """Analog clock. Omit time for blank hands; explicit time drives exact angles."""
    check_geometry(x,y,radius)
    if radius<12*mm: raise ValueError('Clock too small for 12 labels')
    profile=choose_profile(profile); c.saveState(); set_ink(c,profile); c.setLineWidth(.9)
    c.circle(x,y,radius,stroke=1,fill=0); c.setFont('Helvetica',9)
    for m in range(60):
        a=radians(90-6*m); r0=radius-(2.0 if m%5==0 else .9)*mm
        c.setLineWidth(.8 if m%5==0 else .3)
        c.line(x+r0*cos(a),y+r0*sin(a),x+radius*cos(a),y+radius*sin(a))
    for h in range(1,13):
        a=radians(90-30*h); r0=radius-4.1*mm
        c.drawCentredString(x+r0*cos(a),y+r0*sin(a)-3,str(h))
    if time is not None:
        angles=clock_angles(time)
        for label,lw,length in (('hour',1.8,.46),('minute',1.1,.72)):
            a=radians(90-float(angles[label])); c.setLineWidth(lw)
            c.line(x,y,x+radius*length*cos(a),y+radius*length*sin(a))
    c.circle(x,y,.9*mm,stroke=0,fill=1); c.restoreState()
    return (x-radius,y-radius,2*radius,2*radius)


def polyline(c,x,y,vertices,cell,profile='sw', *, closed=True, key=None):
    """Draw grid/model vertices at exact unit scale (cell in points)."""
    from druckprofile import draw_region
    check_geometry(x,y,cell)
    if cell<=0 or len(vertices)<(3 if closed else 2): raise ValueError('Invalid figure')
    vertices=[(float(q(a)),float(q(b))) for a,b in vertices]
    coords=[(x+a*cell,y+b*cell) for a,b in vertices]
    path=c.beginPath(); path.moveTo(*coords[0])
    for p in coords[1:]: path.lineTo(*p)
    xs,ys=zip(*coords); bounds=(min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys))
    if closed: path.close()
    if closed and key is not None:
        draw_region(c,path,bounds,profile,key)
    else:
        c.saveState(); set_ink(c,profile); c.setLineWidth(1.0); c.drawPath(path,stroke=1,fill=0); c.restoreState()
    return bounds


def raster_figure(c,x,y,cells,cell,profile='sw', *, key=None):
    cells=cell_set(cells)
    check_geometry(x,y,cell)
    if cell<=0: raise ValueError('Positive cell size required')
    for a,b in sorted(cells): draw_rect(c,x+a*cell,y+b*cell,cell,cell,profile,key)
    c.saveState(); set_ink(c,profile); c.setLineWidth(1.25)
    for a,b in cells:
        xx,yy=x+a*cell,y+b*cell
        for da,db,line in ((-1,0,(xx,yy,xx,yy+cell)),(1,0,(xx+cell,yy,xx+cell,yy+cell)),
                           (0,-1,(xx,yy,xx+cell,yy)),(0,1,(xx,yy+cell,xx+cell,yy+cell))):
            if (a+da,b+db) not in cells: c.line(*line)
    c.restoreState()


def right_angle_marker(c,x,y,start_degrees, radius=4*mm,profile='sw'):
    """Quarter-circle and dot. start_degrees measured CCW from +x; caller verifies angle."""
    check_geometry(x,y,start_degrees,radius)
    if radius<=0: raise ValueError('Positive radius required')
    c.saveState(); set_ink(c,profile); c.setLineWidth(.75)
    c.arc(x-radius,y-radius,x+radius,y+radius,start_degrees,90)
    a=radians(start_degrees+45); c.circle(x+radius*.53*cos(a),y+radius*.53*sin(a),.6*mm,fill=1,stroke=0)
    c.restoreState()
