import json,re,subprocess,tempfile,pathlib,textwrap,concurrent.futures,hashlib
from PIL import Image,ImageDraw,ImageFont
from subtitle_batch import validate
R=pathlib.Path(__file__).resolve().parents[1]; A=R/'app/src/main/assets'; (A/'lessons').mkdir(exist_ok=True)
P=[(56,0,'Planning Lab: healed posterior site','https://academy.iti.org/academy/consensus-database/consensus-statement/-/consensus/accuracy-of-static-computer-aided-implant-surgery/1820','planning',[
('Define the restoration','In this fictional healed lower molar site, define the proposed crown first. Check the restorative space, opposing teeth and alternatives before selecting the implant.','في موقع الضرس السفلي الملتئم الافتراضي، حدد الكراون أولًا. افحص المسافة التركيبية والأسنان المقابلة والبدائل قبل اختيار الزرعة.'),
('Assess patient risk','Review medical history, periodontal stability, hygiene and smoking. A straightforward looking gap does not automatically make the patient suitable for implant treatment.','راجع التاريخ المرضي واستقرار دواعم السن والنظافة والتدخين. وجود فراغ يبدو بسيطًا لا يعني تلقائيًا أن المريض مناسب للزراعة.'),
('Inspect cross sections','Identify the bone envelope, mandibular canal and lingual contour. Evaluate the actual scan in multiple planes; this schematic is not a patient scan.','حدد حدود العظم وقناة الفك السفلي والسطح اللساني. قيّم الأشعة الفعلية في عدة مستويات؛ هذا الرسم ليس أشعة لمريض.'),
('Reconcile crown and anatomy','Compare the planned crown axis with the available bone and anatomy. If the intended position conflicts with anatomy, revise the treatment plan rather than accepting an unsafe trajectory.','قارن محور الكراون المقترح بالعظم والتشريح المتاحين. لو تعارض الموضع مع التشريح، عدل خطة العلاج بدل قبول مسار غير آمن.'),
('Document for review','Select candidate dimensions from the actual manufacturer library. Account for imaging uncertainty and safety margins. Export the plan and alternatives for supervisor review before surgery.','اختر المقاسات المقترحة من مكتبة الشركة الفعلية. راع عدم يقين الأشعة وهوامش الأمان. صدّر الخطة والبدائل لمراجعة المشرف قبل الجراحة.')]),
(57,2,'Restorative Lab: identify components','https://dpes.dentistry.utoronto.ca/dpes-old/node/760.html','abutment',[
('Fixture and connection','The fixture lies in the bone. Its connection and platform, rather than its outside diameter alone, determine compatible restorative components.','الزرعة داخل العظم. نوع الاتصال والبلاتفورم، وليس القطر الخارجي وحده، يحددان المكونات التركيبية المتوافقة.'),
('Healing components','A cover screw seals the connection for submerged healing. A healing abutment projects through the mucosa when the selected healing protocol permits it.','يغلق الكوفر سكرو الاتصال أثناء الالتئام المدفون. ويبرز الهيلنج أباتمنت عبر المخاطية عندما يسمح بروتوكول الالتئام المختار بذلك.'),
('Scan body','The scan body is a positional reference for digital transfer, not the definitive abutment. Confirm the exact approved part and matching digital library.','الاسكان بودي مرجع موضعي للنقل الرقمي وليس الدعامة النهائية. تأكد من القطعة المعتمدة المحددة والمكتبة الرقمية المطابقة.'),
('Definitive prosthesis','Compare screw retention and cement retention. Assess access, emergence, retrievability and cement control. Use the implant record to verify the exact approved screw and driver.','قارن التثبيت بالمسمار والتثبيت بالإسمنت. قيّم الوصول والبزوغ وقابلية الفك والتحكم في الإسمنت. استخدم سجل الزرعة للتأكد من المسمار والمفك المعتمدين.'),
('Bench exercise','On a training model, sort each component by its purpose. Create a laboratory prescription listing the part identifiers and verify them with manufacturer instructions and your mentor.','على موديل تدريبي، صنف كل قطعة حسب وظيفتها. اكتب طلب المعمل بمعرفات القطع وتحقق منها باستخدام تعليمات الشركة ومع مشرفك.')]),
(58,2,'Digital Lab: scan body to laboratory','https://academy.iti.org/academy/consensus-database/consensus-statement/-/consensus/accuracy-of-different-dental-impression-techniques-for-implant-supported-dental-prostheses/1818','scan',[
('Check readiness','Confirm that the implant is clinically cleared for restoration. Record the implant system, platform, impression level and compatible scan body before scanning.','تأكد من جاهزية الزرعة إكلينيكيًا للتركيب. سجل النظام والبلاتفورم ومستوى الطبعة والاسكان بودي المتوافق قبل السكان.'),
('Capture tissue','Use the scanner specific workflow to capture peri implant tissues and adjacent teeth. Plan how to preserve the emergence profile before manipulating the healing component.','اتبع مسار السكانر المحدد لتسجيل الأنسجة حول الزرعة والأسنان المجاورة. خطط للحفاظ على شكل البزوغ قبل التعامل مع مكون الالتئام.'),
('Verify seating','The digital library assumes correct seating. Check for tissue interference, component compatibility and complete seating by appropriate clinical or radiographic verification when indicated.','تفترض المكتبة الرقمية الجلوس الصحيح. تحقق من تداخل الأنسجة والتوافق والجلوس الكامل بالفحص الإكلينيكي أو الأشعة عند الحاجة.'),
('Inspect and send','Capture the scan body geometry and adjacent landmarks. Inspect the scan for missing surfaces and tracking errors. Capture the opposing arch and bite with the device protocol.','سجل شكل الاسكان بودي والعلامات المجاورة. افحص السكان لنقص الأسطح وأخطاء التتبع. سجل القوس المقابل والعضة وفق بروتوكول الجهاز.'),
('Laboratory verification','Send the relevant scans and exact component information. Ask the laboratory to confirm library matching. Compare the resulting restoration position with the original training model.','أرسل السكانات المطلوبة ومعلومات المكون الدقيقة. اطلب من المعمل تأكيد مطابقة المكتبة. قارن موضع التركيبة الناتجة بالموديل التدريبي الأصلي.')]),
(59,4,'GBR Lab: simultaneous or staged','https://academy.iti.org/academy/theory-and-principles/learning-module/-/module/principles-of-staged-bone-augmentation/8501','gbr',[
('Compare defects','Compare these fictional cross sections. A modest facial deficiency differs from a larger defect that prevents restoration driven implant positioning.','قارن المقاطع العرضية الافتراضية. النقص الوجهي البسيط يختلف عن عيب أكبر يمنع وضع الزرعة وفق الخطة التركيبية.'),
('Evaluate feasibility','Evaluate native bone support, defect shape, tissue conditions and the planned restoration. Determine whether correct implant position and suitable stability are achievable.','قيّم دعم العظم الأصلي وشكل العيب وحالة الأنسجة والتركيبة المقترحة. حدد هل يمكن تحقيق موضع زرعة صحيح وثبات مناسب.'),
('Simultaneous option','Simultaneous augmentation may be considered when a correctly positioned implant can be stabilized in native bone and the defect and soft tissue management are suitable.','يمكن التفكير في زيادة العظم بالتزامن مع الزراعة عندما يمكن تثبيت زرعة في موضع صحيح داخل العظم الأصلي وتكون إدارة العيب والأنسجة مناسبة.'),
('Staged option','When the defect prevents correct positioning or adequate stability, consider staged augmentation or alternatives. Graft volume cannot compensate for an unsuitable implant position.','عندما يمنع العيب الموضع الصحيح أو الثبات المناسب، فكر في زيادة العظم على مراحل أو البدائل. كمية الجرافت لا تعوض الموضع غير المناسب للزرعة.'),
('Stop and refer','Select graft and barrier based on the defect, approved indications and tissue management. If the case exceeds your competence, obtain specialist help before attempting surgery.','اختر الجرافت والممبرين حسب العيب ودواعي الاستخدام المعتمدة وإدارة الأنسجة. إذا تجاوزت الحالة مهارتك، اطلب مساعدة متخصص قبل محاولة الجراحة.')])]
F='/usr/share/fonts/truetype/lato/Lato-Regular.ttf'; B='/usr/share/fonts/truetype/lato/Lato-Bold.ttf'
def f(n,b=False): return ImageFont.truetype(B if b else F,n)
def slide(ident,title,i,head,eng):
 im=Image.new('RGB',(960,540),'#101216');d=ImageDraw.Draw(im);d.rounded_rectangle((25,22,935,518),24,fill='#1c2028');d.text((52,43),'IMPLANT MASTER / OFFLINE MODEL LAB',font=f(19,True),fill='#83b7ff');d.text((52,82),title,font=f(27,True),fill='#e7ebf3');d.text((52,126),head,font=f(34,True),fill='white');d.rounded_rectangle((52,183,482,420),20,fill='#eff3f9');d.rounded_rectangle((502,183,908,420),20,fill='#2a303b');
 for j,l in enumerate(textwrap.wrap(eng,37)):d.text((523,207+j*27),l,font=f(19),fill='#edf0f6')
 def ln(points,color='#526780',width=3):d.line(points,fill=color,width=width)
 def crown(x,y):d.rounded_rectangle((x-40,y,x+40,y+48),13,fill='white',outline='#8da0b8',width=3)
 def fixture(x,y,h=75):
  d.rounded_rectangle((x-16,y,x+16,y+h),9,fill='#93a4ba',outline='#526780',width=2)
  for k in range(12,h,10):ln([(x-19,y+k),(x+19,y+k-5)])
 if ident==56:
  d.rounded_rectangle((75,278,460,392),20,fill='#d6bc95');crown(127,222);crown(405,222);crown(267,215);fixture(267,278,78);d.rounded_rectangle((89,366,448,382),7,fill='#e67770');ln([(267,222),(267,360)],'#1679cb');d.text((87,396),'Canal • schematic, not to scale',font=f(13),fill='#374151');
  if i>=2:d.rounded_rectangle((236,275,298,360),8,outline='#007aff',width=4)
 elif ident==57:
  for j,x in enumerate([105,208,311,414]):
   fixture(x,315,65)
   if j==0:d.rounded_rectangle((x-20,302,x+20,318),5,fill='#657b9b')
   elif j==1:d.rounded_rectangle((x-25,268,x+25,317),10,fill='#b4c0d1',outline='#637792')
   elif j==2:d.polygon([(x-16,317),(x-22,247),(x+12,247),(x+21,317)],fill='#b9dae9',outline='#587f99')
   else:d.rectangle((x-16,273,x+16,317),fill='#92a4bb');crown(x,228)
   d.text((x-41,389),['Cover screw','Healing','Scan body','Crown'][j],font=f(12,True),fill='#334155')
  x=[105,208,311,414,311][i];d.rounded_rectangle((x-46,211,x+46,407),8,outline='#007aff',width=3)
 elif ident==58:
  d.rounded_rectangle((73,279,461,386),24,fill='#c89793');crown(126,237);crown(405,237);fixture(265,315,64);d.polygon([(245,315),(243,230),(273,221),(285,315)],fill='#b9dae9',outline='#587f99');d.rounded_rectangle((315,206,436,228),10,fill='#5b6c88');ln([(315,217),(282,238)],'#5b6c88',8)
  for j in range(8):ln([(225+j*11,239),(217+j*13,310)],'#1886c7',1)
  d.text((90,393),'Scan body + adjacent landmarks',font=f(15,True),fill='#334155')
 else:
  for j,x in enumerate([167,367]):
   top=252 if j==0 else 291;d.polygon([(x-76,380),(x-76,280),(x-42,top),(x+20,top+10),(x+53,313),(x+76,380)],fill='#d4b990',outline='#a78a64')
   if j==0:fixture(x,261,100);d.ellipse((x+16,277,x+52,322),fill='#e5d5a7',outline='#ae9060')
   else:d.rounded_rectangle((x-22,245,x+22,359),8,outline='#5487b8',width=3);ln([(x-22,248),(x+22,359)],'#e76b64')
   d.text((x-58,390),['Smaller defect','Larger defect'][j],font=f(15,True),fill='#334155')
  if i in [2,3]:x=[167,367][i-2];d.rounded_rectangle((x-82,211,x+82,410),9,outline='#007aff',width=3)
 d.text((52,446),'SIMULATED MODEL • EDUCATIONAL ONLY',font=f(14,True),fill='#a6aebd');d.text((832,446),f'{i+1:02}/05',font=f(18,True),fill='#a6aebd')
 for j in range(5):d.rounded_rectangle((52+j*173,482,212+j*173,488),3,fill='#007aff' if j<=i else '#424954')
 return im
