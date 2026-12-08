// node render_gfx.js <timeline.json> <fontdir> <outdir> [from] [to] [step]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [tl, fontdir, out, from = '0', to = '1e9', step = '1'] = process.argv.slice(2);
  const D = JSON.parse(fs.readFileSync(tl, 'utf8'));
  const html = fs.readFileSync(path.join(__dirname, 'graphics.html'), 'utf8').replaceAll('FONTDIR', 'file://' + path.resolve(fontdir));
  const tmp = path.join(path.resolve(out), '_g.html');
  fs.mkdirSync(path.join(out, 'front'), { recursive: true }); fs.mkdirSync(path.join(out, 'back'), { recursive: true }); fs.mkdirSync(path.join(out, 'src'), { recursive: true });
  fs.writeFileSync(tmp, html);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + tmp);
  await p.evaluate(async d => { window.setData(d); await document.fonts.load('64px MorB'); await document.fonts.load('40px MorR'); await document.fonts.ready; }, D);
  const N = Math.round(D.total * D.fps), giantWin = D.g.giant;
  for (let n = +from; n < Math.min(N, +to); n += +step) {
    const t = n / D.fps;
    // which clip frame is under this output frame (the tail holds the last frame)
    let src = null;
    for (const sg of D.segs) if (t >= sg.start - 1e-6) src = { clip: sg.clip, ct: Math.min(sg.in + (t - sg.start), sg.out - 1 / D.fps) };
    for (const layer of ['front', 'back', 'src']) {
      if (layer === 'back' && !giantWin.some(([a, bb]) => t >= a - 0.05 && t <= bb + 0.05)) continue;
      const url = await p.evaluate(([t, l, s]) => window.render(t, l, s) ? document.getElementById('c').toDataURL('image/png') : null, [t, layer, src]);
      if (url) fs.writeFileSync(path.join(out, layer, String(n).padStart(5, '0') + '.png'), Buffer.from(url.split(',')[1], 'base64'));
    }
  }
  await b.close();
})();
