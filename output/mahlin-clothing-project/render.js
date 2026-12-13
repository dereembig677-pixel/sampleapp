// usage: node render.js <outdir> <worker index> <worker count> [f0 f1]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [out, wi, wc] = [process.argv[2], +process.argv[3], +process.argv[4]];
  const f0 = +(process.argv[5] || 0), f1 = +(process.argv[6] || 1170);
  for (const L of ['back', 'front', 'glass']) fs.mkdirSync(`${out}/${L}`, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => console.log('LOG', m.text()));
  await p.goto('file://' + path.resolve(__dirname, 'gfx.html')); await p.evaluate(() => window.ready);
  for (let f = f0; f < f1; f++) {
    if (f % wc !== wi) continue;
    for (const L of ['back', 'front', 'glass']) {
      const d = await p.evaluate(([t, L]) => render(t, L) ? document.getElementById('c').toDataURL('image/png') : null, [f / 30, L]);
      const fn = `${out}/${L}/${String(f).padStart(4, '0')}.png`;
      if (d) fs.writeFileSync(fn, Buffer.from(d.split(',')[1], 'base64')); else if (fs.existsSync(fn)) fs.unlinkSync(fn);
    }
  }
  await b.close();
})();
