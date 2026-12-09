// Premium 3D extruded Persian lettering (style ref: user's «استایل» image)
const T3D_PAL={
  gold:{face:['#FFF25A','#FFD21C','#FFA60C'],rim:'#E8580E',ext:['#C4300C','#5A0E04'],line:'#250602',hi:'rgba(255,252,210,0.95)'},
  cream:{face:['#FFFFFF','#FFF6E6','#F2E2C8'],rim:'#C9A27E',ext:['#9E1F0B','#4E0C04'],line:'#2A0703',hi:'rgba(255,255,255,0.95)'}
};
const _t3dCache={};
function text3D(txt,fs,pal){
  const key=txt+'|'+fs+'|'+pal; if(_t3dCache[key]) return _t3dCache[key];
  const P=T3D_PAL[pal], font=`${fs}px LZ`;
  const m=document.createElement('canvas').getContext('2d'); m.font=font;
  const w=Math.ceil(m.measureText(txt).width), pad=Math.ceil(fs*0.45);
  const c=document.createElement('canvas'); c.width=w+pad*2; c.height=Math.ceil(fs*1.9)+pad;
  const x=c.getContext('2d'); const cx=c.width/2, by=pad*0.6+fs*1.05; // baseline
  x.font=font; x.textAlign='center'; x.textBaseline='alphabetic'; x.direction='rtl'; x.lineJoin='round'; x.miterLimit=2;
  const depth=Math.round(fs*0.085), ol=fs*0.13;
  // 1) soft contact shadow + outer dark outline around face+extrusion
  x.save(); x.shadowColor='rgba(0,0,0,0.42)'; x.shadowBlur=fs*0.16; x.shadowOffsetY=fs*0.07;
  x.strokeStyle=P.line; x.fillStyle=P.line; x.lineWidth=ol;
  for(let k=0;k<=depth;k+=Math.max(1,depth/4)){x.strokeText(txt,cx,by+k);}
  x.restore();
  // 2) extrusion (dark red → near-black, thickened)
  const eg=x.createLinearGradient(0,by-fs,0,by+depth+fs*0.3); eg.addColorStop(0,P.ext[0]); eg.addColorStop(1,P.ext[1]);
  x.fillStyle=eg; x.strokeStyle=eg; x.lineWidth=fs*0.07;
  for(let k=depth;k>=1;k--){x.strokeText(txt,cx,by+k); x.fillText(txt,cx,by+k);}
  // 3) rim around the face
  x.strokeStyle=P.rim; x.lineWidth=fs*0.06; x.strokeText(txt,cx,by);
  // 4) face gradient
  const g=x.createLinearGradient(0,by-fs*0.95,0,by+fs*0.15);
  g.addColorStop(0,P.face[0]); g.addColorStop(0.5,P.face[1]); g.addColorStop(1,P.face[2]);
  x.fillStyle=g; x.fillText(txt,cx,by);
  // 5) bevel from the glyph mask (no internal contours): light crescent top, warm crescent bottom
  const mk=(dx,dy,col,blur)=>{const f=document.createElement('canvas');f.width=c.width;f.height=c.height;const q=f.getContext('2d');
    q.font=font;q.textAlign='center';q.direction='rtl';q.fillStyle='#000';q.fillText(txt,cx,by);
    q.globalCompositeOperation='destination-out';q.fillText(txt,cx+dx,by+dy);
    q.globalCompositeOperation='source-in';q.fillStyle=col;q.fillRect(0,0,f.width,f.height);
    const g2=document.createElement('canvas');g2.width=f.width;g2.height=f.height;const q2=g2.getContext('2d');
    q2.filter=`blur(${blur}px)`;q2.drawImage(f,0,0);q2.filter='none';
    q2.globalCompositeOperation='destination-in';q2.font=font;q2.textAlign='center';q2.direction='rtl';q2.fillText(txt,cx,by);
    x.drawImage(g2,0,0);};
  mk(fs*0.012,fs*0.035,P.hi,fs*0.012);
  mk(-fs*0.006,-fs*0.04,'rgba(200,80,0,0.55)',fs*0.015);
  const r={c,w,cx,by,h:c.height}; _t3dCache[key]=r; return r;
}
