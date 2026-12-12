// node ov.js FPS N worker nworkers [t1 t2 ...]  -> ov/{back,front}_%05d.png
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [fps, N, wi, nw] = process.argv.slice(2, 6).map(Number);
  const only = process.argv.slice(6).map(Number);
  fs.mkdirSync(__dirname + '/ov', { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + __dirname + '/ov.html', { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const frames = only.length ? only.map(t => Math.round(t * fps)) : [...Array(N).keys()].filter(i => i % nw === wi);
  for (const i of frames) {
    for (const L of ['back', 'front']) {
      await p.evaluate(([t, L]) => window.render(t, L), [i / fps, L]);
      await p.screenshot({ path: `${__dirname}/ov/${L}_${String(i).padStart(5, '0')}.png`, omitBackground: true });
    }
  }
  await b.close();
})();
