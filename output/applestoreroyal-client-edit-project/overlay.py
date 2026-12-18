# Builds overlay.html: deterministic render(t, layer) for all graphics (behind / front)
import os, json, sys
R='/tmp/claude-0/s/212185641138/scratchpad/'
sys.path.insert(0,R+'tools')
FONTS=R+'fonts/'
fn={f:[x for x in os.listdir(FONTS) if f in x][0] for f in ['Peyda-Black','Peyda-Bold','Morabba-Black','Morabba-Bold']}
NAVY,SAND,RED='#2C2D40','#D8B684','#C8160A'
def ext(n=10,col=NAVY):
    s=','.join(f'{-i}px {i}px 0 {col}' for i in range(1,n+1))
    return s+f',{-n-4}px {n+10}px 26px rgba(10,10,20,.55)'
CSS=f"""
@font-face{{font-family:Peyda;font-weight:900;src:url(file://{FONTS}{fn['Peyda-Black']})}}
@font-face{{font-family:Peyda;font-weight:700;src:url(file://{FONTS}{fn['Peyda-Bold']})}}
@font-face{{font-family:Morabba;font-weight:700;src:url(file://{FONTS}{fn['Morabba-Bold']})}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden}}
.it{{position:absolute;direction:rtl;white-space:nowrap;line-height:1.15;text-align:center;transform-origin:50% 50%;display:none}}
.w{{display:inline-block}}
.big{{font-family:Peyda;font-weight:900;color:{SAND};-webkit-text-stroke:9px {NAVY};paint-order:stroke fill;text-shadow:{ext(12)}}}
.bigred{{font-family:Peyda;font-weight:900;color:{RED};-webkit-text-stroke:9px #3a0805;paint-order:stroke fill;text-shadow:{ext(12,'#5a0a05')},0 0 60px rgba(200,22,10,.65)}}
.bigsr{{font-family:Peyda;font-weight:900;color:{SAND};-webkit-text-stroke:9px {NAVY};paint-order:stroke fill;text-shadow:{ext(14,RED)}}}
.small{{font-family:Morabba;font-weight:700;color:{SAND};-webkit-text-stroke:6px {NAVY};paint-order:stroke fill;text-shadow:-2px 3px 0 {NAVY},-4px 6px 14px rgba(10,10,20,.7)}}
.cap{{font-family:Peyda;font-weight:900;color:{SAND};-webkit-text-stroke:7px {NAVY};paint-order:stroke fill;word-spacing:.3em;text-shadow:5px 7px 2px rgba(20,20,32,.9)}}
.cap2{{font-family:Peyda;font-weight:700;color:{SAND};-webkit-text-stroke:6px {NAVY};paint-order:stroke fill;word-spacing:.3em;text-shadow:4px 6px 2px rgba(20,20,32,.9)}}
.chip{{display:inline-block;-webkit-text-stroke:0;background:{RED};color:{SAND};padding:0 .22em .04em;border-radius:.16em;text-shadow:none;box-shadow:-6px 8px 0 {NAVY};font-family:Peyda;font-weight:900}}
.capsule{{height:98px;border-radius:49px;
 background:linear-gradient(180deg,rgba(44,45,64,.92),rgba(30,31,46,.92)) padding-box,
 linear-gradient(100deg,#f6ecd9 0%,{SAND} 22%,#6b5a43 48%,#f6ecd9 70%,{SAND} 100%) border-box;
 border:5px solid transparent;box-shadow:0 10px 26px rgba(0,0,0,.5),inset 0 10px 18px rgba(246,236,217,.14);
 padding:0 40px;font-family:Peyda;font-weight:700;font-size:54px;line-height:86px;color:#F6ECD9;word-spacing:.14em;overflow:hidden}}
.capsule .gl{{position:absolute;left:30px;right:120px;top:9px;height:16px;border-radius:9px;background:linear-gradient(90deg,rgba(246,236,217,.55),rgba(246,236,217,0))}}
.capsule .sw{{position:absolute;top:-10px;bottom:-10px;width:70px;transform:skewX(-20deg);background:linear-gradient(90deg,rgba(255,250,240,0),rgba(255,250,240,.55),rgba(255,250,240,0))}}
.callout{{height:130px;padding:0 34px;background:rgba(44,45,64,.94);border-radius:24px;box-shadow:-8px 10px 0 {RED},0 16px 30px rgba(0,0,0,.5);
 font-family:Peyda;font-weight:900;font-size:58px;line-height:126px;color:{SAND}}}
.batt{{position:relative;width:86px;height:44px;border:6px solid {SAND};border-radius:9px;display:inline-block;vertical-align:middle;margin-right:26px}}
.cmt{{width:820px;height:118px;border-radius:59px;background:rgba(44,45,64,.94);border:4px solid {SAND};box-shadow:-8px 10px 0 rgba(10,10,20,.5);
 font:900 58px/108px Peyda;color:{SAND};text-align:right;padding:0 40px}}
.plate{{width:880px;border-radius:40px;background:rgba(44,45,64,.88);border:4px solid {SAND};box-shadow:-10px 12px 0 {RED},0 16px 30px rgba(0,0,0,.5)}}
.cur{{display:inline-block;width:5px;height:56px;background:{SAND};margin-right:8px;vertical-align:-8px}}
.send{{position:absolute;left:14px;top:11px;width:88px;height:88px;border-radius:44px;background:{RED}}}
.send:after{{content:'';position:absolute;left:26px;top:24px;border-top:20px solid transparent;border-bottom:20px solid transparent;border-right:30px solid {SAND}}}
"""
def W(s): return ' '.join(f'<span class="w">{w}</span>' for w in s.split(' '))
def C(s): return f'<span class="chip">{s}</span>'
I=[]
def add(L,t0,t1,x,y,html,cls='',a='rise',size=None,shell=False,stag=0.06,extra='',typ=None):
    I.append(dict(L=L,t0=t0,t1=t1,x=x,y=y,html=html,cls=cls,a=a,size=size,shell=shell,stag=stag,extra=extra,typ=typ))
