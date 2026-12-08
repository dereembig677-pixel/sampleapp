const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [html, fontdir, out] = process.argv.slice(2);
  const tmp = out + '/_t.html'; fs.writeFileSync(tmp, fs.readFileSync(html, 'utf8').replaceAll('FONTDIR', 'file://' + fontdir));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + tmp); await p.evaluate(async () => { await document.fonts.load('42px MorB'); });
  for (const m of ['bg', 'mask_after', 'mask_before']) {
    const u = await p.evaluate(m => { window.draw(m); return document.getElementById('c').toDataURL('image/png'); }, m);
    fs.writeFileSync(`${out}/${m}.png`, Buffer.from(u.split(',')[1], 'base64'));
  }
  await b.close();
})();
