#!/usr/bin/env python3
"""Developer-only batch generator for authorized local lesson videos.
Produces aligned Arabic/English machine drafts, not reviewed captions.
Does not scrape providers, download media, bypass DRM or require an API key.
Manifest: [{"id": 7, "source_url": "exact catalog URL", "file": "video.mp4",
            "permission": "documented authorization", "language": "en"}]
Optional language is a Whisper language code. Model weights must be available.
"""
import argparse, hashlib, json, math, subprocess
from pathlib import Path
from subtitle_batch import validate, integrate, verify_source

LANG = dict(en='eng_Latn', ar='arb_Arab', hi='hin_Deva', ur='urd_Arab',
    ko='kor_Hang', ja='jpn_Jpan', zh='zho_Hans', fr='fra_Latn', de='deu_Latn',
    es='spa_Latn', pt='por_Latn', it='ita_Latn', ru='rus_Cyrl', tr='tur_Latn',
    nl='nld_Latn', id='ind_Latn', fa='pes_Arab', pl='pol_Latn', th='tha_Thai',
    vi='vie_Latn', el='ell_Grek', he='heb_Hebr', uk='ukr_Cyrl', ro='ron_Latn',
    cs='ces_Latn', sv='swe_Latn', da='dan_Latn', fi='fin_Latn', bn='ben_Beng')

def stamp(ms):
    s, milli=divmod(ms,1000); m,s=divmod(s,60);h,m=divmod(m,60)
    return f'{h:02}:{m:02}:{s:02},{milli:03}'

def serialize(rows):
    return '\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{t}' for i,(a,b,t) in enumerate(rows,1))+'\n'

def probe(path):
    result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type','-of','json',str(path)],check=True,capture_output=True,text=True)
    info=json.loads(result.stdout)
    if not any(s.get('codec_type')=='audio' for s in info.get('streams',[])): raise ValueError('No audio stream')
    duration=float(info['format']['duration'])
    if not math.isfinite(duration) or duration<=0: raise ValueError('Invalid media duration')
    return duration

