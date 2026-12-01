const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/gfx.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(async()=>{for(const f of ['60px MorS','60px MorR','60px Doran'])await document.fonts.load(f,'سلام');});
const [a,z]=process.argv.slice(2).map(Number);fs.mkdirSync('gf',{recursive:true});
for(let i=a;i<=z;i++){for(const L of ['back','front']){const d=await p.evaluate(([t,L])=>{render(t,L);return document.getElementById('c').toDataURL('image/png');},[i/30,L]);
fs.writeFileSync(`gf/${L}_${String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));}}
await b.close();})();
