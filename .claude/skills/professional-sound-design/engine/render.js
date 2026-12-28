#!/usr/bin/env node
/* Render a spec.json to MP4 (or stills). Needs: node, playwright + chromium, ffmpeg.
   node engine/render.js spec.json out.mp4 [--workers 4] [--from s --to s] [--stills 0.5,2,3.1] [--guides] [--audio mix.wav]
   Writes next to the output: <out>.cues.json (events for the sound pass) and <out>.boxes.json (layout, 5 fps, for QC). */
const fs = require('fs'), path = require('path'), http = require('http'), { spawn, execFileSync } = require('child_process');
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(execFileSync('npm', ['root', '-g']).toString().trim() + '/playwright')); }
const A = process.argv.slice(2), opt = n => { const i = A.indexOf('--' + n); return i < 0 ? null : (A[i + 1] && !A[i + 1].startsWith('--') ? A[i + 1] : true); };
if (A.length < 2) { console.error('usage: render.js spec.json out.mp4 [options]'); process.exit(2); }
const specPath = path.resolve(A[0]), out = path.resolve(A[1]), root = path.dirname(specPath), eng = __dirname;
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8')); const FPS = spec.fps || 30;
/* word-linked timing: scene.w = index of the word that starts it (cut lands `lead` s before the word);
   any "@12" or "@12+0.2" inside a scene = when word 12 is spoken, relative to that scene; page.w = first spoken word of the page. */
if (spec.words) { const wf = path.isAbsolute(spec.words) ? spec.words : path.join(root, spec.words); const wj = JSON.parse(fs.readFileSync(wf, 'utf8')); const W = wj.words || wj; const at = i => { if (!W[i]) throw new Error('word index out of range: ' + i); return W[i].s; }; const lead = spec.lead ?? .06;
  spec.scenes.forEach((s, i) => { if (s.w != null) s.t0 = i ? Math.max(0, at(s.w) - (s.lead ?? lead)) : 0; s.t0 = Math.round(s.t0 * FPS) / FPS; }); spec.scenes.forEach((s, i) => { const n = spec.scenes[i + 1]; if (n) s.t1 = n.t0; else if (s.t1 == null) s.t1 = spec.duration || W[W.length - 1].e + .4; });
  const res = (o, t0) => { for (const k in o) { const v = o[k]; if (typeof v === 'string') { const m = v.match(/^@(\d+)([+-][\d.]+)?$/); if (m) o[k] = Math.max(0, +(at(+m[1]) + (+m[2] || 0) - t0).toFixed(3)); } else if (v && typeof v === 'object') res(v, t0); } };
  spec.scenes.forEach(s => { [...(s.pages || []), ...(s.head || []), ...(s.foot || [])].forEach(p => { if (p.w != null) { const n = (p.text || '').split('|').join(' ').trim().split(/\s+/).length; p.times = Array.from({ length: n }, (_, k) => +(Math.max(0, at(Math.min(p.w + k, W.length - 1)) - s.t0 - (p.early ?? .05))).toFixed(3)); if (p.at == null) p.at = p.times[0]; } }); res(s, s.t0); }); }
spec.scenes.forEach((s, i) => { if (!(s.t1 > s.t0)) throw new Error(`scene ${i} (${s.type}) has no length: ${s.t0} -> ${s.t1}`); }); const dur = spec.duration || Math.max(...spec.scenes.map(s => s.t1));
if (opt('guides')) spec.guides = true;
const abs = p => path.isAbsolute(p) ? p : path.join(root, p);
const ff = a => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a], { stdio: ['ignore', 'ignore', 'inherit'] });
const styleFiles = [].concat(spec.scenesFile || []).map(p => [abs(p), path.join(eng, '..', 'scenes', path.basename(p))].find(q => fs.existsSync(q)) || (() => { throw new Error('scenes file not found: ' + p); })());
fs.mkdirSync(path.dirname(out), { recursive: true }); const work = fs.mkdtempSync(path.join(path.dirname(out), '.render-'));

