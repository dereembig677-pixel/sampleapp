const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{ const [,,out,a,b,list]=process.argv; fs.mkdirSync(out,{recursive:true});
  const br=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await br.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file:///home/user/work/v10/gfx.html'); await p.evaluate(()=>window.ready);
  const frames = list ? list.split(',').map(Number) : Array.from({length:+b-+a},(_,i)=>+a+i);
  for(const f of frames){ const r=await p.evaluate(t=>{const gl=render(t);return [document.getElementById('c').toDataURL('image/png'),JSON.stringify(gl)];}, f/30);
    const n=String(f).padStart(5,'0'); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(r[0].split(',')[1],'base64')); fs.writeFileSync(`${out}/${n}.json`, r[1]); }
  await br.close(); })();
