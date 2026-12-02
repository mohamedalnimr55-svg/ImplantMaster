"""Public source availability only. Never publish media, credentials or signed stream URLs."""
import json, pathlib, subprocess, tempfile, concurrent.futures, requests
rows=json.loads(pathlib.Path('app/src/main/assets/catalog.json').read_text())
groups={}
for r in rows:
    if r['kind']=='video' and not r.get('original_simulation'):
        url=r.get('media_url') or r['url']
        groups.setdefault(url,[]).append(r['id'])
def probe(item):
    url,ids=item
    out={'lesson_ids':ids,'source':url}
    try:
        with requests.get(url,headers={'Range':'bytes=0-1023'},stream=True,timeout=(10,20)) as response:
            out.update(http=response.status_code,content_type=response.headers.get('Content-Type',''),range=response.headers.get('Content-Range',''))
            if response.status_code in (200,206) and 'video/' in out['content_type']:
                out['classification']='direct_video_response_permission_not_inferred'
            elif response.status_code in (401,403):out['classification']='access_restricted_or_blocked'
            else:out['classification']='page_or_other_response'
    except Exception as e:out.update(classification='request_failed',error=type(e).__name__)
    if 'coursera.org' in url:
        out['extractor']='use official course downloads with enrollment'
    elif not url.lower().endswith('.mp4') and out['classification']!='access_restricted_or_blocked':
        try:
            p=subprocess.run(['yt-dlp','--ignore-config','--no-playlist','--simulate','--skip-download','--no-warnings','--socket-timeout','10','--retries','0','--print','extractor_key',url],capture_output=True,text=True,timeout=35)
            out['extractor_exit']=p.returncode
            out['extractor']=p.stdout.strip().splitlines()[:3] if p.returncode==0 else 'unresolved without login or other access'
        except Exception as e:out['extractor']=type(e).__name__
    if ids==[47]:
        # The publisher explicitly offers an MP4 download. Temporary validation only.
        try:
            with tempfile.TemporaryDirectory() as d:
                f=pathlib.Path(d)/'47.mp4'
                with requests.get(url,stream=True,timeout=(10,45)) as resp:
                    resp.raise_for_status()
                    with f.open('wb') as w:
                        for chunk in resp.iter_content(1024*1024):
                            if chunk:w.write(chunk)
                            if w.tell()>400*1024*1024:raise ValueError('size limit')
                q=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','json',str(f)],capture_output=True,text=True,check=True)
                out['actual_download']=json.loads(q.stdout)['format']
        except Exception as e:out['actual_download_error']=type(e).__name__
    print(ids,out['classification'],out.get('extractor',''),out.get('actual_download',''),flush=True)
    return out
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    result=list(pool.map(probe,groups.items()))
pathlib.Path('offline-audit.json').write_text(json.dumps(result,indent=2))
print('AUDIT',len(result),'sources',sum(len(r['lesson_ids']) for r in result),'lessons')
