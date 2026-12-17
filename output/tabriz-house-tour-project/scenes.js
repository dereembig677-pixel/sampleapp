// ===== House tour (Tabriz Turkish, Persian on-screen text) — reference-23 style =====
const FA=n=>String(n).replace(/\d/g,d=>'۰۱۲۳۴۵۶۷۸۹'[d]);

// big counting number with ring arcs (ref «20 / بعد سنة»); rings in the behind pass, number in front
function bigNumber(t,t0,t1,val,cx,yb,size,labels){
  if(t<t0-0.05||t>t1) return;
  const out=1-eIn(lin(t,t1-0.18,t1));
  if(isB()){
    const rp=eOut(lin(t,t0,t0+0.6)), ra=out*Math.min(eOut(lin(t,t0,t0+0.15)),1-0.55*eIn(lin(t,t0+0.9,t0+1.4)));
    X.save(); X.globalAlpha=ra; X.lineCap='butt';
    [[175,44,'rgba(253,140,72,0.45)',-2.6,2.3],[128,22,'rgba(255,170,110,0.55)',-0.4,1.8],[92,4,'rgba(255,235,215,0.9)',1.1,4.6]].forEach(([r,lw,c,s0,sw],k)=>{
      X.strokeStyle=c; X.lineWidth=lw; X.beginPath(); const s=s0+(1-rp)*(k%2?-1:1)*0.9+(t-t0)*0.25*(k%2?-1:1); X.arc(cx,yb-size*0.36,r*(0.7+0.3*rp),s,s+sw*rp); X.stroke();});
    X.restore(); return;
  }
  if(!isF()) return;
  const p=eOut(lin(t,t0,t0+0.55)), v=Math.round(val*p), s=FA(v);
  const a=appear(t,t0,0.18,12);
  const w=tw(FA(val),'MorH',size);
  X.save(); X.globalAlpha=out;
  txt(s,cx+w/2,yb+a.dy,{font:'MorH',size,fill:()=>ORG(yb,size),alpha:a.alpha*0.9,blur:a.blur,shadow:SHDB});
  txt(s,cx+w/2,yb+a.dy,{font:'MorH',size,fill:()=>ORG(yb,size),alpha:a.alpha,blur:a.blur,shadow:GLOW});
  // stacked label to the left of the number (RTL: number first, then unit)
  labels.forEach(([word,at,font,sz],i)=>{const b=appear(t,at,0.18,8); if(b.alpha>0)
    txt(word,cx-w/2-22,yb-size*0.42+i*(sz+8)+b.dy,{font,size:sz,fill:'#fff',alpha:b.alpha,blur:b.blur,shadow:SHD});});
  X.restore();
}

