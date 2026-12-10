// usage: node render.js <outdir> <fps> <f0> <f1> [workerIndex workerCount]  -> <outdir>/back/NNNNN.png, <outdir>/front/NNNNN.png
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [out,fps,f0,f1]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5]];
  const wi=+(process.argv[6]||0),wc=+(process.argv[7]||1);for(const l of ['back','front'])fs.mkdirSync(`${out}/${l}`,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
  await p.goto('file://'+path.resolve(__dirname,'gfx.html'));await p.evaluate(()=>window.ready);
  for(let f=f0+wi;f<f1;f+=wc){for(const l of ['back','front']){
    const d=await p.evaluate(([t,l])=>{render(t,l);return document.getElementById('c').toDataURL('image/png')},[f/fps,l]);
    fs.writeFileSync(`${out}/${l}/${String(f).padStart(5,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}}
  await b.close()})();
