const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [dir,out]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
for(const f of fs.readdirSync(dir).filter(x=>x.endsWith('.html')).sort()){await p.goto('file://'+dir+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
await p.screenshot({path:out+'/'+f.replace('.html','.png')});}await b.close();})();