/* 1. footage -> jpeg frames in the ranges that are used */
const isVid = p => /\.(mp4|mov|mkv|webm|m4v)$/i.test(p); const foot = {}, assets = {};
for (const [k, v] of Object.entries(spec.footage || {})) { const f = typeof v === 'string' ? { file: v } : v; const p = abs(f.file); if (!fs.existsSync(p)) throw new Error('footage not found: ' + p);
  if (!isVid(p)) { assets[k] = p; continue; }
  const d = path.join(work, k); fs.mkdirSync(d); foot[k] = { dir: d, off: f.offset || 0, loop: !!f.loop, local: !!f.local, alpha: /\.webm$/i.test(p) };
  ff(['-i', p, '-t', String((f.local ? Math.max(...spec.scenes.map(s => s.t1 - s.t0 + (s.srcIn || 0))) : dur) + (f.offset || 0) + .2), '-vf', `fps=${FPS},scale='if(gt(a,9/16),-2,1080)':'if(gt(a,9/16),1920,-2)'`, ...(foot[k].alpha ? [] : ['-q:v', '2']), path.join(d, foot[k].alpha ? '%05d.png' : '%05d.jpg')]);
  foot[k].ext = foot[k].alpha ? '.png' : '.jpg'; foot[k].n = fs.readdirSync(d).length; }

