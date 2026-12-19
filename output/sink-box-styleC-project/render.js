// node render.js OUTDIR F0 F1 [layers] [frameList]
// Serves this folder over http (fonts from $FONT_DIR at /fonts/), renders overlay.html layers to transparent PNGs.
// Empty layers are skipped. Also writes OUTDIR/lens.json (magnifier geometry per frame for the compositor).
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = __dirname, FONT_DIR = process.env.FONT_DIR;
const OUT = process.argv[2], F0 = +process.argv[3], F1 = +process.argv[4];
const LAYERS = (process.argv[5] || 'front,plate,behind').split(',');
const LIST = process.argv[6] ? process.argv[6].split(',').map(Number) : null;
const WORKERS = +(process.env.WORKERS || 3);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.json': 'application/json' };

const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const p = u.startsWith('/fonts/') ? path.join(FONT_DIR, path.basename(u)) : path.join(ROOT, path.normalize(u));
  fs.readFile(p, (err, data) => {
    if (err) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); res.end(data);
  });
});

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  for (const l of LAYERS) fs.mkdirSync(path.join(OUT, l), { recursive: true });
  const frames = LIST || Array.from({ length: F1 - F0 + 1 }, (_, i) => F0 + i);
  const browser = await chromium.launch();
  const lens = {};
  const work = async (wi) => {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    page.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
    page.on('pageerror', e => console.error('pageerror:', e.message));
    await page.goto(`http://127.0.0.1:${port}/overlay.html`);
    await page.waitForFunction('window.READY === true || window.READY_ERR', null, { timeout: 60000 });
    const err = await page.evaluate('window.READY_ERR');
    if (err) throw new Error(err);
    for (let i = wi; i < frames.length; i += WORKERS) {
      const f = frames[i];
      for (const l of LAYERS) {
        const b64 = await page.evaluate(([f, l]) => window.renderFrame(f, l) ? document.getElementById('c').toDataURL('image/png').slice(22) : null, [f, l]);
        if (b64) fs.writeFileSync(path.join(OUT, l, String(f).padStart(4, '0') + '.png'), Buffer.from(b64, 'base64'));
      }
      const L = await page.evaluate(f => window.LENS_FN(f), f);
      if (L) lens[f] = L;
      if (wi === 0 && i % 60 === 0) console.log('frame', f);
    }
    await page.close();
  };
  await Promise.all(Array.from({ length: WORKERS }, (_, i) => work(i)));
  const lp = path.join(OUT, 'lens.json');
  const prev = fs.existsSync(lp) ? JSON.parse(fs.readFileSync(lp)) : {};
  fs.writeFileSync(lp, JSON.stringify(Object.assign(prev, lens)));
  await browser.close(); server.close();
})().catch(e => { console.error(e); process.exit(1); });
