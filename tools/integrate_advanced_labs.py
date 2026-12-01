from pathlib import Path
import json,re
from subtitle_batch import dump,validate
R=Path(__file__).resolve().parents[1]; A=R/'app/src/main/assets'; T=R/'tools'
new=json.loads((T/'advanced_offline_labs_manifest.json').read_text()); catalog=json.loads((A/'catalog.json').read_text()); quality=json.loads((A/'subtitle_coverage.json').read_text()); workflows=json.loads((A/'clinical_workflows.json').read_text()); h=(A/'index.html').read_text(); ids={r['id'] for r in new}; assert len(ids)==len(new)
assert not ids.intersection(r['id'] for r in catalog)
for r in new:
 if r['workflow']=='surgery':r['workflow']='osteotomy'
 w=next(w for w in workflows if w['key']==r['workflow']);w['lessons'].append(r['id']);
 assert validate(r['bundled_srt']['ar'],r['bundled_srt']['en'],r['duration_seconds'])['cues']==5
 assert (A/'lessons'/f"{r['id']}.mp4").is_file()
 quality['lessons'].append(dict(id=r['id'],name=r['en'],url=r['url'],full_srt_ar=True,full_srt_en=True,provider_caption_status='Original authored simulation; not third-party clinical footage',original_simulation=True,**r['subtitle_pack']))
# Insert after existing entries in each module without disturbing previous order or progress IDs.
catalog.extend(new);catalog.sort(key=lambda r:r['group']);
orig=[r for r in catalog if r.get('original_simulation')];ext=[r for r in catalog if r['kind']=='video' and not r.get('original_simulation')]; reading=len(catalog)-len(orig)-len(ext)
quality.update(video_lessons=len(orig)+len(ext),reading_references=reading,localized_lessons=len(catalog),original_simulations=len(orig),original_bilingual_srt_pairs=len(orig),full_bilingual_srt_drafts=len(orig)+quality['external_bilingual_srt_drafts'])
quality['coverage_current'].update(entries=len(catalog),external_video_entries=len(ext),original_simulations=len(orig),reading_entries=reading,original_bilingual_pairs=len(orig))
m=re.search(r'const data=\[.*?\]\s*\nconst groups=',h,re.S); assert m
h=h[:m.start()]+'const data='+json.dumps(catalog,ensure_ascii=False,indent=2).replace('</','<\\/')+'\nconst groups='+h[m.end():]
pos=h.index('const workflows=')+len('const workflows='); _,n=json.JSONDecoder().raw_decode(h[pos:]);h=h[:pos]+json.dumps(workflows,ensure_ascii=False)+h[pos+n:]
h=h.replace('v2.2.2 · External sources','v2.3.0 · External sources')
dump(A/'catalog.json',catalog);dump(A/'subtitle_coverage.json',quality);dump(A/'clinical_workflows.json',workflows);(A/'index.html').write_text(h);dump(T/'advanced_offline_labs_manifest.json',new)
print(quality['coverage_current'])
