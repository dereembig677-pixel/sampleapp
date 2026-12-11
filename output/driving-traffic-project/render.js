// usage: node render.js <outdir> <framelist.json> <workerIndex> <workerCount>
// framelist: [[frame, layer], ...]; writes <outdir>/<layer>/<frame>.png (1920x1080 RGBA)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [out,listf,wi,wc]=[process.argv[2],process.argv[3],+process.argv[4],+process.argv[5]];
  const list=JSON.parse(fs.readFileSync(listf)).filter((f,i)=>i%wc===wi);
  for(const L of ['front','back','glass'])fs.mkdirSync(`${out}/${L}`,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1920,height:1080}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.resolve(__dirname,process.env.PAGE||'gfx.html'));await p.evaluate(()=>window.ready);
  let n=0;
  for(const [f,L] of list){const fn=`${out}/${L}/${String(f).padStart(5,'0')}.png`;if(fs.existsSync(fn))continue;
    const d=await p.evaluate(([t,L])=>{render(t,L);return document.getElementById('c').toDataURL('image/png')},[f/30,L]);
    fs.writeFileSync(fn,Buffer.from(d.split(',')[1],'base64'));if(++n%500===0)console.log(wi,n,'/',list.length)}
  await b.close();console.log('worker',wi,'done',n)})();