cap=lambda t0,t1,y,s,shell: add('f',t0,t1,540,y,'<div class="gl"></div><div class="sw"></div>'+W(s),'capsule',a='rise',shell=shell)
# ---- S1
batt=f'<span class="batt"><span style="position:absolute;left:4px;top:4px;width:18px;height:24px;background:{RED};border-radius:3px"></span><span style="position:absolute;right:-16px;top:10px;width:9px;height:14px;background:{SAND};border-radius:0 4px 4px 0"></span></span>'
add('f',0.0,1.02,540,1250,W('اگه باتریش خراب بود')+batt,'callout',a='pop')
add('f',1.02,1.96,520,1160,W('یا یه')+' '+C('عیب')+' '+W('دیگه‌ای'),'cap',a='drop',size=96)
add('f',1.74,1.96,560,1290,'داشـــــــــــت','cap2',a='rise',size=66)
cap(1.96,2.46,1300,'میان اینجا رو',True)
cap(2.46,3.42,1300,'به آتیش می‌کشن',False)
add('b',2.54,3.42,600,300,W('آتیش'),'bigsr',a='drop',size=270)
# ---- S2
cap(3.42,4.74,1060,'حالا واسه یه دوازده پرو',True)
add('b',4.40,6.52,470,262,'حالا واسه یه','small',a='drop',size=60)
add('b',4.48,6.52,470,330,'<span dir="ltr" style="display:inline-block"><span class="w">۱</span><span class="w">۲</span></span> <span class="w" style="color:#C8160A">پرو</span>','big',a='drop',size=230,stag=0.1)
cap(4.74,5.46,1060,'که دیگه نمی‌خواد',False)
cap(5.46,6.52,1060,'اینجا رو به آتیش بکشی',False)
cal=f'''<div style="position:relative;width:330px;height:360px;transform:rotate(-7deg);filter:drop-shadow(-10px 16px 18px rgba(0,0,0,.55))">
 <div style="position:absolute;inset:0;background:{SAND};border-radius:22px;box-shadow:-10px 10px 0 {NAVY}"></div>
 <div style="position:absolute;left:0;right:0;top:0;height:104px;background:{RED};border-radius:22px 22px 0 0;font:900 52px/104px Peyda;color:{SAND}">مهلت تست</div>
 <div style="position:absolute;left:70px;top:-26px;width:22px;height:56px;border-radius:11px;background:{NAVY};border:5px solid {SAND}"></div>
 <div style="position:absolute;right:70px;top:-26px;width:22px;height:56px;border-radius:11px;background:{NAVY};border:5px solid {SAND}"></div>
 <div style="position:absolute;left:0;right:0;top:118px;font:900 96px/1.6 Peyda;color:{NAVY}">یک ماه</div></div>'''
