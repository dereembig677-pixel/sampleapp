// node ov2.js FPS i0 i1 outdir [--times t...]  -> outdir/{front,back}_%05d.png
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const a = process.argv.slice(2); const fps = +a[0];
  let frames; const dir = a[3];
  if (a[4] === '--times') frames = a.slice(5).map(t => Math.round(+t * fps)); else frames = [...Array(+a[2] - +a[1]).keys()].map(k => k + +a[1]);
  fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + __dirname + '/ov2.html', { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  for (const i of frames) {
    const t = i / fps, n = String(i).padStart(5, '0');
    if (t < 12.5 && await p.evaluate(t => window.render(t, 'back'), t))
      await p.screenshot({ path: `${dir}/back_${n}.png`, omitBackground: true });
    await p.evaluate(t => window.render(t, 'front'), t);
    await p.screenshot({ path: `${dir}/front_${n}.png`, omitBackground: true });
  }
  await b.close();
})();
