const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{
  const [,,out,a,b,list]=process.argv; fs.mkdirSync(out,{recursive:true});
  const br=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await br.newPage({viewport:{width:1080,height:1920}});
  await p.goto('file:///home/user/work/gfx/index.html'); await p.evaluate(()=>window.ready);
  const frames = list ? list.split(',').map(Number) : Array.from({length:+b-+a},(_,i)=>+a+i);
  for(const f of frames){
    const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png');}, f/30);
    fs.writeFileSync(`${out}/${String(f).padStart(5,'0')}.png`, Buffer.from(d.split(',')[1],'base64'));
  }
  await br.close();
})();
