// usage: node render_gfx.js <outDir> <t0> <t1> [step] [workerIndex workerCount]
const {chromium}=require('playwright');const fs=require('fs');const http=require('http');const path=require('path');
const [out,t0,t1,step=String(1/60),wi='0',wn='1']=process.argv.slice(2);
const root=__dirname;
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}
  r.writeHead(200,{'Content-Type':f.endsWith('.html')?'text/html':f.endsWith('.png')?'image/png':'font/ttf'});r.end(d)})});
srv.listen(0,async()=>{
  const port=srv.address().port;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
  await p.goto(`http://127.0.0.1:${port}/gfx.html`);await p.waitForFunction('window.READY===true');
  fs.mkdirSync(out,{recursive:true});
  const s=parseFloat(step);const N=Math.round((parseFloat(t1)-parseFloat(t0))/s);
  const TL=process.env.TIMES?process.env.TIMES.split(",").map(Number):null;const LIST=TL||[...Array(N+1).keys()].filter(i=>i%(+wn)==+wi).map(i=>parseFloat(t0)+i*s);for(const t of LIST){const fi=Math.round(t*(+(process.env.FPS||60)));
    const data=await p.evaluate(t=>{window.render(t);return document.getElementById('c').toDataURL('image/png')},t);
    fs.writeFileSync(path.join(out,`${String(fi).padStart(4,'0')}.png`),Buffer.from(data.split(',')[1],'base64'));}
  await b.close();srv.close();
});
