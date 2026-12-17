// ===== Dehnaad video 2 — reference-23 style =====
// ref-23 vocabulary: glowing Light/Heavy kashida headlines that sit BEHIND the head (kashida passes behind it),
// white pills with an orange badge, a white pill with a grey second line, an orange flat semicircle with a white
// line icon and curved rotating text, an orange tag that grows from a thin bar, thin outline circles,
// vertical words on frosted glass, a B-roll collage behind the speaker, hard cuts.
const CREAMG=s=>y=>{const g=X.createLinearGradient(0,y-s*0.85,0,y+s*0.1);g.addColorStop(0,'#FFF6EE');g.addColorStop(1,'#FFD3B2');return g;};
const ORG=(y,s)=>grad(y,s,'#FFC9A2','#FD8C48');
const GLOW=['rgba(255,168,104,0.85)',34,0,0];
const DARKT='#24170E';
const fadeWin=(t,a,b,din=0.12,dout=0.16)=>Math.min(eOut(lin(t,a,a+din)),1-eIn(lin(t,b-dout,b)));

// words that appear one by one (RTL), right-aligned at xR
function wordsLine(t,list,xR,y,font,size,fill,alpha,o={}){
  const sp=tw(' ',font,size)*1.25; let x=xR;
  for(const [w,at] of list){
    const ww=tw(w,font,size), a=appear(t,at-0.02,0.16,10);
    if(a.alpha>0) txt(w,x,y+a.dy,{font,size,fill,alpha:a.alpha*alpha,blur:a.blur,shadow:o.shadow});
    x-=ww+sp;
  }
}
// kashida headline: a (right group) + tatweel*n + b (left group). Revealed from the kashida outward (ref «طريقـــة»)
function kashWord(t,t0,a,b,n,xR,y,size,font,fill,alpha,o={}){
  if(alpha<=0||t<t0) return;
  const s=a+TW.repeat(n)+b, wA=tw(a,font,size), wFull=tw(s,font,size), wB=tw(b,font,size);
  const kc=xR-wA-(wFull-wA-wB)/2;               // centre of the kashida
  const p=eOut(lin(t,t0,t0+(o.dur||0.55)));
  const half=Math.max(4,p*(Math.max(xR-kc,kc-(xR-wFull))+30));
  X.save(); X.beginPath(); X.rect(kc-half,y-size*1.4,half*2,size*2); X.clip();
  const al=alpha*Math.min(1,0.25+p*1.2), bl=(1-p)*6;
  txt(s,xR,y,{font,size,fill,alpha:al,blur:bl,shadow:o.glow===false?null:GLOW});
  if(o.glow!==false) txt(s,xR,y,{font,size,fill,alpha:al*0.55,blur:bl,shadow:['rgba(255,200,150,0.6)',12,0,0]});
  X.restore();
  return {wFull,kc};
}

// ---------- icons (white line icons, centred at 0,0, unit ~ size) ----------
function icon(kind,s,col='#fff',lw){
  X.save(); X.strokeStyle=col; X.fillStyle=col; X.lineWidth=lw||Math.max(2,s*0.09); X.lineCap='round'; X.lineJoin='round';
  const L=(...p)=>{X.beginPath();X.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)X.lineTo(p[i],p[i+1]);X.stroke();};
  if(kind==='plus'){L(-s*0.32,0,s*0.32,0);L(0,-s*0.32,0,s*0.32);}
  if(kind==='exit'){L(s*0.05,-s*0.38,-s*0.3,-s*0.38,-s*0.3,s*0.38,s*0.05,s*0.38);L(-s*0.08,0,s*0.38,0);L(s*0.22,-s*0.16,s*0.38,0,s*0.22,s*0.16);}
  if(kind==='person'){X.beginPath();X.arc(0,-s*0.17,s*0.16,0,7);X.stroke();X.beginPath();X.arc(0,s*0.38,s*0.3,Math.PI*1.08,Math.PI*1.92);X.stroke();}
  if(kind==='eye'){X.beginPath();X.moveTo(-s*0.45,0);X.quadraticCurveTo(0,-s*0.42,s*0.45,0);X.quadraticCurveTo(0,s*0.42,-s*0.45,0);X.stroke();X.beginPath();X.arc(0,0,s*0.13,0,7);X.fill();}
  if(kind==='comment'){rrect(-s*0.42,-s*0.34,s*0.84,s*0.56,s*0.14);X.stroke();L(-s*0.18,s*0.22,-s*0.26,s*0.42,s*0.02,s*0.22);L(-s*0.22,-s*0.07,s*0.22,-s*0.07);}
  if(kind==='ledger'){ // open ledger with a small bar chart (accounting)
    X.beginPath();X.moveTo(0,-s*0.28);X.quadraticCurveTo(-s*0.25,-s*0.4,-s*0.5,-s*0.34);X.lineTo(-s*0.5,s*0.36);X.quadraticCurveTo(-s*0.25,s*0.3,0,s*0.42);
    X.quadraticCurveTo(s*0.25,s*0.3,s*0.5,s*0.36);X.lineTo(s*0.5,-s*0.34);X.quadraticCurveTo(s*0.25,-s*0.4,0,-s*0.28);X.closePath();X.stroke();
    L(0,-s*0.28,0,s*0.42);
    L(-s*0.38,-s*0.14,-s*0.12,-s*0.18);L(-s*0.38,s*0.02,-s*0.12,-s*0.02);L(-s*0.38,s*0.18,-s*0.12,s*0.14);
    L(s*0.14,s*0.2,s*0.14,s*0.04);L(s*0.25,s*0.2,s*0.25,-s*0.06);L(s*0.36,s*0.2,s*0.36,-s*0.16);
  }
  X.restore();
}