def run(cmd):subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def duration(p):return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(p)]))
def stamp(ms):h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{s:02},{ms:03}'
def make(p):
 ident,group,title,url,wf,scenes=p;out=A/'lessons'/f'{ident}.mp4';en=[];ar=[];pos=0
 with tempfile.TemporaryDirectory() as td:
  t=pathlib.Path(td);clips=[]
  for i,(head,eng,ara) in enumerate(scenes):
   pic=t/f'{i}.png';wav=t/f'{i}.wav';clip=t/f'{i}.mp4';slide(ident,title,i,head,eng).save(pic);run(['espeak','-v','en-us','-s','148','-w',str(wav),eng]);length=duration(wav)+.65
   run(['ffmpeg','-y','-v','error','-loop','1','-framerate','12','-i',str(pic),'-i',str(wav),'-af','apad','-t',f'{length:.3f}','-c:v','libx264','-threads','1','-preset','ultrafast','-crf','27','-pix_fmt','yuv420p','-c:a','aac','-b:a','64k','-ar','44100','-ac','1',str(clip)])
   end=pos+round(duration(clip)*1000);block=f'{i+1}\n{stamp(pos)} --> {stamp(end-100)}\n';en.append(block+'\n'.join(textwrap.wrap(eng,55)));ar.append(block+'\n'.join(textwrap.wrap(ara,57)));pos=end;clips.append(clip)
  lst=t/'files.txt';lst.write_text(''.join(f"file '{p}'\n" for p in clips));run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(lst),'-c','copy','-movflags','+faststart',str(out)])
 dur=duration(out);en='\n\n'.join(en)+'\n';ar='\n\n'.join(ar)+'\n';report=validate(ar,en,dur)
 for l,s in [('en',en),('ar',ar)]:(A/'subtitles'/f'{ident}.{l}.srt').write_text(s,encoding='utf-8')
 return dict(id=ident,group=group,ar=title,en=title,source='Implant Master · Original model simulation',url=url,mins=round(dur/60,2),focus='Five narrated schematic training scenes. '+scenes[-1][1],access='Offline original simulation; synthetic English voice; authored bilingual scene captions. Not clinical footage.',video=None,chapters=[],caption='bundled_bilingual_draft',kind='video',exercise=scenes[-1][1],pitfall='Simulated diagrams are not patient scans, clinical footage or manufacturer-specific instructions.',mastery='Explain the decisions and complete the model exercise with supervisor review.',bundled_srt={'ar':ar,'en':en},srt_status='full_bilingual_draft',clinical_notes={'basis':'original_script','takeaways':[s[1] for s in scenes],'review':f'What is the final training deliverable? {scenes[-1][1]}','timeline':None,'reference':{'name':'Scientific / university reference','url':url}},media_url=f'https://appassets.androidplatform.net/assets/lessons/{ident}.mp4',original_simulation=True,duration_seconds=dur,subtitle_pack={'provenance':'Original authored simulation; synthetic English audio; authored Arabic translation with scene-level synchronization','independent_audio_review':False,**report},workflow=wf)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:new=list(pool.map(make,P))
 (R/'tools/original_lessons_manifest.json').write_text(json.dumps(new,ensure_ascii=False,indent=2))
 for r in new:print(r['id'],r['duration_seconds'],r['subtitle_pack']['cues'])
