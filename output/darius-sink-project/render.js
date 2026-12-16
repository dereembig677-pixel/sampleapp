// usage: node render.js <outdir> <fps> <firstFrame> <lastFrame> [workerIndex workerCount]
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [out, fps, a, b] = [process.argv[2], +process.argv[3], +process.argv[4], +process.argv[5]];
  const wi = +(process.argv[6] || 0), wc = +(process.argv[7] || 1);
  for (const L of ['back', 'front']) fs.mkdirSync(`${out}/${L}`, {recursive: true});
  const br = await chromium.launch({args: ['--allow-file-access-from-files']});
  const p = await br.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => console.log('LOG', m.text()));
  await p.goto('file://' + path.resolve(__dirname, 'gfx.html')); await p.evaluate(() => window.ready);
  for (let f = a + wi; f <= b; f += wc) for (const L of ['back', 'front']) {
    const d = await p.evaluate(([t, L]) => { render(t, L); return document.getElementById('c').toDataURL('image/png'); }, [f / fps, L]);
    fs.writeFileSync(`${out}/${L}/${String(f).padStart(4, '0')}.png`, Buffer.from(d.split(',')[1], 'base64'));
  }
  await br.close();
})();
