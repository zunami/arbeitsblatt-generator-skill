from pathlib import Path
import io
import tempfile
import unittest
import zipfile
import publication_scope as g


def zip_bytes(items):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        for n,v in items:
            z.writestr(n,v)
    return b.getvalue()


def approve(e):
    # Test fixture only. Real manifests require actual review/evidence.
    e.update(classification='original', decision='public',
             origin_rights_evidence='synthetic test fixture', manual_review_evidence='fixture review')
    for c in e.get('members', {}).values():
        approve(c)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/'generic.py').write_bytes(b'print(4+3)\n')
    def reviewed(self):
        m = g.inventory(self.root); m['audience']='public'
        for e in m['files'].values(): approve(e)
        return m
    def test_inventory_defaults_hold(self):
        m = g.inventory(self.root)
        self.assertEqual(m['files']['generic.py']['decision'], 'hold')
        with self.assertRaises(ValueError): g.audit(self.root, m)
        m['audience']='public'
        with self.assertRaises(ValueError): g.audit(self.root, m)
    def test_exact_review(self): self.assertEqual(g.audit(self.root, self.reviewed()), 1)
    def test_sha_typo_same_git_blob(self):
        m=self.reviewed(); m['files']['generic.py']['sha256']=m['files']['generic.py']['sha256'][:-2]
        with self.assertRaisesRegex(ValueError,'format'): g.audit(self.root,m)
    def test_sha_valid_but_wrong(self):
        m=self.reviewed(); m['files']['generic.py']['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'mismatch'): g.audit(self.root,m)
    def test_changed_bytes(self):
        m=self.reviewed(); (self.root/'generic.py').write_text('print(8)')
        with self.assertRaisesRegex(ValueError,'mismatch'): g.audit(self.root,m)
    def test_extra_file(self):
        m=self.reviewed(); (self.root/'extra.txt').write_text('extra')
        with self.assertRaisesRegex(ValueError,'path mismatch'): g.audit(self.root,m)
    def test_missing_file(self):
        (self.root/'extra.txt').write_text('extra');m=self.reviewed();(self.root/'extra.txt').unlink()
        with self.assertRaisesRegex(ValueError,'path mismatch'): g.audit(self.root,m)
    def test_private_edition(self):
        (self.root/'PRIVATE-EDITION.md').write_text('private')
        with self.assertRaisesRegex(ValueError,'private'): g.inventory(self.root)
    def test_private_paraphrased_catalog(self):
        (self.root/'catalog.md').write_text('synthetic stand-in for a source-specific index')
        m=self.reviewed();m['files']['catalog.md']['classification']='private_source'
        with self.assertRaisesRegex(ValueError,'held/unreviewed'): g.audit(self.root,m)
    def test_missing_evidence(self):
        m=self.reviewed();m['files']['generic.py']['origin_rights_evidence']=' '
        with self.assertRaisesRegex(ValueError,'missing evidence'): g.audit(self.root,m)
    def test_nested_zip_review(self):
        (self.root/'skill.zip').write_bytes(zip_bytes([('skill/code.py',b'pass'),('skill/example.txt',b'Example')]))
        self.assertEqual(g.audit(self.root,self.reviewed()),4)
    def test_zip_extra_member_unreviewed(self):
        (self.root/'skill.zip').write_bytes(zip_bytes([('ok.txt',b'x'),('extra.txt',b'y')]))
        m=self.reviewed();del m['files']['skill.zip']['members']['extra.txt']
        with self.assertRaisesRegex(ValueError,'path mismatch'):g.audit(self.root,m)
    def test_zip_private_marker(self):
        (self.root/'skill.zip').write_bytes(zip_bytes([('skill/PRIVATE-EDITION.md',b'x')]))
        with self.assertRaisesRegex(ValueError,'private'):g.inventory(self.root)
    def test_zip_path_traversal(self):
        (self.root/'skill.zip').write_bytes(zip_bytes([('../x',b'x')]))
        with self.assertRaisesRegex(ValueError,'unsafe path'):g.inventory(self.root)
    def test_zip_case_collision(self):
        (self.root/'skill.zip').write_bytes(zip_bytes([('X',b'x'),('x',b'y')]))
        with self.assertRaisesRegex(ValueError,'colliding'):g.inventory(self.root)
    def test_other_archive(self):
        (self.root/'book.tar.gz').write_bytes(b'example')
        with self.assertRaisesRegex(ValueError,'unsupported'):g.inventory(self.root)
    def test_symlink(self):
        (self.root/'link').symlink_to(self.root/'generic.py')
        with self.assertRaisesRegex(ValueError,'symlink'):g.inventory(self.root)
    def test_private_source_marker_renamed(self):
        (self.root/'renamed.md').write_text('<!-- PUBLICATION_SCOPE: PRIVATE_SOURCE -->\nPrivate example')
        with self.assertRaisesRegex(ValueError,'restricted source'):g.audit(self.root,self.reviewed())
    def test_restricted_fingerprint_renamed_and_nested(self):
        content=b'Known restricted historical asset'
        (self.root/'skill.zip').write_bytes(zip_bytes([('different.txt',content)]))
        with self.assertRaisesRegex(ValueError,'restricted source'):g.audit(self.root,self.reviewed(),{g.fingerprints(content)['sha256']})
    def test_draft_marker_even_if_manifest_approved(self):
        (self.root/'PUBLIC-EDITION-DRAFT.md').write_text('draft')
        with self.assertRaisesRegex(ValueError,'draft'):g.audit(self.root,self.reviewed())
    def test_duplicate_manifest_key(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):g.unique_json([('x',1),('x',2)])

if __name__=='__main__': unittest.main()
