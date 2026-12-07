// Text-placement QC: safe zone (x 60-900, y 220-1420 for Reels UI) + overlap with rotoscoped subjects.
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--disable-web-security']});
 const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.resolve(__dirname,'index.html'));await p.evaluate(()=>window.ready);
 const issues=new Map();
 for(let t=0.2;t<70.3;t+=0.25){const boxes=await p.evaluate(t=>qc(t),t);
   for(const x of boxes){const why=[];if(x.x0<60)why.push('left '+x.x0);if(x.x1>900)why.push('right '+x.x1);if(x.y0<220)why.push('top '+x.y0);if(x.y1>1420)why.push('bottom '+x.y1);if(x.onSubject>0.08)why.push('on subject '+x.onSubject);
     if(why.length){const k=x.label+' | '+why.map(w=>w.split(' ')[0]).join(',');if(!issues.has(k))issues.set(k,`t=${t.toFixed(2)} "${x.label}" ${why.join('; ')}`)}}}
 console.log(issues.size?[...issues.values()].join('\n'):'no issues');await b.close()})();
