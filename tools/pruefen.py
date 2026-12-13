#!/usr/bin/env python3
"""Struktur-, Versions-, Syntax- und Regressionstests, kein Upload."""
from __future__ import annotations
import ast, os, re, subprocess, sys
from pathlib import Path
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[1]
SKILL=ROOT/'arbeitsblatt-generator'
REQUIRED=('SKILL.md','VERSION','LICENSE','LIZENZ.md','RECHTLICHES.md','agents/openai.yaml','assets/icon.svg',
 'references/mathematik.md','references/deutsch.md','references/deutsch-vs4-grammatik.md','scripts/deutsch_grammatik.py','scripts/test_deutsch_grammatik.py','references/englisch.md','references/deutsch-fabeln-nacherzaehlung.md','references/deutsch-blankoformate.md','references/mathe-vs4-methoden.md','references/mathe-visualisierungen.md','references/mathe-vs4-muster-und-wuerfel.md','references/druckprofile-und-farbraetsel.md','references/schriftliche-division-rechenwege.md','references/schularbeitstraining.md','references/serienproduktion-und-pruefung.md','references/fehlertraining-und-lernplanung.md','references/oeffentlich-und-privat.md','scripts/worksheet_logic.py','scripts/math_quality_gate.py','scripts/schriftliche_division.py','scripts/druckprofile.py','scripts/mathe_grafikbausteine.py','scripts/visual_math_quality_gate.py','scripts/muster_wuerfel.py','scripts/serienplanung.py','scripts/serien_pdf.py','scripts/serien_aufgaben.py','scripts/fehlertraining.py','scripts/eltern_kontrolle.py','scripts/publication_scope.py')
FORBIDDEN={'private-edition.md','public-edition-draft.md','mathe-vs4-vorlagenkatalog.md','mathe-vs4-zr10000-vorlagenkatalog.md','deutsch-fabeln-vorlagenkatalog.md','fabel-blankovorlagen.pdf','fabel_blankovorlagen.py'}
ALLOWED_EXT={'.md','.py','.yaml','.svg'}
def validate_structure():
    version=(ROOT/'VERSION').read_text().strip()
    if not re.fullmatch(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)',version): raise ValueError('VERSION ungueltig')
    if (SKILL/'VERSION').read_text().strip()!=version: raise ValueError('Versionsdateien stimmen nicht ueberein')
    for rel in REQUIRED:
        if not (SKILL/rel).is_file(): raise ValueError('Pflichtdatei fehlt: '+rel)
    entry=(SKILL/'SKILL.md').read_text()
    header=re.match(r'^---\n(.*?)\n---\n',entry,re.S)
    if not header or not re.search(r'^name: arbeitsblatt-generator$',header[1],re.M) or not re.search(r'^description: .+',header[1],re.M): raise ValueError('Skill-Header ungueltig')
    if '**Paketversion: '+version+'**' not in entry: raise ValueError('Versionszeile stimmt nicht')
    if (ROOT/'LICENSE').read_bytes()!=(SKILL/'LICENSE').read_bytes(): raise ValueError('Lizenztexte stimmen nicht ueberein')
    for p in SKILL.rglob('*'):
        if p.is_symlink(): raise ValueError('Keine Links: '+str(p))
        if p.is_file():
            if p.name.lower() in FORBIDDEN or '__pycache__' in p.parts or (p.suffix not in ALLOWED_EXT and p.name not in {'LICENSE','VERSION'}): raise ValueError('Nicht zugelassene Paketdatei: '+p.name)
            if re.search(rb'(?m)^\s*(?:<!--\s*|#\s*)PUBLICATION_SCOPE:\s*PRIVATE_SOURCE\s*(?:-->)?\s*$',p.read_bytes()): raise ValueError('Private Quellenmarkierung: '+p.name)
    for p in ROOT.rglob('*.py'):
        if 'dist' not in p.parts: ast.parse(p.read_text(encoding='utf-8'),filename=str(p.relative_to(ROOT)))
    for p in ROOT.rglob('*.md'):
        if 'dist' in p.parts: continue
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if '://' in target or target.startswith(('#','mailto:')): continue
            rel=unquote(target.split('#',1)[0])
            if rel and not (p.parent/rel).exists(): raise ValueError(f'Fehlender lokaler Verweis in {p.name}: {rel}')
    return version

def main():
    try:
        version=validate_structure();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
        commands=[[sys.executable,'-m','unittest','discover','-s',str(SKILL/'scripts'),'-p','test_*.py','-v'],[sys.executable,str(SKILL/'scripts/test_math_quality_gate.py')],[sys.executable,str(SKILL/'scripts/test_schriftliche_division.py')],[sys.executable,'-m','unittest','discover','-s',str(ROOT/'tests'),'-v']]
        for command in commands: subprocess.run(command,cwd=ROOT,env=env,check=True,timeout=60)
        print('Struktur, Version, Syntax, lokale Verweise und Regressionen bestanden: '+version)
        print('Keine juristische Freigabe, keine Plattforminstallation.')
        return 0
    except (ValueError,OSError,SyntaxError,subprocess.SubprocessError) as exc:
        print('PRUEFUNG FEHLGESCHLAGEN: '+str(exc),file=sys.stderr);return 1
if __name__=='__main__': raise SystemExit(main())