// ---------- white pill (ref «الطب» / «هذا هو المحتوى») ----------
function pill(t,t0,t1,cx,cy,main,o={}){
  if(t<t0||t>t1) return;
  const size=o.size||64, font=o.font||'MorH', subS=34;
  const wm=tw(main,font,size), ws=o.sub?tw(o.sub,'PeyB',subS):0;
  const h=o.sub?150:112, Wf=Math.max(wm,ws)+(o.sub?96:84);
  const g=eOut(lin(t,t0,t0+0.38)), dot=lin(t,t0,t0+0.12);
  const out=1-eIn(lin(t,t1-0.18,t1));
  const w=h+(Wf-h)*g, sc=(0.35+0.65*eOut(dot))*(1-0.12*(1-out));
  X.save(); X.translate(cx,cy); X.scale(sc,sc); X.globalAlpha=out;
  X.filter=`blur(${(1-eOut(dot))*10}px)`;
  X.shadowColor='rgba(10,5,0,0.45)'; X.shadowBlur=30; X.shadowOffsetY=10;
  const gr=X.createLinearGradient(0,-h/2,0,h/2); gr.addColorStop(0,'#FFFFFF'); gr.addColorStop(1,'#EDE7E2');
  X.fillStyle=gr; rrect(-w/2,-h/2,w,h,h/2); X.fill(); X.shadowColor='transparent';
  X.lineWidth=2.5; X.strokeStyle='rgba(190,175,165,0.55)'; rrect(-w/2+1,-h/2+1,w-2,h-2,h/2); X.stroke();
  X.filter='none';
  const ta=eOut(lin(t,t0+0.2,t0+0.45));
  if(ta>0){
    X.save(); X.beginPath(); X.rect(-w/2,-h/2,w,h); X.clip();
    const my=o.sub?-4:size*0.36;
    txt(main,wm/2,my+(1-ta)*10,{font,size,fill:DARKT,alpha:ta,blur:(1-ta)*5});
    if(o.sub){const sa=eOut(lin(t,(o.subAt||t0+0.35),(o.subAt||t0+0.35)+0.25)); txt(o.sub,ws/2,50,{font:'PeyB',size:subS,fill:'#8A7F78',alpha:sa,blur:(1-sa)*4});}
    X.restore();
  }
  if(o.badge){ // orange badge sitting on the top edge (ref: orange circle + white plus)
    const bp=eOut(lin(t,t0+0.28,t0+0.5)), bx=o.badgeX||0;
    if(bp>0){X.save(); X.translate(bx,-h/2-6); X.scale(bp,bp);
      X.shadowColor='rgba(0,0,0,0.35)';X.shadowBlur=10;X.shadowOffsetY=3;
      X.fillStyle='#FFFFFF'; X.beginPath(); X.arc(0,0,36,0,7); X.fill(); X.shadowColor='transparent';
      X.fillStyle='#FD8C48'; X.beginPath(); X.arc(0,0,30,0,7); X.fill(); icon(o.badge,40,'#fff',5.5); X.restore();}
  }
  X.restore();
}

