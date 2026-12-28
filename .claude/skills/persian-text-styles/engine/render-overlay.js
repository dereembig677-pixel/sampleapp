// Render a cue list (JSON) to a transparent overlay, optionally composited over a video.
// usage: node render-overlay.js <cues.json> <out.(mov|webm|mp4)> [--fps=30] [--over=<video>] [--workers=4] [--bg=#hex]
//   .mov  → ProRes 4444 with alpha (Premiere / Resolve / After Effects)
//   .webm → VP9 with alpha (browsers / OBS)
//   .mp4  → H.264 preview; transparent areas show --over video, or --bg colour (default dark grey)
// cues.json: {"w":1920,"h":1080,"cues":[{"style":"slam","text":"چالش","t":0.5,"dur":2,"preset":"red","x":0.5,"y":0.45,"size":220}]}
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const os=require('os');const {execFileSync}=require('child_process');
const args=process.argv.slice(2), fl=Object.fromEntries(args.filter(a=>a.startsWith('--')).map(a=>a.slice(2).split('=')));
const [cuesPath,out]=args.filter(a=>!a.startsWith('--'));const fps=+(fl.fps||30), workers=+(fl.workers||4);
const spec=JSON.parse(fs.readFileSync(cuesPath,'utf8'));const dir=fs.mkdtempSync(path.join(os.tmpdir(),'ovl-'));
async function work(wi,n){const b=await chromium.launch({args:['--allow-file-access-from-files']});
  const p=await b.newPage({viewport:{width:spec.w||1920,height:spec.h||1080}});p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+path.resolve(__dirname,'overlay.html'));await p.evaluate(()=>window.ready);await p.evaluate(s=>setup(s),spec);
  for(let f=wi;f<n;f+=workers){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/png')},f/fps);
    fs.writeFileSync(`${dir}/${String(f).padStart(5,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}await b.close()}
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage();
  await p.goto('file://'+path.resolve(__dirname,'overlay.html'));await p.evaluate(()=>window.ready);
  const total=await p.evaluate(s=>setup(s),spec);await b.close();const n=Math.ceil((spec.duration||total+.2)*fps);
  await Promise.all([...Array(workers).keys()].map(i=>work(i,n)));
  const inp=['-y','-loglevel','error','-framerate',String(fps),'-i',`${dir}/%05d.png`];const ext=path.extname(out);let a;
  if(ext==='.mov')a=[...inp,'-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le',out];
  else if(ext==='.webm')a=[...inp,'-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','30',out];
  else if(fl.over)a=['-y','-loglevel','error','-i',fl.over,'-framerate',String(fps),'-i',`${dir}/%05d.png`,'-filter_complex',
    `[0:v]scale=${spec.w||1920}:${spec.h||1080}:force_original_aspect_ratio=increase,crop=${spec.w||1920}:${spec.h||1080}[b];[b][1:v]overlay=eof_action=pass[v]`,
    '-map','[v]','-map','0:a?','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-shortest',out];
  else a=['-y','-loglevel','error','-f','lavfi','-i',`color=c=${(fl.bg||'#26262a').replace('#','0x')}:s=${spec.w||1920}x${spec.h||1080}:r=${fps}`,
    '-framerate',String(fps),'-i',`${dir}/%05d.png`,'-filter_complex','[0][1]overlay=shortest=1','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out];
  execFileSync('ffmpeg',a,{stdio:'inherit'});fs.rmSync(dir,{recursive:true});console.log('wrote',out,n,'frames')})();
