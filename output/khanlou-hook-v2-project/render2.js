const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.cwd()+'/gfx2.html');
await p.evaluate(async()=>{for(const f of ['60px MorS','60px MorR','60px Doran'])await document.fonts.load(f,'سلام');});
const ids=process.argv.slice(2).map(Number);fs.mkdirSync('g2',{recursive:true});
for(const i of ids){for(const L of ['front','glass','win']){const d=await p.evaluate(([t,L])=>{render(t,L);return document.getElementById('c').toDataURL('image/png');},[i/30,L]);
fs.writeFileSync(`g2/${L}_${String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));}}
await b.close();})();
