const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/overlay.html');
await p.evaluate(w=>{WORDS=w},JSON.parse(fs.readFileSync(__dirname+'/words.json')));
await p.evaluate(async()=>{await document.fonts.load('72px Mor');await new Promise(r=>{if(logo.complete)r();else logo.onload=r})});
const only=process.argv[2];fs.mkdirSync(__dirname+'/ov',{recursive:true});
const N=Math.round(11.6*24);const list=only?only.split(',').map(Number):[...Array(N).keys()];
for(const f of list){await p.evaluate(t=>render(t),f/24);const el=await p.$('canvas');
 await el.screenshot({path:`${__dirname}/ov/${String(f).padStart(4,'0')}.png`,omitBackground:true});}
await b.close();})();
