const {chromium}=require('playwright');const fs=require('fs');
const D='/tmp/claude-0/s/212185641138/scratchpad/edit/';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+D+'overlay.html');await p.evaluate(()=>document.fonts.ready);
 const only=process.argv[2]?process.argv[2].split(',').map(Number):null;
 for(const L of ['b','f']){fs.mkdirSync(D+L,{recursive:true});
  for(let i=0;i<689;i++){if(only&&!only.includes(i))continue;const t=i/30;
   const n=await p.evaluate(([t,L])=>render(t,L),[t,L]);if(!n)continue;
   await p.screenshot({path:`${D}${L}/${String(i).padStart(4,'0')}.png`,omitBackground:true});}}
 await b.close();})();
