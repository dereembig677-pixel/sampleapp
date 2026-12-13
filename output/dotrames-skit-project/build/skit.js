// Dotrames 20 s skit – deterministic renderer: window.render(t)
(function(){
const T=window.TL, FPS=T.fps, FRAMES=window.FRAMES_DIR||'../frames';
const $=s=>document.querySelector(s);
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,p)=>a+(b-a)*p;
const eo=p=>1-Math.pow(1-clamp(p),4);
const expo=p=>{p=clamp(p);return p>=1?1:1-Math.pow(2,-10*p);};
const eio=p=>{p=clamp(p);return p<.5?8*p*p*p*p:1-Math.pow(-2*p+2,4)/2;};
const prog=(t,a,d)=>clamp((t-a)/d);
const S={}; T.segs.forEach(s=>S[s.name]=s.start);
const norm=w=>w.replace(/[،.؟,!]/g,'').replace(/‌/g,'');
function wt(txt,after=0){const w=T.words.find(w=>w[0]>=after-0.01&&norm(w[2]).startsWith(norm(txt)));return w?w[0]:after;}
function trk(t,k){ if(t<=k[0][0])return k[0][1]; for(let i=1;i<k.length;i++){ if(t<=k[i][0]){const e=k[i][2]||expo; return lerp(k[i-1][1],k[i][1],e((t-k[i-1][0])/(k[i][0]-k[i-1][0])));} } return k[k.length-1][1]; }
const fpad=i=>String(i).padStart(5,'0');
// ---- key times ----
const K={};
K.tala=wt('طلا',S.A); K.geroon=wt('گرون',S.A);
K.gooshi=wt('این',S.B); K.mes=wt('مس',S.B); K.mesQ=wt('مس',S.C);
K.sarmaye=wt('سرمایه',S.D); K.amn=wt('امن',S.D); K.nasb=wt('نصبش',S.D); K.jayeze=wt('جایزه',S.D);
K.pay=S.END; K.homeAt=K.jayeze-0.1;
window.KEYS=K;
const WHITE=t=>t>=S.D&&t<S.END;
// ---- DOM helpers ----
function el(tag,cls,parent,html){const e=document.createElement(tag); if(cls)e.className=cls; if(html!=null)e.innerHTML=html; (parent||document.body).appendChild(e); return e;}
function show(e,v){e.style.display=v?'':'none';}
const imgs=[]; function setSrc(img,src){ if(img.getAttribute('src')!==src) img.setAttribute('src',src); imgs.push(img); }
function reveal(e,p,blur=10){ p=clamp(p); e.style.opacity=clamp(p*1.4); e.style.clipPath=`inset(-20% 0 -20% ${(1-p)*100}%)`; e.style.filter=p<1?`blur(${(1-p)*blur}px)`:'none'; const mk=e.querySelector('.mk i'); if(mk) mk.style.transform=`scaleX(${eo((p-0.55)/0.45)})`; }
function inout(t,a,b,din=0.5,dout=0.3){ if(t<a||t>b+dout) return 0; if(t<a+din) return expo((t-a)/din); if(t>b) return 1-eio((t-b)/dout); return 1; }
function pop(e,t,a,b,base=''){ const p=t<a?0:expo((t-a)/0.45); const o=t>b?1-eio((t-b)/0.3):1; const v=p*o; e.style.opacity=clamp(v*1.3); e.style.transform=`${base} scale(${lerp(.55,1,p)*lerp(.85,1,o)})`; e.style.filter=v<0.98?`blur(${(1-v)*8}px)`:'none'; show(e,v>0.001); }
// hide unused containers of the shared page
['#panels','#glitch','#cdl','#sub'].forEach(s=>{const e=$(s); if(e) e.style.display='none';});
// ---- white world rings ----
const white=$('#white');
[[-380,540,1500,'#f1f2f4'],[-380,540,1050,'#ebecef'],[-380,540,640,'#f4f5f7'],[2300,540,1500,'#f1f2f4'],[2300,540,1050,'#ebecef'],[2300,540,640,'#f4f5f7']].forEach(([x,y,d,c])=>{
  const r=el('div','ring',white); Object.assign(r.style,{left:(x-d/2)+'px',top:(y-d/2)+'px',width:d+'px',height:d+'px',background:c});});
// ---- phone (shared CSS) ----
// the phone sits in its own layer above footage AND white world
const pw=$('#phoneWrap'); $('#stage').insertBefore(pw,$('#cdl'));
const phone=$('#phone');
for(let k=-6;k<=6;k++){const l=el('div','layer',phone); l.style.transform=`translateZ(${k*2.3}px)`;}
const front=el('div','face',phone); front.id='front'; front.style.transform='translateZ(15px)';
const screen=el('div','',front); screen.id='screen'; el('div','',front).id='island';
const spec=el('div','',front); spec.id='spec';
const back=el('div','face',phone); back.id='back';
const cam=el('div','',back); cam.id='cam';
[[14,14],[94,14],[54,94]].forEach(([x,y])=>{const l=el('div','lens',cam); l.style.left=x+'px'; l.style.top=y+'px';});
{const lb=el('img','',back); lb.id='logoBack'; lb.src='assets/icon.png';}
const SCR=window.SCREENS||{}; const scrEls={};
{const d=el('div','scr ph-splash',screen); d.innerHTML='<img class="ico" src="assets/icon.png"><div class="wm">دوترامس</div><div class="sub">پلتفرم خرید و فروش مس</div>'; scrEls.splash={el:d};}
['home','buy'].forEach(n=>{const d=el('div','scr',screen); const im=el('img','',d); scrEls[n]={el:d,img:im,cfg:SCR[n]};});
if(SCR.home) SCR.home.at=[K.gooshi+0.7,K.homeAt]; if(SCR.buy) SCR.buy.at=S.D+0.6;
// ---- gold price card (problem) ----
const gc=el('div','',$('#stage')); gc.id='goldCard';
Object.assign(gc.style,{position:'absolute',left:'1270px',top:'250px',width:'540px',height:'350px',borderRadius:'30px',background:'rgba(20,16,30,.55)',backdropFilter:'blur(18px)',
  boxShadow:'inset 0 0 0 2px rgba(255,255,255,.18),0 30px 60px rgba(0,0,0,.35)',overflow:'hidden',direction:'rtl'});
gc.innerHTML=`<div style="position:absolute;right:34px;top:28px;display:flex;align-items:center;gap:16px">
  <div style="width:62px;height:38px;clip-path:polygon(14% 0,86% 0,100% 100%,0 100%);background:linear-gradient(180deg,#fff3b0,#f4c430 40%,#b8860b 75%,#ffe27a)"></div>
  <div style="font-family:Morabba;font-weight:800;font-size:44px;color:#fff">قیمت طلا</div></div>
 <svg width="540" height="330" style="position:absolute;left:0;top:0"><path id="gline" d="M40 270 L110 255 L170 262 L230 240 L290 248 L330 228 L380 170 L430 110 L500 60" fill="none" stroke="#FFD60A" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
 <circle id="gdot" r="13" fill="#fff"/></svg>
 <div id="gup" style="position:absolute;right:34px;top:262px;font-family:Morabba;font-weight:900;font-size:50px;color:#FFD60A;white-space:nowrap">گرون شد!</div>`;
const gline=gc.querySelector('#gline'); const GL=gline.getTotalLength(); gline.style.strokeDasharray=GL;
// ---- titles / chips ----
const titles=$('#titles'), chips=$('#chips');
function mkTitle(html,x,y,size){const d=el('div','title',titles,html); d.style.fontSize=size+'px'; d.style.left=x+'px'; d.style.top=y+'px'; d.style.transform='translate(-50%,-50%)'; return d;}
const tD=mkTitle('سرمایه‌گذاری <span class="mk"><i></i>امن</span> جدید',1340,500,80);
const tD2=el('div','title',titles,'خرید و فروش آنلاین مس'); Object.assign(tD2.style,{fontFamily:'Doran',fontWeight:500,fontSize:'42px',color:'#6b6f78',left:'1340px',top:'595px',transform:'translate(-50%,-50%)'});
const IC={
 ingot:'<svg viewBox="0 0 24 24" fill="#fff"><path d="M6 8h12l3 9H3z"/></svg>',
 shield:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4" stroke-linecap="round"/></svg>',
 down:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11"/><path d="M7 10.5l5 5 5-5"/><path d="M5 20h14"/></svg>',
 gift:'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.3" stroke-linejoin="round"><rect x="3.5" y="9" width="17" height="11.5" rx="1.5"/><path d="M2.5 9h19M12 9v11.5"/><path d="M12 9c-1.5-3.5-6-4-6-1.5S10 9 12 9zM12 9c1.5-3.5 6-4 6-1.5S14 9 12 9z"/></svg>'};
function mkChip(icon,text,x,y,size){const c=el('div','chip',chips,`<div class="ic">${IC[icon]}</div><span>${text}</span>`); c.style.left=x+'px'; c.style.top=y+'px'; if(size)c.style.fontSize=size+'px'; return c;}
const chB=mkChip('ingot','خرید مس',1010,690,36); $('#stage').insertBefore(chB,$('#cdl'));
const chD=[mkChip('shield','سرمایه‌گذاری امن',860,250),mkChip('down','نصبش کن',120,540),mkChip('gift','جایزه‌ت رو بگیر',860,790)];
// ---- footage titles ----
const ft=$('#ftitles');
const mesQ=el('div','ftitle',$('#stage'),'<span class="y">مس</span>؟'); $('#stage').insertBefore(mesQ,$('#endcard')); Object.assign(mesQ.style,{fontSize:'190px',fontWeight:900,left:'1330px',top:'470px',transform:'translate(-50%,-50%)'});
// ---- end card (reuse previous markup) ----
const ec=$('#endcard');
ec.innerHTML=`<div id="tile"><img src="assets/icon.png" style="width:100%;height:100%"></div>
<div class="ec" id="ecName" style="top:560px;font-family:Morabba;font-weight:800;font-size:58px">دوترامس</div>
<div class="ec" id="ecTag" style="top:640px;font-family:Doran;font-weight:300;font-size:30px;opacity:.75">پلتفرم آنلاین خرید و فروش مس</div>
<div class="ec" id="ecSlo" style="top:705px;font-family:Doran;font-weight:700;font-size:50px">مس، سرمایه‌گذاری <span class="y">امن</span> جدید</div>
<div class="btn" id="b1" style="left:990px;top:800px;width:380px"><svg class="out"><rect x="1" y="1" width="378" height="94" rx="24" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="2"/></svg>
 <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11"/><path d="M7 10.5l5 5 5-5"/><path d="M5 20h14"/></svg><span>دانلود اپلیکیشن</span></div>
<div class="btn" id="b2" style="left:550px;top:800px;width:380px;font-family:Doran;font-weight:700;direction:rtl"><svg class="out"><rect x="1" y="1" width="378" height="94" rx="24" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="2"/></svg>
 <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/></svg><span style="font-size:34px;font-family:Doran;font-weight:700">وب اپلیکیشن</span></div>
<div class="ec" id="ecUrl" style="top:935px;font-family:Doran;font-weight:500;font-size:26px;letter-spacing:10px;direction:ltr;opacity:.85">www.dotrames.com</div>`;
const tile=$('#tile');
['b1','b2'].forEach(id=>{const r=$('#'+id+' rect'); const L=2*(378+94); r.style.strokeDasharray=L; r.dataset.L=L;});
// hide footage RGB/zoom helper layers (whips are done in post)
['#z1','#z2','#rgb'].forEach(s=>{const e=$(s); if(e) e.style.display='none';});

// ---------- render ----------
const NFR=T.segs.reduce((a,s)=>a+Math.round(s.dur*FPS),0);
window.render=function(t){
  imgs.length=0;
  const fi=Math.min(NFR-1,Math.floor(t*FPS+1e-6)); const fsrc=`${FRAMES}/${fpad(fi)}.jpg`;
  const W=WHITE(t);
  // footage
  const foot=$('#foot'); show(foot,!W);
  if(!W){
    setSrc($('#f0'),fsrc);
    let sc=1, ox=51, oy=41;
    if(t<S.B){ sc=lerp(1.0,1.16,eio(t/S.B)); }
    else if(t<S.C){ sc=lerp(1.28,1.34,prog(t,S.B,S.C-S.B)); ox=46; oy=45; }
    else if(t<S.D){ sc=lerp(2.0,2.06,prog(t,S.C,S.D-S.C)); ox=51; oy=40; }
    else { sc=lerp(1.12,1.2,prog(t,S.END,3.5)); }
    foot.style.transformOrigin=`${ox}% ${oy}%`; foot.style.transform=`scale(${sc})`;
    let blur=0, bright=1; if(t>=S.END){ const p=eio(prog(t,S.END+0.25,0.6)); blur=p*22; bright=lerp(1,.5,p); }
    $('#fbase').style.filter=(blur>0.2||bright<1)?`blur(${blur}px) brightness(${bright})`:'none';
  }
  reveal(mesQ, inout(t,K.mesQ-0.06,S.D-0.12,0.3,0.12),14); show(mesQ,t>=S.C&&t<S.D);
  // gold card
  const gIn=t>=K.tala-0.15&&t<S.B+0.1; show(gc,gIn);
  if(gIn){ const p=expo(prog(t,K.tala-0.15,0.6)); const o=t>S.B-0.35?1-eio(prog(t,S.B-0.35,0.35)):1;
    gc.style.transform=`translateX(${(1-p)*140+(1-o)*120}px) translateY(${Math.sin(t*1.3)*5}px)`; gc.style.opacity=p*o; gc.style.filter=p*o<.98?`blur(${(1-p*o)*10}px)`:'none';
    const lp1=eo(prog(t,K.tala+0.1,0.9))*0.55, lp2=0.45*expo(prog(t,K.geroon-0.05,0.45)); const lp=lp1+lp2; gline.style.strokeDashoffset=GL*(1-lp);
    const pt=gline.getPointAtLength(GL*Math.max(0.001,lp)); const d=gc.querySelector('#gdot'); d.setAttribute('cx',pt.x); d.setAttribute('cy',pt.y);
    const up=gc.querySelector('#gup'); const pu=expo(prog(t,K.geroon,0.4)); up.style.opacity=pu; up.style.transform=`scale(${lerp(1.4,1,pu)})`; up.style.filter=pu<.98?`blur(${(1-pu)*8}px)`:'none'; }
  // white world
  const wg=$('#wg'); show(wg,W);
  if(W){ white.querySelectorAll('.ring').forEach((r,i)=>{r.style.transform=`translate(${Math.sin(t*0.25+i)*20}px,${Math.cos(t*0.2+i)*14}px) scale(${1+0.03*Math.sin(t*0.4+i)})`;});
    reveal(tD,inout(t,K.sarmaye-0.05,S.END-0.3,0.6,0.25)); reveal(tD2,inout(t,K.sarmaye+0.35,S.END-0.3,0.6,0.25),6);
    [K.amn,K.nasb,K.jayeze].forEach((a,i)=>pop(chD[i],t,a-0.08,S.END-0.25,`translateY(${Math.sin(t*1.4+i*2)*6}px)`));
  }
  // B chip over footage
  if(t>=S.B&&t<S.C) pop(chB,t,K.mes-0.1,S.C-0.25,`translateY(${Math.sin(t*1.4)*6}px)`); else show(chB,false);
  renderPhone(t);
  // end card
  const E0=S.END; show(ec,t>=E0);
  if(t>=E0){ const p1=expo(prog(t,E0+0.5,0.6)); tile.style.left=(960-95)+'px'; tile.style.top=(300+(1-p1)*40)+'px'; tile.style.opacity=clamp(p1*1.5); tile.style.transform=`scale(${lerp(.4,1,p1)})`; tile.style.filter=p1<.98?`blur(${(1-p1)*10}px)`:'none';
    reveal($('#ecName'),expo(prog(t,E0+0.7,0.5))); reveal($('#ecTag'),expo(prog(t,E0+0.85,0.5))); reveal($('#ecSlo'),expo(prog(t,E0+1.05,0.55)),12);
    ['b1','b2'].forEach((id,i)=>{const b=$('#'+id); const a=E0+1.4+i*0.15; const pd=eo(prog(t,a,0.55)); const pf=expo(prog(t,a+0.35,0.4));
      const r=b.querySelector('rect'); r.style.strokeDashoffset=r.dataset.L*(1-pd); b.style.background=`rgba(255,255,255,${0.12*pf})`; b.style.opacity=t<a?0:1;
      [...b.children].slice(1).forEach(c=>{c.style.opacity=pf; c.style.filter=pf<.98?`blur(${(1-pf)*6}px)`:'none';});});
    $('#ecUrl').style.opacity=0.85*expo(prog(t,E0+1.95,0.5)); }
  return Promise.all(imgs.map(im=>im.complete&&im.naturalWidth?Promise.resolve():im.decode().catch(()=>{})));
};
function renderPhone(t){
  const inB=t>=K.gooshi-0.05&&t<S.C, inD=t>=S.D&&t<S.END;
  show($('#phoneWrap'),inB||inD); if(!(inB||inD)) return;
  let x=960,y=540,ry=0,rx=0,rz=0,sc=1,fr=0,glow=0;
  const fl=Math.sin(t*1.3)*7, flr=Math.sin(t*0.9)*1.2;
  let cur='splash', nxt=null, sp=0;
  if(inB){ // phone flies out of the friend's hand to the right of her
    const a=K.gooshi-0.05;
    x=trk(t,[[a,700],[a+0.65,1480,eo]]); y=trk(t,[[a,500],[a+0.65,540,eo]]); sc=trk(t,[[a,.22],[a+0.65,.82,eo],[S.C-0.2,.82],[S.C,.5,eio]]);
    ry=trk(t,[[a,-70],[a+0.7,-14,eo]]); rz=trk(t,[[a,-28],[a+0.6,0,eo]]); fr=1-prog(t,a+0.1,0.55);
    if(t>S.C-0.2){ x=lerp(1480,2350,eio(prog(t,S.C-0.2,0.2))); fr=prog(t,S.C-0.2,0.2); }
    const sw=eio(prog(t,a+0.75,0.45)); if(sw>0&&sw<1){nxt='home'; sp=sw;} else if(sw>=1) cur='home';
  } else { // white world: rise from bottom, slide left, glow on the prize
    const a=S.D, b=K.sarmaye-0.15;
    y=trk(t,[[a,1560],[a+0.7,540,eo]]); ry=trk(t,[[a,-78],[a+0.75,0,eo],[b,0],[b+0.7,16,eo]]); rx=trk(t,[[a,24],[a+0.7,0,eo]]);
    sc=trk(t,[[a,.82],[a+0.7,1,eo]]); x=trk(t,[[b,960],[b+0.7,600,eo]]); fr=1-prog(t,a+0.05,0.6);
    if(t<a+0.6) cur='splash'; else { const sw=eio(prog(t,a+0.6,0.4)); if(sw<1){cur='splash';nxt='buy';sp=sw;} else cur='buy'; }
    if(t>=K.homeAt){ const sw=eio(prog(t,K.homeAt,0.4)); if(sw<1){cur='buy';nxt='home';sp=sw;} else {cur='home';nxt=null;} }
    glow=Math.max(0,Math.sin(Math.PI*prog(t,K.jayeze,0.9)))+0.25*prog(t,K.jayeze+0.8,0.4);
  }
  phone.style.transform=`translate3d(${x}px,${y+fl}px,0) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz+flr}deg) scale(${sc})`;
  const sh=[`drop-shadow(0 40px 50px rgba(20,16,30,${inB?.45:.22}))`];
  if(fr>0.02) sh.unshift(`drop-shadow(${-18*fr}px 0 0 rgba(255,96,0,${0.85*fr}))`,`drop-shadow(${18*fr}px 0 0 rgba(0,170,255,${0.85*fr}))`);
  if(glow>0.01) sh.unshift(`drop-shadow(0 0 ${30*glow}px rgba(214,104,58,${0.9*glow}))`,`drop-shadow(0 0 ${8*glow}px rgba(255,190,150,${glow}))`);
  $('#phoneWrap').style.filter=sh.join(' ');
  spec.style.background=`linear-gradient(${110+ry*0.6}deg, rgba(255,255,255,0) 30%, rgba(255,255,255,${0.10+0.08*Math.abs(Math.sin(ry*Math.PI/90))}) 48%, rgba(255,255,255,0) 62%)`;
  for(const n in scrEls){ const o=scrEls[n]; const vis=n===cur||n===nxt; o.el.style.display=vis?'':'none';
    if(vis){ o.el.style.transform= n===nxt?`translateX(${-(1-sp)*100}%)`:(nxt?`translateX(${sp*100}%)`:'none');
      if(o.cfg){ const c=o.cfg; const ats=[].concat(c.at); const at0=ats.filter(a=>a<=t+1e-6).pop(); const lt=Math.max(0,t-(at0!=null?at0:ats[0])); const k=Math.min(c.frames-1,Math.floor(lt*c.fps)); setSrc(o.img,`${c.dir}/${fpad(k+1)}.jpg`);} } }
}
})();
