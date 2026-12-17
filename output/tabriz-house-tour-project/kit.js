// ===== Dehnaad video 2 — reference-23 style =====
// ref-23 vocabulary: glowing Light/Heavy kashida headlines that sit BEHIND the head (kashida passes behind it),
// white pills with an orange badge, a white pill with a grey second line, an orange flat semicircle with a white
// line icon and curved rotating text, an orange tag that grows from a thin bar, thin outline circles,
// vertical words on frosted glass, a B-roll collage behind the speaker, hard cuts.
const CREAMG=s=>y=>{const g=X.createLinearGradient(0,y-s*0.85,0,y+s*0.1);g.addColorStop(0,'#FFF6EE');g.addColorStop(1,'#FFD3B2');return g;};
const ORG=(y,s)=>grad(y,s,'#FFC9A2','#FD8C48');
const GLOW=['rgba(255,168,104,0.85)',34,0,0];
const SHD=['rgba(18,9,4,0.62)',20,0,3];          // soft dark halo: keeps white text readable on the bright office walls
const SHDB=['rgba(20,10,4,0.55)',30,0,4];
const DARKT='#24170E';
const fadeWin=(t,a,b,din=0.12,dout=0.16)=>Math.min(eOut(lin(t,a,a+din)),1-eIn(lin(t,b-dout,b)));

// words that appear one by one (RTL), right-aligned at xR
function wordsLine(t,list,xR,y,font,size,fill,alpha,o={}){
  const sp=tw(' ',font,size)*1.25+size*0.14; let x=xR;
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
  txt(s,xR,y,{font,size,fill,alpha:al*0.9,blur:bl,shadow:SHDB});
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
  if(kind==='pin'){X.beginPath();X.moveTo(0,s*0.45);X.bezierCurveTo(-s*0.42,-s*0.02,-s*0.34,-s*0.45,0,-s*0.45);X.bezierCurveTo(s*0.34,-s*0.45,s*0.42,-s*0.02,0,s*0.45);X.stroke();X.beginPath();X.arc(0,-s*0.14,s*0.12,0,7);X.stroke();}
  if(kind==='house'){L(-s*0.42,-s*0.02,0,-s*0.4,s*0.42,-s*0.02);L(-s*0.3,-s*0.12,-s*0.3,s*0.4,s*0.3,s*0.4,s*0.3,-s*0.12);L(-s*0.08,s*0.4,-s*0.08,s*0.12,s*0.08,s*0.12,s*0.08,s*0.4);}
  if(kind==='door'){L(-s*0.26,s*0.42,-s*0.26,-s*0.42,s*0.26,-s*0.42,s*0.26,s*0.42);L(-s*0.4,s*0.42,s*0.4,s*0.42);X.beginPath();X.arc(s*0.12,s*0.04,s*0.05,0,7);X.fill();}
  if(kind==='doc'){L(-s*0.28,-s*0.42,s*0.12,-s*0.42,s*0.3,-s*0.24,s*0.3,s*0.42,-s*0.28,s*0.42,-s*0.28,-s*0.42);L(s*0.12,-s*0.42,s*0.12,-s*0.24,s*0.3,-s*0.24);L(-s*0.15,-s*0.04,s*0.17,-s*0.04);L(-s*0.15,s*0.12,s*0.17,s*0.12);L(-s*0.15,s*0.28,s*0.05,s*0.28);}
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
  const size=o.size||64, font=o.font||'MorH', subS=40;
  const wm=tw(main,font,size), ws=o.sub?tw(o.sub,'PeyB',subS):0;
  const h=o.sub?160:112, Wf=Math.max(wm,ws)+(o.sub?96:84);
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

