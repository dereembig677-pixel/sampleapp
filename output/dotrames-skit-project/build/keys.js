const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+path.resolve(__dirname,'index.html')); const k=await p.evaluate(()=>({K:window.KEYS,S:Object.fromEntries(window.TL.segs.map(s=>[s.name,s.start]))}));
console.log(JSON.stringify(k)); await b.close();})();
