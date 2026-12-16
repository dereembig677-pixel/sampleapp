const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
  const [,,from,to,outdir]=process.argv; const b=await chromium.launch(); const p=await b.newPage();
  await p.goto('file://'+path.resolve('gfx.html')); await p.evaluate(d=>window.setData(d), JSON.parse(fs.readFileSync('data.json')));
  await p.evaluate(async()=>{for(const f of ['MorM','MorB','MorK']) await document.fonts.load(`50px ${f}`,'سلام');});
  for(let i=+from;i<+to;i++){
    const [fr,bk]=await p.evaluate(i=>window.renderFrame(i),i);
    fs.writeFileSync(`${outdir}/f${String(i).padStart(5,'0')}.png`,Buffer.from(fr.split(',')[1],'base64'));
    fs.writeFileSync(`${outdir}/b${String(i).padStart(5,'0')}.png`,Buffer.from(bk.split(',')[1],'base64'));
  }
  await b.close();
})();
