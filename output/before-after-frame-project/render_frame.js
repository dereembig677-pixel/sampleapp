const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/frame.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
for(const [m,o] of [['bgl','bg.png'],['fg','fg.png'],['','full.png']]){await p.evaluate(m=>document.body.className=m,m);
await p.screenshot({path:__dirname+'/'+o,omitBackground:m==='fg'});}await b.close()})();
