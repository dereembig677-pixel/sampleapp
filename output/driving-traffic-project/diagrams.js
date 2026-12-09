// Full-screen / panel diagram scenes (top-down, futuristic blueprint look). Uses globals from gfx.html.
(function(){
const G={};
function panelBG(t,d,o){
  // dark blueprint panel with grid + vignette, slides in as a rounded card
  x.save();x.globalAlpha=o;
  x.fillStyle='rgba(7,9,13,.93)';x.beginPath();x.roundRect(60,60,W-120,H-120,36);x.fill();
  x.save();x.clip();
  x.strokeStyle='rgba(255,255,255,.05)';x.lineWidth=1;
  for(let gx=60;gx<W;gx+=48){x.beginPath();x.moveTo(gx,60);x.lineTo(gx,H-60);x.stroke()}
  for(let gy=60;gy<H;gy+=48){x.beginPath();x.moveTo(60,gy);x.lineTo(W-60,gy);x.stroke()}
  const sy=(t*260)%(H+200)-100;const g=x.createLinearGradient(0,sy-80,0,sy+80);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,'rgba(255,255,255,.05)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,sy-80,W,160);
  x.restore();
  x.strokeStyle='rgba(255,255,255,.2)';x.lineWidth=1.5;x.beginPath();x.roundRect(60,60,W-120,H-120,36);x.stroke();
  brackets(84,84,W-168,H-168,60,Y,3);
  x.restore();
}
function car(cx,cy,ang,hero,len=110,wid=54,brake=0){
  x.save();x.translate(cx,cy);x.rotate(ang);
  x.shadowColor=hero?'rgba(255,214,10,.55)':'rgba(0,0,0,.6)';x.shadowBlur=hero?28:12;
  x.fillStyle=hero?Y:'#D9DEE6';x.beginPath();x.roundRect(-len/2,-wid/2,len,wid,14);x.fill();x.shadowBlur=0;
  x.fillStyle='rgba(10,12,16,.85)';x.beginPath();x.roundRect(len*0.06,-wid/2+7,len*0.22,wid-14,6);x.fill();
  x.beginPath();x.roundRect(-len*0.36,-wid/2+8,len*0.16,wid-16,5);x.fill();
  // headlights
  x.fillStyle='rgba(255,255,255,.95)';x.fillRect(len/2-6,-wid/2+6,5,10);x.fillRect(len/2-6,wid/2-16,5,10);
  // brake lights
  x.fillStyle=brake>0?`rgba(255,40,40,${0.4+0.6*brake})`:'rgba(120,20,20,.8)';
  if(brake>0){x.shadowColor='rgba(255,40,40,.9)';x.shadowBlur=20*brake}
  x.fillRect(-len/2+1,-wid/2+6,5,10);x.fillRect(-len/2+1,wid/2-16,5,10);
  x.restore();
}
function title(str,sub,o){
  x.save();x.globalAlpha=o;setFont('PB',64);x.textAlign='right';x.fillStyle=WH;x.fillText(str,W-150,150);
  if(sub){setFont('MR',34);x.fillStyle='rgba(255,255,255,.75)';x.fillText(sub,W-150,210)}
  x.fillStyle=Y;x.fillRect(W-150-120,240,120,4);x.restore();
}

// ---- Heavy vs light traffic: two lanes, stop-and-go vs slow flow ----
G.traffic=function(q,t){
  const d=q.dur;if(t<0||t>d)return;
  const o=ease(t,0,0.45)*(1-ease(t,d-0.35,d,cubicIn));
  x.save();x.translate(0,lerp(40,0,ease(t,0,0.5)));
  panelBG(t,d,o);x.globalAlpha=o;
  title(q.title||'دو نوع ترافیک',q.sub,o);
  const lanes=[{y:470,label:'ترافیک سنگین',sub:'داخل شهر · پشت چراغ قرمز',heavy:true},{y:780,label:'ترافیک سبک',sub:'بزرگراه و جاده · سرعت کم ولی روان',heavy:false}];
  for(const L of lanes){
    const lp=ease(t,L.heavy?0.3:0.9,(L.heavy?0.3:0.9)+0.5);
    x.save();x.globalAlpha=o*lp;
    // road
    x.fillStyle='rgba(255,255,255,.06)';x.fillRect(150,L.y-70,1130,140);
    x.strokeStyle='rgba(255,255,255,.35)';x.setLineDash([36,28]);x.lineWidth=3;x.beginPath();x.moveTo(150,L.y-70);x.lineTo(1280,L.y-70);x.moveTo(150,L.y+70);x.lineTo(1280,L.y+70);x.stroke();x.setLineDash([]);
    // cars driving right-to-left (towards x small)? Use left-to-right visual flow
    const n=L.heavy?6:3,gap=L.heavy?170:330;
    let pos;
    if(L.heavy){ // stop & go: move 0.9s, stop 0.9s
      const cyc=1.8,k=Math.floor(t/cyc),f=(t%cyc)/cyc;const mv=f<0.5?cubicOut(f/0.5):1;pos=(k+mv)*60}
    else pos=t*120;
    const brake=L.heavy?((t%1.8)/1.8>0.5?1:0):0;
    x.save();x.beginPath();x.rect(150,L.y-70,1130,140);x.clip();
    for(let i=0;i<n+2;i++){const cx=((i*gap+pos)%((n+2)*gap))+60;car(cx,L.y,0,i===2,110,54,brake)}
    x.restore();
    // label (right side)
    setFont('PB',50);x.textAlign='right';x.fillStyle=L.heavy?Y:WH;x.fillText(L.label,W-150,L.y-20);
    setFont('PM',28);x.fillStyle='rgba(255,255,255,.8)';x.fillText(L.sub,W-150,L.y+34);
    // speed readout
    const sp=L.heavy?(brake?0:Math.round(8*Math.abs(Math.sin(t*3)))+2):Math.round(28+4*Math.sin(t));
    setFont('PS',28);x.fillStyle='rgba(255,255,255,.6)';x.fillText(`سرعت حدود ${fa(sp)} کیلومتر`,W-150,L.y+82);
    x.restore();
  }
  x.restore();
};

// ---- Roundabout top-down: hero car enters, circles, exits; gear readout follows ----
G.roundabout=function(q,t){
  const d=q.dur;if(t<0||t>d)return;
  const o=ease(t,0,0.45)*(1-ease(t,d-0.35,d,cubicIn));
  x.save();x.translate(0,lerp(40,0,ease(t,0,0.5)));
  panelBG(t,d,o);x.globalAlpha=o;
  title(q.title||'دور میدان',q.sub,o);
  const cx=760,cy=560,R=230;
  // roads
  x.fillStyle='rgba(255,255,255,.07)';
  x.fillRect(cx-70,90,140,H-180);x.fillRect(150,cy-70,1220,140);
  x.beginPath();x.arc(cx,cy,R+70,0,7);x.fill();
  x.fillStyle='rgba(7,9,13,1)';x.beginPath();x.arc(cx,cy,R-70,0,7);x.fill();
  x.strokeStyle='rgba(255,214,10,.5)';x.lineWidth=3;x.beginPath();x.arc(cx,cy,R-70,0,7);x.stroke();
  x.strokeStyle='rgba(255,255,255,.3)';x.setLineDash([26,22]);x.beginPath();x.arc(cx,cy,R,0,7);x.stroke();x.setLineDash([]);
  // path: from bottom road up, around counter-clockwise (Iran drives on the right -> counter-clockwise), exit left
  const P=[];const enter=ease(t,0.6,2.0,p=>p);const around=ease(t,2.0,4.6,p=>p);const exit=ease(t,4.6,5.8,p=>p);
  let px,py,ang;
  const a0=Math.PI/2,a1=a0-Math.PI*1.5; // bottom -> (counter-clockwise on screen = decreasing angle) -> left
  if(around<=0){px=cx+40;py=lerp(H-60,cy+R,enter);ang=-Math.PI/2}
  else if(exit<=0){const a=lerp(a0,a1+Math.PI*2-Math.PI*2,around);const aa=a0-around*Math.PI*1.5;px=cx+R*Math.cos(aa);py=cy+R*Math.sin(aa);ang=aa-Math.PI/2}
  else{px=lerp(cx-R,150,exit);py=cy-40;ang=Math.PI}
  // trail
  x.strokeStyle='rgba(255,214,10,.35)';x.lineWidth=6;x.setLineDash([2,14]);x.lineCap='round';x.beginPath();
  x.moveTo(cx+40,H-60);x.lineTo(cx+40,cy+R);
  if(around>0){x.arc(cx,cy,R,a0,a0-around*Math.PI*1.5,true)}
  if(exit>0){x.lineTo(px,py)}
  x.stroke();x.setLineDash([]);
  car(px,py,ang,true,100,50);
  // phase readouts (right column)
  const steps=q.steps||[['ورود','دنده ۲ · سرعت کم'],['داخل میدان','دنده ۲ · بدون کلاچ'],['خروج','گاز نرم · دنده ۳']];
  steps.forEach((s,i)=>{const on=[enter>0&&around<=0,around>0&&exit<=0,exit>0][i];const seen=[enter>0,around>0,exit>0][i];
    const yy=420+i*150;x.save();x.globalAlpha=o*(seen?1:0.3);
    x.fillStyle=on?'rgba(255,214,10,.14)':'rgba(255,255,255,.04)';x.beginPath();x.roundRect(1240,yy-55,540,110,20);x.fill();
    if(on){x.strokeStyle=Y;x.lineWidth=2;x.stroke()}
    setFont('PB',44);x.textAlign='right';x.fillStyle=on?Y:WH;x.fillText(s[0],1740,yy-12);
    setFont('PM',30);x.fillStyle='rgba(255,255,255,.85)';x.fillText(s[1],1740,yy+30);x.restore()});
  x.restore();
};

// ---- Stop & go timeline: pedals vs time (clutch / brake / gas bars) ----
G.pedals=function(q,t){
  const d=q.dur;if(t<0||t>d)return;
  const o=ease(t,0,0.45)*(1-ease(t,d-0.35,d,cubicIn));
  const k=q.keys; // [[time, clutch, brake, gas], ...] in local seconds, values 0..1
  let i=0;while(i<k.length-1&&k[i+1][0]<=t)i++;
  const a=k[i],b=k[Math.min(i+1,k.length-1)];const f=b[0]>a[0]?clamp((t-a[0])/(b[0]-a[0])):0;const e=expoOut(f);
  const v=[1,2,3].map(j=>lerp(a[j],b[j],e));
  const bx=q.x??1600,by=q.y??260,bw=260,bh=560;
  x.save();x.globalAlpha=o;x.translate(lerp(60,0,ease(t,0,0.5)),0);
  x.fillStyle='rgba(8,10,14,.72)';x.beginPath();x.roundRect(bx,by,bw,bh,28);x.fill();x.strokeStyle='rgba(255,255,255,.18)';x.lineWidth=1.5;x.stroke();
  const names=['کلاچ','ترمز','گاز'];
  names.forEach((n,j)=>{const cx=bx+bw-50-j*80;const top=by+60,hh=bh-150;
    x.fillStyle='rgba(255,255,255,.08)';x.beginPath();x.roundRect(cx-18,top,36,hh,18);x.fill();
    const fh=hh*v[j];x.fillStyle=j===0?Y:WH;x.globalAlpha=o*(0.35+0.65*v[j]);x.beginPath();x.roundRect(cx-18,top+hh-fh,36,Math.max(fh,0.1),18);x.fill();x.globalAlpha=o;
    setFont('PS',30);x.fillStyle=WH;x.fillText(n,cx,by+bh-50)});
  x.restore();
};

Object.assign(DRAW,G);
})();
