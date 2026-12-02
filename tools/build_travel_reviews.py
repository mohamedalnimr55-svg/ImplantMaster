"""Build original narrated revision aids from existing study notes. Not provider footage or transcript translations."""
import pathlib,json,re,subprocess,tempfile,textwrap,concurrent.futures,math
from PIL import Image,ImageDraw,ImageFont
A=pathlib.Path(__file__).resolve().parents[1]/'app/src/main/assets'
D=A/'offline_reviews';D.mkdir(exist_ok=True)
rows=json.loads((A/'catalog.json').read_text())
def run(*args):
    subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def duration(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(p)]))
def stamp(v):
    h,v=divmod(v,3600000);m,v=divmod(v,60000);s,v=divmod(v,1000);return f'{h:02}:{m:02}:{s:02},{v:03}'
def font(s,b=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
def wrap(s,f,maxw):
    words=s.split();ls=[];line=''
    for w in words:
        test=(line+' '+w).strip()
        if line and f.getlength(test)>maxw:ls.append(line);line=w
        else:line=test
    if line:ls.append(line)
    return ls
def make(row):
    ident=row['id'];title=row['en'];n=row['clinical_notes'];basis=n.get('basis','study notes')
    points=[str(x) for x in n.get('takeaways',[]) if str(x).strip()]
    caution=str(row.get('pitfall','')).strip()
    if caution:points.append('Clinical caution: '+caution)
    if not points:points=[str(row['focus'])]
    # Preserve the existing note text, removing source timestamps because these are new videos.
    scenes=[]
    for x in points:
        x=re.sub(r'^\d{1,2}:\d{2}\s*[-–]\s*\d{1,2}:\d{2}\s*\|\s*','',x)
        words=x.split()
        for k in range(0,len(words),38):scenes.append(' '.join(words[k:k+38]))
    pos=0; cues=[]
    with tempfile.TemporaryDirectory() as td:
        t=pathlib.Path(td); clips=[]
        for i,txt in enumerate(scenes):
            pic=t/f'{i}.png';wav=t/f'{i}.wav';clip=t/f'{i}.mp4'
            im=Image.new('RGB',(960,540),'#101a2c');d=ImageDraw.Draw(im)
            d.rounded_rectangle((24,24,936,516),24,fill='#20324a')
            d.text((48,43),'IMPLANT MASTER  /  OFFLINE REVISION',font=font(20,True),fill='#9ed5ff')
            for k,line in enumerate(wrap(title,font(26,True),850)):d.text((48,82+k*34),line,font=font(26,True),fill='#fff')
            d.rounded_rectangle((48,170,912,435),18,fill='#eef5ff')
            ls=wrap(txt,font(28),810)
            if len(ls)>7:raise ValueError(f'Overflow {ident}: {len(ls)}')
            for k,line in enumerate(ls):d.text((72,193+k*33),line,font=font(28),fill='#142c44')
            d.text((48,454),'Study-note narration • not original clinical footage • not independently reviewed',font=font(15),fill='#c7d6ea')
            d.text((48,482),f'{i+1}/{len(scenes)}  |  Training aid — clinical supervision required',font=font(15),fill='#c7d6ea')
            im.save(pic)
            run('espeak','-v','en-us','-s','150','-w',str(wav),txt)
            length=duration(wav)+0.7
            run('ffmpeg','-y','-v','error','-loop','1','-framerate','2','-i',str(pic),'-i',str(wav),'-af','apad','-t',f'{length:.3f}','-c:v','libx264','-threads','1','-preset','ultrafast','-crf','28','-pix_fmt','yuv420p','-c:a','aac','-b:a','48k','-ac','1','-ar','44100',str(clip))
            end=pos+round(duration(clip)*1000)
            cues.append(f'{i+1}\n{stamp(pos)} --> {stamp(end-100)}\n'+'\n'.join(textwrap.wrap(txt,55)))
            pos=end;clips.append(clip)
        listing=t/'list.txt';listing.write_text(''.join(f"file '{p}'\n" for p in clips))
        out=D/f'{ident}.mp4';run('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(out))
    (D/f'{ident}.en.srt').write_text('\n\n'.join(cues)+'\n',encoding='utf-8')
    return {'id':ident,'seconds':round(duration(out),2),'bytes':out.stat().st_size,'cues':len(cues),'basis':basis,'type':'original_revision_narration','clinical_review':'not independently reviewed','subtitles':['en']}
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        report=list(pool.map(make,[r for r in rows if r['kind']=='video' and not r.get('original_simulation')]))
    assert len(report)==58 and len({r['id'] for r in report})==58
    (D/'manifest.json').write_text(json.dumps(report,indent=2))
    print('Generated revision videos:',len(report),'minutes:',round(sum(r['seconds'] for r in report)/60,1),'bytes:',sum(r['bytes'] for r in report))
