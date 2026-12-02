// node render.js OUTDIR [t1,t2,...]   -> PNG per frame (all frames if no list)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+path.resolve(__dirname,'overlay.html'));await p.evaluate(()=>window.ready);
 const list=process.argv[3]?process.argv[3].split(',').map(Number):[...Array(+(process.env.NF||468)).keys()].map(n=>(n+ +(process.env.FROM||0))/30);
 for(const t of list){const d=await p.evaluate(([t,m])=>{(m==='bg'?renderBG:render)(t);return document.getElementById('c').toDataURL('image/png');},[t,process.env.MODE||'fg']);
  const n=process.argv[3]?String(t):String(Math.round(t*30)).padStart(4,'0');
  fs.writeFileSync(path.join(out,n+'.png'),Buffer.from(d.split(',')[1],'base64'));}
 await b.close();})();
