const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
  const [out,a,b,...extra]=process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
  const br=await chromium.launch(); const p=await br.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+__dirname+'/overlay.html'); await p.evaluate(()=>window.ready);
  let frames=[]; if(extra.length) frames=extra.map(Number); else for(let i=+a;i<+b;i++) frames.push(i);
  for(const f of frames){
    const t=extra.length? f : f/30; const name=extra.length? `t${f.toFixed(2)}` : String(f).padStart(5,'0');
    for(const L of ['front','back']){
      const d=await p.evaluate(([t,L])=>{render(t,L);return document.getElementById('c').toDataURL('image/png');},[t,L]);
      fs.writeFileSync(`${out}/${L[0]}_${name}.png`,Buffer.from(d.split(',')[1],'base64'));
    }
  }
  await br.close();
})();
