"""Original narrated decision labs, not clinical footage. All scripts authored for this project."""
import original_lessons as core
from PIL import Image, ImageDraw
import textwrap, json, concurrent.futures, pathlib
ITI='https://academy.iti.org/academy/consensus-database/consensus-statement/-/consensus/'
P=[
(65,1,'Surgery Lab: preflight and stop decisions','https://academy.iti.org/academy/theory-and-principles/learning-module/-/module/surgical-complications-and-management/241','surgery',[
('Verify the plan','On a training model, match the planned crown, implant trajectory and site to the case record. Do not start if the site, anatomy or plan is uncertain.','على موديل تدريبي، طابق الكراون المخطط ومسار الزرعة والموقع مع سجل الحالة. لا تبدأ لو كان الموقع أو التشريح أو الخطة غير مؤكدة.'),
('Match the kit','Find the exact implant family and its current instructions. Lay out the matching drills, drivers and depth verification tools before the simulated surgery.','حدد عائلة الزرعة وتعليماتها الحالية. رتب أدوات الحفر والمفكات وأدوات التحقق من العمق المتوافقة قبل الجراحة التدريبية.'),
('Check orientation','Use the planned axis and the training model to assess the initial trajectory. Confirm direction and available depth before progressing; do not chase bone at the expense of the restoration.','استخدم المحور المخطط والموديل لتقييم المسار الأولي. تحقق من الاتجاه والعمق المتاح قبل المتابعة؛ لا تضح بالموضع التركيبي لمجرد وجود العظم.'),
('Recognize a stop signal','An unexpected change in resistance, uncertain depth, inadequate visibility or a suspected anatomical injury requires stopping and reassessing, not continuing the planned sequence blindly.','التغير غير المتوقع في المقاومة أو عدم تأكد العمق أو ضعف الرؤية أو الاشتباه في إصابة تشريحية يستدعي التوقف وإعادة التقييم، لا متابعة التسلسل دون تحقق.'),
('Record the outcome','Record the actual implant identity, position, stability measurements, healing component and any deviation from the plan. Discuss how the deviation changes follow-up and restoration.','سجل هوية الزرعة الفعلية وموضعها وقياسات الثبات ومكون الالتئام وأي اختلاف عن الخطة. ناقش تأثير الاختلاف على المتابعة والتركيب.')]),
(66,1,'Healing Lab: stability and loading',ITI+'implant-placement-and-loading-protocols/1802','healing',[
('Separate two decisions','Placement timing describes when the implant is inserted relative to extraction. Loading timing describes when the prosthesis is functionally loaded. These are separate decisions.','توقيت الزراعة يحدد وقت إدخال الزرعة بالنسبة للخلع. توقيت التحميل يحدد وقت تحميل التركيبة وظيفيًا. القراران منفصلان.'),
('Interpret stability','Insertion torque reflects rotational resistance during placement. Resonance frequency analysis measures another aspect of stability. Neither is a stand-alone guarantee of integration.','يعكس عزم الإدخال مقاومة الدوران أثناء الزراعة. ويقيس تحليل تردد الرنين جانبًا آخر من الثبات. لا يضمن أي منهما الاندماج العظمي وحده.'),
('Compare healing choices','Submerged and transmucosal healing are different strategies. Consider stability, tissue conditions, augmentation and the implant system before choosing with your supervisor.','الالتئام المدفون والالتئام عبر المخاطية استراتيجيتان مختلفتان. راع الثبات والأنسجة وزيادة العظم ونظام الزرعة قبل الاختيار مع المشرف.'),
('Do not force a deadline','A promised same-day tooth must not override the clinical criteria. If the loading criteria are not met, revise the temporary restoration and loading plan.','لا تجعل وعد المريض بسن في اليوم نفسه يتجاوز المعايير الإكلينيكية. إذا لم تتحقق معايير التحميل فراجع خطة التركيبة المؤقتة والتحميل.'),
('Review readiness','Before definitive restoration, review healing, symptoms, tissue health, component compatibility and the original plan. Document the reason for proceeding or delaying.','قبل التركيب النهائي راجع الالتئام والأعراض وصحة الأنسجة وتوافق المكونات والخطة الأصلية. وثق سبب المتابعة أو التأجيل.')]),
(67,2,'Crown Lab: delivery and verification',ITI+'survival-and-complication-rates-of-implant-supported-fixed-prostheses-over-the-last-decades/1317','delivery',[
('Inspect before delivery','On a model, check that the restoration matches the implant system and prescription. Inspect the screw, interface, emergence profile and access path before trying it in.','على موديل، تحقق من مطابقة التركيبة لنظام الزرعة وطلب المعمل. افحص المسمار والاتصال وشكل البزوغ ومسار الوصول قبل التجربة.'),
('Assess seating','Evaluate complete seating and contacts without using the screw to force a misfitting restoration into position. Use radiographic verification when clinically indicated.','قيّم الجلوس الكامل ونقاط التماس دون استخدام المسمار لإجبار تركيبة غير متطابقة على الجلوس. استخدم التحقق بالأشعة عند الحاجة الإكلينيكية.'),
('Assess the occlusion','Check the planned contacts in maximum intercuspation and excursions. Identify excessive or unfavorable loading and review the case-specific occlusal scheme with your mentor.','افحص نقاط الإطباق المخططة في الإطباق الأعظمي والحركات الجانبية والأمامية. حدد التحميل الزائد أو غير الملائم وراجع خطة الإطباق الخاصة بالحالة مع المشرف.'),
('Follow component instructions','Use the exact manufacturer-approved driver and torque for the definitive screw. Record the applied value and component identity; do not borrow torque values from another system.','استخدم المفك وعزم الشد المعتمدين من الشركة للمسمار النهائي. سجل القيمة المطبقة وهوية المكون؛ لا تنقل قيم العزم من نظام آخر.'),
('Create the baseline','Document delivery, tissue health and radiographic findings when indicated. Teach cleaning access and arrange risk-based follow-up. Keep the implant and restorative part record.','وثق التسليم وصحة الأنسجة ونتائج الأشعة عند الحاجة. علم المريض الوصول للتنظيف ورتب متابعة حسب الخطورة. احتفظ بسجل الزرعة والمكونات التركيبية.')]),
(68,4,'Sinus Lab: approach selection','https://academy.iti.org/academy/theory-and-principles/learning-module/-/module/principles-of-sinus-floor-elevation/4301','sinus',[
('Read the anatomy','Compare fictional posterior maxillary cross sections. Evaluate the available bone, sinus floor, sinus anatomy and relevant pathology on the actual scan before planning augmentation.','قارن مقاطع افتراضية للفك العلوي الخلفي. قيّم العظم المتاح وأرضية الجيب وتشريحه وأي مرض ذي صلة في الأشعة الفعلية قبل تخطيط زيادة العظم.'),
('Consider alternatives','First test whether an alternative implant dimension or restorative plan could meet the treatment objectives without augmentation. Check the evidence and approved indications.','اختبر أولًا هل يمكن لمقاس زرعة بديل أو خطة تركيبية أخرى تحقيق الأهداف دون زيادة العظم. راجع الأدلة ودواعي الاستخدام المعتمدة.'),
('Compare access approaches','Transcrestal and lateral approaches differ in access and indications. Selection depends on the required gain, anatomy, residual bone and clinical expertise, not a single height rule.','يختلف الرفع عبر العرف والنافذة الجانبية في الوصول ودواعي الاستخدام. يعتمد الاختيار على الزيادة المطلوبة والتشريح والعظم المتبقي والخبرة، لا قاعدة ارتفاع واحدة.'),
('Assess placement timing','Consider whether the planned implant can be stabilized in native bone. If that cannot be achieved, a staged approach or another plan may be preferable.','قيّم إمكانية تثبيت الزرعة المخططة في العظم الأصلي. لو تعذر ذلك قد تكون الخطة المرحلية أو خطة بديلة أنسب.'),
('Recognize complexity','A suspected membrane perforation or sinus pathology changes the plan. Do not continue by default. Practice on a model and obtain specialist training before patient treatment.','الاشتباه في انثقاب الغشاء أو مرض الجيب يغير الخطة. لا تستمر تلقائيًا. تدرب على موديل واحصل على تدريب متخصص قبل علاج المرضى.')]),
(69,5,'Full-Arch Lab: restoration first',ITI+'number-of-implants-placed-for-complete-arch-fixed-prostheses/1701','fullarch',[
('Define the prosthesis','Compare fixed and removable solutions for a fictional edentulous arch. Assess restorative space, lip support, cleaning access, patient preference and maintenance burden.','قارن الحل الثابت والمتحرك لفك افتراضي عديم الأسنان. قيّم المسافة التركيبية ودعم الشفة وإمكانية التنظيف وتفضيل المريض وعبء المتابعة.'),
('Plan distribution','Map possible implant positions to the planned prosthesis and anatomy. Consider the distribution of support and cantilever, not just the total number of implants.','اربط مواضع الزرعات المحتملة بالتركيبة المخططة والتشريح. راع توزيع الدعم والامتداد الحر، وليس العدد الإجمالي للزرعات فقط.'),
('Select the interfaces','Identify the implant platform, multi-unit components if indicated, and the laboratory workflow. Ensure that every digital and physical component matches the selected system.','حدد بلاتفورم الزرعات ومكونات المالتي يونت عند الحاجة ومسار العمل مع المعمل. تحقق من توافق كل مكون رقمي ومادي مع النظام المختار.'),
('Review loading feasibility','Immediate full-arch loading requires a case-specific stability and prosthetic assessment. Do not assume that a particular number of implants guarantees eligibility.','يتطلب التحميل الفوري للفك الكامل تقييم الثبات والتركيبة بحسب الحالة. لا تفترض أن عددًا معينًا من الزرعات يضمن صلاحية التحميل.'),
('Verify the deliverable','Plan how to verify the transfer record, passive fit, occlusion and hygiene access. Full-arch treatment requires coordinated surgical and restorative expertise and supervised training.','خطط للتحقق من سجل النقل والملاءمة دون إجهاد والإطباق وإمكانية التنظيف. يتطلب علاج الفك الكامل خبرات جراحية وتركيبية منسقة وتدريبًا تحت الإشراف.')]),
(70,5,'Maintenance Lab: triage and differential','https://www.efp.org/education/continuing-education/clinical-guidelines/guideline-on-treatment-of-peri-implant-diseases/','maintenance',[
('Establish a baseline','Use the restorative baseline record to compare probing findings, tissue health and bone levels over time. A single observation without context is often insufficient.','استخدم سجل خط الأساس عند التركيب لمقارنة نتائج السبر وصحة الأنسجة ومستويات العظم مع الوقت. غالبًا لا تكفي ملاحظة منفردة دون سياق.'),
('Separate inflammation and bone loss','Bleeding on gentle probing suggests inflammation. Assess whether there is progressive supporting bone loss and evaluate the full clinical picture before diagnosing peri-implantitis.','النزف عند السبر برفق يشير إلى التهاب. قيّم وجود فقد عظمي داعم متزايد والصورة الإكلينيكية الكاملة قبل تشخيص التهاب ما حول الزرعة.'),
('Investigate mobility','Distinguish a loose restoration or screw from movement of the implant fixture itself. Do not attempt blind tightening of an unidentified component.','ميّز بين ارتخاء التركيبة أو المسمار وحركة جسم الزرعة نفسه. لا تحاول شد مكون غير محدد دون تحقق.'),
('Identify urgent findings','New altered sensation, uncontrolled bleeding, rapidly spreading infection or airway symptoms require prompt assessment and appropriate emergency escalation. Do not rely on an educational checklist alone.','تغير الإحساس الجديد أو النزف غير المسيطر عليه أو العدوى سريعة الانتشار أو أعراض مجرى الهواء تستدعي تقييمًا سريعًا وتصعيدًا مناسبًا للطوارئ. لا تعتمد على قائمة تعليمية وحدها.'),
('Plan maintenance','Evaluate plaque control, periodontal history, smoking, prosthesis cleanability and previous disease. Set individual supportive care intervals and refer complex disease for appropriate management.','قيّم التحكم في البلاك وتاريخ دواعم السن والتدخين وإمكانية تنظيف التركيبة والمرض السابق. حدد فترات متابعة فردية وأحل المرض المعقد للتدبير المناسب.')])]

