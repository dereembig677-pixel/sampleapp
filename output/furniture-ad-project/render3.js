const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{
  const [,,from,to,outdir]=process.argv; const b=await chromium.launch(); const p=await b.newPage();
  await p.goto('file://'+path.resolve('gfx3.html')); await p.evaluate(d=>window.setData(d), JSON.parse(fs.readFileSync('data3.json')));
  await p.evaluate(async()=>{for(const f of ['MorM','MorB','MorX','MorK']) await document.fonts.load(`50px ${f}`,'سلام');});
  for(let i=+from;i<+to;i++){
    const r=await p.evaluate(i=>window.renderFrame(i),i);
    ['f','b','x'].forEach((k,j)=>fs.writeFileSync(`${outdir}/${k}${String(i).padStart(5,'0')}.png`,Buffer.from(r[j].split(',')[1],'base64')));
  }
  await b.close();
})();
