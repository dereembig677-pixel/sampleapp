// usage: node render.js <outdir> <first> <last> [workerIndex workerCount] [samples]
// Renders gfx.html (output time) with motion blur (180-degree shutter) into outdir/{back,front}/NNNN.png
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const FPS = 30, NOUT = 150;
(async () => {
  const out = process.argv[2], a = +process.argv[3], b = Math.min(+process.argv[4], NOUT - 1);
  const wi = +(process.argv[5] || 0), wc = +(process.argv[6] || 1), K = +(process.argv[7] || 4);
  for (const L of ['back', 'front']) fs.mkdirSync(`${out}/${L}`, {recursive: true});
  const br = await chromium.launch({args: ['--allow-file-access-from-files']});
  const p = await br.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.resolve(__dirname, 'gfx.html')); await p.evaluate(() => window.ready);
  for (let n = a + wi; n <= b; n += wc){
    const t = n / FPS, sm = []; for (let i = 0; i < K; i++) sm.push(Math.max(0, t + ((i + 0.5) / K - 0.5) * 0.5 / FPS));
    for (const L of ['back', 'front']){
      const d = await p.evaluate(([sm, L, n]) => { renderMB(sm, L, n); return document.getElementById('c').toDataURL('image/png'); }, [sm, L, n]);
      fs.writeFileSync(`${out}/${L}/${String(n).padStart(4, '0')}.png`, Buffer.from(d.split(',')[1], 'base64'));
    }
  }
  await br.close();
})();
