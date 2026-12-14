// usage: node render.js outdir [times...]  (no times = all frames of the trimmed edit)
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
const TRIM=0.30, FPS=30, DUR=5.582-TRIM;
(async()=>{
  const out=process.argv[2]; fs.mkdirSync(out,{recursive:true});
  let times=process.argv.slice(3).map(Number);
  const frames=times.length?times.map(t=>[t,`t${t}`]):[...Array(Math.round(DUR*FPS)).keys()].map(i=>[TRIM+i/FPS,String(i).padStart(4,'0')]);
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file://'+path.resolve('graphics.html'));
  await p.evaluate(async()=>{for(const f of ['MorabbaBlack','MorabbaXB','DoranReg','DoranMed','DoranLight']) await document.fonts.load(`40px ${f}`,'سلام'); await document.fonts.ready;});
  console.log(JSON.stringify(await p.evaluate(()=>geom())));
  for(const [t,n] of frames){const d=await p.evaluate(t=>render(t),t); fs.writeFileSync(`${out}/${n}.png`,Buffer.from(d.split(',')[1],'base64'));}
  await b.close();
})();
