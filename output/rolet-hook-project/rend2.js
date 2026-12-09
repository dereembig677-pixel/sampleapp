const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const E='/home/user/sampleapp/.claude/skills/persian-text-styles/engine';
(async()=>{const [a,b]=[+process.argv[2],+process.argv[3]];
const br=await chromium.launch({args:['--allow-file-access-from-files']});const p=await br.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+E+'/overlay.html');await p.evaluate(()=>window.ready);
await p.evaluate(s=>setup(s),JSON.parse(fs.readFileSync(__dirname+'/cues.json')));
fs.mkdirSync(__dirname+'/ov2',{recursive:true});
for(let i=a;i<b;i++){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png')},i/30);
 fs.writeFileSync(`${__dirname}/ov2/${String(i).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));}
await br.close();})();
