// usage: node render.js <out_dir> <workers> [start_s] [end_s] [step(frames)]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const out = process.argv[2] || 'out', N = +(process.argv[3] || 4);
const FPS = 30;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const TLsrc = fs.readFileSync(path.join(__dirname, 'timeline.js'), 'utf8');
  const dur = +(TLsrc.match(/"duration":\s*([\d.]+)/) || [0, 10])[1];
  const s0 = +(process.argv[4] || 0), s1 = +(process.argv[5] || dur), step = +(process.argv[6] || 1);
  const f0 = Math.round(s0 * FPS), f1 = Math.round(s1 * FPS);
  const total = f1 - f0, per = Math.ceil(total / N);
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
  const t0 = Date.now();
  await Promise.all([...Array(N).keys()].map(async w => {
    const a = f0 + w * per, b = Math.min(f1, a + per); if (a >= b) return;
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
    await page.goto('file://' + path.join(__dirname, 'index.html'));
    await page.evaluate(() => window.ready);
    const seg = path.join(out, `seg_${String(w).padStart(2, '0')}.mp4`);
    const ff = step === 1 ? spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', seg], { stdio: ['pipe', 'inherit', 'inherit'] }) : null;
    await page.evaluate(t => window.render(t), a / FPS); await page.screenshot({ type: 'jpeg', quality: 50 });  // warm-up: first paint is blank
    for (let f = a; f < b; f += step) {
      await page.evaluate(t => window.render(t), f / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (ff) { if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
      else fs.writeFileSync(path.join(out, `f_${String(f).padStart(6, '0')}.jpg`), buf);
      if (w === 0 && (f - a) % 300 === 0) console.log(`w0 ${f - a}/${b - a} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    if (ff) { ff.stdin.end(); await new Promise(r => ff.on('close', r)); }
    await page.close();
  }));
  await browser.close();
  console.log('done', ((Date.now() - t0) / 1000).toFixed(1), 's');
})();
