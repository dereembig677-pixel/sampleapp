// usage: node render.js <outdir> <firstOutFrame> <lastOutFrame> [workerIndex workerCount] [samples]
// Maps each OUTPUT frame to SOURCE time through edl.json, renders gfx.html with motion blur
// (sub-frame samples over a 180-degree shutter, kept inside the segment), writes outdir/{back,front}/NNNN.png.
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const FPS = 30;
const edl = JSON.parse(fs.readFileSync(path.join(__dirname, 'edl.json')));
let o = 0; edl.segments.forEach((s, k) => { const nx = edl.segments[k + 1]; s.out = o; s.dur = s.end - s.src; s.vstart = o - (s.vlead || 0); s.v1 = s.end - (nx ? (nx.vlead || 0) : 0); o += s.dur; });
const NOUT = Math.round(o * FPS);
const BACK = [[2.4, 3.9], [6.2, 7.9], [28.267, 30.36]];       // source windows where the back layer has content
function seg(t){ let c = edl.segments[0]; for (const s of edl.segments){ if (t >= s.vstart - 1e-6) c = s; else break; } return c; }
function samples(n, k){
  const t = n / FPS, s = seg(t), base = s.src + (t - s.out), lo = s.src - (s.vlead || 0), hi = s.v1 - 1e-3;
  if (k <= 1) return [base];
  const r = []; for (let i = 0; i < k; i++){ const d = ((i + 0.5) / k - 0.5) * 0.5 / FPS; r.push(Math.min(hi, Math.max(lo, base + d))); }
  return r;
}
(async () => {
  const out = process.argv[2], a = +process.argv[3], b = Math.min(+process.argv[4], NOUT - 1);
  const wi = +(process.argv[5] || 0), wc = +(process.argv[6] || 1), K = +(process.argv[7] || 4);
  for (const L of ['back', 'front']) fs.mkdirSync(`${out}/${L}`, {recursive: true});
  const br = await chromium.launch({args: ['--allow-file-access-from-files']});
  const p = await br.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + path.resolve(__dirname, 'gfx.html')); await p.evaluate(() => window.ready);
  for (let n = a + wi; n <= b; n += wc){
    const sm = samples(n, K), mid = sm[Math.floor(sm.length / 2)];
    for (const L of ['back', 'front']){
      if (L === 'back' && !BACK.some(([x, y]) => mid >= x - 0.05 && mid < y)) continue;
      const d = await p.evaluate(([sm, L, n]) => { renderMB(sm, L, n); return document.getElementById('c').toDataURL('image/png'); }, [sm, L, n]);
      fs.writeFileSync(`${out}/${L}/${String(n).padStart(4, '0')}.png`, Buffer.from(d.split(',')[1], 'base64'));
    }
    if (n % 60 < wc) console.log('frame', n);
  }
  await br.close();
})();
