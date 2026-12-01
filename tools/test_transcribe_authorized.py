import json,tempfile,unittest,shutil
from pathlib import Path
from types import SimpleNamespace as S
from transcribe_authorized import make_pair,run,stamp
from subtitle_batch import parse, source_identity
ROOT=Path(__file__).resolve().parents[1]
class Fake:
    def transcribe(self,path,language=None):return [S(start=1,end=2,text='Test'),S(start=3,end=4,text='Test two')],language or 'en',.99
    def translate(self,texts,src,dst):return ['اختبار' if dst=='arb_Arab' else 'Test' for _ in texts]
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.r=Path(self.temp.name);shutil.copytree(ROOT/'app',self.r/'app');(self.r/'video.mp4').write_bytes(b'fake fixture only');self.m=self.r/'input.json';self.o=self.r/'out';self.f=Fake();c=json.loads((self.r/'app/src/main/assets/catalog.json').read_text());self.item={'id':7,'source_url':next(x['url'] for x in c if x['id']==7),'permission':'synthetic test fixture','file':'video.mp4','source_identity':source_identity(next(x for x in c if x['id']==7),c)}
    def tearDown(self):self.temp.cleanup()
    def call(self,items=None,**kwargs):
        self.m.write_text(json.dumps([self.item] if items is None else items));return run(self.r,self.m,self.o,self.f,probe_fn=lambda p:420,**kwargs)
    def test_stamp(self):self.assertEqual(stamp(3723456),'01:02:03,456')
    def test_generate(self):
        r=self.call();self.assertEqual(r['draft_pairs'],1);self.assertEqual(r['independently_reviewed'],0);a=parse((self.o/'7.ar.srt').read_text());e=parse((self.o/'7.en.srt').read_text());self.assertEqual([x[:2] for x in a],[x[:2] for x in e])
    def test_integrate(self):self.assertEqual(self.call(integrate_drafts=True)['integration']['integrated_drafts'],1)
    def test_missing_permission(self):self.item['permission']='';self.assertRaises(ValueError,self.call)
    def test_duplicate(self):self.assertRaises(ValueError,self.call,[self.item,self.item])
    def test_wrong_source(self):self.item['source_url']='bad';self.assertRaises(ValueError,self.call)
    def test_empty_asr(self):self.f.transcribe=lambda *a:([],'en',1);self.assertEqual(self.call()['failed'],1)
    def test_bad_translation(self):self.f.translate=lambda *a:[];self.assertEqual(self.call()['failed'],1)
    def test_unsupported(self):self.f.transcribe=lambda *a:([S(start=1,end=2,text='test')],'xx',1);self.assertEqual(self.call()['failed'],1)
    def test_uncertain_language(self):self.f.transcribe=lambda *a:([S(start=1,end=2,text='test')],'en',.2);self.assertEqual(self.call()['failed'],1)
    def test_timestamp_outside(self):self.assertRaises(ValueError,make_pair,[S(start=1,end=5,text='Test')],'en',3,self.f.translate)
    def test_arabic_original(self):
        a,e,r=make_pair([S(start=1,end=2,text='زرعة')],'ar',3,self.f.translate);self.assertIn('زرعة',a);self.assertIn('Test',e);self.assertEqual(r['cues'],1)
if __name__=='__main__':unittest.main()
