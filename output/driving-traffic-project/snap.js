// usage: node snap.js out.png t1,t2,...  -> renders gfx over a checker background for preview
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1920,height:1080}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
await p.goto('file://'+path.resolve(__dirname,'gfx.html'));await p.evaluate(()=>window.ready);
const ts=process.argv[3].split(',').map(Number);let i=0;
for(const t of ts){await p.evaluate(t=>{render(t);document.body.style.background='#557'},t);await p.screenshot({path:process.argv[2].replace('.png',`_${i++}.png`)})}
await b.close()})();
