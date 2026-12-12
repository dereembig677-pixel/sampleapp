// usage: node render_frames.js <outDir> <startFrame> <endFrame(excl)> [step]
const { chromium } = require('playwright');
const path=require('path');
(async()=>{
  const [out,a,b,step]=[process.argv[2],+process.argv[3],+process.argv[4],+(process.argv[5]||1)];
  const browser=await chromium.launch({args:['--allow-file-access-from-files','--disable-web-security']});
  const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('PAGEERR',e.message));
  page.on('console',m=>{if(m.type()==='error')console.error('CONSOLE',m.text())});
  await page.goto('file://'+path.resolve(__dirname,'index.html'));
  await page.evaluate(()=>document.fonts.ready);
  for(let f=a;f<b;f+=step){
    await page.evaluate(t=>window.render(t),f/25);
    await page.screenshot({path:`${out}/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});
  }
  await browser.close();
})();
