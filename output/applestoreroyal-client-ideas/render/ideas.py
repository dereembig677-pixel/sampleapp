import json, os
R='/tmp/claude-0/s/212185641138/scratchpad/'
C=R+'client/'
FONTS=R+'fonts/'
fn={f:[x for x in os.listdir(FONTS) if f in x][0] for f in ['Peyda-Black','Peyda-Bold','Morabba-Black','Morabba-Bold']}
NAVY,SAND,RED='#2C2D40','#D8B684','#C8160A'
def ext(n=10,col=NAVY):  # extrusion toward lower-left
    s=','.join(f'{-i}px {i}px 0 {col}' for i in range(1,n+1))
    return s+f',{-n-4}px {n+10}px 26px rgba(10,10,20,.55)'
CSS=f"""
@font-face{{font-family:Peyda;font-weight:900;src:url(file://{FONTS}{fn['Peyda-Black']})}}
@font-face{{font-family:Peyda;font-weight:700;src:url(file://{FONTS}{fn['Peyda-Bold']})}}
@font-face{{font-family:Morabba;font-weight:900;src:url(file://{FONTS}{fn['Morabba-Black']})}}
@font-face{{font-family:Morabba;font-weight:700;src:url(file://{FONTS}{fn['Morabba-Bold']})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;position:relative;overflow:hidden;background:#000}}
.L{{position:absolute;inset:0}} .L img{{width:1080px;height:1920px;display:block}}
.t{{position:absolute;direction:rtl;white-space:nowrap;line-height:1.15;text-align:center}}
.big{{font-family:Peyda;font-weight:900;color:{SAND};-webkit-text-stroke:9px {NAVY};paint-order:stroke fill;text-shadow:{ext(12)}}}
.bigred{{font-family:Peyda;font-weight:900;color:{RED};-webkit-text-stroke:9px #3a0805;paint-order:stroke fill;text-shadow:{ext(12,'#5a0a05')},0 0 60px rgba(200,22,10,.65)}}
.small{{font-family:Morabba;font-weight:700;color:{SAND};-webkit-text-stroke:6px {NAVY};paint-order:stroke fill;text-shadow:-2px 3px 0 {NAVY},-4px 6px 14px rgba(10,10,20,.7)}}
.cap{{font-family:Peyda;font-weight:900;color:{SAND};-webkit-text-stroke:7px {NAVY};paint-order:stroke fill;word-spacing:.3em;text-shadow:5px 7px 2px rgba(20,20,32,.9)}}
.cap2{{font-family:Peyda;font-weight:700;color:{SAND};-webkit-text-stroke:6px {NAVY};paint-order:stroke fill;word-spacing:.3em;text-shadow:4px 6px 2px rgba(20,20,32,.9)}}
.chip{{display:inline-block;-webkit-text-stroke:0;background:{RED};color:{SAND};padding:0 .22em .04em;border-radius:.16em;text-shadow:none;box-shadow:-6px 8px 0 {NAVY}}}
.red{{color:{RED}}}
.bigsr{{font-family:Peyda;font-weight:900;color:{SAND};-webkit-text-stroke:9px {NAVY};paint-order:stroke fill;text-shadow:{ext(14,RED)}}}
.t{{word-spacing:.12em}}
.capsule{{position:absolute;height:86px;border-radius:43px;direction:rtl;
 background:linear-gradient(180deg,rgba(44,45,64,.92),rgba(30,31,46,.92)) padding-box,
 linear-gradient(100deg,#f6ecd9 0%,{SAND} 22%,#6b5a43 48%,#f6ecd9 70%,{SAND} 100%) border-box;
 border:5px solid transparent;box-shadow:0 10px 26px rgba(0,0,0,.5),inset 0 10px 18px rgba(246,236,217,.14);
 display:flex;align-items:center;justify-content:center;padding:0 40px;
 font-family:Peyda;font-weight:700;font-size:46px;color:#F6ECD9;white-space:nowrap;word-spacing:.14em}}
.capsule:before{{content:'';position:absolute;left:30px;right:120px;top:9px;height:16px;border-radius:9px;
 background:linear-gradient(90deg,rgba(246,236,217,.55),rgba(246,236,217,0));}}
"""
def page(frame,behind='',front='',extra_css=''):
    return f"""<!doctype html><html lang="fa"><head><meta charset="utf-8"><style>{CSS}{extra_css}</style></head><body>
<div class="L"><img src="file://{C}hi/{frame}.jpg"></div>
<div class="L">{behind}</div>
<div class="L"><img src="file://{C}mat/{frame}.png"></div>
<div class="L">{front}</div></body></html>"""
def T(cls,text,x,y,size,w=None,extra=''):
    # x = centre x, y = top
    return f'<div class="t {cls}" style="left:{x}px;top:{y}px;font-size:{size}px;transform:translateX(-50%);{extra}">{text}</div>'
