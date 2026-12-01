#!/usr/bin/env python3
"""Generate bilingual draft pairs from authorized timed captions, without audio or ASR.
Input manifest: [{"id":7,"source_url":"...","source_identity":{...},"caption":"7.en.vtt",
"language":"en","duration_seconds":420,"permission":"documented authorization"}].
Caption filenames are relative to the manifest. Source identity and duration are assertions
that require human verification. No downloading or access-control bypass is performed.
"""
import argparse, hashlib, json, math, re
from pathlib import Path
from subtitle_batch import read_caption, parse, validate, verify_source, integrate
from transcribe_authorized import LANG, Models, serialize


def make_pair(raw, lang, duration, translate):
    if lang not in LANG: raise ValueError('Unsupported source language')
    rows = parse(raw)
    if not math.isfinite(duration) or duration <= 0: raise ValueError('Invalid duration')
    if max(b for a,b,t in rows) > duration*1000+100: raise ValueError('Caption exceeds media duration')
    if lang == 'en' and not any(re.search(r'[A-Za-z]', t) for a,b,t in rows): raise ValueError('English source text not detected')
    if lang == 'ar' and not any(re.search(r'[\u0600-\u06ff]', t) for a,b,t in rows): raise ValueError('Arabic source text not detected')
    def track(target):
        if target == lang: return raw  # preserve the provider track, including line breaks
        text = translate([t for a,b,t in rows], LANG[lang], LANG[target])
        if len(text) != len(rows) or any(not isinstance(t,str) or not t.strip() for t in text):
            raise ValueError('Incomplete translated cue list')
        return serialize([(a,b,' '.join(t.split())) for (a,b,_),t in zip(rows,text)])
    ar,en=track('ar'),track('en')
    return ar,en,validate(ar,en,duration)


def run(root, manifest, out, translate, integrate_drafts=False):
    catalog=json.loads((root/'app/src/main/assets/catalog.json').read_text(encoding='utf-8'))
    by_id={r['id']:r for r in catalog}; jobs=json.loads(manifest.read_text(encoding='utf-8-sig'))
    if not isinstance(jobs,list) or not jobs: raise ValueError('Manifest must be a nonempty list')
    seen=set(); validated=[]
    for item in jobs:
        i=item['id']; r=by_id.get(i)
        if i in seen or not r or r['kind']!='video' or r.get('original_simulation') or r.get('bundled_srt'):
            raise ValueError(f'Duplicate, unknown, nonexternal or already translated lesson {i}')
        seen.add(i); identity=verify_source(r,item,catalog)
        if not item.get('permission','').strip(): raise ValueError(f'Missing authorization: {i}')
        if item.get('language') not in LANG: raise ValueError(f'Unsupported source language: {i}')
        path=(manifest.parent/item['caption']).resolve()
        if not path.is_file(): raise ValueError(f'Missing caption: {i}')
        dur=float(item['duration_seconds'])
        if not math.isfinite(dur) or dur<=0: raise ValueError(f'Invalid duration: {i}')
        if r.get('duration_seconds') and abs(float(r['duration_seconds'])-dur)>2: raise ValueError(f'Duration mismatch: {i}')
        validated.append((item,r,identity,path,dur))
    out.mkdir(parents=True,exist_ok=True); entries=[]; results=[]
    for item,r,identity,path,dur in validated:
        i=r['id']
        try:
            source_sha=hashlib.sha256(path.read_bytes()).hexdigest()
            ar,en,report=make_pair(read_caption(path),item['language'],dur,translate)
            a,e=f'{i}.ar.srt',f'{i}.en.srt'
            (out/a).write_text(ar,encoding='utf-8'); (out/e).write_text(en,encoding='utf-8')
            entries.append(dict(id=i,source_url=r['url'],source_identity=identity,ar=a,en=e,duration_seconds=dur,provenance=f'Authorized timed source caption ({item["language"]}); SHA256 {source_sha}; permission: {item["permission"]}. Machine translation draft; audio match and clinical accuracy not independently reviewed.'))
            results.append(dict(id=i,status='machine_draft_pending_review',source_caption_sha256=source_sha,**report))
        except Exception as exc: results.append(dict(id=i,status='failed',error=str(exc)))
    pack=out/'integration_manifest.json'; pack.write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
    summary=dict(requested=len(jobs),draft_pairs=len(entries),failed=len(jobs)-len(entries),independently_reviewed=0,results=results)
    if integrate_drafts and entries: summary['integration']=integrate(root,pack)
    (out/'run_report.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--translation-model',default='facebook/nllb-200-distilled-600M');p.add_argument('--offline',action='store_true');p.add_argument('--integrate-drafts',action='store_true');a=p.parse_args()
    model=Models(None,a.translation_model,a.offline)
    result=run(a.root,a.manifest,a.out,model.translate,a.integrate_drafts)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(1 if result['failed'] else 0)
