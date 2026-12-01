#!/usr/bin/env python3
"""Validate and integrate legally obtained, matching bilingual SRT drafts.
No media downloading, ASR, translation, or clinical validation is performed.
Manifest is a JSON array: [{"id":47,"source_url":"...","ar":"a.srt","en":"e.srt","duration_seconds":910.153,"provenance":"..."}]. Paths relative to manifest.
"""
import argparse, json, re, math, hashlib, html as html_lib
from pathlib import Path

STAMP = re.compile(r'^(\d{2,}):(\d{2}):(\d{2}),(\d{3})$')
def ms(s):
    m=STAMP.fullmatch(s.strip())
    if not m: raise ValueError(f'Invalid timestamp: {s}')
    h,mi,se,milli=map(int,m.groups())
    if mi>=60 or se>=60: raise ValueError('Invalid timestamp range')
    return ((h*60+mi)*60+se)*1000+milli

def parse(text):
    rows=[]
    for block in re.split(r'\n\s*\n', text.replace('\r\n','\n').replace('\r','\n').lstrip('\ufeff').strip()):
        lines=block.split('\n')
        if len(lines)<3 or not lines[0].strip().isdigit() or lines[1].count(' --> ')!=1: raise ValueError('Malformed SRT block')
        a,b=map(ms,lines[1].split(' --> ')); body='\n'.join(lines[2:]).strip()
        if int(lines[0])!=len(rows)+1 or b<=a or not body or (rows and a<rows[-1][0]): raise ValueError('Invalid cue number, ordering, time or text')
        rows.append((a,b,body))
    if not rows: raise ValueError('Empty subtitle')
    return rows

VTT_STAMP = re.compile(r'^(?:(\d{2,}):)?(\d{2}):(\d{2})\.(\d{3})$')
def vtt_ms(value):
    m=VTT_STAMP.fullmatch(value)
    if not m: raise ValueError(f'Invalid WebVTT timestamp: {value}')
    h,mi,se,milli=(int(x or 0) for x in m.groups())
    if mi>=60 or se>=60: raise ValueError('Invalid WebVTT timestamp range')
    return ((h*60+mi)*60+se)*1000+milli

def srt_stamp(value):
    secs,milli=divmod(value,1000); mins,sec=divmod(secs,60); hours,minute=divmod(mins,60)
    return f'{hours:02}:{minute:02}:{sec:02},{milli:03}'

def convert_vtt(text):
    """Convert plain standalone WebVTT to SRT, keeping exact cue boundaries.
    Reject timestamp maps and karaoke rather than silently shifting cues.
    Presentation-only formatting is discarded; voice labels are retained.
    """
    text=text.lstrip('\ufeff').replace('\r\n','\n').replace('\r','\n')
    blocks=re.split(r'\n[ \t]*\n',text.strip())
    header=blocks.pop(0).split('\n')
    if not re.fullmatch(r'WEBVTT(?:[ \t].*)?',header[0]): raise ValueError('Invalid WebVTT header')
    if any(line.startswith('X-TIMESTAMP-MAP') for line in header[1:]): raise ValueError('Segmented WebVTT requires timeline reconstruction')
    rows=[]
    for block in blocks:
        lines=block.split('\n')
        if lines[0]=='NOTE' or lines[0].startswith('NOTE ') or lines[0] in ('STYLE','REGION'): continue
        if '-->' not in lines[0]: lines=lines[1:]
        if len(lines)<2: raise ValueError('Malformed WebVTT cue')
        m=re.fullmatch(r'(\S+)\s+-->\s+(\S+)(?:[ \t]+.*)?',lines[0])
        if not m: raise ValueError('Malformed WebVTT time line')
        a,b=map(vtt_ms,m.groups());body='\n'.join(lines[1:])
        if re.search(r'<[0-9]',body): raise ValueError('Inline timestamp requires manual review')
        body=re.sub(r'<v(?:\.[^ >]+)* ([^>]+)>',lambda m:m.group(1)+': ',body)
        body=re.sub(r'</?(?:c(?:\.[^ >]+)*|i|b|u|v|lang(?: [^>]+)?)>', '',body)
        if re.search(r'<[^>]+>',body): raise ValueError('Unsupported WebVTT markup')
        body=html_lib.unescape(body).strip()
        if not body or b<=a or (rows and a<rows[-1][0]): raise ValueError('Invalid WebVTT cue')
        rows.append((a,b,body))
    output='\n\n'.join(f'{i}\n{srt_stamp(a)} --> {srt_stamp(b)}\n{body}' for i,(a,b,body) in enumerate(rows,1))+'\n'
    parse(output)
    return output