def slide(ident,title,i,head,eng):
 im=Image.new('RGB',(960,540),'#101216');d=ImageDraw.Draw(im);f=core.f
 d.rounded_rectangle((22,20,938,520),26,fill='#20252e');d.text((48,42),'IMPLANT MASTER  /  CLINICAL DECISION LAB',font=f(17,True),fill='#9fc9ff')
 d.text((48,82),title,font=f(26,True),fill='#e5eaf3');d.text((48,124),head,font=f(33,True),fill='white')
 d.rounded_rectangle((48,183,474,421),18,fill='#f1f5fa');d.rounded_rectangle((490,183,912,421),18,fill='#2c3440')
 for j,line in enumerate(textwrap.wrap(eng,39)):d.text((509,203+j*25),line,font=f(18),fill='#f3f6fc')
 def line(coords,c='#667c92',w=3):d.line(coords,fill=c,width=w)
 def implant(x,y,h=78):
  d.rounded_rectangle((x-15,y,x+15,y+h),7,fill='#95a9c0',outline='#52677d',width=2)
  for k in range(9,h-3,10):line([(x-17,y+k),(x+17,y+k-5)])
 def crown(x,y):d.rounded_rectangle((x-38,y,x+38,y+47),12,fill='white',outline='#8297af',width=3)
 def tag(s,x,y):d.text((x,y),s,font=f(13,True),fill='#34465b')
 def ring(x,y):d.ellipse((x-8,y-8,x+8,y+8),fill='#007aff')
 if ident==65:
  d.rounded_rectangle((74,282,449,380),16,fill='#ddc4a1');crown(128,235);crown(396,235);line([(261,215),(261,362)],'#007aff',3);implant(261,285,74);line([(84,368),(439,368)],'#dc7775',5);tag('Planned axis / anatomical boundary',82,390);ring(261,[218,255,282,340,368][i])
 elif ident==66:
  for x in [155,361]:d.rounded_rectangle((x-78,291,x+78,381),14,fill='#ddc4a1');implant(x,296,73)
  d.rectangle((139,281,171,297),fill='#667d92');d.rounded_rectangle((342,257,380,299),8,fill='#a7b6c5');tag('Submerged',117,390);tag('Transmucosal',310,390);line([(151,233),(361,233)],'#91a4ba',2);ring([155,361,155,361,361][i],233)
 elif ident==67:
  d.rounded_rectangle((78,311,445,382),13,fill='#c99491');implant(260,316,60);d.rectangle((246,284,274,319),fill='#90a9bd');crown(260,236);line([(260,210),(260,274)],'#007aff',4);crown(127,237);crown(395,237);tag('Seating / contact / screw access',91,389);ring([260,222,300,260,395][i],[225,283,237,310,280][i])
 elif ident==68:
  for x,h in [(155,72),(361,42)]:
   d.rounded_rectangle((x-77,235,x+77,385),15,fill='#ddc4a1');d.rounded_rectangle((x-63,248,x+63,385-h),23,fill='#cce4f7',outline='#84b3d4');line([(x-63,385-h),(x+63,385-h)],'#5686aa',3)
  tag('Residual bone',104,393);tag('Reduced height',309,393);ring([155,361,155,361,361][i],[307,343,313,351,320][i])
 elif ident==69:
  d.arc((96,212,423,402),0,180,fill='#b68c78',width=30)
  for j,(x,y) in enumerate([(122,306),(177,355),(259,372),(341,355),(396,306)]):
   d.ellipse((x-13,y-13,x+13,y+13),fill='#8fa6bd',outline='#52677d',width=2)
  line([(115,278),(160,324),(220,344),(299,344),(359,324),(405,278)],'#007aff',4);tag('Example distribution — not a prescription',82,393);ring([122,177,259,341,396][i],[306,355,372,355,306][i])
 else:
  for x,bone in [(155,305),(361,334)]:
   d.rounded_rectangle((x-76,bone,x+76,383),14,fill='#ddc4a1');implant(x,286,88);d.rounded_rectangle((x-75,268,x+75,bone+1),10,fill='#d5a3a0');crown(x,219)
  line([(155,305),(361,305)],'#89a1b4',2);tag('Baseline',125,390);tag('Changed bone level',302,390);ring([155,361,361,155,361][i],[305,334,278,258,305][i])
 d.text((48,447),'SCHEMATIC MODEL • NOT PATIENT FOOTAGE • NOT TO SCALE',font=f(14,True),fill='#b8c3d3');d.text((843,445),f'{i+1:02}/05',font=f(17,True),fill='#b8c3d3')
 for j in range(5):d.rounded_rectangle((48+j*174,484,211+j*174,490),3,fill='#007aff' if j<=i else '#49525e')
 return im

if __name__=='__main__':
 core.slide=slide
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool: rows=list(pool.map(core.make,P))
 for r in rows:
  r['focus']='Five narrated decision and verification scenes; schematic training, not a surgical demonstration. '+r['clinical_notes']['takeaways'][-1]
  r['clinical_notes']['reference']['name']='ITI consensus / learning module or EFP clinical guideline'
  r['exercise']=r['clinical_notes']['takeaways'][-1]
  r['mastery']='Explain each decision, identify a stop criterion, and demonstrate the relevant checks on a training model with your mentor.'
 (core.R/'tools/advanced_offline_labs_manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
 for r in rows: print(r['id'],r['duration_seconds'],r['subtitle_pack']['cues'])
