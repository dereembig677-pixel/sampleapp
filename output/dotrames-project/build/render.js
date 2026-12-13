// Deterministic renderer: window.render(t) draws timeline time t (seconds).
(function(){
const T = window.TL, FPS = T.fps;
const FRAMES = window.FRAMES_DIR || '../frames';
const $ = s => document.querySelector(s);
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,p)=>a+(b-a)*p;
const eo=p=>1-Math.pow(1-clamp(p),4);           // quart out
const expo=p=>{p=clamp(p);return p>=1?1:1-Math.pow(2,-10*p);};
const eio=p=>{p=clamp(p);return p<.5?8*p*p*p*p:1-Math.pow(-2*p+2,4)/2;};
const prog=(t,a,d)=>clamp((t-a)/d);
const S={}; T.segs.forEach(s=>S[s.name]=s.start);
const norm=w=>w.replace(/[،.؟,!]/g,'').replace(/‌/g,'');
function wt(txt,after=0){const w=T.words.find(w=>w[0]>=after-0.01&&norm(w[2]).startsWith(norm(txt)));return w?w[0]:after;}
// keyframe track: [[t,v],[t,v,ease]...]
function trk(t,k){ if(t<=k[0][0])return k[0][1]; for(let i=1;i<k.length;i++){ if(t<=k[i][0]){const e=k[i][2]||expo; return lerp(k[i-1][1],k[i][1],e((t-k[i-1][0])/(k[i][0]-k[i-1][0])));} } return k[k.length-1][1]; }
const fpad=i=>String(i).padStart(5,'0');

// ---------- key times ----------
const K={};
K.p2=wt('مس',0); K.p3=wt('فلزات',0);
K.glitch0=S.B-0.32;
K.bTitle=wt('پلتفرم',S.B);
K.cTitle=wt('بدون',S.C);
K.mal=wt('مالیات',S.D); K.ojr=wt('اجرت',S.D); K.dard=wt('دردسری',S.D);
K.hamoon=wt('همون',S.F); K.deghat=wt('دقت',S.F);
K.variz=wt('واریز',S.G); K.sood=wt('سود',S.G);
K.c3=wt('سه',S.H); K.c2=wt('دو',S.H+0.3); K.c1=wt('یک',S.H+0.6);
K.sup=wt('پشتیبانی',S.I); K.hefz=wt('حفظ',S.I); K.amn=wt('امنیت',S.I);
K.pay=wt('همیشه',S.I);
K.spin=S.G-0.24;
const EC0=K.pay+0.45;   // end card start (was S.END)
window.KEYS=K;
// white-world intervals and whip boundaries
const WHITE=[[S.B,S.C],[S.D,S.E],[S.F,S.H],[S.I,K.pay]];
const inWhite=t=>WHITE.some(([a,b])=>t>=a&&t<b);
const WHIPS=[S.C,S.D,S.E,S.F,S.H,S.I,K.pay];   // boundaries with zoom-blur whip

// ---------- build DOM ----------
function el(tag,cls,parent,html){const e=document.createElement(tag); if(cls)e.className=cls; if(html!=null)e.innerHTML=html; (parent||document.body).appendChild(e); return e;}
// rings
const white=$('#white');
[[ -380,540,1500,'#f1f2f4'],[-380,540,1050,'#ebecef'],[-380,540,640,'#f4f5f7'],[2300,540,1500,'#f1f2f4'],[2300,540,1050,'#ebecef'],[2300,540,640,'#f4f5f7']].forEach(([x,y,d,c],i)=>{
  const r=el('div','ring',white); Object.assign(r.style,{left:(x-d/2)+'px',top:(y-d/2)+'px',width:d+'px',height:d+'px',background:c}); r.dataset.i=i;});
// phone
const phone=$('#phone');
for(let k=-6;k<=6;k++){const l=el('div','layer',phone); l.style.transform=`translateZ(${k*2.3}px)`;}
const front=el('div','face',phone); front.id='front'; front.style.transform='translateZ(15px)';
const screen=el('div','',front); screen.id='screen'; el('div','',front).id='island';
const spec=el('div','',front); spec.id='spec';
const back=el('div','face',phone); back.id='back';
const cam=el('div','',back); cam.id='cam';
[[14,14],[94,14],[54,94]].forEach(([x,y])=>{const l=el('div','lens',cam); l.style.left=x+'px'; l.style.top=y+'px';});
{const lb=el('img','',back); lb.id='logoBack'; lb.src='assets/icon.png';}
// screens
const SCR=window.SCREENS||{};
const scrEls={};
function placeholder(name){
  const d=el('div','scr',screen);
  if(name==='splash'){ d.className='scr ph-splash'; d.innerHTML='<img class="ico" src="assets/icon.png"><div class="wm">دوترامس</div><div class="sub">پلتفرم خرید و فروش مس</div>'; return d;}
  d.style.background='#f4f5f7';
  const blocks={home:[[24,90,322,150],[24,262,150,110],[196,262,150,110],[24,392,322,64],[24,470,322,64],[24,548,322,64]],
    buy:[[24,90,322,60],[24,170,322,200],[24,390,322,70],[24,480,322,70],[24,640,322,74]],
    sell:[[24,90,322,60],[24,170,322,150],[24,340,322,70],[24,430,322,70],[24,640,322,74]]}[name]||[];
  blocks.forEach(([x,y,w,h],i)=>{const s=el('div','sk',d); Object.assign(s.style,{left:x+'px',top:y+'px',width:w+'px',height:h+'px'}); if(i===blocks.length-1&&name!=='home')s.style.background='#d9dde2';});
  el('div','ph-label',d,'پیش‌نمایش — صفحهٔ واقعی اپ');
  return d;
}
['splash','home','buy','sell'].forEach(n=>{
  if(SCR[n]){const d=el('div','scr',screen); const im=el('img','',d); scrEls[n]={el:d,img:im,cfg:SCR[n]};}
  else scrEls[n]={el:placeholder(n)};
});
// hook panels content
const p2=$('#p2'), p3=$('#p3');
p2.innerHTML=`<div id="ingGlow" style="position:absolute;left:50%;top:50%;width:900px;height:900px;margin:-470px 0 0 -450px;border-radius:50%;background:radial-gradient(closest-side,rgba(214,104,58,.38),rgba(214,104,58,.12) 55%,rgba(214,104,58,0))"></div>
<div id="ingSh" style="position:absolute;left:50%;top:50%;width:560px;height:70px;margin:150px 0 0 -280px;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.75),rgba(0,0,0,0));"></div>
<div id="ingStage" style="position:absolute;left:50%;top:50%;width:0;height:0;perspective:1400px">
 <div id="ingWrap" style="position:absolute;width:600px;height:337px;left:-300px;top:-190px;transform-style:preserve-3d">
  <img src="assets/ingot.png" style="position:absolute;left:0;top:0;width:600px;height:337px">
  <div id="ingSweep" style="position:absolute;left:0;top:0;width:600px;height:337px;mix-blend-mode:screen;-webkit-mask:url(assets/ingot.png) center/100% 100% no-repeat;mask:url(assets/ingot.png) center/100% 100% no-repeat"></div>
 </div>
</div>`;
const gl=el('div','',p2);
p3.innerHTML=`<svg width="640" height="1080" viewBox="0 0 640 1080" style="position:absolute;left:0;top:0;overflow:visible">
 <defs>
  <linearGradient id="lg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#e0875a" stop-opacity=".42"/><stop offset=".7" stop-color="#e0875a" stop-opacity=".06"/><stop offset="1" stop-color="#e0875a" stop-opacity="0"/></linearGradient>
  <linearGradient id="sg" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#c8693e"/><stop offset=".65" stop-color="#f2a274"/><stop offset="1" stop-color="#FFD60A"/></linearGradient>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
  <clipPath id="ac"><rect id="acr" x="0" y="0" width="0" height="1080"/></clipPath><radialGradient id="dg"><stop offset="0" stop-color="#FFD60A" stop-opacity=".55"/><stop offset="1" stop-color="#FFD60A" stop-opacity="0"/></radialGradient>
 </defs>
 <g stroke="#ffffff" stroke-opacity=".07" stroke-width="1.5" stroke-dasharray="4 8"><line x1="40" x2="600" y1="360" y2="360"/><line x1="40" x2="600" y1="480" y2="480"/><line x1="40" x2="600" y1="600" y2="600"/><line x1="40" x2="600" y1="720" y2="720"/><line x1="40" x2="600" y1="840" y2="840"/></g>
 <g id="cands"><g class="cd" data-i="0"><line x1="70" x2="70" y1="758.0" y2="826.0" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="61" y="770.0" width="18" height="40" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="1"><line x1="125" x2="125" y1="735.0" y2="820.0" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="116" y="750.0" width="18" height="50" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="2"><line x1="180" x2="180" y1="714.0" y2="790.5" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="171" y="727.5" width="18" height="45" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="3"><line x1="235" x2="235" y1="677.0" y2="779.0" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="226" y="695.0" width="18" height="60" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="4"><line x1="290" x2="290" y1="646.0" y2="739.5" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="281" y="662.5" width="18" height="55" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="5"><line x1="345" x2="345" y1="604.0" y2="723.0" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="336" y="625.0" width="18" height="70" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="6"><line x1="400" x2="400" y1="572.0" y2="674.0" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="391" y="590.0" width="18" height="60" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="7"><line x1="455" x2="455" y1="521.0" y2="657.0" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="446" y="545.0" width="18" height="80" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="8"><line x1="510" x2="510" y1="475.0" y2="602.5" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="501" y="497.5" width="18" height="75" rx="3" fill="#fff" fill-opacity=".12"/></g><g class="cd" data-i="9"><line x1="565" x2="565" y1="398.0" y2="551.0" stroke="#fff" stroke-opacity=".18" stroke-width="2"/><rect x="556" y="425.0" width="18" height="90" rx="3" fill="#fff" fill-opacity=".12"/></g></g>
 <path id="area" d="M40 812 C50.8 808.7 84.2 793.7 105 792 C125.8 790.3 144.2 809.8 165 802 C185.8 794.2 208.3 752.7 230 745 C251.7 737.3 274.2 766.2 295 756 C315.8 745.8 335.0 694.3 355 684 C375.0 673.7 395.0 708.7 415 694 C435.0 679.3 456.7 617.3 475 596 C493.3 574.7 509.2 593.7 525 566 C540.8 538.3 562.5 452.7 570 430 L570 880 L40 880Z" clip-path="url(#ac)" fill="url(#lg)"/>
 <path id="lglow" d="M40 812 C50.8 808.7 84.2 793.7 105 792 C125.8 790.3 144.2 809.8 165 802 C185.8 794.2 208.3 752.7 230 745 C251.7 737.3 274.2 766.2 295 756 C315.8 745.8 335.0 694.3 355 684 C375.0 673.7 395.0 708.7 415 694 C435.0 679.3 456.7 617.3 475 596 C493.3 574.7 509.2 593.7 525 566 C540.8 538.3 562.5 452.7 570 430" fill="none" stroke="#f2a274" stroke-opacity=".55" stroke-width="18" stroke-linecap="round" filter="url(#glow)"/>
 <path id="line" d="M40 812 C50.8 808.7 84.2 793.7 105 792 C125.8 790.3 144.2 809.8 165 802 C185.8 794.2 208.3 752.7 230 745 C251.7 737.3 274.2 766.2 295 756 C315.8 745.8 335.0 694.3 355 684 C375.0 673.7 395.0 708.7 415 694 C435.0 679.3 456.7 617.3 475 596 C493.3 574.7 509.2 593.7 525 566 C540.8 538.3 562.5 452.7 570 430" fill="none" stroke="url(#sg)" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>
 <circle id="halo" cx="570" cy="430" r="60" fill="url(#dg)"/>
 <circle id="ring" cx="570" cy="430" r="14" fill="none" stroke="#FFD60A" stroke-width="3"/>
 <circle id="dot" cx="570" cy="430" r="11" fill="#FFD60A" stroke="#fff" stroke-width="4"/>
</svg>
<div id="chT" style="position:absolute;right:56px;top:170px;direction:rtl;text-align:right;font-family:Morabba;font-weight:800;font-size:56px;color:#fff;line-height:1">قیمت مس</div>
<div id="chS" style="position:absolute;right:58px;top:240px;direction:rtl;font-family:Doran;font-weight:500;font-size:28px;color:rgba(255,255,255,.6)">روند رشد</div>
<div id="chP" style="position:absolute;left:0;top:0;font-family:Morabba;font-weight:900;font-size:34px;color:#111;background:#FFD60A;border-radius:999px;padding:6px 20px 10px;direction:ltr;white-space:nowrap">+۴۸٪</div>`;
const line=p3.querySelector('#line'); const LL=line.getTotalLength(); line.style.strokeDasharray=LL; p3.querySelector('#lglow').style.strokeDasharray=LL;
// glitch strips (clones of panels)
const glitch=$('#glitch'); const NSTR=14; const strips=[];
// titles
const titles=$('#titles');
function mkTitle(html,x,y,size){const d=el('div','title',titles,html); d.style.fontSize=size+'px'; d.style.left=x+'px'; d.style.top=y+'px'; d.style.transform='translate(-50%,-50%)'; return d;}
const tB=mkTitle('خرید و فروش <span class="mk"><i></i>آنلاین مس</span>',1350,540,82);
const tD=mkTitle('خرید مس <span class="mk"><i></i>بدون هزینه</span>',1350,540,82);
const tF=mkTitle('<span class="mk"><i></i>خرید آنی</span> مس',620,500,88);
const tF2=el('div','title',titles,'هر مقدار، همون لحظه'); Object.assign(tF2.style,{fontFamily:'Doran',fontWeight:500,fontSize:'40px',color:'#6b6f78',left:'620px',top:'590px',transform:'translate(-50%,-50%)'});
const tG=mkTitle('فروش آنی، <span class="mk"><i></i>واریز به کارت</span>',1340,540,78);
// footage titles
const ft=$('#ftitles');
const cT1=el('div','ftitle',ft,'خرید مس'); Object.assign(cT1.style,{fontFamily:'Doran',fontWeight:500,fontSize:'46px',left:'1530px',top:'430px',transform:'translate(-50%,-50%)',opacity:.9});
const cT2=el('div','ftitle',ft,'بدون <span class="y">هزینه</span>'); Object.assign(cT2.style,{fontSize:'104px',left:'1530px',top:'530px',transform:'translate(-50%,-50%)'});
const eT=el('div','ftitle',ft,'حالا <span class="y">چطوری؟</span>'); Object.assign(eT.style,{fontSize:'96px',left:'1470px',top:'500px',transform:'translate(-50%,-50%)'});
// chips
const chips=$('#chips');
const IC={
 pct:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"><path d="M19 5L5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/></svg>',
 hand:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"/><path d="M9 12h6"/></svg>',
 check:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
 bolt:'<svg viewBox="0 0 24 24" fill="#fff"><path d="M13.5 2L4 13.5h6.5L9.5 22 20 9.5h-6.5z"/></svg>',
 up:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 16l6-6 4 4 6-7"/><path d="M14 7h6v6"/></svg>',
 head:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><path d="M4 14v-2a8 8 0 0116 0v2"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/></svg>',
 shield:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4" stroke-linecap="round"/></svg>',
 lock:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><rect x="5" y="11" width="14" height="10" rx="2.5"/><path d="M8 11V8a4 4 0 018 0v3"/></svg>'};
function mkChip(icon,text,x,y,size){const c=el('div','chip',chips,`<div class="ic">${IC[icon]}</div><span>${text}</span>`); c.style.left=x+'px'; c.style.top=y+'px'; if(size)c.style.fontSize=size+'px'; return c;}
const chD=[mkChip('pct','۰٪ مالیات',890,250),mkChip('hand','بدون اجرت',300,520),mkChip('check','بدون دردسر',880,780)];
const chF=mkChip('bolt','همون لحظه',1010,770);
const chG=mkChip('up','+ سود خرید',880,250);
const chI=[mkChip('head','پشتیبانی ۲۴ ساعته',560,330,38),mkChip('shield','حفظ سرمایه',1360,540,38),mkChip('lock','امنیت حساب کاربری',560,750,38)];
// props
const props=$('#props');
const coins=[[1080,220,1],[1600,380,.8],[1610,800,.9]].map(([x,y,s])=>{const c=el('div','coin',props); c.style.left=(x-60)+'px'; c.style.top=(y-60)+'px'; c.dataset.s=s; return c;});
const card=el('div','',props,'<div class="chipc"></div><div class="num">•••• •••• •••• 2468</div>'); card.id='card';
// countdown
const cdl=$('#cdl'); const cds=['۳','۲','۱'].map(n=>{const d=el('div','cd',cdl,n); d.style.left='1500px'; d.style.top='540px'; return d;});
// end card
const ec=$('#endcard');
ec.innerHTML=`<div id="tile"></div>
<div class="ec" id="ecName" style="top:560px;font-family:Morabba;font-weight:800;font-size:58px">دوترامس</div>
<div class="ec" id="ecTag" style="top:640px;font-family:Doran;font-weight:300;font-size:30px;opacity:.75">پلتفرم آنلاین خرید و فروش مس</div>
<div class="ec" id="ecSlo" style="top:705px;font-family:Doran;font-weight:700;font-size:50px">دوترامس، همیشه <span class="y">همراه</span> شما</div>
<div class="btn" id="b1" style="left:990px;top:800px;width:380px"><svg class="out"><rect x="1" y="1" width="378" height="94" rx="24" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="2"/></svg>
 <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11"/><path d="M7 10.5l5 5 5-5"/><path d="M5 20h14"/></svg><span>دانلود اپلیکیشن</span></div>
<div class="btn" id="b2" style="left:550px;top:800px;width:380px;font-family:Doran;font-weight:700;direction:rtl"><svg class="out"><rect x="1" y="1" width="378" height="94" rx="24" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="2"/></svg>
 <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/></svg><span style="font-size:34px;font-family:Doran;font-weight:700">وب اپلیکیشن</span></div>
<div class="ec" id="ecUrl" style="top:935px;font-family:Doran;font-weight:500;font-size:26px;letter-spacing:10px;direction:ltr;opacity:.85">www.dotrames.com</div>`;
const tile=$('#tile'); const ti=el('img','',tile); ti.src='assets/icon.png'; Object.assign(ti.style,{width:'100%',height:'100%'});
['b1','b2'].forEach(id=>{const r=$('#'+id+' rect'); const L=2*(378+94); r.style.strokeDasharray=L; r.dataset.L=L;});
// subtitles
const CH=[
 'امروز سرمایه‌گذاری تو دنیا','خیلی تغییر کرده','و *مس* داره','با فلزات ارزشمند دنیا','رقابت می‌کنه',
 'به *دوترامس*','پلتفرم آنلاین','خرید و فروش *مس*','خوش اومدید',
 'پلتفرم *دوترامس*','مسیر خرید مس رو','راحت و *بدون هزینه*','در اختیار شما قرار داده',
 'یعنی شما','نه *مالیات*','و نه *اجرت*','و نه *دردسری*','بابت خرید مس','پرداخت نمی‌کنید',
 'حالا چطوری؟',
 'وارد اپلیکیشن می‌شی','هر چقدر که بخوای','از سی گرم','*همون لحظه*','خریدت رو انجام می‌دی','دقت کن،','*همون لحظه*',
 'هر وقت خواستی بفروشیش','*آنی* با سود خریدت','واریز می‌شه به کارتت',
 '*دوترامس* در کنار','پشتیبانی *۲۴ ساعته*','حفظ سرمایه','و امنیت حساب کاربری','همیشه همراه شماست'];
const SUBS=[]; {let wi=0; const W=T.words;
 for(const c of CH){const skip=c.startsWith('#'); const txt=c.replace(/^#/,''); const n=txt.replace(/\*/g,'').split(/\s+/).length;
   const a=W[wi][0], b=W[wi+n-1][1]; wi+=n; if(!skip) SUBS.push({a:a-0.05,b:b,html:txt.replace(/\*([^*]+)\*/g,'<span class="y">$1</span>')});}
 for(let i=0;i<SUBS.length;i++){const nx=SUBS[i+1]; const hold=SUBS[i].b+0.35; SUBS[i].b= nx? Math.min(hold, nx.a): hold; if(nx && nx.a-SUBS[i].b<0.12) SUBS[i].b=nx.a;}
}
window.SUBS=SUBS;
const sub=$('#sub'), pill=$('#subpill');

// ---------- render ----------
const imgs=[];
function setSrc(img,src){ if(img.getAttribute('src')!==src){img.setAttribute('src',src);} imgs.push(img); }
function show(e,v){e.style.display=v?'':'none';}
function reveal(e,p,blur=10,dy=0){ // RTL wipe reveal (right to left)
  p=clamp(p); e.style.opacity=clamp(p*1.4); e.style.clipPath=`inset(-20% 0 -20% ${(1-p)*100}%)`;
  e.style.filter=p<1?`blur(${(1-p)*blur}px)`:'none'; if(dy) e.style.marginTop=((1-p)*dy)+'px';
  const mk=e.querySelector('.mk i'); if(mk) mk.style.transform=`scaleX(${eo((p-0.55)/0.45)})`;
}
function inout(t,a,b,din=0.5,dout=0.3){ if(t<a||t>b+dout) return 0; if(t<a+din) return expo((t-a)/din); if(t>b) return 1-eio((t-b)/dout); return 1; }
function pop(e,t,a,b,base=''){ // chip pop scale+blur
  const p= t<a?0: expo((t-a)/0.45); const o = t>b? 1-eio((t-b)/0.3):1; const v=p*o;
  e.style.opacity=clamp(v*1.3); e.style.transform=`${base} scale(${lerp(.55,1,p)*lerp(.85,1,o)})`; e.style.filter=v<0.98?`blur(${(1-v)*8}px)`:'none'; show(e,v>0.001);
}
function whipAmt(t){ // in-page whips disabled: transitions are done in post (post_transitions.py)
  if(!window.INPAGE_WHIPS) return {o:0,i:0};
  for(const b of WHIPS){ if(t>=b-0.18&&t<b) return {o:(t-(b-0.18))/0.18,i:0,b}; if(t>=b&&t<b+0.36) return {o:0,i:1-(t-b)/0.36,b}; }
  return {o:0,i:0};
}
window.render=function(t){
  imgs.length=0;
  const fi=Math.min(T.segs.reduce((a,s)=>a+Math.round(s.dur*FPS),0)-1, Math.floor(t*FPS+1e-6));
  const fsrc=`${FRAMES}/${fpad(fi)}.jpg`;
  const W=inWhite(t); const wh=whipAmt(t);
  // ---- footage layer ----
  const foot=$('#foot'); const showFoot=!W && !(t>=K.glitch0&&t<S.B);
  show(foot,showFoot);
  if(showFoot){
    ['#f0','#z1','#z2','#cr','#cg','#cb'].forEach(s=>setSrc($(s),fsrc));
    let sc=1, ox='50%', oy='40%';
    if(t<S.B){ sc=lerp(1,1.04,t/S.B); }
    else if(t<S.D){ sc=lerp(1,1.07,prog(t,S.C,S.D-S.C)); }
    else if(t<S.F){ sc=1.2; oy='30%'; }
    else if(t<S.I){ sc=lerp(1.08,1.12,prog(t,S.H,S.I-S.H)); }
    else if(t<S.END){ sc=lerp(1.0,1.03,prog(t,K.pay,S.END-K.pay)); }
    else { sc=lerp(1.03,1.08,prog(t,S.END,3)); }
    let blur=0, extra=0, rgbA=0;
    if(wh.o>0){ extra=eio(wh.o)*0.55; blur=eio(wh.o)*14; rgbA=wh.o; }
    if(wh.i>0){ extra=eo(wh.i)*0.35; blur=eo(wh.i)*12; rgbA=wh.i; }
    let bright=1;
    if(t>=EC0-0.1){ const p=eio(prog(t,EC0-0.1,0.5)); blur=Math.max(blur,p*22); bright=lerp(1,.48,p); }
    foot.style.transformOrigin=`${ox} ${oy}`;
    foot.style.transform=`scale(${sc+extra})`;
    $('#fbase').style.filter=(blur>0.2||bright<1)?`blur(${blur}px) brightness(${bright})`:'none';
    // zoom-blur copies
    [$('#z1'),$('#z2')].forEach((z,k)=>{z.style.opacity=rgbA>0?0.28*rgbA:0; z.style.transform=`scale(${1+(k+1)*0.05*rgbA})`; z.style.filter=`blur(${blur}px)`;});
    $('#rgb').style.opacity=rgbA>0?0.55*rgbA:0;
    $('#cr').style.transform=`translateX(${-26*rgbA}px) scale(${1+0.02*rgbA})`; $('#cb').style.transform=`translateX(${26*rgbA}px)`;
    // footage titles
    reveal(cT1, inout(t,K.cTitle-0.25,S.D-0.45,0.5,0.3)); reveal(cT2, inout(t,K.cTitle-0.1,S.D-0.4,0.55,0.3),12);
    show(cT1,t>S.C&&t<S.D); show(cT2,t>S.C&&t<S.D);
    reveal(eT, inout(t,S.E+0.05,S.F-0.25,0.35,0.2),12); show(eT,t>=S.E&&t<S.F);
  }
  // ---- hook panels ----
  const panels=$('#panels'); const showP=t<S.B; show(panels,showP && t<K.glitch0+0.04);
  if(showP){
    const a2=expo(prog(t,K.p2,0.5)), a3=expo(prog(t,K.p3,0.5));
    // widths: 1 panel -> 2 -> 3 (new panels enter from the right, RTL-friendly from the right edge)
    const w1=lerp(lerp(1920,960,a2),640,a3);
    const x2=lerp(1920,960,a2)-lerp(0,320,a3), w2=lerp(960,640,a3);
    const x3=lerp(1920,1280,a3);
    const P1=$('#p1'); P1.style.left='0px'; P1.style.width=w1+'px';
    const im=$('#p1img'); setSrc(im,fsrc); im.style.left=((w1-1920)/2)+'px';
    $('#p2').style.left=x2+'px'; $('#p2').style.width=w2+'px';
    $('#p3').style.left=x3+'px'; $('#p3').style.width='640px';
    show($('#p2'),a2>0); show($('#p3'),a3>0);
    // 3D copper render sequence (assets3d/ingseq, rendered from K.p2)
    { // copper ingot (photo): rises in with a slight 3D tilt, slow float, light sweep, floor shadow
      const tt=t-K.p2, pin=eo(prog(t,K.p2+0.1,0.9)); const sc=Math.min(1,(w2-80)/600);
      const fl=Math.sin(tt*1.5)*6;
      $('#ingWrap').style.transform=`translateY(${(1-pin)*140+fl}px) scale(${sc*lerp(.86,1,pin)*(1+0.03*prog(t,K.p2,3.2))}) rotateX(${lerp(28,6,pin)}deg) rotateY(${lerp(-24,0,pin)+Math.sin(tt*0.9)*4}deg)`;
      $('#ingWrap').style.opacity=clamp(pin*1.6);
      const sw=prog(t,K.p2+0.9,1.1), sx=lerp(-60,160,sw);
      $('#ingSweep').style.background=`linear-gradient(105deg,rgba(255,220,190,0) ${sx-22}%,rgba(255,226,200,.55) ${sx}%,rgba(255,220,190,0) ${sx+22}%)`;
      $('#ingSh').style.opacity=pin*(1-0.25*(fl+6)/12); $('#ingSh').style.transform=`scale(${sc*lerp(.6,1,pin)})`;
      $('#ingGlow').style.opacity=0.6+0.4*pin; $('#ingGlow').style.transform=`scale(${sc})`;
    }
    const lp=eo(prog(t,K.p3+0.15,1.5)); line.style.strokeDashoffset=LL*(1-lp); p3.querySelector('#lglow').style.strokeDashoffset=LL*(1-lp);
    const pt=line.getPointAtLength(LL*lp);
    ['dot','ring','halo'].forEach(id=>{const c=p3.querySelector('#'+id); c.setAttribute('cx',pt.x); c.setAttribute('cy',pt.y);});
    const rp=Math.max(0,((t-K.p3)*1.1)%1); const ring=p3.querySelector('#ring'); ring.setAttribute('r',11+rp*26); ring.style.opacity=(1-rp)*(lp>0.05?1:0);
    p3.querySelector('#dot').style.opacity=lp>0.02?1:0; p3.querySelector('#halo').style.opacity=lp;
    p3.querySelector('#area').style.opacity=1; p3.querySelector('#acr').setAttribute('width',pt.x);
    p3.querySelectorAll('.cd').forEach((g,i)=>{const p=eo(prog(t,K.p3+0.1+i*0.07,0.5)); g.style.opacity=p; g.style.transform=`translateY(${(1-p)*30}px)`;});
    const tp=eo(prog(t,K.p3+0.05,0.6)); const T=p3.querySelector('#chT'),Ss=p3.querySelector('#chS');
    T.style.opacity=tp; T.style.transform=`translateY(${(1-tp)*24}px)`; const sp=eo(prog(t,K.p3+0.2,0.6)); Ss.style.opacity=sp; Ss.style.transform=`translateY(${(1-sp)*18}px)`;
    const pp=eo(prog(t,K.p3+1.45,0.45)); const P=p3.querySelector('#chP'); P.style.opacity=pp;
    P.style.transform=`translate(${pt.x-150}px,${pt.y-86+(1-pp)*16}px)`;
  }
  // ---- glitch (A -> B) ----
  const gOn=t>=K.glitch0&&t<S.B; show(glitch,gOn);
  if(gOn){
    if(!strips.length){ for(let i=0;i<NSTR;i++){const s=el('div','strip',glitch); const inn=el('div','inner',s); inn.innerHTML=$('#panels').innerHTML; inn.querySelectorAll('[id]').forEach(n=>n.removeAttribute('id')); strips.push(s);} }
    const g=prog(t,K.glitch0,S.B-K.glitch0); const fr=Math.floor(t*FPS);
    let y=0; const rnd=k=>{const x=Math.sin(fr*12.9898+k*78.233)*43758.5453; return x-Math.floor(x);};
    strips.forEach((s,i)=>{const h=i===NSTR-1?1080-y:Math.round(30+rnd(i)*120); s.style.top=y+'px'; s.style.height=h+'px';
      const inn=s.firstChild; inn.style.top=(-y)+'px'; const off=(rnd(i+50)-0.5)*g*420; inn.style.transform=`translateX(${off}px) scaleX(${1+g*rnd(i+9)*0.3})`;
      inn.style.filter=rnd(i+3)>0.7?`hue-rotate(${(rnd(i+4)-0.5)*60*g}deg) contrast(${1+0.4*g})`:'none'; inn.querySelectorAll('img').forEach(im=>setSrc(im,fsrc)); y+=h;});
    glitch.style.opacity=1; $('#flash').style.opacity=g>0.75?(g-0.75)*3.2:0;
  } else $('#flash').style.opacity=0;
  if(t>=S.B&&t<S.B+0.12) $('#flash').style.opacity=1-(t-S.B)/0.12;
  // ---- white world ----
  const wg=$('#wg'); show(wg,W);
  if(W){
    let sc=1, blur=0;
    if(wh.o>0){ sc=1+eio(wh.o)*0.6; blur=eio(wh.o)*16; }
    if(wh.i>0){ sc=1+eo(wh.i)*0.35; blur=eo(wh.i)*12; }
    wg.style.transform=`scale(${sc})`; wg.style.filter=blur>0.2?`blur(${blur}px)`:'none';
    white.querySelectorAll('.ring').forEach((r,i)=>{const side=i<3?1:-1; r.style.transform=`translate(${Math.sin(t*0.25+i)*20}px,${Math.cos(t*0.2+i)*14}px) scale(${1+0.03*Math.sin(t*0.4+i)})`; });
    renderPhone(t);
    renderWhiteText(t);
  }
  // ---- countdown ----
  show(cdl,t>=S.H&&t<S.I);
  if(t>=S.H&&t<S.I){ [K.c3,K.c2,K.c1].forEach((a,i)=>{const e=cds[i]; const nx=[K.c2,K.c1,S.I][i];
    const p=expo(prog(t,a-0.04,0.3)); const o=t>nx-0.06?1-prog(t,nx-0.06,0.08):1; const v=p*o; show(e,t>=a-0.04&&t<nx+0.04);
    e.style.opacity=v; e.style.transform=`translate(-50%,-50%) scale(${lerp(1.5,1,p)})`; e.style.filter=v<0.98?`blur(${(1-p)*14}px)`:'none';}); }
  // ---- end card ----
  const E0=EC0; show(ec,t>=E0);
  if(t>=E0){
    const p1=expo(prog(t,E0+0.05,0.5)); tile.style.left=(960-95)+'px'; tile.style.top=(300+ (1-p1)*40)+'px'; tile.style.opacity=clamp(p1*1.5); tile.style.transform=`scale(${lerp(.4,1,p1)})`; tile.style.filter=p1<.98?`blur(${(1-p1)*10}px)`:'none';
    reveal($('#ecName'),expo(prog(t,E0+0.2,0.45))); reveal($('#ecTag'),expo(prog(t,E0+0.3,0.45)));
    reveal($('#ecSlo'),expo(prog(t,E0+0.42,0.5)),12);
    ['b1','b2'].forEach((id,i)=>{const b=$('#'+id); const a=E0+0.6+i*0.1; const pd=eo(prog(t,a,0.55)); const pf=expo(prog(t,a+0.35,0.4));
      const r=b.querySelector('rect'); r.style.strokeDashoffset=r.dataset.L*(1-pd); b.style.background=`rgba(255,255,255,${0.12*pf})`; b.style.opacity=t<a?0:1;
      [...b.children].slice(1).forEach(c=>{c.style.opacity=pf; c.style.filter=pf<.98?`blur(${(1-pf)*6}px)`:'none';});});
    $('#ecUrl').style.opacity=0.85*expo(prog(t,E0+0.95,0.45));
  }
  // ---- subtitles ----
  let s=null; if(t<S.END) for(const x of SUBS){ if(t>=x.a&&t<x.b){s=x;break;} }
  if(s){ pill.innerHTML=s.html; const p=expo((t-s.a)/0.22); sub.style.opacity=clamp(p*1.3); pill.style.filter=p<.98?`blur(${(1-p)*6}px)`:'none'; sub.style.transform=`translateY(${(1-p)*10}px)`; }
  else sub.style.opacity=0;
  return Promise.all(imgs.map(im=>im.complete&&im.naturalWidth?Promise.resolve():im.decode().catch(()=>{})));
};

function screenAt(t){
  // which screen is on the phone and swipe progress
  if(t<K.bTitle+0.6) return ['splash',null,0];
  if(t<S.D) { const p=eio(prog(t,K.bTitle+0.6,0.45)); return p<1?['splash','home',p]:['home',null,0]; }
  if(t<S.F) return ['home',null,0];
  if(t<K.spin+0.33) return ['buy',null,0];
  if(t<S.I+0.4) return ['sell',null,0];
  return ['home',null,0];
}
function renderPhone(t){
  let x=960,y=540,ry=0,rx=0,rz=0,sc=1,fr=0,glow=0;
  const fl=Math.sin(t*1.3)*7, flr=Math.sin(t*0.9)*1.2;
  if(t<S.C){ // B: rise from bottom, then slide left
    const a=S.B, b=K.bTitle;
    y=trk(t,[[a,1560],[a+0.7,540,eo]]); ry=trk(t,[[a,-78],[a+0.75,0,eo],[b,0],[b+0.7,16,eo]]); rx=trk(t,[[a,24],[a+0.7,0,eo]]);
    sc=trk(t,[[a,.82],[a+0.7,1,eo]]); x=trk(t,[[b,960],[b+0.7,600,eo]]); fr=1-prog(t,a+0.05,0.6);
  } else if(t<S.E){ // D: push in from right
    const a=S.D; x=trk(t,[[a,2350],[a+0.6,600,eo]]); ry=trk(t,[[a,-55],[a+0.7,16,eo]]); rz=trk(t,[[a,6],[a+0.6,0,eo]]); fr=0.6*(1-prog(t,a,0.4));
  } else if(t<S.H){ // F + G
    const a=S.F;
    if(t<K.spin){ x=trk(t,[[a,1560],[a+1.1,1320,eo]]); ry=trk(t,[[a,-58],[a+1.2,-16,eo]]); sc=trk(t,[[a,.88],[a+1.1,1,eo]]); y=trk(t,[[a,600],[a+1.1,540,eo]]); }
    else { const p=eio(prog(t,K.spin,0.7)); x=lerp(1320,600,p); ry=lerp(-16,376,p); sc=1-0.12*Math.sin(Math.PI*p); fr=0.5*Math.sin(Math.PI*p); }
  } else { // I: centre, glow, burst
    const a=S.I; const p=eio(prog(t,a,0.8)); x=lerp(600,960,p); ry=lerp(16,360,p); sc=1-0.12*Math.sin(Math.PI*p); fr=0.5*Math.sin(Math.PI*p);
    glow=Math.max(0,Math.sin(Math.PI*prog(t,a+0.85,0.9)))+0.25*prog(t,a+1.7,0.4);
  }
  phone.style.transform=`translate3d(${x}px,${y+fl}px,0) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz+flr}deg) scale(${sc})`;
  // RGB fringe on fast moves
  const pw=$('#phoneWrap');
  const sh=[`drop-shadow(0 40px 50px rgba(30,32,40,.22))`];
  if(fr>0.02) sh.unshift(`drop-shadow(${-18*fr}px 0 0 rgba(255,96,0,${0.85*fr}))`,`drop-shadow(${18*fr}px 0 0 rgba(0,170,255,${0.85*fr}))`);
  if(glow>0.01) sh.unshift(`drop-shadow(0 0 ${30*glow}px rgba(214,104,58,${0.9*glow}))`,`drop-shadow(0 0 ${8*glow}px rgba(255,190,150,${glow}))`);
  pw.style.filter=sh.join(' ');
  // specular follows rotation
  const a=((ry%360)+360)%360; const s=Math.cos(a*Math.PI/180);
  spec.style.background=`linear-gradient(${110+ry*0.6}deg, rgba(255,255,255,0) 30%, rgba(255,255,255,${0.10+0.08*Math.abs(Math.sin(ry*Math.PI/90))}) 48%, rgba(255,255,255,0) 62%)`;
  // screens
  const [cur,nxt,p]=screenAt(t);
  for(const n in scrEls){ const o=scrEls[n]; const vis=n===cur||n===nxt; o.el.style.display=vis?'':'none';
    if(vis){ o.el.style.transform= n===nxt? `translateX(${-(1-p)*100}%)` : (nxt? `translateX(${p*100}%)`:'none');
      if(o.cfg){ const c=o.cfg; const ats=[].concat(c.at!=null?c.at:0); const at0=ats.filter(a=>a<=t+1e-6).pop(); const lt=Math.max(0,t-(at0!=null?at0:ats[0])); const k=Math.min(c.frames-1,Math.floor(lt*c.fps)); setSrc(o.img,`${c.dir}/${fpad(k+1)}.jpg`);} } }
}
function renderWhiteText(t){
  // B title
  reveal(tB,inout(t,K.bTitle+0.2,S.C-0.35,0.6,0.25)); show(tB,t>=S.B&&t<S.C);
  reveal(tD,inout(t,S.D+0.35,S.E-0.4,0.6,0.25)); show(tD,t>=S.D&&t<S.E);
  reveal(tF,inout(t,S.F+0.45,K.spin-0.05,0.6,0.25)); show(tF,t>=S.F&&t<K.spin+0.3);
  reveal(tF2,inout(t,S.F+0.75,K.spin-0.1,0.6,0.25),6); show(tF2,t>=S.F&&t<K.spin+0.3);
  reveal(tG,inout(t,K.spin+0.5,S.H-0.4,0.6,0.25)); show(tG,t>=K.spin&&t<S.H);
  // chips D
  [K.mal,K.ojr,K.dard].forEach((a,i)=>{const c=chD[i]; if(t>=S.D&&t<S.E){pop(c,t,a-0.08,S.E-0.35,`translateY(${Math.sin(t*1.4+i*2)*6}px)`);} else show(c,false);});
  // chip F with pulse on "دقت کن"
  if(t>=S.F&&t<S.H){ const pul=1+0.08*Math.sin(Math.PI*prog(t,K.deghat,0.5)); pop(chF,t,K.hamoon-0.08,K.spin-0.1,`translateY(${Math.sin(t*1.4)*6}px) scale(${pul})`); } else show(chF,false);
  // coins F
  coins.forEach((c,i)=>{ if(t>=S.F&&t<K.spin+0.4){ const p=expo(prog(t,S.F+0.8+i*0.12,0.6)); const o=t>K.spin-0.1?1-eio(prog(t,K.spin-0.1,0.35)):1;
      c.style.opacity=p*o; show(c,true); c.style.transform=`translateY(${Math.sin(t*1.2+i*1.7)*10+(1-p)*60}px) rotate(${Math.sin(t*0.8+i)*12}deg) scale(${c.dataset.s*lerp(.5,1,p)*lerp(.6,1,o)})`; c.style.filter=p<.98?`blur(${(1-p)*8}px)`:'none'; }
    else show(c,false); });
  // card + profit chip G
  if(t>=K.spin&&t<S.H){ const p=expo(prog(t,K.variz-0.1,0.6)); show(card,p>0); card.style.opacity=clamp(p*1.4); card.style.left=lerp(1500,820,p)+'px'; card.style.top=(700+Math.sin(t*1.3)*7)+'px';
      card.style.transform=`rotate(${lerp(25,-10,p)}deg)`; card.style.filter=p<.98?`blur(${(1-p)*10}px)`:'none';
      pop(chG,t,K.sood-0.1,S.H-0.35,`translateY(${Math.sin(t*1.4+1)*6}px)`); }
  else { show(card,false); show(chG,false); }
  // burst I
  [K.sup,K.hefz,K.amn].forEach((a,i)=>{const c=chI[i]; if(t>=S.I&&t<K.pay){ const p=expo(prog(t,a-0.1,0.55));
      const tx=parseFloat(c.style.left), ty=parseFloat(c.style.top); const dx=(960-tx-170)*(1-p), dy=(540-ty-40)*(1-p);
      pop(c,t,a-0.1,K.pay-0.2,`translate(${dx}px,${dy+Math.sin(t*1.4+i*2)*6}px)`);} else show(c,false);});
}
})();