def capsule(text,cx,cy,w):
    return f'<div class="capsule" style="left:{cx-w/2}px;top:{cy-43}px;width:{w}px">{text}</div>'

I={}
# ---------- SCENE 1 : hook (0.00-3.30)
I['S1-A']=page('2.9',
  behind=T('bigsr','آتیش',600,320,270),
  front=capsule('میان اینجا رو به آتیش می‌کشن',480,1060,700))
batt=f'''<div style="position:absolute;left:300px;top:600px;width:600px;height:130px;background:rgba(44,45,64,.93);border-radius:24px;
 box-shadow:-8px 10px 0 {RED},0 16px 30px rgba(0,0,0,.5);display:flex;align-items:center;justify-content:space-between;padding:0 30px;direction:rtl">
 <span style="font-family:Peyda;font-weight:900;font-size:56px;white-space:nowrap;color:{SAND}">باتریش خراب بود؟</span>
 <span style="position:relative;width:86px;height:44px;border:6px solid {SAND};border-radius:9px;display:inline-block">
  <span style="position:absolute;left:4px;top:4px;width:18px;height:24px;background:{RED};border-radius:3px"></span>
  <span style="position:absolute;right:-16px;top:10px;width:9px;height:14px;background:{SAND};border-radius:0 4px 4px 0"></span></span></div>
 <svg style="position:absolute;left:0;top:0" width="1080" height="1920"><polyline points="880,600 900,470" stroke="{SAND}" stroke-width="6" fill="none"/>
 <circle cx="900" cy="462" r="12" fill="{RED}" stroke="{SAND}" stroke-width="5"/></svg>'''
I['S1-B']=page('0.2',behind='',front=batt+capsule('اگه باتریش خراب بود',480,1330,560))
I['S1-C']=page('2.2',
  behind='',
  front=T('cap','یا یه <span class="chip">عیب</span> دیگه‌ای',470,900,96)+T('cap2','داشـــــــــــــــــت',560,1030,64))
# ---------- SCENE 2 : offer (3.30-9.40)
I['S2-A']=page('6.0',
  behind=T('small','حالا واسه یه',470,262,60)+T('big','۱۲ <span class="red">پرو</span>',470,330,230),
  front=capsule('اینجا رو به آتیش بکشی',470,1040,600))
cal=f'''<div style="position:absolute;left:80px;top:560px;width:330px;height:360px;transform:rotate(-7deg);filter:drop-shadow(-10px 16px 18px rgba(0,0,0,.55))">
 <div style="position:absolute;inset:0;background:{SAND};border-radius:22px;box-shadow:-10px 10px 0 {NAVY}"></div>
 <div style="position:absolute;left:0;right:0;top:0;height:104px;background:{RED};border-radius:22px 22px 0 0;display:flex;align-items:center;justify-content:center;
   font-family:Peyda;font-weight:900;font-size:52px;color:{SAND};direction:rtl">مهلت تست</div>
 <div style="position:absolute;left:70px;top:-26px;width:22px;height:56px;border-radius:11px;background:{NAVY};border:5px solid {SAND}"></div>
 <div style="position:absolute;right:70px;top:-26px;width:22px;height:56px;border-radius:11px;background:{NAVY};border:5px solid {SAND}"></div>
 <div style="position:absolute;left:0;right:0;top:118px;text-align:center;direction:rtl;font-family:Peyda;font-weight:900;font-size:96px;line-height:1.6;white-space:nowrap;color:{NAVY}">یک ماه</div>
 <div style="position:absolute;right:0;bottom:0;width:0;height:0;border-left:70px solid #b8955f;border-top:70px solid transparent;border-radius:0 0 22px 0"></div></div>'''
I['S2-B']=page('7.0',behind=cal,
  front=T('cap','<span class="chip">یک ماه</span> مهلت تست',480,960,84)+T('cap2','بهت میـــــــــــدم',520,1085,62))
I['S2-C']=page('3.7',
  behind=f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;perspective:900px">'
         +T('big','دوازده پرو',520,1020,190,extra='transform:translateX(-50%) rotateX(52deg) rotateZ(-27deg);transform-origin:50% 50%')+'</div>',
  front=T('small','حالا واسه یه',500,560,66)+capsule('که دیگه نمی‌خواد اینجا رو به آتیش بکشی',480,1360,800))
