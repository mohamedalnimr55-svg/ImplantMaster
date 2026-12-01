import json, tempfile, unittest, shutil
from pathlib import Path
from subtitle_batch import parse,source_identity
from translate_authorized_captions import make_pair,run
from transcribe_authorized import Models
ROOT=Path(__file__).resolve().parents[1]
EN='1\n00:00:01,000 --> 00:00:02,500\nTest\nline\n\n2\n00:00:03,000 --> 00:00:04,000\nSecond\n'
AR=EN.replace('Test\nline','اختبار').replace('Second','ثاني')
def fake(texts,src,dst):return ['اختبار' if dst=='arb_Arab' else 'Test' for t in texts]
class Tests(unittest.TestCase):
    def test_keep_english(self):
        a,e,r=make_pair(EN,'en',5,fake);self.assertEqual(e,EN);self.assertEqual(r['cues'],2);self.assertEqual([x[:2] for x in parse(a)],[x[:2] for x in parse(e)])
    def test_keep_arabic(self):
        a,e,r=make_pair(AR,'ar',5,fake);self.assertEqual(a,AR);self.assertEqual(r['cues'],2)
    def test_wrong_language(self):self.assertRaises(ValueError,make_pair,AR,'en',5,fake)
    def test_duration(self):self.assertRaises(ValueError,make_pair,EN,'en',2,fake)
    def test_missing_cues(self):self.assertRaises(ValueError,make_pair,EN,'en',5,lambda *a:[])
    def test_lazy_asr(self):self.assertIsNone(Models(None,'dummy',True).asr)
    def test_vtt_integrate_and_duplicate_reject(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);shutil.copytree(ROOT/'app',root/'app');c=json.loads((root/'app/src/main/assets/catalog.json').read_text());r=next(x for x in c if x['id']==7)
            (root/'source.vtt').write_text('WEBVTT\n\n00:01.000 --> 00:02.500\nTest\n')
            item=dict(id=7,source_url=r['url'],source_identity=source_identity(r,c),caption='source.vtt',language='en',duration_seconds=420,permission='Synthetic fixture only');m=root/'manifest.json';m.write_text(json.dumps([item]));res=run(root,m,root/'out',fake,True)
            self.assertEqual(res['integration']['integrated_drafts'],1);self.assertEqual(res['independently_reviewed'],0);self.assertRaises(ValueError,run,root,m,root/'out',fake)
    def test_manifest_rejects_missing_permission_or_wrong_identity(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);shutil.copytree(ROOT/'app',root/'app');c=json.loads((root/'app/src/main/assets/catalog.json').read_text());r=next(x for x in c if x['id']==7);m=root/'manifest.json';item=dict(id=7,source_url=r['url'],source_identity=source_identity(r,c),caption='source.srt',language='en',duration_seconds=420,permission='');m.write_text(json.dumps([item]));self.assertRaises(ValueError,run,root,m,root/'out',fake);item['permission']='fixture';item['source_identity']={};m.write_text(json.dumps([item]));self.assertRaises(ValueError,run,root,m,root/'out',fake);self.assertFalse((root/'out').exists())
