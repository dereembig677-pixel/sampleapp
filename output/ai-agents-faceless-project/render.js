// Renders engine.html frames [startFrame, endFrame) to an MP4 chunk via ffmpeg.
// usage: node render.js timeline.json out.mp4 startFrame endFrame [fps]
// or:    node render.js timeline.json still.png --still <seconds>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [tlPath, out, a, b, fpsArg] = process.argv.slice(2);
  const tl = JSON.parse(fs.readFileSync(tlPath, 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto('file://' + path.resolve(__dirname, 'engine.html'));
  await page.evaluate(async (j) => { await window.ready; window.setTimeline(j); }, tl);
  if (a === '--still') {
    const ts = b.split(',').map(Number);
    for (let i = 0; i < ts.length; i++) {
      await page.evaluate((t) => window.render(t), ts[i]);
      const f = ts.length > 1 ? out.replace(/\.png$/, `_${ts[i].toFixed(1)}.png`) : out;
      await (await page.$('canvas')).screenshot({ path: f });
    }
    await browser.close(); return;
  }
  const fps = Number(fpsArg || 30), s = Number(a), e = Number(b);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = s; f < e; f++) {
    const url = await page.evaluate((t) => { window.render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95); }, f / fps);
    const buf = Buffer.from(url.split(',')[1], 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - s) % 300 === 0) console.error(`[${path.basename(out)}] ${f - s}/${e - s}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
})();
