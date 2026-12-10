// node render.js OUTDIR [t1,t2,...]  -> PNG per frame; env FROM, NF for a frame range
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.error('PAGEERR',e.message));
 await p.goto('file://'+path.resolve(__dirname,'gfx.html'));await p.evaluate(()=>window.ready);
 const list=process.argv[3]?process.argv[3].split(',').map(Number):[...Array(+(process.env.NF||475)).keys()].map(n=>(n+ +(process.env.FROM||0))/(+process.env.FPS||60));
 for(const t of list){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png');},t);
  const n=process.argv[3]?t.toFixed(2):String(Math.round(t*(+process.env.FPS||60))).padStart(4,'0');
  fs.writeFileSync(path.join(out,n+'.png'),Buffer.from(d.split(',')[1],'base64'));}
 await b.close();})();
