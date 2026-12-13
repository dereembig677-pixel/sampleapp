// node render_overlay.js <outdir>  -> bg.png + fg/NNNN.png for the intro (0-2 s), last one is reused
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => { const out = process.argv[2]; fs.mkdirSync(`${out}/fg`, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.log('ERR', e.message)); await p.goto('file://' + path.resolve(__dirname, 'overlay.html')); await p.evaluate(() => window.ready);
  const grab = async (t, L, fn) => { const d = await p.evaluate(([t, L]) => { render(t, L); return document.getElementById('c').toDataURL('image/png'); }, [t, L]); fs.writeFileSync(fn, Buffer.from(d.split(',')[1], 'base64')); };
  await grab(0, 'bg', `${out}/bg.png`);
  for (let f = 0; f <= 60; f++) await grab(f / 30, 'fg', `${out}/fg/${String(f).padStart(4, '0')}.png`);
  await b.close(); })();