def read_caption(path):
    text=path.read_text(encoding='utf-8-sig')
    return convert_vtt(text) if text.startswith('WEBVTT') else text

def validate(ar,en,duration):
    a,e=parse(ar),parse(en)
    if [(x[0],x[1]) for x in a]!=[(x[0],x[1]) for x in e]: raise ValueError('Tracks must have identical cue boundaries')
    if not math.isfinite(duration) or duration<=0: raise ValueError('Invalid video duration')
    if max(x[1] for x in a)>duration*1000+100: raise ValueError('Caption ends beyond media duration')
    if not re.search('[\u0600-\u06ff]',ar) or not re.search('[A-Za-z]',en): raise ValueError('Expected Arabic and English text not detected')
    return {'cues':len(a),'last_cue_ms':max(x[1] for x in a),'duration_seconds':duration,'sha256_ar':hashlib.sha256(ar.encode()).hexdigest(),'sha256_en':hashlib.sha256(en.encode()).hexdigest()}

def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def source_identity(record, catalog):
    """Describe known media identity. A shared landing page is not a video ID."""
    if record.get('source_identity_block'):
        return {'blocked':record['source_identity_block']}
    if record.get('kind')!='video':
        return {'blocked':'Not a video lesson'}
    if record.get('media_url'):
        return {'media_url':record['media_url']}
    if record.get('video'):
        return {'video_id':record['video']}
    locator=record.get('provider_locator') or {}
    videos=locator.get('videos') or []
    if len(videos)>1:
        return {'blocked':'Multiple video timelines; split or explicitly map them before import'}
    if len(videos)==1:
        v=videos[0]
        return {'module':locator['module'],'position':v['position'],'title':v['title']}
    peers=[r for r in catalog if r.get('kind')=='video' and not r.get('original_simulation') and r.get('url')==record.get('url')]
    if len(peers)>1:
        return {'blocked':'Shared landing page with no unique video locator'}
    return {'source_url':record['url']}

def verify_source(record,item,catalog):
    if record['url']!=item.get('source_url'):
        raise ValueError(f'Source mismatch: {record["id"]}')
    expected=source_identity(record,catalog)
    if 'blocked' in expected:
        raise ValueError(f'Lesson {record["id"]}: {expected["blocked"]}')
    if expected != {'source_url':record['url']} and item.get('source_identity')!=expected:
        raise ValueError(f'Media identity missing or mismatched: {record["id"]}')
    return expected

def pending_queue(catalog, previous=()):
    """Derive the pending acquisition queue from the current canonical catalog."""
    queue=[]
    prior={x['id']:x for x in previous}
    for r in catalog:
        if r.get('kind')!='video' or r.get('original_simulation'):
            continue
        pair=r.get('bundled_srt') or {}
        if pair.get('ar') and pair.get('en'):
            continue
        identity=source_identity(r,catalog)
        old=prior.get(r['id'],{})
        note=old.get('provider_caption_note') if old.get('source_identity')==identity and old.get('source_url')==r['url'] else None
        queue.append(dict(id=r['id'],title=r.get('en') or r.get('ar'),provider=r.get('source'),source_url=r['url'],source_identity=identity,status='requires_exact_video_identification' if 'blocked' in identity else 'awaiting_authorized_media_or_captions',provider_caption_note=r.get('provider_caption_note') or note or 'unverified'))
    return queue

