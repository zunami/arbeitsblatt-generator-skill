import copy
import tempfile
import unittest
from pathlib import Path
import fitz
from serien_demo import sample_model
from serien_pdf import make_pages,preflight,package_days,file_hash
from serien_aufgaben import RENDERERS,rounded
from eltern_kontrolle import make_parent_sheet

class PdfTests(unittest.TestCase):
    def test_rounding_boundaries(self):
        for b in (10,100,1000):
            for n in range(10001): self.assertEqual(rounded(n,b),((n+b//2)//b)*b)
    def test_profiles_and_review_gate(self):
        for p in ('sw','grau','farbe'):
            with self.subTest(p=p), tempfile.TemporaryDirectory() as d:
                m=sample_model(); mf=make_pages(m,RENDERERS,p,d); r=preflight(m,mf,d,render_dir=Path(d)/'renders')
                self.assertTrue(r['automatic_ok'],r); self.assertFalse(r['layout_ready']); self.assertEqual(len(r['rendered']),4)
                with self.assertRaises(ValueError): package_days(mf,d,r)
                wrong=copy.deepcopy(mf); wrong['pages'][0]['tasks'][0]['student_fields'][0]['min_w_mm']=500
                self.assertFalse(preflight(m,wrong,d)['automatic_ok'])
                wrong=copy.deepcopy(mf); wrong['pages'][0]['tasks'][0]['rect'][3]+=200
                self.assertFalse(preflight(m,wrong,d)['automatic_ok'])
    def test_corrupt_solution_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            m=sample_model(); m['tasks'][0]['solution'][0][0]=42
            with self.assertRaises(ValueError): make_pages(m,RENDERERS,'sw',d)
    def test_parent(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'eltern.pdf'; make_parent_sheet(sample_model(),p)
            with fitz.open(p) as doc:
                self.assertEqual(len(doc),2); self.assertTrue(all('Eltern-Kontrollblatt' in pg.get_text() for pg in doc))
    def test_tampered_pdf_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            m=sample_model(); mf=make_pages(m,RENDERERS,'sw',d); p=Path(d)/'Arbeitsblatt.pdf'
            with fitz.open(p) as pdf:
                pdf[0].insert_text((15,18),'Falscher Randtext'); pdf.saveIncr()
            self.assertFalse(preflight(m,mf,d)['automatic_ok'])

if __name__=='__main__': unittest.main()