/* 2. tiny local server so the canvas stays readable */
const types = { '.js': 'text/javascript', '.html': 'text/html', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webp': 'image/webp' };
const files = { '/core.js': path.join(eng, 'core.js') }; styleFiles.forEach((f, i) => files[`/style${i}.js`] = f); Object.entries(assets).forEach(([k, p]) => files['/asset/' + encodeURIComponent(k)] = p);
const fontCss = fs.readdirSync(path.join(eng, 'fonts')).filter(f => f.endsWith('.woff2')).map(f => { files['/font/' + f] = path.join(eng, 'fonts', f); const m = f.match(/^(.+?)-(latin|arabic)-(\d+)-(normal|italic)/); const fam = { 'inter-tight': 'Inter Tight', 'playfair-display': 'Playfair Display', vazirmatn: 'Vazirmatn' }[m[1]] || m[1]; const ur = m[2] === 'arabic' ? 'unicode-range:U+0600-06FF,U+0750-077F,U+200C-200E,U+FB50-FDFF,U+FE70-FEFC;' : ''; return `@font-face{font-family:"${fam}";font-weight:${m[3]};font-style:${m[4]};src:url(/font/${f}) format("woff2");${ur}}`; }).join('\n');
const icons = fs.readdirSync(path.join(eng, 'icons')).filter(f => f.endsWith('.svg')); icons.forEach(f => files['/icon/' + f] = path.join(eng, 'icons', f));
(spec.fontFiles || []).forEach((f, i) => files['/uf/' + i] = abs(f.file));
const userFonts = (spec.fontFiles || []).map((f, i) => `@font-face{font-family:"${f.family}";font-weight:${f.weight || 400};font-style:${f.style || 'normal'};src:url(/uf/${i});}`).join('\n');
const html = `<!doctype html><meta charset=utf-8><style>${fontCss}\n${userFonts}\nbody{margin:0}</style><canvas id=c width=1080 height=1920></canvas><script src=/core.js></script>${styleFiles.map((_, i) => `<script src=/style${i}.js></script>`).join('')}`;
const srv = http.createServer((q, r) => { const u = q.url.split('?')[0]; if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end(html); } let p = files[u]; const m = u.match(/^\/f\/([^/]+)\/(\d+)$/); if (m && foot[decodeURIComponent(m[1])]) { const f = foot[decodeURIComponent(m[1])]; p = path.join(f.dir, m[2].padStart(5, '0') + f.ext); } if (!p || !fs.existsSync(p)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', types[path.extname(p).toLowerCase()] || 'application/octet-stream'); fs.createReadStream(p).pipe(r); });

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const url = `http://127.0.0.1:${srv.address().port}/`; const br = await chromium.launch();
  const open = async () => { const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } }); pg.on('console', m => { if (/^WARN/.test(m.text())) console.error(m.text()); }); pg.on('pageerror', e => { console.error('page error:', e.message); process.exitCode = 1; }); await pg.goto(url);
    await pg.evaluate(async ([spec, foot, assets, icons]) => { J.FPS = spec.fps || 30; J.theme = spec.theme || {}; J.lang = spec.lang || 'en'; J.rtl = /^(fa|ar|he|ur)/.test(J.lang); const load = (k, u) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { J.img[k] = i; ok(); }; i.onerror = () => no(new Error('cannot load ' + k)); i.src = u; }); await Promise.all([...icons.map(f => load('icon:' + f.replace('.svg', ''), '/icon/' + f)), ...assets.map(k => load('asset:' + k, '/asset/' + encodeURIComponent(k)))]); await Promise.all([...document.fonts].map(f => f.load().catch(() => { throw new Error('font failed ' + f.family); }))); J.footage = foot;
      /* parse text shorthand once: page.text -> page.lines */
      for (const s of spec.scenes) for (const p of [...(s.pages || []), ...(s.head || []), ...(s.foot || [])]) if (!p.lines) p.lines = J.parse(p.text, p.at, p.times, p.step);
      window.SPEC = spec; window.ctx = document.getElementById('c').getContext('2d');
      window.go = async t => { const f = Math.round(t * J.FPS), S = spec.scenes, a = S.find(s => t >= s.t0 - 1e-6 && t < s.t1 - 1e-6) || S[S.length - 1]; const need = new Set([a.src || 'speaker']); (function dig(o) { for (const v of Object.values(o)) { if (typeof v === 'string') { if (J.footage[v]) need.add(v); } else if (v && typeof v === 'object') dig(v); } })(a); await Promise.all([...need].filter(k => J.footage[k]).map(k => { const F = J.footage[k]; let n = (F.local ? Math.round((t - a.t0) * J.FPS) + Math.round((a.srcIn || 0) * J.FPS) : f) + Math.round(F.off * J.FPS); if (n >= F.n && !F.loop && !F.warned) { F.warned = 1; console.log('WARN footage "' + k + '" ends before ' + t.toFixed(2) + ' s: the last frame is held'); } n = F.loop ? n % F.n : Math.min(n, F.n - 1); return new Promise((ok, no) => { const i = new Image(); i.onload = () => { F.current = i; ok(); }; i.onerror = () => no(new Error('frame ' + k + ' ' + n)); i.src = `/f/${encodeURIComponent(k)}/${n + 1}`; }); })); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none'; ctx.globalCompositeOperation = 'source-over'; J.frame(ctx, spec, f / J.FPS); };
      window.shot = async (t, png) => { await go(t); return document.getElementById('c').toDataURL(png ? 'image/png' : 'image/jpeg', .96); }; }, [spec, foot, Object.keys(assets), icons]); return pg; };
  const buf = d => Buffer.from(d.slice(d.indexOf(',') + 1), 'base64'); const stem = out.replace(/\.[^.]+$/, '');
  const p0 = await open(); fs.writeFileSync(stem + '.cues.json', JSON.stringify(await p0.evaluate(() => J.cues(SPEC)), null, 1));
  if (opt('stills')) { for (const t of String(opt('stills')).split(',').map(Number)) { const f = `${stem}-${t.toFixed(2)}.png`; fs.writeFileSync(f, buf(await p0.evaluate(t => shot(t, true), t))); console.log(f); } }
  else {
    const a = Math.round((+opt('from') || 0) * FPS), b = Math.round((opt('to') ? +opt('to') : dur) * FPS), W = Math.max(1, Math.min(+opt('workers') || 4, Math.ceil((b - a) / 20))), step = Math.ceil((b - a) / W); const boxes = [];
    await Promise.all(Array.from({ length: W }, async (_, w) => { const pg = w ? await open() : p0; const s = a + w * step, e = Math.min(b, s + step); const enc = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-threads', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '30000', path.join(work, `seg${w}.mp4`)], { stdio: ['pipe', 'ignore', 'inherit'] }); const done = new Promise(r => enc.on('close', r));
      for (let f = s; f < e; f++) { const t = f / FPS; const d = buf(await pg.evaluate(t => shot(t), t)); if (f % 6 === 0) boxes.push({ t: +t.toFixed(3), boxes: await pg.evaluate(() => J.boxes) }); if (!enc.stdin.write(d)) await new Promise(r => enc.stdin.once('drain', r)); } enc.stdin.end(); if (await done) throw new Error('encoder failed'); }));
    fs.writeFileSync(stem + '.boxes.json', JSON.stringify(boxes.sort((x, y) => x.t - y.t)));
    fs.writeFileSync(path.join(work, 'l.txt'), Array.from({ length: W }, (_, w) => `file 'seg${w}.mp4'`).join('\n')); const au = opt('audio') || (spec.audio && abs(spec.audio));
    ff(['-f', 'concat', '-safe', '0', '-i', path.join(work, 'l.txt'), ...(au ? ['-i', String(au), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-t', String((b - a) / FPS)] : []), '-c:v', 'copy', '-movflags', '+faststart', out]); console.log(out);
  }
  await br.close(); srv.close(); fs.rmSync(work, { recursive: true, force: true });
})().catch(e => { console.error(e); fs.rmSync(work, { recursive: true, force: true }); process.exit(1); });
