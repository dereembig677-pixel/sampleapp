const { chromium } = require('playwright');
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1280,height:2000}});
 const q=process.argv[2]; const vids=new Set(), imgs=new Set();
 p.on('response', r=>{const u=r.url(); if(/pinimg\.com.*\.(mp4|m3u8)/.test(u)) vids.add(u);});
 await p.goto('https://www.pinterest.com/search/pins/?q='+encodeURIComponent(q),{waitUntil:'domcontentloaded',timeout:60000});
 await p.waitForTimeout(6000);
 for(let i=0;i<3;i++){await p.mouse.wheel(0,2000); await p.waitForTimeout(1500);}
 const srcs=await p.$$eval('img',a=>a.map(i=>i.src).filter(s=>s.includes('pinimg')));
 srcs.forEach(s=>imgs.add(s.replace(/\/\d+x\//,'/736x/')));
 console.log(JSON.stringify({title:await p.title(),imgs:[...imgs].slice(0,40),vids:[...vids].slice(0,20)}));
 await b.close();})();