add('f',6.52,9.46,250,560,cal,'',a='rise')
add('f',6.52,8.27,520,960,C('یک ماه')+' '+W('مهلت تست'),'cap',a='drop',size=84)
add('f',7.54,8.27,560,1085,'بهت میـــــــــدم','cap2',a='rise',size=62)
cap(8.48,9.46,1240,'برو باهاش کار کن',True)
# ---- S3
add('f',9.46,10.60,470,900,W('اگه هر')+' '+C('عیب و ایرادی'),'cap',a='drop',size=84)
add('f',10.34,10.60,540,1020,'داشــــــــــت','cap2',a='rise',size=62)
cap(10.60,11.50,1240,'بیا یه دونه بهترش',True)
cap(11.50,12.09,1240,'بهت میدم',False)
add('b',11.06,12.28,500,330,W('بهترش'),'bigred',a='drop',size=250)
# ---- S4
add('f',12.46,15.59,540,1130,C('شرایط اقساط'),'',a='pop',size=56)
cap(12.46,13.51,1250,'شرایط اقساط که',True)
cap(13.51,15.59,1250,'حتی بدون پیش‌پرداخت هم داریم',False)
add('b',13.85,15.59,500,560,W('بدون'),'bigsr',a='drop',size=170)
add('b',14.14,15.59,500,770,W('پیش‌پرداخت'),'big',a='drop',size=120)
cap(15.59,16.25,1250,'آیفون هم که',True)
add('b',16.25,17.55,500,330,W('هر مدل بخواید'),'big',a='drop',size=112,stag=0.24)
add('f',17.09,17.55,540,1150,C('موجود داریم'),'',a='pop',size=62)
# ---- S5
add('f',17.55,19.63,540,1120,'','plate',a='pop',extra='',size=None)
I[-1]['h']=270
add('f',22.03,22.99,540,980,'','plate',a='pop')
I[-1]['h']=330
add('f',17.55,19.63,520,1150,'این پایین واسه‌مون','small',a='rise',size=62)
add('f',18.29,19.63,690,1240,'بنویسید','cap',a='drop',size=96)
add('f',18.75,19.63,350,1228,C('تسبیح'),'',a='tumble',size=104)
add('b',19.81,22.99,500,240,'لیست قیمت و موجودی','big',a='drop',size=86,extra='perspective(1100px) rotateY(-14deg)')
add('b',21.17,22.99,500,360,C('و شرایط اقساط‌مون'),'',a='drop',size=56,extra='perspective(1100px) rotateY(-14deg)')
add('f',22.03,22.99,540,1015,'براتون ارسال بشه','small',a='rise',size=58)
add('f',22.03,22.99,540,1135,'','cmt',a='pop',typ='تسبیح')
html=f"""<!doctype html><html lang="fa"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<script>
const I={json.dumps(I,ensure_ascii=False)};
const els=I.map((it,k)=>{{const d=document.createElement('div');d.className='it '+it.cls;d.innerHTML=it.html;
 if(it.size)d.style.fontSize=it.size+'px';if(it.h)d.style.height=it.h+'px';d.style.left=it.x+'px';d.style.top=it.y+'px';document.body.appendChild(d);
 if(it.typ){{d.innerHTML='<span class="tx"></span><span class="cur"></span><span class="send"></span>'}}return d}});
const eo=p=>p>=1?1:1-Math.pow(2,-10*p), cl=p=>Math.max(0,Math.min(1,p));
function render(t,L){{let n=0;
 I.forEach((it,k)=>{{const d=els[k];
  if(it.L!==L||t<it.t0||t>=it.t1){{d.style.display='none';return}}
  d.style.display='block';n++;const dt=t-it.t0,D=0.27;
  let base='translateX(-50%) '+(it.extra||'');let tr='',op=1;const p=eo(cl(dt/D));
  if(it.a==='pop'){{tr=`scale(${{0.6+0.4*p}})`;op=cl(dt/0.1)}}
  if(it.a==='tumble'){{tr=`translateY(${{-120*(1-p)}}px) rotate(${{-28*(1-p)}}deg) scale(${{1.3-0.3*p}})`;op=cl(dt/0.08)}}
  if(it.a==='rise'&&it.cls!=='capsule'&&!d.querySelector('.w')){{tr=`translateY(${{50*(1-p)}}px)`;op=0.3+0.7*p}}
  if(it.cls==='capsule'){{if(it.shell){{tr=`scaleX(${{0.85+0.15*p}})`;op=cl(dt/0.12)}}
    const sw=d.querySelector('.sw');const ps=cl((dt-0.08)/0.5);sw.style.left=(-15+130*ps)+'%';sw.style.opacity=ps>0&&ps<1?1:0}}
  d.style.transform=base+' '+tr;d.style.opacity=op;
  d.querySelectorAll('.w').forEach((w,j)=>{{const q=eo(cl((dt-j*it.stag)/D));
    if(it.a==='drop')w.style.transform=`translateY(${{-90*(1-q)}}px)`,w.style.opacity=cl((dt-j*it.stag)/0.08);
    else if(it.a==='rise')w.style.transform=`translateY(${{45*(1-q)}}px)`,w.style.opacity=dt<j*it.stag?0:0.3+0.7*q;}});
  if(it.typ){{const s=it.typ,c=Math.min(s.length,Math.floor(cl((dt-0.15)/0.45)*s.length+0.0001));d.querySelector('.tx').textContent=s.slice(0,c);
    d.querySelector('.cur').style.opacity=(Math.floor(dt*4)%2||c<s.length)?1:0}}
 }});return n}}
</script></body></html>"""
open(R+'edit/overlay.html','w').write(html)
json.dump(I,open(R+'edit/items.json','w'),ensure_ascii=False)
print(len(I))
