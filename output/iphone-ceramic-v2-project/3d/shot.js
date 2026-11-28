// node shot.js <outdir> <fps> <frames comma list or a-b> [wi wc]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const out=process.argv[2],fps=+process.argv[3];let L=process.argv[4];let fr=L.includes('-')&&!L.includes(',')?(()=>{const[a,b]=L.split('-').map(Number);return[...Array(b-a).keys()].map(i=>i+a)})():L.split(',').map(Number);
 const wi=+(process.argv[5]||0),wc=+(process.argv[6]||1);fr=fr.filter((f,i)=>i%wc===wi);fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text())});
 await p.goto('file://'+path.resolve(__dirname,'phone.html'));await p.waitForFunction(()=>window.render);
 const A={};
 for(const f of fr){const t0=Date.now();const [d,a]=await p.evaluate(t=>{render(t);return [document.getElementById('c').toDataURL('image/jpeg',0.95),window.anchors]},f/fps);
   A[f]=a;fs.writeFileSync(`${out}/${String(f).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));if(fr.length<20)console.log(f,Date.now()-t0,'ms')}
 fs.writeFileSync(`${out}/anchors_${wi}.json`,JSON.stringify(A));await b.close()})();
