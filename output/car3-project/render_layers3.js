const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
 const [,,from,to,step]=process.argv.map(Number);
 const m=JSON.parse(fs.readFileSync('amap.json'));
 const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+process.cwd()+'/overlay3.html'); await p.evaluate(m=>{window.setMap(m);return window.ready},m);
 fs.mkdirSync('layers3',{recursive:true});
 for(let i=from;i<to;i+=(step||1)){ for(const L of ['front','glass']){
   await p.evaluate(([t,L])=>render(t,L),[i/30,L]);
   await p.locator('#c').screenshot({path:`layers3/${L}_${String(i).padStart(4,'0')}.png`,omitBackground:true}); } }
 await b.close();
})();
