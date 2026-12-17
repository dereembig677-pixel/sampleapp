// usage: node rgfx.js startFrame endFrame outroot [times...]
// writes three transparent PNG sequences per frame:
//   outroot/gfxB/  behind pass (under the person matte)    - only in the windows that use it
//   outroot/gfxM/  glass mask pass (white card shapes)     - only 18.5-23.5 s
//   outroot/gfx/   front pass (text, stickers' labels, subtitles)
const {chromium}=require('playwright'); const fs=require('fs');
const W='/tmp/claude-0/s/175998105372/scratchpad/work/';
const inB=t=>t<6.2||(t>=10.4&&t<14.1)||(t>=14.4&&t<23.5);
const inM=t=>t>=18.5&&t<23.5;
(async()=>{
  const [a,b,out,...times]=process.argv.slice(2);
  const br=await chromium.launch(); const pg=await br.newPage({viewport:{width:1080,height:1920}});
  await pg.goto('file://'+W+'gfx.html'); await pg.evaluate(()=>document.fonts.ready);
  const lg='data:image/png;base64,'+fs.readFileSync(W+'logo_disc.png').toString('base64');
  await pg.evaluate(u=>new Promise(r=>{const i=document.getElementById('logo');i.onload=r;i.src=u;}),lg);
  const subs=JSON.parse(fs.readFileSync(W+'subs.json','utf8'));
  await pg.evaluate(s=>window.setSubs(s),subs);
  for(const d of ['gfx','gfxB','gfxM']) fs.mkdirSync(`${out}/${d}`,{recursive:true});
  const list=times.length? times.map(Number).map(t=>Math.round(t*30)) : Array.from({length:+b-+a},(_,i)=>+a+i);
  const snap=async(t,pass)=>{const d=await pg.evaluate(([t,p])=>{window.render(t,p);return document.getElementById('c').toDataURL('image/png');},[t,pass]);return Buffer.from(d.split(',')[1],'base64');};
  for(const f of list){
    const t=f/30, name=`g${String(f).padStart(5,'0')}.png`;
    fs.writeFileSync(`${out}/gfx/${name}`,await snap(t,'front'));
    if(inB(t)) fs.writeFileSync(`${out}/gfxB/${name}`,await snap(t,'behind'));
    if(inM(t)) fs.writeFileSync(`${out}/gfxM/${name}`,await snap(t,'mask'));
  }
  await br.close();
})();
