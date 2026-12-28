// node render.js spec.json out.mov [--over=footage.mp4] [--fps=25] [--dur=s] [--frames=dir]   (ProRes 4444 + alpha, or burned over footage)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
(async()=>{const a=process.argv.slice(2),o=Object.fromEntries(a.filter(x=>x.startsWith('--')).map(x=>{const[k,...v]=x.slice(2).split('=');return[k,v.join('=')]})),[sp,out]=a.filter(x=>!x.startsWith('--'));
const spec=JSON.parse(fs.readFileSync(sp)),fps=+(o.fps||spec.fps||25),dur=+(o.dur||spec.dur||Math.max(...spec.cues.map(c=>c.out))),n=Math.round(dur*fps),wk=+(o.workers||3);
const b=await chromium.launch({args:['--allow-file-access-from-files']}),pages=await Promise.all([...Array(wk)].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,'kadr.html'));await p.evaluate(s=>setup(s),spec);return p}));
const shot=(p,i)=>p.evaluate(t=>{render(t);return c.toDataURL('image/png')},i/fps).then(u=>Buffer.from(u.split(',')[1],'base64'));
if(o.frames)fs.mkdirSync(o.frames,{recursive:true});let ff;
if(out){const io=['-y','-loglevel','error',...(o.over?['-i',o.over]:[]),'-f','image2pipe','-framerate',fps,'-c:v','png','-i','-'];
ff=spawn('ffmpeg',[...io,...(o.over?['-filter_complex','[0:v]scale=1080:1920,setsar=1[b];[b][1:v]overlay=format=auto,format=yuv420p[v]','-map','[v]','-map','0:a?','-c:v','libx264','-crf','16','-preset','fast','-c:a','copy']:['-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le']),out],{stdio:['pipe','inherit','inherit']})}
for(let i=0;i<n;i+=wk){const r=await Promise.all(pages.map((p,k)=>i+k<n?shot(p,i+k):null));for(let k=0;k<wk;k++)if(r[k]){if(o.frames)fs.writeFileSync(path.join(o.frames,String(i+k).padStart(4,'0')+'.png'),r[k]);if(ff&&!ff.stdin.write(r[k]))await new Promise(z=>ff.stdin.once('drain',z))}}
if(ff){ff.stdin.end();await new Promise(z=>ff.on('close',z))}await b.close()})().catch(e=>{console.error(e);process.exit(1)});
