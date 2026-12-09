// usage: node render-glossy.js still <out.png> [text]            → the 8-style grid (like the reference)
//        node render-glossy.js png <outdir> [text]               → one transparent PNG per preset
//        node render-glossy.js anim <framedir> [text] [fps=30]   → animated grid frames (2.2 s)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const [mode,out,text='استایل',fps=30]=process.argv.slice(2);
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1920,height:1080}});
  p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.resolve(__dirname,'glossy.html'));await p.evaluate(()=>window.ready);
  const shot=async(t,o,f)=>{const d=await p.evaluate(([t,o])=>{render(t,o);return document.getElementById('c').toDataURL('image/png')},[t,o]);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))};
  if(mode==='still')await shot(null,{text},out);
  if(mode==='png'){fs.mkdirSync(out,{recursive:true});for(const k of await p.evaluate(()=>Object.keys(PRESETS)))await shot(null,{text,bg:false,only:k},`${out}/${k}.png`)}
  if(mode==='anim'){fs.mkdirSync(out,{recursive:true});const n=Math.round(2.2*fps);for(let i=0;i<n;i++)await shot(i/fps,{text},`${out}/${String(i).padStart(4,'0')}.png`)}
  await b.close()})();
