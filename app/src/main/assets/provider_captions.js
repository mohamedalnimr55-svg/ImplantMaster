// Operates only on visible same-document HTML5 video tracks; no extraction, network or DRM bypass.
(function(command){
  const norm = s => String(s || '').toLowerCase().split(/[-_]/)[0];
  const videos = Array.from(document.querySelectorAll('video')).filter(v => v.clientWidth > 0 && v.clientHeight > 0);
  const v = videos.sort((a,b) => b.clientWidth*b.clientHeight-a.clientWidth*a.clientHeight)[0];
  if (!v) return {status:'no_video',tracks:[]};
  const tracks = Array.from(v.textTracks || []).filter(t => ['subtitles','captions'].includes(t.kind) && !String(t.label||'').startsWith('IM custom '));
  const metadata = () => tracks.map((t,i)=>({index:i,language:t.language||'',label:t.label||'',active:t.mode==='showing'}));
  if(command==='list') return {status:'ok',tracks:metadata()};
  if(command==='off') {
    tracks.forEach(t=>t.mode='disabled');
    return {status:'ok',tracks:metadata()};
  }
  if(!['ar','en'].includes(command)) return {status:'invalid',tracks:metadata()};
  const selected=tracks.find(t=>norm(t.language)===command && t.mode==='showing') || tracks.find(t=>norm(t.language)===command);
  if(!selected) return {status:'unavailable',tracks:metadata()}; // leave current track alone
  try {
    tracks.forEach(t=>t.mode=t===selected?'showing':'disabled');
    Array.from(v.textTracks||[]).filter(t=>String(t.label||'').startsWith('IM custom ')).forEach(t=>t.mode='disabled');
    return {status:'ok',tracks:metadata()};
  } catch(e) {return {status:'unavailable',tracks:metadata()};}
})
