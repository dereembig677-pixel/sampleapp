// usage: node render.js <outdir> <fps> <f0> <f1> [workerIndex workerCount] -> <outdir>/{page,back,front}/NNNNN.png (empty layers skipped)
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const [out,fps,f0,f1]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5]];
  const wi=+(process.argv[6]||0),wc=+(process.argv[7]||1);for(const l of ['page','back','front'])fs.mkdirSync(`${out}/${l}`,{recursive:true});
  const shots=JSON.parse(fs.readFileSync(path.join(__dirname,'shots.json'))), faces=JSON.parse(fs.readFileSync(path.join(__dirname,'faces.json')));
  const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
  await p.goto('file://'+path.resolve(__dirname,'gfx.html'));await p.evaluate(d=>{window.DATA=d},{shots:shots.shots,faces,track:JSON.parse(fs.readFileSync(path.resolve(__dirname,'headtrack.json'),'utf8'))});await p.evaluate(()=>window.ready);await p.evaluate(()=>window.init());
  for(let f=f0+wi;f<f1;f+=wc){for(const l of ['page','back','front']){
    const d=await p.evaluate(([t,l])=>{render(t,l);const c=document.getElementById('c');const x=c.getContext('2d').getImageData(0,0,1080,1920).data;let any=false;for(let i=3;i<x.length;i+=4*97){if(x[i]>0){any=true;break;}}return any?c.toDataURL('image/png'):null},[f/fps,l]);
    const fn=`${out}/${l}/${String(f).padStart(5,'0')}.png`; if(d) fs.writeFileSync(fn,Buffer.from(d.split(',')[1],'base64')); else if(fs.existsSync(fn)) fs.unlinkSync(fn);}}
  await b.close()})();