def fingerprint(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def make_pair(segments,lang,duration,translate):
    if lang not in LANG: raise ValueError(f'Unsupported detected language {lang}; requires translator review')
    rows=[]
    for s in segments:
        a,b=round(float(s.start)*1000),round(float(s.end)*1000)
        t=' '.join(s.text.split())
        if not t: continue
        if a<0 or b<=a or b>round(duration*1000)+100 or (rows and a<rows[-1][0]):raise ValueError('Invalid ASR cue boundaries')
        rows.append((a,b,t))
    if not rows: raise ValueError('No intelligible speech extracted')
    original=[t for _,_,t in rows]
    def track(target):
        texts=original if lang==target else translate(original,LANG[lang],LANG[target])
        if len(texts)!=len(rows) or any(not str(t).strip() for t in texts):raise ValueError('Incomplete translated cue list')
        return serialize([(a,b,' '.join(t.split())) for (a,b,_),t in zip(rows,texts)])
    ar,en=track('ar'),track('en')
    report=validate(ar,en,duration)
    return ar,en,report

class Models:
    def __init__(self,asr,mt,offline):
        self.asr_name=asr;self.asr=None
        self.mt=mt;self.offline=offline;self.model=None
    def transcribe(self,path,language=None):
        if self.asr is None:
            from faster_whisper import WhisperModel
            self.asr=WhisperModel(self.asr_name,device='cpu',compute_type='int8',local_files_only=self.offline)
        segments,info=self.asr.transcribe(str(path),language=language,task='transcribe',beam_size=5,vad_filter=True,condition_on_previous_text=False)
        return list(segments),info.language,float(info.language_probability)
    def translate(self,texts,src,dst):
        import torch
        from transformers import AutoTokenizer,AutoModelForSeq2SeqLM
        if self.model is None:
            self.model=AutoModelForSeq2SeqLM.from_pretrained(self.mt,local_files_only=self.offline);self.model.eval()
        tok=AutoTokenizer.from_pretrained(self.mt,src_lang=src,local_files_only=self.offline)
        bos=tok.convert_tokens_to_ids(dst)
        if bos==tok.unk_token_id:raise ValueError('Unknown target language token')
        out=[]
        for i in range(0,len(texts),8):
            batch=tok(texts[i:i+8],padding=True,return_tensors='pt',truncation=False)
            if batch['input_ids'].shape[1]>512:raise ValueError('Cue too long; split and review')
            with torch.inference_mode(): result=self.model.generate(**batch,forced_bos_token_id=bos,max_new_tokens=384,num_beams=4)
            if any(tok.eos_token_id not in seq.tolist() for seq in result):raise ValueError('Unterminated translation')
            out.extend(tok.batch_decode(result,skip_special_tokens=True))
        return out

def run(root,manifest,out,engine,integrate_drafts=False,probe_fn=probe):
    catalog={r['id']:r for r in json.loads((root/'app/src/main/assets/catalog.json').read_text())}
    inputs=json.loads(manifest.read_text()); seen=set(); jobs=[]
    if not isinstance(inputs,list) or not inputs:raise ValueError('Expected nonempty manifest list')
    for item in inputs:
        i=item['id'];r=catalog.get(i)
        if i in seen or not r or r['kind']!='video' or r.get('original_simulation') or r.get('bundled_srt'):raise ValueError(f'Unknown, duplicate, nonexternal, or already translated lesson {i}')
        seen.add(i)
        verify_source(r,item,catalog.values())
        if not item.get('permission','').strip():raise ValueError(f'Authorization missing: {i}')
        path=(manifest.parent/item['file']).resolve()
        if not path.is_file():raise ValueError(f'Missing authorized local media: {i}')
        if item.get('language') and item['language'] not in LANG:raise ValueError(f'Unsupported language: {i}')
        jobs.append((item,r,path))
    out.mkdir(parents=True,exist_ok=True); entries=[]; results=[]
    for item,r,path in jobs:
        i=item['id']
        try:
            dur=probe_fn(path)
            if r.get('duration_seconds') and abs(float(r['duration_seconds'])-dur)>2:raise ValueError('Catalog/media duration mismatch')
            seg,lang,prob=engine.transcribe(path,item.get('language'))
            if not item.get('language') and prob<0.60:raise ValueError('Uncertain language detection; review required')
            ar,en,report=make_pair(seg,lang,dur,engine.translate)
            a,e=f'{i}.ar.srt',f'{i}.en.srt'
            (out/a).write_text(ar,encoding='utf-8');(out/e).write_text(en,encoding='utf-8')
            media_sha=fingerprint(path)
            entries.append({'id':i,'source_url':r['url'],'source_identity':verify_source(r,item,catalog.values()),'ar':a,'en':e,'duration_seconds':dur,'provenance':f'Local ASR + machine translation draft; media SHA256 {media_sha}; authorization: {item["permission"]}. Source match asserted by manifest; not independently audio/clinically reviewed.'})
            results.append({'id':i,'status':'machine_draft_pending_review','language':lang,'language_probability':prob,'media_sha256':media_sha,**report})
        except Exception as exc:results.append({'id':i,'status':'failed','error':str(exc)})
    pack=out/'integration_manifest.json';pack.write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'requested':len(jobs),'draft_pairs':len(entries),'failed':len(jobs)-len(entries),'independently_reviewed':0,'results':results}
    if integrate_drafts and entries:summary['integration']=integrate(root,pack)
    (out/'run_report.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--asr-model',default='large-v3');p.add_argument('--translation-model',default='facebook/nllb-200-distilled-600M');p.add_argument('--offline',action='store_true',help='Require preinstalled local model weights');p.add_argument('--integrate-drafts',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.root,a.manifest,a.out,Models(a.asr_model,a.translation_model,a.offline),a.integrate_drafts),ensure_ascii=False,indent=2))
