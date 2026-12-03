#!/usr/bin/env python3
"""Reusable A4 page compositor, paired outputs, manifest and automated PDF preflight.
Register task-specific renderers: (canvas, task, x, top, width, height, solved, profile)
-> list of answer-field dicts with bottom-left PDF coordinates. See reference.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
from math import isfinite
import re
import zipfile

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from serienplanung import analyze, digest, require
from druckprofile import choose_profile

W,H=A4
M=15*mm
TOP=H-47*mm
BOTTOM=23*mm
GAP=5*mm


def file_hash(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def box(x,y,w,h):
    """Convert bottom-left ReportLab coordinates to top-left PDF inspection coordinates."""
    return [x,H-y-h,x+w,H-y]


def text(c,x,y,value,size=12,bold=False):
    c.setFillGray(0); c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    c.drawString(x,y,str(value))


def wrapped(c,x,top,width,value,size=12,leading=17,bold=False):
    """Wrap at actual text width; return next usable top position."""
    font='Helvetica-Bold' if bold else 'Helvetica'; y=top
    for paragraph in str(value).split('\n'):
        line=''
        for word in paragraph.split():
            require(stringWidth(word,font,size)<=width, f'Word exceeds line: {word}')
            candidate=(line+' '+word).strip()
            if stringWidth(candidate,font,size)>width:
                text(c,x,y-size,line,size,bold); y-=leading; line=word
            else: line=candidate
        text(c,x,y-size,line,size,bold); y-=leading
    return y


def field(x,y,w,h,min_w_mm,min_h_mm,*,kind='blank', label=''):
    require(kind in ('blank','grid','drawing','open'), 'Unknown answer field kind')
    return dict(rect=box(x,y,w,h), min_w_mm=min_w_mm,min_h_mm=min_h_mm, kind=kind,label=label)


def make_pages(model, renderers, profile, out_dir):
    """Create same pages from one validated plan. Task heights are explicit, not squeezed.
    renderers maps renderer name -> callable; each callback is responsible for arithmetic,
    actual task semantics, writing capacity and matching solution. Preflight cannot prove those.
    """
    report=analyze(model); require(report['ok'], f'Planning gate failed: {report["errors"]}')
    profile=choose_profile(profile); tasks={t['id']:t for t in model['tasks']}
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    pages=[]; serial=0
    for day in model['days']:
        groups=[(f'Block {j+1}', ids) for j,ids in enumerate(day['blocks'])]
        if day.get('reserve'): groups.append(('Reserve (freiwillig)',day['reserve']))
        for label,ids in groups:
            y=TOP; entries=[]
            def flush():
                nonlocal entries,serial,y
                if entries:
                    serial+=1; pages.append(dict(page=serial,date=day['date'],block=label,tasks=entries))
                    entries=[]; y=TOP
            for i in ids:
                t=tasks[i]; require(t['renderer'] in renderers, f'No renderer: {t["renderer"]}')
                h=t['height_mm']*mm
                require(isfinite(h) and 20*mm<=h<=TOP-BOTTOM,'Invalid task height')
                if y-h<BOTTOM: flush()
                entries.append(dict(id=i,rect=box(M,y-h,W-2*M,h),task_sha256=digest(t),top=y,height=h))
                y-=h+GAP
            flush()
    model_hash=digest(model)
    for p in pages:
        for e in p['tasks']:
            # Include page-local serial in marker to disambiguate intentionally repeated tasks.
            e['marker']='ID '+hashlib.sha256(f'{p["page"]}:{e["id"]}:{e["task_sha256"]}'.encode()).hexdigest()[:10]
        p['marker']='SEITE '+str(p['page'])+' / '+model_hash[:12]
    result=dict(model_sha256=model_hash,profile=profile,pages=pages, files={})
    for solved,name in [(False,'Arbeitsblatt'),(True,'Loesungen')]:
        path=out/f'{name}.pdf'; c=canvas.Canvas(str(path),pagesize=A4)
        for p in pages:
            text(c,M,H-19*mm,'Probeschularbeit' if model.get('mode')=='simulation' else 'Schularbeitstraining',18,True)
            text(c,M,H-28*mm,p['date']+'  |  '+p['block']+'  |  '+('Lösungen' if solved else 'Arbeitsblatt'),12)
            text(c,M,H-37*mm,'Name:'); c.setStrokeGray(0); c.setLineWidth(.6); c.line(M+16*mm,H-38*mm,M+100*mm,H-38*mm)
            c.line(M,H-42*mm,W-M,H-42*mm)
            for k,e in enumerate(p['tasks'],1):
                t=tasks[e['id']]; top=e['top']; height=e['height']
                text(c,M,top-5*mm,f'{k}.',13,True)
                marker_x=W-M-stringWidth(e['marker'],'Helvetica',8)
                text(c,marker_x,top-5*mm,e['marker'],8)
                # Reserve a separate header strip, so prompt cannot collide with ID or number.
                fields=renderers[t['renderer']](c,t,M,top-9*mm,W-2*M,height-9*mm,solved,profile)
                key='solution_fields' if solved else 'student_fields'
                e[key]=fields or []
            text(c,M,15*mm,p['marker'],9); c.showPage()
        c.save(); result['files'][name]={'name':path.name,'sha256':file_hash(path)}
    # The complete manifest includes the original task/solution fingerprints, and two independent field lists.
    (out/'serienmanifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'stoffabdeckung.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return result


def preflight(model, manifest, directory, *, render_dir=None, visual_review=None):
    """Check every page and every declared field. Geometric checks are conservative;
    legitimate overlaps inside a chart/grid are not blanket errors. Manual page review
    is separately required, bound to final file and PNG hashes, never synthesized.
    """
    import fitz
    directory=Path(directory); findings=[]; evidence=[]; hashes={}
    def fail(msg): findings.append(msg)
    if digest(model)!=manifest['model_sha256']: fail('Model hash mismatch')
    plan_report=analyze(model)
    if not plan_report['ok']: fail('Plan gate failed: '+str(plan_report['errors']))
    expected=[]
    for d in model['days']:
        for j,b in enumerate(d['blocks'],1): expected.extend((d['date'],f'Block {j}',i) for i in b)
        expected.extend((d['date'],'Reserve (freiwillig)',i) for i in d.get('reserve',[]))
    actual=[(p['date'],p['block'],e['id']) for p in manifest['pages'] for e in p['tasks']]
    if actual!=expected: fail('PDF manifest does not match planned task order/role')
    if [p['page'] for p in manifest['pages']]!=list(range(1,len(manifest['pages'])+1)): fail('Nonsequential pages')
    tasks={t['id']:t for t in model['tasks']}
    def valid_rect(rect):
        return len(rect)==4 and all(isinstance(z,(int,float)) and isfinite(z) for z in rect) and rect[0]<rect[2] and rect[1]<rect[3]
    def contains(outer,inner,tol=.8):
        return outer.x0-tol<=inner.x0 and outer.y0-tol<=inner.y0 and outer.x1+tol>=inner.x1 and outer.y1+tol>=inner.y1
    def area_overlap(a,b):
        r=a&b; return max(0,r.get_area())
    page_area=fitz.Rect(M,H-TOP,W-M,H-BOTTOM)
    if render_dir is not None: render_dir=Path(render_dir); render_dir.mkdir(parents=True,exist_ok=True)
    for name in ('Arbeitsblatt','Loesungen'):
        info=manifest['files'][name]; path=directory/info['name']; sha=file_hash(path); hashes[name]=sha
        if sha!=info['sha256']: fail(f'{name}: file hash changed')
        with fitz.open(path) as doc:
            if len(doc)!=len(manifest['pages']): fail(f'{name}: page count mismatch')
            for i,(page,p) in enumerate(zip(doc,manifest['pages']),1):
                prefix=f'{name} p{i}'
                if abs(page.rect.width-W)>.8 or abs(page.rect.height-H)>.8: fail(prefix+': non-A4 size')
                plain=page.get_text()
                if plain.count(p['marker'])!=1: fail(prefix+': missing or repeated page marker')
                spans=[(s['text'],fitz.Rect(s['bbox'])) for b in page.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'] if s['text'].strip()]
                drawings=[(fitz.Rect(d['rect']),d.get('fill'),d.get('type')) for d in page.get_drawings()]
                images=[fitz.Rect(v['bbox']) for v in page.get_image_info()]
                regions=[]
                for e in p['tasks']:
                    if e['id'] not in tasks or digest(tasks[e['id']])!=e['task_sha256']: fail(prefix+': task fingerprint mismatch')
                    if plain.count(e['marker'])!=1: fail(prefix+': missing or repeated task marker '+e['id'])
                    if not valid_rect(e['rect']): fail(prefix+': invalid task region'); continue
                    r=fitz.Rect(e['rect']); regions.append(r)
                    if not contains(page_area,r): fail(prefix+': task region outside usable page')
                    for f in e['student_fields' if name=='Arbeitsblatt' else 'solution_fields']:
                        if not valid_rect(f['rect']): fail(prefix+': invalid answer region'); continue
                        b=fitz.Rect(f['rect'])
                        if not contains(r,b): fail(prefix+': answer region outside task '+e['id'])
                        if b.width+0.2 < f['min_w_mm']*mm or b.height+0.2 < f['min_h_mm']*mm: fail(prefix+': inadequate declared writing space '+e['id'])
                        if name=='Arbeitsblatt' and f['kind'] in ('blank','grid','drawing'):
                            # Check interior; lines touching the boundary are intentional.
                            inner=fitz.Rect(b.x0+1,b.y0+1,b.x1-1,b.y1-1)
                            for txt,sr in spans:
                                if area_overlap(sr,inner)>min(sr.get_area()*.15,8): fail(prefix+': text in blank answer field '+e['id']+' '+txt)
                            if f['kind']=='blank':
                                for dr,fill,typ in drawings:
                                    if fill is not None and area_overlap(dr,inner)>4: fail(prefix+': fill in blank answer field '+e['id'])
                                for ir in images:
                                    if area_overlap(ir,inner)>4: fail(prefix+': image in blank answer field '+e['id'])
                for j,a in enumerate(regions):
                    for b in regions[j+1:]:
                        if area_overlap(a,b)>1: fail(prefix+': task regions overlap')
                # Detect overflow into a different task or gutters for ALL text, graphic and image objects.
                header=fitz.Rect(M-1,12*mm,W-M+1,H-TOP-1)
                footer=fitz.Rect(M-1,H-21*mm,W-M+1,H-9*mm)
                zones=[header,footer]+regions
                for label,r in [(t,r) for t,r in spans]+[('vector',r) for r,_,_ in drawings]+[('image',r) for r in images]:
                    if not any(contains(z,r,1.3) for z in zones): fail(prefix+': object outside assigned regions: '+label)
                for j,(ta,a) in enumerate(spans):
                    for tb,b in spans[j+1:]:
                        if area_overlap(a,b)>max(1,min(a.get_area(),b.get_area())*.18): fail(prefix+': possible text collision '+ta+' | '+tb)
                # Check that field geometry matches between task and solution.
                for e in p['tasks']:
                    sf=e['student_fields']; lf=e['solution_fields']
                    if [(f['rect'],f['kind']) for f in sf]!=[(f['rect'],f['kind']) for f in lf]: fail(prefix+': answer field geometry differs '+e['id'])
                if render_dir:
                    img=render_dir/f'{name}_{i:03}.png'; page.get_pixmap(matrix=fitz.Matrix(2.5,2.5),alpha=False).save(img)
                    evidence.append(dict(file=name,page=i,pdf_sha256=sha,png=img.name,png_sha256=file_hash(img)))
    # Only explicit, page-by-page confirmations of final PNG and PDF accepted.
    confirmed=[]
    if visual_review is not None:
        review_index={(r['file'],r['page']):r for r in visual_review}
        if len(review_index)!=len(visual_review): fail('Duplicate visual review entries')
        for e in evidence:
            r=review_index.get((e['file'],e['page']))
            if r and r.get('reviewed') is True and r.get('pdf_sha256')==e['pdf_sha256'] and r.get('png_sha256')==e['png_sha256'] and r.get('reviewer') and r.get('notes'):
                confirmed.append((e['file'],e['page']))
    total_pages=2*len(manifest['pages'])
    return dict(automatic_ok=not findings, findings=findings, pdf_hashes=hashes,rendered=evidence,
                visual_confirmed=len(confirmed),visual_expected=total_pages,
                layout_ready=not findings and len(confirmed)==total_pages,
                limitation='Declared-region preflight cannot prove all in-region graphics, pedagogy, arithmetic, semantic equivalence, or physical print quality.')


def package_days(manifest,directory,report):
    """Split identical paired page sequences into dated PDFs and zip, after final review.
    The caller must additionally complete the existing subject-specific quality gates.
    """
    import fitz
    require(report['layout_ready'],'Final visual/layout gate is not complete')
    directory=Path(directory); out=directory/'Tagespakete'; out.mkdir(exist_ok=True)
    paths=[]; dates=list(dict.fromkeys(p['date'] for p in manifest['pages']))
    for name in ('Arbeitsblatt','Loesungen'):
        srcpath=directory/manifest['files'][name]['name']
        require(file_hash(srcpath)==report['pdf_hashes'][name]==manifest['files'][name]['sha256'],'PDF changed since review')
        with fitz.open(srcpath) as doc:
            for d in dates:
                indices=[p['page']-1 for p in manifest['pages'] if p['date']==d]
                require(indices==list(range(indices[0],indices[-1]+1)), 'Noncontiguous day pages')
                target=out/f'{d}_{name}.pdf'; dst=fitz.open(); dst.insert_pdf(doc,from_page=indices[0],to_page=indices[-1]); dst.save(target); dst.close()
                with fitz.open(target) as check:
                    require(len(check)==len(indices),'Split count mismatch')
                    for page_index,j in enumerate(indices):
                        require(check[page_index].get_pixmap().samples==doc[j].get_pixmap().samples,'Split page visual differs')
                paths.append(target)
    z=directory/'Tagespakete.zip'
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for p in sorted(paths): f.write(p,p.name)
    with zipfile.ZipFile(z) as f: require(f.testzip() is None and len(f.namelist())==2*len(dates),'Zip verification failed')
    return z
