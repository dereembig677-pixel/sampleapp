const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
 const [,,from,to,step]=process.argv.map(Number);
 const cam=JSON.parse(fs.readFileSync('cam.json'));
 const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+process.cwd()+'/overlay2_p1.html'); await p.evaluate(c=>{window.setCam(c);return window.ready},cam);
 fs.mkdirSync('layers2',{recursive:true});
 for(let i=from;i<to;i+=(step||1)){ for(const L of ['behind','front','glass']){
   await p.evaluate(([t,L])=>render(t,L),[i/30,L]);
   await p.locator('#c').screenshot({path:`layers2/${L}_${String(i).padStart(4,'0')}.png`,omitBackground:true}); } }
 await b.close();
})();
