// usage: node render.js <outdir> <fps> <from> <to> <worker> <workers>   -> <outdir>/{front,back,mask}/NNNN.png
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [out,fps,a,b,wi,wc]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5],+(process.argv[6]||0),+(process.argv[7]||1)];
  for(const L of ['back','front','mask'])fs.mkdirSync(`${out}/${L}`,{recursive:true});
  const br=await chromium.launch({args:['--allow-file-access-from-files']});const p=await br.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.resolve(__dirname,process.env.GFX||'gfx.html'));await p.evaluate(()=>window.ready);
  for(let f=a;f<b;f++){if(f%wc!==wi)continue;
    const r=await p.evaluate(([t])=>{const o={};for(const L of ['back','front','mask']){render(t,L);const c=document.getElementById('c');
      const d=c.getContext('2d').getImageData(0,0,1080,1920).data;let any=false;for(let i=3;i<d.length;i+=64)if(d[i]){any=true;break}
      o[L]=any?c.toDataURL('image/png'):null}return o},[f/fps]);
    for(const L of ['back','front','mask'])if(r[L])fs.writeFileSync(`${out}/${L}/${String(f>=3000?f+6000:f).padStart(4,'0')}.png`,Buffer.from(r[L].split(',')[1],'base64'))}
  await br.close()})();
