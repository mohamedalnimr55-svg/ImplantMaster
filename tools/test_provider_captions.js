const assert=require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('app/src/main/assets/provider_captions.js','utf8');
let count=0;
function t(label,language,mode='disabled',kind='subtitles'){return {label,language,mode,kind}}
function v(tracks,w=640,h=360){return {textTracks:tracks,clientWidth:w,clientHeight:h}}
function run(videos,cmd){return vm.runInNewContext(`(${src})(${JSON.stringify(cmd)})`,{document:{querySelectorAll:()=>videos}})}
function test(n,f){f();count++;console.log('PASS '+n)}
test('no video',()=>assert.equal(run([],'list').status,'no_video'));
test('hidden video ignored',()=>assert.equal(run([v([t('English','en')],0,0)],'en').status,'no_video'));
test('lists only provider subtitle/caption tracks',()=>{let a=run([v([t('English','en'),t('Arabic','ar'),t('IM custom en','en'),t('Chapters','en','disabled','chapters')])],'list');assert.equal(a.tracks.length,2)});
test('language variants and selection',()=>{let a=t('English','en-US'),b=t('Arabic','ar-EG');assert.equal(run([v([a,b])],'ar').status,'ok');assert.equal(b.mode,'showing');assert.equal(a.mode,'disabled')});
test('missing language preserves active provider track',()=>{let a=t('English','en','showing');assert.equal(run([v([a])],'ar').status,'unavailable');assert.equal(a.mode,'showing')});
test('select English disables previous custom overlay',()=>{let a=t('English','en'),b=t('IM custom ar','ar','showing');run([v([a,b])],'en');assert.equal(a.mode,'showing');assert.equal(b.mode,'disabled')});
test('off only disables provider captions',()=>{let a=t('English','en','showing'),b=t('IM custom ar','ar','showing');run([v([a,b])],'off');assert.equal(a.mode,'disabled');assert.equal(b.mode,'showing')});
test('largest visible video',()=>{let a=t('English','en'),b=t('English','en');run([v([a],100,100),v([b])],'en');assert.equal(a.mode,'disabled');assert.equal(b.mode,'showing')});
test('captions kind supported',()=>assert.equal(run([v([t('English','en','disabled','captions')])],'en').status,'ok'));
test('invalid command rejected',()=>assert.equal(run([v([])],'fake').status,'invalid'));
console.log(`${count}/10 provider-caption logic tests passed`);
