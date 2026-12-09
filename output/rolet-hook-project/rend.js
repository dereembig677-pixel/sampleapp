const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [a,b]=[+process.argv[2],+process.argv[3]];
const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/overlay.html');
await p.evaluate(()=>{window.NO_TEXT=1});await p.evaluate(c=>setCam(c),JSON.parse(fs.readFileSync(__dirname+'/cam.json')));
await p.evaluate(async()=>{await document.fonts.load('66px MB');await document.fonts.load('66px MR');await document.fonts.load('100px LZ');});
fs.mkdirSync(__dirname+'/ov',{recursive:true});
for(let i=a;i<b;i++){await p.evaluate(([t,i])=>render(t,i),[i/30,i]);
 const d=await p.evaluate(()=>document.getElementById('c').toDataURL('image/png'));
 fs.writeFileSync(`${__dirname}/ov/${String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));}
await br.close();})();
