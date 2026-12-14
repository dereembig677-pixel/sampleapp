// usage: node render.js <outdir> <fps> <nframes> [worker index] [worker count] [frame list]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [out,fps,n]=[process.argv[2],+process.argv[3],+process.argv[4]];const wi=+(process.argv[5]||0),wc=+(process.argv[6]||1);
  const list=process.argv[7]?process.argv[7].split(',').map(Number):[...Array(n).keys()];
  for(const L of ['back','front','glass'])fs.mkdirSync(`${out}/${L}`,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.resolve(__dirname,'gfx.html'));await p.evaluate(()=>window.ready);
  for(const f of list.filter((f,i)=>i%wc===wi)){const nm=String(f).padStart(4,'0');
    for(const L of ['back','front']){const [d,g]=await p.evaluate(([t,L])=>{const g=render(t,L);return [document.getElementById('c').toDataURL('image/png'),g]},[f/fps,L]);
      fs.writeFileSync(`${out}/${L}/${nm}.png`,Buffer.from(d.split(',')[1],'base64'));
      if(L==='back')fs.writeFileSync(`${out}/glass/${nm}.json`,JSON.stringify(g));}}
  await b.close()})();
