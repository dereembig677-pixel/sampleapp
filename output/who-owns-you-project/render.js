// usage: node render.js <outDir> <fps> <duration> <workers> [onlyTimes comma list]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const [out,fps,dur,workers,only]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5],process.argv[6]];
fs.mkdirSync(out,{recursive:true});
const frames=only?only.split(',').map(Number).map(t=>Math.round(t*fps)):[...Array(Math.round(dur*fps)).keys()];
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--disable-web-security']});
 await Promise.all([...Array(workers).keys()].map(async w=>{
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file://'+path.resolve(__dirname,'index.html'));await p.evaluate(()=>window.ready);
  for(let i=w;i<frames.length;i+=workers){const f=frames[i];
    const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png')},f/fps);
    fs.writeFileSync(path.join(out,`f${String(f).padStart(5,'0')}.png`),Buffer.from(d.split(',')[1],'base64'))}
 }));await b.close()})();
