// usage: node rgfx.js startFrame endFrame outdir [times...]
const {chromium}=require('playwright'); const fs=require('fs');
const W='/tmp/claude-0/s/175998105372/scratchpad/work/';
(async()=>{
  const [a,b,out,...times]=process.argv.slice(2);
  const br=await chromium.launch(); const pg=await br.newPage({viewport:{width:1080,height:1920}});
  await pg.goto('file://'+W+'gfx.html'); await pg.evaluate(()=>document.fonts.ready);
  const lg='data:image/png;base64,'+fs.readFileSync(W+'logo_disc.png').toString('base64');
  await pg.evaluate(u=>new Promise(r=>{const i=document.getElementById('logo');i.onload=r;i.src=u;}),lg);
  const subs=JSON.parse(fs.readFileSync(W+'subs.json','utf8'));
  await pg.evaluate(s=>window.setSubs(s),subs);
  fs.mkdirSync(out,{recursive:true});
  const list=times.length? times.map(Number).map(t=>Math.round(t*30)) : Array.from({length:+b-+a},(_,i)=>+a+i);
  for(const f of list){
    const d=await pg.evaluate(t=>{window.render(t);return document.getElementById('c').toDataURL('image/png');},f/30);
    fs.writeFileSync(`${out}/g${String(f).padStart(5,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));
  }
  await br.close();
})();