def integrate(root,manifest,replace=False):
    assets=root/'app/src/main/assets'; cp=assets/'catalog.json'; qp=assets/'subtitle_coverage.json'; hp=assets/'index.html'
    catalog=json.loads(cp.read_text()); quality=json.loads(qp.read_text()); html=hp.read_text(); items=json.loads(manifest.read_text());
    by_id={r['id']:r for r in catalog}; q_by_id={r['id']:r for r in quality['lessons']}; staged=[]; seen=set()
    if not isinstance(items,list) or not items: raise ValueError('Manifest must be a nonempty array')
    for item in items:
        ident=item['id']; r=by_id.get(ident)
        if ident in seen or r is None or r['kind']!='video' or r.get('original_simulation'): raise ValueError(f'Duplicate, unknown, or nonvideo lesson: {ident}')
        seen.add(ident)
        identity=verify_source(r,item,catalog)
        if r.get('bundled_srt') and not replace: raise ValueError(f'Existing subtitles protected: {ident}; use --replace deliberately')
        provenance=item.get('provenance','').strip()
        if not provenance: raise ValueError('Source/provenance is required')
        ar=read_caption(manifest.parent/item['ar']); en=read_caption(manifest.parent/item['en']); dur=float(item['duration_seconds'])
        if r.get('duration_seconds') and abs(float(r['duration_seconds'])-dur)>2: raise ValueError(f'Duration mismatch: {ident}')
        report=validate(ar,en,dur); staged.append((ident,ar,en,provenance,report,identity))
    # Validate every item and HTML data boundary before writing any file.
    m=re.search(r'const data=\[.*?\]\s*\nconst groups=',html,re.S)
    if not m: raise ValueError('Embedded catalog boundary not found')
    for ident,ar,en,provenance,report,identity in staged:
        r=by_id[ident];r.update(bundled_srt={'ar':ar,'en':en},caption='bundled_bilingual_draft',srt_status='full_bilingual_draft',duration_seconds=report['duration_seconds'],subtitle_pack={'provenance':provenance,'source_identity':identity,'independent_audio_review':False,**report})
        q_by_id[ident].update(full_srt_ar=True,full_srt_en=True,independent_audio_review=False,provider_caption_status='Bilingual draft imported; independent review pending',**report)
    quality['full_bilingual_srt_verified']=sum(bool(x.get('full_srt_ar') and x.get('full_srt_en') and x.get('independent_audio_review')) for x in quality['lessons'])
    quality['full_bilingual_srt_drafts']=sum(bool(x.get('full_srt_ar') and x.get('full_srt_en')) for x in quality['lessons'])
    quality['external_bilingual_srt_drafts']=sum(bool(x.get('full_srt_ar') and x.get('full_srt_en') and not x.get('original_simulation')) for x in quality['lessons'])
    # Recalculate the canonical coverage ledger, not only historical counters.
    external=[r for r in catalog if r['kind']=='video' and not r.get('original_simulation')]
    originals=[r for r in catalog if r['kind']=='video' and r.get('original_simulation')]
    def has_pair(r):
        return bool(r.get('bundled_srt',{}).get('ar') and r.get('bundled_srt',{}).get('en'))
    quality['coverage_current']={'entries':len(catalog),'external_video_entries':len(external),'original_simulations':len(originals),'reading_entries':len(catalog)-len(external)-len(originals),'external_bilingual_draft_pairs':sum(map(has_pair,external)),'original_bilingual_pairs':sum(map(has_pair,originals)),'independently_audio_verified_external_pairs':sum(has_pair(r) and bool(q_by_id.get(r['id'],{}).get('independent_audio_review')) for r in external)}
    embedded=json.dumps(catalog,ensure_ascii=False,indent=2).replace('</','<\\/')
    html=html[:m.start()]+'const data='+embedded+'\nconst groups='+html[m.end():]
    queue_path=root/'tools/pending_subtitle_queue.json'
    previous=json.loads(queue_path.read_text(encoding='utf-8')) if queue_path.is_file() else []
    queue=pending_queue(catalog,previous)
    for ident,ar,en,_,_,_ in staged:
        (assets/'subtitles'/f'{ident}.ar.srt').write_text(ar,encoding='utf-8');(assets/'subtitles'/f'{ident}.en.srt').write_text(en,encoding='utf-8')
    dump(cp,catalog);dump(qp,quality);hp.write_text(html,encoding='utf-8')
    queue_path.parent.mkdir(parents=True,exist_ok=True)
    dump(queue_path,queue)
    return {'integrated_drafts':len(staged),'total_drafts':quality['full_bilingual_srt_drafts'],'independently_reviewed':quality['full_bilingual_srt_verified'],'pending_external_entries':len(queue)}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--replace',action='store_true');a=p.parse_args();print(json.dumps(integrate(a.root,a.manifest,a.replace),indent=2))
