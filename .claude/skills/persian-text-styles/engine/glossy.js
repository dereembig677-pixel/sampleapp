// ───────── 3D glossy thumbnail text (Persian / Arabic). drawGlossy(ctx, text, cx, baselineY, px, preset, opts) ─────────
// Layers, bottom → top: drop shadow · extruded side · thick dark outline · light rim · gradient face · inner bevel (light top edge, dark bottom edge) · gloss
const PRESETS={
  yellow:{face:['#FFF04A','#FFD000','#FF9F00'],rim:'#FFF6A8',outline:'#5A2200',side:'#C24A00',sideDark:'#6B2000'},
  orange:{face:['#FFC23A','#FF7A00','#FF4A00'],rim:'#FFD58A',outline:'#4A1200',side:'#B32600',sideDark:'#5A0F00'},
  chrome:{face:['#FFFFFF','#F1F1F4','#BDBDC6'],rim:'#FFFFFF',outline:'#D3001B',side:'#8C0012',sideDark:'#2A0006',outline2:'#1A0004'},
  silver:{face:['#FFFFFF','#E9E9EE','#B8B8C2'],rim:'#FFFFFF',outline:'#1B1B20',side:'#3A3A42',sideDark:'#C8001A'},
  red:{face:['#FF6A5A','#F01818','#B80000'],rim:'#FF9F94',outline:'#330000',side:'#7A0000',sideDark:'#2A0000'},
  purple:{face:['#E27BFF','#B52CFF','#7A00E0'],rim:'#F0B8FF',outline:'#22003F',side:'#4D0096',sideDark:'#1A0033'},
  amber:{face:['#FFEC5C','#FFC400','#FF9C00'],rim:'#FFF3A0',outline:'#FF7A00',side:'#E05200',sideDark:'#7A2A00',outline2:'#7A2A00'},
  gold:{face:['#FFD96A','#FFB21A','#FF8A00'],rim:'#FFE6A0',outline:'#5C2C00',side:'#A35000',sideDark:'#3D1A00'},
};
const _c=()=>document.createElement('canvas');
function drawGlossy(ctx,text,cx,y,px,P,o={}){
  const {depth=px*.09, angle=Math.PI*.62, shadow=true, scale=1, alpha=1, blur=0}=o;
  const f=`${px}px GLOSSY`;ctx.save();ctx.font=f;const tw=ctx.measureText(text).width;ctx.restore();
  const pad=Math.ceil(px*.6+depth), w=Math.ceil(tw+pad*2), h=Math.ceil(px*1.9+pad);
  const L=_c();L.width=w;L.height=h;const g=L.getContext('2d');
  const ox=w/2, oy=pad+px*1.0;                                    // local text anchor (centre, baseline)
  const setF=c=>{c.font=f;c.textAlign='center';c.direction='rtl';c.lineJoin='round';c.textBaseline='alphabetic'};
  setF(g);const dx=Math.cos(angle), dy=Math.sin(angle), ow=px*.13, rw=px*.05;
  // drop shadow under the whole block
  if(shadow){g.save();g.shadowColor='rgba(0,0,0,.75)';g.shadowBlur=px*.18;g.shadowOffsetY=px*.08;
    g.strokeStyle='#000';g.lineWidth=ow;g.strokeText(text,ox+dx*depth,oy+dy*depth);g.restore()}
  // extruded side (stacked outlines), darkest at the back
  for(let i=Math.ceil(depth);i>=1;i--){const k=i/depth;g.strokeStyle=k>.82?(P.sideDark):P.side;g.fillStyle=g.strokeStyle;
    g.lineWidth=ow;g.strokeText(text,ox+dx*i,oy+dy*i);g.fillText(text,ox+dx*i,oy+dy*i)}
  if(P.outline2){g.strokeStyle=P.outline2;g.lineWidth=ow+px*.03;g.strokeText(text,ox,oy)}
  g.strokeStyle=P.outline;g.lineWidth=ow;g.strokeText(text,ox,oy);     // outline
  g.strokeStyle=P.rim;g.lineWidth=rw;g.strokeText(text,ox,oy);         // light rim (bevel edge)
  // face: vertical 3-stop gradient + bevel + gloss, built on its own layer then clipped to the glyphs
  const F=_c();F.width=w;F.height=h;const fc=F.getContext('2d');setF(fc);
  const gr=fc.createLinearGradient(0,oy-px*.72,0,oy+px*.05);gr.addColorStop(0,P.face[0]);gr.addColorStop(.5,P.face[1]);gr.addColorStop(1,P.face[2]);
  fc.fillStyle=gr;fc.fillText(text,ox,oy);
  const band=(shift,col,b)=>{const M=_c();M.width=w;M.height=h;const m=M.getContext('2d');setF(m);
    m.fillStyle=col;m.fillRect(0,0,w,h);m.globalCompositeOperation='destination-out';m.fillStyle='#000';m.fillText(text,ox,oy+shift);
    fc.save();fc.globalCompositeOperation='source-atop';fc.filter=`blur(${b}px)`;fc.drawImage(M,0,0);fc.restore()};
  band(px*.035,'rgba(255,255,255,.7)',px*.01);                         // light inner top edge
  band(-px*.045,'rgba(0,0,0,.42)',px*.018);                                 // dark inner bottom edge
  fc.save();fc.globalCompositeOperation='source-atop';                    // soft gloss on the upper half
  const gl=fc.createLinearGradient(0,oy-px*.78,0,oy-px*.5);gl.addColorStop(0,'rgba(255,255,255,.32)');gl.addColorStop(1,'rgba(255,255,255,0)');
  fc.fillStyle=gl;fc.fillRect(0,0,w,oy-px*.5);fc.restore();
  g.drawImage(F,0,0);
  ctx.save();ctx.globalAlpha=alpha;if(blur>.2)ctx.filter=`blur(${blur}px)`;ctx.translate(cx,y);ctx.scale(scale,scale);
  ctx.drawImage(L,-ox,-oy);ctx.restore();return tw}

if(typeof window!=='undefined'){window.drawGlossy=drawGlossy;window.PRESETS=PRESETS}
