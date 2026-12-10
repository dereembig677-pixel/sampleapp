const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.resolve(__dirname,'layers.html'));await p.evaluate(()=>window.ready);
  for(const l of ['bg','shadow']){const d=await p.evaluate(l=>{draw(l);return document.getElementById('c').toDataURL('image/png')},l);
    fs.writeFileSync(path.join(__dirname,l+'.png'),Buffer.from(d.split(',')[1],'base64'));}
  await b.close();})();
