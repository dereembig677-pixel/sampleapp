// usage: node render_gfx.js <outdir> [from] [to]   — renders graphics.html frames at 30 fps as transparent PNGs
const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
  const out=process.argv[2]; const from=+(process.argv[3]||0), to=+(process.argv[4]||307);
  fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});
  const p=await b.newPage({viewport:{width:1080,height:1920}});
  const idx=JSON.parse(fs.readFileSync(path.join(__dirname,'card/index.json')));
  await p.addInitScript(`window.CARD_IDX=${JSON.stringify(idx)}`);
  await p.addInitScript(`window.HEAD=${fs.readFileSync(path.join(__dirname,'head.json'))}`);
  p.on('console',m=>console.log('page:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.join(__dirname,'graphics.html'));
  console.log('card imgs', await p.evaluate(()=>window.ready));
  for(let f=from; f<=to; f++){
    await p.evaluate(t=>window.render(t), f/30);
    await p.locator('#c').screenshot({path:path.join(out,String(f).padStart(4,'0')+'.png'),omitBackground:true});
  }
  await b.close();
})();
