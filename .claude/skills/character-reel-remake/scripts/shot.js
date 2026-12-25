// node shot.js outdir f1,f2,... [only] [scale]
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const [,,out,list,only,sc]=process.argv;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:720,height:1280},deviceScaleFactor:+(sc||1.5)});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()=='error')console.log('C',m.text())});
await p.goto('file://'+path.resolve(__dirname,(process.env.SC||'scene')+'/index.html'));
await p.waitForFunction('window.ready||window.err',null,{timeout:60000});const e=await p.evaluate('window.err');if(e){console.log(e);process.exit(1)}
if(only&&only!='-')await p.evaluate(o=>{window.ONLY=o},only);
const t=Date.now();const L=list.split(',');for(const f of L){await p.evaluate(f=>window.render(f),+f);await p.screenshot({path:`${out}/${(+f).toFixed(3).padStart(7,'0')}.png`,type:'png'});}
console.log(L.length,'frames',(Date.now()-t)/L.length,'ms each');await b.close();})();
