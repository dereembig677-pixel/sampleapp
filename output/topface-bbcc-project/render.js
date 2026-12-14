// usage: node render.js <outdir> <fps> <f0> <f1> [workerIndex workerCount]  -> <outdir>/c_NNNNN.png (colour) and m_NNNNN.png (glass mask)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [out,fps,f0,f1]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5]];
  const wi=+(process.argv[6]||0),wc=+(process.argv[7]||1);fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
  await p.goto('file://'+path.resolve(__dirname,'gfx.html'));await p.evaluate(()=>window.ready);
  for(let f=f0+wi;f<f1;f+=wc){const d=await p.evaluate(t=>{const o=[];for(const L of ['fg','mask','back']){render(t,L);o.push(document.getElementById('c').toDataURL('image/png'))}return o},f/fps);
    const n=String(f).padStart(5,'0');fs.writeFileSync(`${out}/c_${n}.png`,Buffer.from(d[0].split(',')[1],'base64'));fs.writeFileSync(`${out}/m_${n}.png`,Buffer.from(d[1].split(',')[1],'base64'));fs.writeFileSync(`${out}/b_${n}.png`,Buffer.from(d[2].split(',')[1],'base64'))}
  await b.close()})();
