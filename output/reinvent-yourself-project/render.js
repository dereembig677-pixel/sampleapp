const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const [mode,...a]=process.argv.slice(2);
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
 pg.on('console',m=>console.log('console:',m.text()));pg.on('pageerror',e=>console.log('ERR',e.message));
 await pg.goto('http://127.0.0.1:8765/index.html');await pg.evaluate('window.ready');
 if(mode==='test'){for(const t of a){const n=Math.round(+t*30);const d=await pg.evaluate(`renderFrame(${n})`);fs.writeFileSync(`test_${(+t).toFixed(2).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));}}
 else{const [s,e,out]=[+a[0],+a[1],a[2]];const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
  for(let n=s;n<e;n++){const d=await pg.evaluate(`renderFrame(${n},0.95)`);if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));}
 await b.close();})();
