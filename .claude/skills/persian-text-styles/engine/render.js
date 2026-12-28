// Render Persian text styles to PNG frames.
// usage: node render.js <outdir> [fps=30] [workerIndex=0] [workerCount=1] [--alpha=<styleIndex>] [--times=a,b,c]
//   default: full showcase (all styles in sequence, dark background, labels)
//   --alpha=N : style N alone on a transparent background, no label (→ ProRes 4444 / WebM overlay)
//   --times   : only these timestamps (seconds), for quick stills
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const a=process.argv.slice(2), flags=Object.fromEntries(a.filter(x=>x.startsWith('--')).map(x=>x.slice(2).split('=')));
const [out,fps='30',wi='0',wc='1']=a.filter(x=>!x.startsWith('--'));
(async()=>{fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
  await p.goto('file://'+path.resolve(__dirname,'gfx.html'));const total=await p.evaluate(()=>window.ready);
  const only=flags.alpha!==undefined?+flags.alpha:null;
  const dur=only!==null?await p.evaluate(i=>STYLES[i].dur,only):total;
  const times=flags.times?flags.times.split(',').map(Number):[...Array(Math.round(dur*fps)).keys()].map(f=>f/fps);
  const opts=only!==null?{bg:false,labels:false,only}:{};
  for(let k=0;k<times.length;k++){if(k%+wc!==+wi)continue;
    const d=await p.evaluate(([t,o])=>{render(t,o);return document.getElementById('c').toDataURL('image/png')},[times[k],opts]);
    fs.writeFileSync(`${out}/${String(k).padStart(4,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}
  await b.close();console.log('done',out,times.length,'frames total')})();