// ---------- orange tag (ref «epopee.ae»): thin bar -> box, tail below, white icon + text ----------
function tagBox(t,t0,t1,cx,cy,text,ic,o={}){
  if(t<t0||t>t1) return;
  const size=o.size||52, font=o.font||'PeyB', wt=tw(text,font,size), Wf=wt+(ic?size*1.15:0)+70, Hf=o.h||96;
  const pw=eOut(lin(t,t0,t0+0.26)), ph=eOut(lin(t,t0+0.18,t0+0.44)), out=1-eIn(lin(t,t1-0.2,t1));
  const w=Wf*pw, h=8+(Hf-8)*ph*(0.15+0.85*out);
  X.save(); X.translate(cx,cy); X.globalAlpha=Math.min(1,pw*3);
  X.shadowColor='rgba(25,10,0,0.45)';X.shadowBlur=22;X.shadowOffsetY=8;
  const g=X.createLinearGradient(0,-h/2,0,h/2); g.addColorStop(0,'#FF9F63'); g.addColorStop(1,'#F5813D');
  X.fillStyle=g; rrect(-w/2,-h/2,w,h,Math.min(12,h/2)); X.fill();
  if(ph>0.6){X.beginPath();X.moveTo(-14,h/2-1);X.lineTo(0,h/2+16*ph*out);X.lineTo(14,h/2-1);X.closePath();X.fill();}
  X.shadowColor='transparent';
  const ta=eOut(lin(t,t0+0.34,t0+0.56))*out;
  if(ta>0){X.save(); X.beginPath(); X.rect(-w/2,-h/2,w,h); X.clip();
    const x0=Wf/2-35; txt(text,x0,size*0.36,{font,size,fill:'#fff',alpha:ta,blur:(1-ta)*4});
    if(ic){X.globalAlpha=ta; X.translate(-Wf/2+35+size*0.42,0); icon(ic,size*0.9,'#fff',4.5);} X.restore();}
  X.restore();
}

// ---------- thin outline circle drawing on ----------
function ring(t,t0,t1,cx,cy,r,o={}){
  if(t<t0||t>t1) return;
  const p=eOut(lin(t,t0,t0+0.7)), a=1-eIn(lin(t,t1-0.25,t1)), st=(o.start||0)+(t-t0)*(o.spin||0.12);
  X.save(); X.globalAlpha=a*(o.alpha||0.55); X.strokeStyle='#FFE6D2'; X.lineWidth=o.lw||2.5;
  X.shadowColor='rgba(255,180,120,0.6)'; X.shadowBlur=8;
  X.beginPath(); X.arc(cx,cy,r,st,st+Math.PI*2*p); X.stroke(); X.restore();
}

// ---------- vertical word on frosted glass (ref «معلومات») ----------
function vGlass(t,t0,t1,x,y,w,h,word,size){
  if(t<t0||t>t1) return;
  const p=eOut(lin(t,t0,t0+0.4)), out=1-eIn(lin(t,t1-0.15,t1)), dy=(1-p)*h*0.7;
  if(isM()){X.save(); X.globalAlpha=out*Math.min(1,p*1.5); X.fillStyle='#fff'; rrect(x,y+dy,w,h,w/2); X.fill(); X.restore(); return;}
  if(isF()){
    X.save(); X.globalAlpha=out*Math.min(1,p*1.5); X.lineWidth=2; X.strokeStyle='rgba(255,255,255,0.75)'; rrect(x+1,y+dy+1,w-2,h-2,w/2); X.stroke();
    X.beginPath(); X.rect(x,y,w,h); X.clip();
    const a=eOut(lin(t,t0+0.25,t0+0.5));
    txt(word,0,0,{font:'PeyK',size,fill:'#fff',align:'center',alpha:a,blur:(1-a)*6,rot:-Math.PI/2,dx:x+w/2+size*0.36,dy:y+dy+h*0.42,shadow:['rgba(60,25,5,0.45)',10,0,0]});
    X.restore();
  }
}

