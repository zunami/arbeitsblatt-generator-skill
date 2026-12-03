#!/usr/bin/env python3
"""Starter renderers for mixed VS practice; other task families register their own.
Solutions are independently recomputed before drawing. No invented source references.
"""
from reportlab.lib.units import mm
from serienplanung import require
from serien_pdf import text, wrapped, field
from mathe_grafikbausteine import numberline, grid
from schriftliche_division import solution, draw_division, required_height
from fehlertraining import simulate


def rounded(n,base):
    require(type(n) is int and n>=0 and base in (10,100,1000),'Invalid rounding data')
    lo=(n//base)*base; hi=lo+base
    ans=hi if n-lo>=hi-n else lo
    assert ans%base==0 and abs(n-ans)<=base//2
    return ans


def line_answer(c,x,y,w,h,ans,solved,min_w=30):
    c.setStrokeGray(0); c.setLineWidth(.6); c.rect(x,y,w,h,stroke=1,fill=0)
    if solved: text(c,x+3*mm,y+3*mm,ans)
    return field(x,y,w,h,min_w,9)


def rounding_table(c,t,x,top,width,height,solved,profile):
    p=t['problem']; ns=p['numbers']; bases=p['bases']
    expected=[[rounded(n,b) for b in bases] for n in ns]
    require(expected==t['solution'],'Wrong rounding table solution')
    require(1<=len(ns)<=8 and len(bases)==len(set(bases)) and len(bases)>0,'Bad table size')
    y=wrapped(c,x,top,width,t['instruction'],bold=True)-2*mm
    row_h=11*mm; w=width/(1+len(bases)); fields=[]
    require(y-(len(ns)+1)*row_h>=top-height,'Rounding table does not fit')
    c.setStrokeGray(0); c.setLineWidth(.6)
    for i,head in enumerate(['Zahl']+[{10:'Zehner',100:'Hunderter',1000:'Tausender'}[b] for b in bases]):
        c.rect(x+i*w,y-row_h,w,row_h); text(c,x+i*w+3*mm,y-row_h+3*mm,head,12,True)
    for r,n in enumerate(ns):
        yy=y-(r+2)*row_h
        c.rect(x,yy,w,row_h); text(c,x+3*mm,yy+3*mm,n)
        for j,a in enumerate(expected[r]): fields.append(line_answer(c,x+(j+1)*w,yy,w,row_h,a,solved))
    return fields


def rounding_numberline(c,t,x,top,width,height,solved,profile):
    p=t['problem']; n,b=p['number'],p['base']; expected=rounded(n,b)
    require(expected==t['solution'],'Wrong rounding number line solution')
    lo=(n//b)*b; hi=lo+b
    y=wrapped(c,x,top,width,t['instruction'],bold=True)-4*mm
    px=x+12*mm; plot=width-24*mm; yy=y-20*mm
    text(c,x,y-4*mm,f'Zahl: {n}     Runde auf { {10:"Zehner",100:"Hunderter",1000:"Tausender"}[b]}')
    numberline(c,px,yy,plot,lo,hi,b//10,profile,label_every=5,marked=[n])
    text(c,x,yy-20*mm,'Gerundete Zahl:')
    a_y=yy-24*mm
    require(a_y>=top-height,'Number line block does not fit')
    return [line_answer(c,x+47*mm,a_y,40*mm,11*mm,expected,solved)]


def error_task(c,t,x,top,width,height,solved,profile):
    p=t['problem']; require(p.get('maximum',10000)<=10000,'Starter error renderer limited to ZR 10000; use adapted renderer for larger numbers'); generated=simulate(p['kind'],*p['operands'],maximum=p.get('maximum',10000))
    require(t['solution']==generated['correct'] and p['wrong']==generated['wrong'],'Error example mismatch')
    require(isinstance(generated['correct'],int),'Use the division-specific renderer for quotient errors')
    y=wrapped(c,x,top,width,t['instruction'],bold=True)-2*mm
    a,b=generated['operands']; operator={'*':'·'}.get(generated['operator'],generated['operator'])
    text(c,x,y-5*mm,f'Fehlerhafte Rechnung: {a} {operator} {b} = {generated["wrong"]}',13)
    steps=generated['synthetic_steps']
    evidence='; '.join(f'{["Einer","Zehner","Hunderter","Tausender","Zehntausender"][s["place"]]}: {s["a"]}{operator}{s["b"]}, Ziffer {s["written"]}' for s in steps)
    y=wrapped(c,x,y-10*mm,width,'So wurde gerechnet: '+evidence,11,15)-7*mm
    text(c,x,y-4*mm,'Richtiges Ergebnis:'); first=line_answer(c,x+49*mm,y-8*mm,38*mm,11*mm,generated['correct'],solved)
    y-=17*mm; text(c,x,y-3*mm,'Rechenweg:')
    gtop=y-6*mm; gcell=6*mm; gcols=11; grows=4; gb=gtop-grows*gcell
    grid(c,x,gb,gcols,grows,gcell,profile)
    if solved:
        # Correct vertical placement and result. Carry/borrow explanation is below.
        c.setFillGray(0); c.setFont('Helvetica',12)
        right=x+(gcols-2.5)*gcell
        for ri,val in enumerate((a,b,generated['correct'])):
            row=ri if ri<2 else 3
            for j,digit in enumerate(reversed(str(val))): c.drawCentredString(right-j*gcell,gtop-(row+.72)*gcell,digit)
        c.drawCentredString(x+1.5*gcell,gtop-1.72*gcell,operator)
        if generated['operator'] in ('+','*'):
            carry=0; c.setFont('Helvetica',9)
            for j in range(max(len(str(a)),len(str(b))) if generated['operator']=='+' else len(str(a))):
                u=(a//10**j)%10; v=(b//10**j)%10
                carry=(u+v+carry)//10 if generated['operator']=='+' else (u*b+carry)//10
                if carry: c.drawCentredString(right-(j+1)*gcell,gtop-2.68*gcell,str(carry))
        c.setStrokeGray(0); c.setLineWidth(.8); c.line(x+gcell,gtop-3*gcell,x+gcols*gcell-gcell,gtop-3*gcell)
    calc=field(x,gb,gcols*gcell,grows*gcell,60,24,kind='grid')
    y=gb-5*mm; text(c,x,y-3*mm,'Was ist passiert?')
    answer_y=y-28*mm; require(answer_y>=top-height,'Error block does not fit')
    c.setStrokeGray(0); c.setLineWidth(.5)
    for j in (0,1): c.line(x,answer_y+j*10*mm,x+width,answer_y+j*10*mm)
    if solved: wrapped(c,x+2*mm,answer_y+20*mm,width-4*mm,generated['explanation'],12,20)
    return [first,calc,field(x,answer_y,width,22*mm,120,18)]


def written_division(c,t,x,top,width,height,solved,profile):
    p=t['problem']; a,b=p['dividend'],p['divisor']; q,r,_=solution(a,b)
    require(t['solution']=={'quotient':q,'remainder':r},'Division solution mismatch')
    y=wrapped(c,x,top,width,t['instruction'],bold=True)-3*mm
    cell=6*mm; cols=int(width/cell); rows=int(required_height(a,b,cell=cell,padding=0)/cell+0.001)
    h=rows*cell; bottom=y-h
    require(bottom>=top-height,'Insufficient full division writing area')
    grid(c,x,bottom,cols,rows,cell,profile)
    if solved: draw_division(c,x,y,a,b,cell=cell,total_cols=cols,grid=False,font_size=12,min_bottom=top-height)
    else:
        xpos=x+1.4*cell; baseline=y-.5*cell-.35*12
        c.setFillGray(0); c.setFont('Helvetica',12)
        for j,d in enumerate(str(a)): c.drawCentredString(xpos+j*cell,baseline,d)
        c.drawString(xpos+(len(str(a))-.27)*cell,baseline,f': {b} =')
    # Header row already contains printed operands, so validate the blank working rows separately.
    return [field(x,bottom,cols*cell,h-cell,90,(rows-1)*6,kind='grid')]


RENDERERS={'rounding_table':rounding_table,'rounding_numberline':rounding_numberline,'error_task':error_task,'written_division':written_division}