// S1 0-4.15 stairs: tag «تبریز» (pin), pill «با پولِ آپارتمان» (house badge), «۲۵۰ / متر / دوبلکس»
function s1(t){
  if(t>4.2) return;
  if(isF()) tagBox(t,0.05,1.55,540,330,'تبریز','pin',{size:62,h:108,font:'PeyK'});
  bigNumber(t,1.55,4.12,250,500,440,170,[['متر',1.84,'PeyK',62],['دوبلکس',2.46,'PeyK',58]]);
  if(isF()) pill(t,0.66,3.02,540,1030,'با پولِ آپارتمان',{size:64,badge:'house'});
}
// S2 4.0-8.35 hall: «۱۰۰ متر» small, heavy orange «پذیـــرایی», pill «قابلِ هر نوع چیدمان» / grey «و هر سلیقه‌ای»
function s2(t){
  if(!isF()||t<4.0||t>8.4) return;
  const out=1-eIn(lin(t,8.2,8.38)), xR=880, y=575, sz=168;
  wordsLine(t,[[FA(100),4.40],['متر',4.66]],xR,385,'MorH',72,'#fff',out,{shadow:SHD});
  kashWord(t,5.02,'پذی','رایی',6,xR,y,sz,'MorH',s=>ORG(y,sz),out,{dur:0.5});
  X.save(); X.globalAlpha=out; pill(t,5.80,8.5,540,770,'قابلِ هر نوع چیدمان',{size:58,sub:'و هر سلیقه‌ای',subAt:7.26}); X.restore();
}
// S3 8.45-11.05 kitchen: two pills with orange badges, high on the marble wall (clear of her head)
function s3(t){
  if(!isF()) return;
  pill(t,9.30,11.02,400,430,'کابینتِ شیک',{size:62,badge:'plus'});
  pill(t,9.92,11.02,690,590,'آشپزخانه',{size:62,badge:'plus'});
}
// S4 11.4-14.75 WC: orange tag with a door icon and a tail pointing at the door
function s4(t){
  if(!isF()) return;
  tagBox(t,12.10,14.72,640,470,'سرویسِ مجزای مهمان','door',{size:56,h:104,font:'PeyK'});
}
// S5 15.0-19.85 roof at night: small «۱۰۰ متر», Light glow «روف», pills «ویوی ابدی» (eye), «سندِ شش‌دانگ» (doc)
function s5(t){
  if(!isF()||t<15.9||t>19.9) return;
  const out=1-eIn(lin(t,19.66,19.86));
  wordsLine(t,[[FA(100),15.94],['متر',16.14]],540+tw(FA(100)+' متر','MorH',66)/2+8,330,'MorH',66,'#fff',out,{shadow:SHD});
  const a=appear(t,16.42,0.35,14);
  if(a.alpha>0){ const sz=230, w=tw('روف','MorL',sz);
    txt('روف',540+w/2,560+a.dy,{font:'MorL',size:sz,fill:CREAMG(sz),alpha:a.alpha*out*0.9,blur:a.blur*1.5,shadow:SHDB});
    txt('روف',540+w/2,560+a.dy,{font:'MorL',size:sz,fill:CREAMG(sz),alpha:a.alpha*out,blur:a.blur*1.5,shadow:GLOW});
    txt('روف',540+w/2,560+a.dy,{font:'MorL',size:sz,fill:CREAMG(sz),alpha:a.alpha*out*0.5,blur:a.blur*1.5,shadow:['rgba(255,200,150,0.6)',12,0,0]}); }
  X.save(); X.globalAlpha=out;
  pill(t,17.22,20.0,540,745,'ویوی ابدی',{size:60,badge:'eye'});
  pill(t,18.10,20.0,540,905,'سندِ شش‌دانگ',{size:60,badge:'doc'});
  X.restore();
}
// S6 20.15-23.5 CTA beside her (she stands at x 626-785): Light glow line, «کلمه‌ی», orange tag «روف», «رو کامنت کنید»
function s6(t){
  if(!isF()||t<20.1||t>23.62) return;
  const out=1-eIn(lin(t,23.42,23.6)), xR=585;
  wordsLine(t,[['برای',20.18],['اعلامِ',20.62],['قیمت',21.30]],xR,1130,'PeyK',68,'#fff',out,{shadow:SHD});
  wordsLine(t,[['کلمه‌ی',21.80]],xR,1222,'PeyK',58,'#fff',out,{shadow:SHD});
  const tw0=tw('روف','MorH',70)+70*1.15+70;
  X.save(); X.globalAlpha=out; tagBox(t,22.10,23.8,xR-tw0/2,1318,'روف','comment',{size:70,font:'MorH',h:116}); X.restore();
  wordsLine(t,[['رو',22.44],['کامنت',22.50],['کنید',22.90]],xR,1452,'PeyK',62,'#fff',out,{shadow:SHD});
}

function render(t,pass){
  PASS=pass||'front';
  X.clearRect(0,0,1080,1920);
  s1(t); s2(t); s3(t); s4(t); s5(t); s6(t);
}
window.render=render;
window.setSubs=s=>{};
</script></body></html>