# ---------- SCENE 3 : guarantee (9.40-12.28)
I['S3-A']=page('9.6',behind='',
  front=T('cap','اگه هر <span class="chip">عیب و ایرادی</span>',440,900,84)+T('cap2','داشــــــــــت',520,1020,62))
I['S3-B']=page('10.6',
  behind=T('small','بیا یه دونه',470,300,66)+T('bigred','بهترش',470,370,250),
  front=T('small','بهت میــــــدم',470,1080,70))
icons=f'''<div style="position:absolute;left:560px;top:560px;width:300px;height:360px;transform:scale(1.15);transform-origin:0 0">
 <div style="position:absolute;left:170px;top:40px;width:120px;height:220px;border:9px solid {SAND};border-radius:24px;box-shadow:-6px 8px 0 {NAVY}"></div>
 <div style="position:absolute;left:236px;top:18px;width:56px;height:56px;border-radius:28px;background:{NAVY};color:{SAND};font:900 44px Peyda;display:flex;align-items:center;justify-content:center;border:4px solid {SAND}">!</div>
 <div style="position:absolute;left:112px;top:130px;font:900 64px Peyda;color:{SAND};text-shadow:-3px 4px 0 {NAVY}">←</div>
 <div style="position:absolute;left:0;top:40px;width:120px;height:220px;background:{SAND};border-radius:24px;box-shadow:-6px 8px 0 {NAVY};border:9px solid {SAND}">
   <div style="position:absolute;inset:14px;border-radius:14px;background:{NAVY}"></div></div>
 <div style="position:absolute;left:0;width:300px;top:280px;text-align:center;direction:rtl;white-space:nowrap"><span class="chip" style="font:900 46px Peyda">یه دونه بهترش</span></div></div>'''
I['S3-C']=page('11.6',behind=icons,front=capsule('یه دونه بهترش بهت میدم',470,1090,620))
# ---------- SCENE 4 : installments + stock (12.28-17.50)
I['S4-A']=page('15.0',
  behind=T('small','شرایط اقســـــاط',420,520,62)+T('bigsr','بدون',420,590,170)+T('big','پیش‌پرداخت',420,790,120),
  front='')
I['S4-B']=page('13.2',behind='',
  front=f'<div class="t" style="left:480px;top:880px;transform:translateX(-50%)"><span class="chip" style="font:900 54px Peyda">شرایط اقساط</span></div>'
        +capsule('حتی بدون پیش‌پرداخت هم داریم',480,1010,700))
I['S4-C']=page('17.0',
  behind=T('small','آیفون هم که',480,268,60)+T('big','هر مدل بخواید',480,340,112),
  front=f'<div class="t" style="left:600px;top:1010px;transform:translateX(-50%)"><span class="chip" style="font:900 62px Peyda">موجود داریم</span></div>')
# ---------- SCENE 5 : CTA (17.50-22.99)
I['S5-A']=page('19.2',behind='',
  front=T('small','این پایین واسه‌مون',480,1150,62)
        +T('cap','بنویسید <span class="chip" style="font-size:104px">تسبیح</span>',480,1235,96))
I['S5-B']=page('18.8',
  behind=f'<div style="position:absolute;inset:0;perspective:1100px">'
         +T('big','لیست قیمت و موجودی',480,300,86,extra='transform:translateX(-50%) rotateY(-14deg)')
         +f'<div class="t" style="left:480px;top:430px;transform:translateX(-50%) rotateY(-14deg)"><span class="chip" style="font:900 56px Peyda">و شرایط اقساط‌مون</span></div></div>',
  front='')
box=f'''<div style="position:absolute;left:80px;top:1160px;width:820px;height:118px;border-radius:59px;background:rgba(44,45,64,.94);
 border:4px solid {SAND};box-shadow:-8px 10px 0 rgba(10,10,20,.5);direction:rtl;display:flex;align-items:center;padding:0 40px 0 16px;justify-content:space-between">
 <span style="font:900 58px Peyda;color:{SAND}">تسبیح<span style="display:inline-block;width:5px;height:56px;background:{SAND};margin-right:8px;vertical-align:-8px"></span></span>
 <span style="width:88px;height:88px;border-radius:44px;background:{RED};display:flex;align-items:center;justify-content:center">
  <span style="width:0;height:0;border-top:20px solid transparent;border-bottom:20px solid transparent;border-right:30px solid {SAND};margin-right:6px"></span></span></div>'''
I['S5-C']=page('22.4',behind='',
  front=T('cap','این پایین بنویسید',480,1030,84)+box+T('small','تا لیست قیمت و موجودی',490,1296,46)+T('small','و شرایط اقساط‌مون براتون ارسال بشه',490,1356,46))
for k,v in I.items(): open(C+f'html/{k}.html','w').write(v)
print(list(I))