// ===================== SCENES =====================
// S1 hook 0.25-4.98 (shot A, walking toward camera)
const PAN=[0,1,2,3,4,5,6,2,0];
function hook(t){
  if(t<0.2||t>5.0) return;
  const out=1-eIn(lin(t,4.82,4.98));
  if(isB()&&t>2.4){
    // B-roll collage wall behind the speaker (ref 1.3-4.8)
    for(let i=0;i<9;i++){
      const c=i%3, r=Math.floor(i/3), at=2.42+[0,2,4,1,3,5,2,4,6][i]*0.07, p=eOut(lin(t,at,at+0.35));
      if(p<=0) continue;
      const im=document.getElementById('p'+PAN[i]), x=c*364-4, y=r*644-4;
      X.save(); X.globalAlpha=p*out*0.92; X.filter=`blur(${(1-p)*10}px)`;
      X.translate(x+180,y+320); X.scale(1.06-0.06*p,1.06-0.06*p); X.drawImage(im,-180,-320,360,640);
      X.globalCompositeOperation='multiply'; X.fillStyle=i===4?'#A58ED0':(i%2?'#E9B184':'#D9A07A'); X.fillRect(-180,-320,360,640);
      X.globalCompositeOperation='source-over'; X.fillStyle='rgba(22,12,6,0.30)'; X.fillRect(-180,-320,360,640);
      X.restore();
    }
  }
  if(isF()){
    // ring arcs building around the hero (ref «20» intro)
    const cx=540, cy=985;
    const rp=eOut(lin(t,0.28,0.85)), ra=Math.min(eOut(lin(t,0.28,0.45)),1-eIn(lin(t,1.0,1.35)));
    if(ra>0){X.save(); X.globalAlpha=ra*out; X.lineCap='butt';
      [[250,60,'rgba(253,140,72,0.36)',-2.6,2.3],[185,30,'rgba(255,170,110,0.42)',-0.4,1.8],[128,5,'rgba(255,225,200,0.75)',1.1,4.5]].forEach(([r,lw,c,s0,sw],k)=>{
        X.strokeStyle=c; X.lineWidth=lw; X.beginPath(); const s=s0+(1-rp)*(k%2?-1:1)*0.9; X.arc(cx,cy,r*(0.7+0.3*rp),s,s+sw*rp); X.stroke();});
      X.restore();}
    // small label «دیگه نه» above the hero (ref «بعد / سنة»)
    wordsLine(t,[['دیگه',0.30],['نه',0.56]],952,840,'PeyB',62,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
    // hero «نگـــران» on the chest (he walks and sways, so it cannot sit behind the head)
    kashWord(t,0.74,'نگ','ران',7,952,1030,190,'MorH',s=>ORG(1030,190),out);
    // white pill with orange badge (ref «الطب»)
    pill(t,1.24,4.98,540,1215,'رفتنِ حسابدارت',{badge:'exit'});
    // vertical word top-left with a thin circle (ref «مدرسة»)
    if(t>3.62){const a=appear(t,3.66,0.25,0); txt('کی؟',0,0,{font:'PeyK',size:118,fill:'#fff',align:'center',rot:-Math.PI/2,dx:112,dy:700,alpha:a.alpha*out,blur:a.blur,shadow:['rgba(40,15,0,0.5)',14,0,0]});}
    ring(t,3.62,4.98,120,700,150,{start:0.6,spin:0.3,alpha:0.6});
  }
  // vertical word on frosted glass at the right (ref «معلومات»)
  vGlass(t,4.30,4.98,902,1190,160,700,'ادامه',104);
}

// S2 brand 5.27-6.45 (flag shot): small «شرکت», Light glow «دهـــناد» behind the head, small «اینجاست»
function brand(t){
  if(t<5.25||t>6.5) return;
  const out=1-eIn(lin(t,6.3,6.46));
  if(!isB()) return;
  wordsLine(t,[['شرکت',5.27]],820,200,'PeyB',58,'#fff',out,{shadow:['rgba(0,0,0,0.3)',10,0,2]});
  kashWord(t,5.42,'ده','ناد',14,820,400,190,'MorL',CREAMG(210),out,{dur:0.6});
  wordsLine(t,[['اینجاست',5.86]],820,490,'PeyK',62,'#fff',out,{shadow:['rgba(0,0,0,0.3)',10,0,2]});
}

// S3 relief 6.45-7.95: heavy orange «راحـــت» with kashida underline, small «تا خیالت» above, «باشه» below (ref «مواقف»)
function relief(t){
  if(!isF()||t<6.4||t>8.0) return;
  const out=1-eIn(lin(t,7.82,7.98)), xR=820, y=930, sz=176;
  wordsLine(t,[['تا',6.42],['خیالت',6.56]],xR,760,'PeyB',58,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
  const r=kashWord(t,6.98,'راح','ت',7,xR,y,sz,'MorH',s=>ORG(y,sz),out,{dur:0.45});
  if(r){ // kashida underline stroke drawing on
    const p=eOut(lin(t,7.1,7.5)); X.save(); X.globalAlpha=out*0.9; X.strokeStyle='#FD8C48'; X.lineWidth=7; X.lineCap='round';
    X.shadowColor='rgba(253,140,72,0.8)';X.shadowBlur=14;
    X.beginPath(); X.moveTo(xR-40,y+36); X.lineTo(xR-40-(r.wFull-80)*p,y+36); X.stroke(); X.restore(); }
  wordsLine(t,[['باشه',7.55]],xR-200,1030,'PeyB',58,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
}

// S4 team 8.95-11.65: orange semicircle from bottom-left, white ledger icon, curved rotating text (ref book semicircle)
const arcCv=document.createElement('canvas'); let arcReady=false;
function makeArcText(){
  const s='تیمِ متخصصِ حسابداری  •  تیمِ متخصصِ حسابداری  •  ', size=64;
  const c=arcCv.getContext('2d'); c.font=`${size}px PeyK`; const w=Math.ceil(c.measureText(s).width)+20;
  arcCv.width=w; arcCv.height=100; c.font=`${size}px PeyK`; c.direction='rtl'; c.textAlign='right'; c.fillStyle='#fff';
  c.shadowColor='rgba(60,20,0,0.45)'; c.shadowBlur=8; c.fillText(s,w-10,72); arcReady=true;
}
function team(t){
  if(!isF()||t<8.9||t>11.7) return;
  if(!arcReady) makeArcText();
  const rise=eOut(lin(t,8.92,9.42)), sink=eIn(lin(t,11.32,11.66));
  const cx=250, cy=1960+ (1-rise)*700 + sink*760, R=600;
  X.save();
  const g=X.createLinearGradient(0,cy-R,0,cy); g.addColorStop(0,'#FF9A5C'); g.addColorStop(1,'#F07A36');
  X.shadowColor='rgba(30,10,0,0.45)'; X.shadowBlur=40; X.fillStyle=g; X.beginPath(); X.arc(cx,cy,R,0,Math.PI*2); X.fill(); X.shadowColor='transparent';
  X.translate(cx+40,cy-R*0.62); icon('ledger',190,'#fff',8); X.restore();
  // curved text along radius R+60, rotating slowly clockwise; reveals along the arc
  const RT=R+52, w=arcCv.width, rot=0.95+(t-8.9)*0.12, rev=eOut(lin(t,9.15,9.9));
  const ta=Math.min(1,rise)*(1-sink);
  X.save(); X.globalAlpha=ta;
  for(let x=0;x<w;x+=3){
    if(x<w*(1-rev)) continue;           // RTL: reveal from the right end of the string
    const ph=rot+(x-w)/RT;              // right end of the string sits at angle rot
    if(ph<-0.45||ph>1.5) continue;
    X.save(); X.translate(cx+RT*Math.sin(ph), cy-RT*Math.cos(ph)); X.rotate(ph);
    X.drawImage(arcCv,x,0,3,100,0,-72,3.4,100); X.restore();
  }
  X.restore();
}

// S5 deploy 11.3-13.3 (shot C): white pill with grey second line + thin circles (ref «هذا هو المحتوى»)
function deploy(t){
  if(!isF()) return;
  pill(t,11.34,13.25,525,860,'اعزام به مجموعه‌ها',{size:60,sub:'تیم حسابداری رو به شرکتت می‌فرستیم',subAt:12.05});
  ring(t,11.3,13.3,1010,170,250,{start:1.7,spin:0.18});
  ring(t,11.45,13.3,60,1560,300,{start:-1.2,spin:-0.15});
}
// S6 supervise 13.4-16.1: orange tag with eye icon (ref «epopee.ae» tag)
function supervise(t){
  if(!isF()) return;
  tagBox(t,13.42,16.05,535,840,'نظارتِ مستقیم روی عملکرد','eye',{size:50});
}

// S7 supervisor 16.7-20.1 (shot D): Light glow «سرپـــرست», «یک» above, «حسابداری» below, «از طرفِ دهناد» (ref «طريقة»)
function supervisor(t){
  if(!isF()||t<16.7||t>20.2) return;
  const out=1-eIn(lin(t,19.98,20.16)), xR=930, y=1110;
  wordsLine(t,[['یک',16.75]],xR,940,'PeyB',60,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
  kashWord(t,16.98,'سرپ','رست',8,xR,y,196,'MorL',CREAMG(196),out,{dur:0.6});
  wordsLine(t,[['حسابداری',17.74]],xR,1210,'PeyK',66,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
  const a=appear(t,18.6,0.2,10);
  if(a.alpha>0){ const sz=58, w1=tw('از طرفِ ','PeyB',sz), x=xR-tw('حسابداری','PeyK',66)-40;
    txt('از طرفِ',x,1210+a.dy,{font:'PeyB',size:sz,fill:'#fff',alpha:a.alpha*out,blur:a.blur,shadow:['rgba(0,0,0,0.35)',10,0,2]});
    const b=appear(t,19.18,0.2,10);
    txt('دهناد',x-w1,1210+b.dy,{font:'PeyK',size:sz+6,fill:'#FFB07A',alpha:b.alpha*out,blur:b.blur,shadow:['rgba(253,140,72,0.7)',16,0,0]}); }
  ring(t,16.9,20.15,980,1500,210,{start:2.4,spin:0.2,alpha:0.45});
}
// S8 no extra cost 20.25-22.65: «بدونِ پرداختِ» above, peach glow «هزینـــه», «اضافی» below (ref «بيعيش / لاسم / اونلاين»)
function noCost(t){
  if(!isF()||t<20.2||t>22.7) return;
  const out=1-eIn(lin(t,22.5,22.68)), xR=900, y=1120, sz=200;
  wordsLine(t,[['بدونِ',20.29],['پرداختِ',20.73]],xR,935,'PeyB',60,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
  kashWord(t,21.28,'هزین','ه',9,xR,y,sz,'MorH',s=>ORG(y,sz),out,{dur:0.5});
  wordsLine(t,[['اضافی',21.78]],xR-260,1225,'PeyK',66,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
}
// S9 process 22.7-24.8: pill with grey second line
function process(t){
  if(!isF()) return;
  pill(t,22.72,24.8,540,1040,'نظارت بر روند حسابداری',{size:58,sub:'روند حسابداری مجموعه رو نظارت می‌کنیم',subAt:23.3});
  ring(t,22.7,24.8,1000,1580,260,{start:3.4,spin:0.16,alpha:0.5});
}
// S10 both 25.9-29.15 (shot E, face on the right): two pills with orange badges
function both(t){
  if(!isF()) return;
  pill(t,25.98,29.15,330,900,'هم حسابدار',{size:62,badge:'person'});
  pill(t,27.22,29.15,470,1110,'هم سرپرست حسابداری',{size:62,badge:'plus'});
  ring(t,25.9,29.15,70,640,170,{start:0.2,spin:0.25,alpha:0.5});
}
// S11 CTA 29.15-33.05: Light glow line, «کلمه», orange tag «دهناد» with comment icon, «رو کامنت کن»
function cta(t){
  if(!isF()||t<29.1||t>33.08) return;
  const out=1-eIn(lin(t,32.9,33.05));
  const L=[['برای',29.17],['دریافتِ',29.50],['اطلاعاتِ',29.94],['بیشتر',30.44]];
  const sz=78, wAll=tw(L.map(x=>x[0]).join(' '),'MorL',sz);
  wordsLine(t,L,540+wAll/2,930,'MorL',sz,CREAMG(sz),out,{shadow:GLOW});
  wordsLine(t,[['کلمه',31.06]],540+tw('کلمه','PeyB',58)/2,1030,'PeyB',58,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
  X.save(); X.globalAlpha=out; tagBox(t,31.42,33.2,540,1135,'دهناد','comment',{size:72,font:'MorH',h:118}); X.restore();
  wordsLine(t,[['رو',31.92],['کامنت',32.02],['کن',32.36]],540+tw('رو کامنت کن','PeyK',64)/2,1290,'PeyK',64,'#fff',out,{shadow:['rgba(0,0,0,0.35)',10,0,2]});
}

function render(t,pass){
  PASS=pass||'front';
  X.clearRect(0,0,1080,1920);
  hook(t); brand(t); relief(t); team(t); deploy(t); supervise(t); supervisor(t); noCost(t); process(t); both(t); cta(t);
}
window.render=render;
window.setSubs=s=>{};
</script></body></html>
