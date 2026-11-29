// Renders graphics.html frame by frame to transparent PNGs (30 fps)
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
  const dir=__dirname, out=path.join(dir,'gfx'); fs.mkdirSync(out,{recursive:true});
  const [from,to]=[+process.argv[2],+process.argv[3]];
  const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1080,height:1920}});
  await pg.goto('file://'+path.join(dir,'graphics.html')); await pg.evaluate(()=>document.fonts.ready);
  await pg.evaluate(async()=>{for(const f of ['112px PeydaBlack','60px PeydaBold','46px PeydaLight']) await document.fonts.load(f,'سلام');});
  for(let i=from;i<to;i++){
    const t=i/30; const fn=path.join(out,String(i).padStart(5,'0')+'.png');
    if(await pg.evaluate(t=>isEmpty(t),t)){ fs.copyFileSync(path.join(dir,'blank.png'),fn); continue; }
    const data=await pg.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png')},t);
    fs.writeFileSync(fn,Buffer.from(data.split(',')[1],'base64'));
  }
  await b.close();
})();
