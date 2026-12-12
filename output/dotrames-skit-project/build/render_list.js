// usage: node render_list.js <outDir> <listFile>  (one frame number per line)
const { chromium } = require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{ const out=process.argv[2]; const list=fs.readFileSync(process.argv[3],'utf8').split(/\s+/).filter(Boolean).map(Number);
  const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:1920,height:1080}});
  p.on('console',m=>{if(m.type()==='error')console.error('CONSOLE',m.text())});
  await p.goto('file://'+path.resolve(__dirname,'index.html')); await p.evaluate(()=>document.fonts.ready);
  for(const f of list){ await p.evaluate(t=>window.render(t),f/25); await p.screenshot({path:`${out}/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:93}); }
  await b.close(); })();
