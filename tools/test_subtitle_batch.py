import unittest, tempfile, shutil, json, re
from pathlib import Path
from subtitle_batch import integrate, validate, convert_vtt, parse, source_identity
ROOT=Path(__file__).resolve().parents[1]
AS='app/src/main/assets'
class SubtitleTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);shutil.copytree(ROOT/'app',self.root/'app');self.assets=self.root/AS
        self.ar='1\n00:00:00,000 --> 00:00:01,000\nاختبار\n';self.en='1\n00:00:00,000 --> 00:00:01,000\nTest\n';self.catalog=json.loads((self.assets/'catalog.json').read_text());self.id=7
        self.item={'id':self.id,'source_url':next(x['url'] for x in self.catalog if x['id']==self.id),'ar':'a.srt','en':'e.srt','duration_seconds':420,'provenance':'Synthetic fixture for software tests only'}
        self.item['source_identity']=source_identity(next(x for x in self.catalog if x['id']==self.id),self.catalog)
        (self.root/'a.srt').write_text(self.ar);(self.root/'e.srt').write_text(self.en);self.manifest=self.root/'manifest.json'
    def tearDown(self):self.tmp.cleanup()
    def run_pack(self,items=None,replace=False):
        self.manifest.write_text(json.dumps([self.item] if items is None else items));return integrate(self.root,self.manifest,replace)
    def test_pending_queue_updates_after_integration(self):
        result=self.run_pack()
        pending=json.loads((self.root/'tools/pending_subtitle_queue.json').read_text())
        self.assertEqual(result['pending_external_entries'],56)
        self.assertEqual(len(pending),56)
        self.assertNotIn(self.id,[r['id'] for r in pending])
        self.assertNotIn(47,[r['id'] for r in pending])
        self.assertFalse(set(range(56,60)) & {r['id'] for r in pending})
    def test_queue_unchanged_when_invalid_batch(self):
        path=self.root/'tools/pending_subtitle_queue.json'
        path.parent.mkdir();original=b'[]';path.write_bytes(original)
        self.item['source_url']='https://invalid.example'
        self.assertRaises(ValueError,self.run_pack)
        self.assertEqual(path.read_bytes(),original)
    def test_original_235(self):
        a=self.assets/'subtitles';self.assertEqual(validate((a/'47.ar.srt').read_text(),(a/'47.en.srt').read_text(),910.153)['cues'],235)
    def test_pack_updates_all(self):
        r=self.run_pack();self.assertEqual(r['total_drafts'],sum(bool(x.get('bundled_srt',{}).get('ar') and x.get('bundled_srt',{}).get('en')) for x in self.catalog)+1);self.assertEqual(r['independently_reviewed'],0);self.assertTrue((self.assets/'subtitles/7.ar.srt').exists());c=json.loads((self.assets/'catalog.json').read_text());h=(self.assets/'index.html').read_text();self.assertEqual(json.loads(re.search(r'const data=(\[.*?\])\s*\nconst groups=',h,re.S).group(1)),c)
    def test_original_media(self):
        for x in self.catalog:
            if x.get('original_simulation'):
                i=x['id'];self.assertTrue((self.assets/'lessons'/f'{i}.mp4').stat().st_size>1000);self.assertEqual(validate(x['bundled_srt']['ar'],x['bundled_srt']['en'],x['duration_seconds'])['cues'],5)
    def test_external_ledger(self):
        self.run_pack();q=json.loads((self.assets/'subtitle_coverage.json').read_text());self.assertEqual(q['external_bilingual_srt_drafts'],2);self.assertEqual(q['original_bilingual_srt_pairs'],sum(bool(r.get('original_simulation')) for r in self.catalog))
    def test_refuse_overwrite(self):
        self.run_pack();self.assertRaises(ValueError,self.run_pack)
    def test_wrong_source(self):
        self.item['source_url']='https://example.invalid';self.assertRaises(ValueError,self.run_pack)
    def test_mismatched_cue(self):
        (self.root/'e.srt').write_text(self.en.replace('01,000','02,000'));self.assertRaises(ValueError,self.run_pack)
    def test_duration(self):
        self.item['duration_seconds']=0.1;self.assertRaises(ValueError,self.run_pack)
    def test_malformed(self):
        (self.root/'a.srt').write_text('not SRT');self.assertRaises(ValueError,self.run_pack)
    def test_duplicate_batch_no_writes(self):
        before=(self.assets/'catalog.json').read_bytes();self.assertRaises(ValueError,self.run_pack,[self.item,self.item]);self.assertEqual(before,(self.assets/'catalog.json').read_bytes());self.assertFalse((self.assets/'subtitles/7.ar.srt').exists())
    def test_wrong_language(self):
        (self.root/'a.srt').write_text(self.en);self.assertRaises(ValueError,self.run_pack)
    def test_vtt_mixed_formats(self):
        (self.root/'e.srt').write_text('WEBVTT\n\n00:00.000 --> 00:01.000 align:start\nTest\n')
        self.run_pack();self.assertEqual(parse((self.assets/'subtitles/7.en.srt').read_text()),[(0,1000,'Test')])
    def test_vtt_both_tracks(self):
        for lang,body in [('a','اختبار'),('e','Test')]:
            (self.root/f'{lang}.srt').write_text('WEBVTT\n\ncue-1\n00:00.000 --> 00:01.000\n'+body+'\n')
        self.run_pack();q=json.loads((self.assets/'subtitle_coverage.json').read_text());self.assertEqual(q['coverage_current']['external_bilingual_draft_pairs'],2);self.assertEqual(q['coverage_current']['original_bilingual_pairs'],sum(bool(r.get('original_simulation')) for r in self.catalog))
    def test_vtt_notes_styles_voice(self):
        s='WEBVTT\n\nNOTE test\nignore\n\nSTYLE\n::cue {}\n\n01:02:03.456 --> 01:02:04.567\n<v Dr Smith><i>A &amp; B</i>\n'
        self.assertEqual(parse(convert_vtt(s)),[(3723456,3724567,'Dr Smith: A & B')])
    def test_vtt_timestamp_map_rejected(self):
        with self.assertRaises(ValueError):convert_vtt('WEBVTT\nX-TIMESTAMP-MAP=LOCAL:00:00:00.000,MPEGTS:90000\n\n00:00.000 --> 00:01.000\nTest')
    def test_vtt_inline_timestamp_rejected(self):
        with self.assertRaises(ValueError):convert_vtt('WEBVTT\n\n00:00.000 --> 00:01.000\n<00:00.500>Test')
    def test_vtt_invalid_range(self):
        with self.assertRaises(ValueError):convert_vtt('WEBVTT\n\n00:60.000 --> 01:01.000\nTest')
    def test_vtt_mismatch_no_writes(self):
        (self.root/'e.srt').write_text('WEBVTT\n\n00:00.000 --> 00:02.000\nTest')
        before=(self.assets/'catalog.json').read_bytes();self.assertRaises(ValueError,self.run_pack);self.assertEqual(before,(self.assets/'catalog.json').read_bytes())
if __name__=='__main__':unittest.main()
