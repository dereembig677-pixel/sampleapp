/* Joseph-course engine: deterministic canvas drawing library.
   Everything is a pure function of time, so any frame can be rendered alone.
   All motion decelerates (no overshoot, no bounce) and is timed from frame-by-frame measurements
   of the course edits (see references/measured-timings.md in each style skill). */
(function () {
const J = window.J = { W: 1080, H: 1920, FPS: 30, scenes: {}, events: {}, img: {}, boxes: [], theme: {}, lang: 'en' };

/* ---------- time ---------- */
const clamp = J.clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lin = J.lin = (t, a, b) => b <= a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a));
const out3 = J.out3 = p => 1 - Math.pow(1 - p, 3);
const out5 = J.out5 = p => 1 - Math.pow(1 - p, 5);
const inOut = J.inOut = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
J.in3 = p => p * p * p;
J.prog = (t, a, d, e = out3) => e(lin(t, a, a + d));
const mix = J.mix = (a, b, p) => a + (b - a) * p;
const rnd = J.rnd = (a, b = 0) => { const x = Math.sin(a * 127.1 + b * 311.7 + 74.7) * 43758.5453; return x - Math.floor(x); };

/* measured timings, seconds */
J.T = { word: .27, glitch: .45, panIn: .23, panOut: .067, selFlicker: .17, selGrow: .24, underline: .40, titleLine: .85, titleGap: .43, rise: .38, line: .22, camSettle: .33 };

/* ---------- colour ---------- */
J.rgba = (hex, a = 1) => { const h = hex.replace('#', ''); const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };
J.lerpHex = (a, b, p) => { const f = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const A = f(a), B = f(b); return '#' + A.map((v, i) => Math.round(mix(v, B[i], p)).toString(16).padStart(2, '0')).join(''); };

/* ---------- canvases ---------- */
const cv = J.cv = (w = J.W, h = J.H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const cache = {};
J.memo = (k, f) => cache[k] || (cache[k] = f());
const scratch = {};
J.tmp = (name, w = J.W, h = J.H) => { let c = scratch[name]; if (!c || c.width !== w || c.height !== h) c = scratch[name] = cv(w, h); const x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.filter = 'none'; x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, w, h); return [c, x]; };
/* cheap large blur: downscale, blur small, upscale */
J.blurCanvas = (src, r, name = 'bl') => { const k = r > 6 ? 6 : 2; const [s, sx] = J.tmp(name + 's' + k, Math.ceil(J.W / k), Math.ceil(J.H / k)); sx.filter = `blur(${r / k}px)`; sx.drawImage(src, 0, 0, s.width, s.height); return s; };

/* ---------- grounds and textures ---------- */
J.noise = (seed = 1, size = 512, lo = 0, hi = 255) => J.memo(`n${seed}-${size}-${lo}-${hi}`, () => { const c = cv(size, size), x = c.getContext('2d'), d = x.createImageData(size, size); let s = seed * 9301 + 49297; for (let i = 0; i < d.data.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = lo + (s / 0x7fffffff) * (hi - lo); d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); return c; });
const tile = (x, c, a, op, sc = 1) => { x.save(); x.globalAlpha = a; x.globalCompositeOperation = op; x.scale(sc, sc); x.fillStyle = x.createPattern(c, 'repeat'); x.fillRect(0, 0, J.W / sc, J.H / sc); x.restore(); };
J.grain = (x, a = .06, seed = 1, sc = 1.5) => tile(x, J.noise(seed), a, 'overlay', sc);
J.cloth = (x, a = .22) => { const c = J.memo('cloth', () => { const c = cv(240, 240), g = c.getContext('2d'); g.fillStyle = '#808080'; g.fillRect(0, 0, 240, 240); for (let i = 0; i < 240; i += 3) { g.fillStyle = `rgba(0,0,0,${.12 + .3 * rnd(i)})`; g.fillRect(i, 0, 1, 240); g.fillStyle = `rgba(255,255,255,${.1 + .3 * rnd(i, 2)})`; g.fillRect(0, i, 240, 1); } return c; }); tile(x, c, a, 'overlay', 1); J.grain(x, a * .5, 5, 2); };
J.halftone = (x, col = '#000000', a = .10, gap = 14, r = 2.4) => { const c = J.memo(`ht${col}${gap}${r}`, () => { const c = cv(gap, gap), g = c.getContext('2d'); g.fillStyle = col; g.beginPath(); g.arc(gap / 2, gap / 2, r, 0, 7); g.fill(); return c; }); /* dots fade out in the middle so they never sit under the subject */
  const m = J.memo(`htm${col}${gap}${r}`, () => { const k = cv(), g = k.getContext('2d'); g.fillStyle = g.createPattern(c, 'repeat'); g.fillRect(0, 0, J.W, J.H); g.globalCompositeOperation = 'destination-out'; const rg = g.createRadialGradient(540, 900, 120, 540, 900, 1050); rg.addColorStop(0, 'rgba(0,0,0,1)'); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(0, 0, J.W, J.H); return k; });
  x.save(); x.globalAlpha = a; x.drawImage(m, 0, 0); x.restore(); };
J.grid = (x, col = '#000000', a = .06, step = 120, w = 1.5) => { x.save(); x.strokeStyle = J.rgba(col, a); x.lineWidth = w; x.beginPath(); for (let i = step / 2; i < J.W; i += step) { x.moveTo(i, 0); x.lineTo(i, J.H); } for (let i = step / 2; i < J.H; i += step) { x.moveTo(0, i); x.lineTo(J.W, i); } x.stroke(); x.restore(); };
J.vignette = (x, a = .5, col = '#000000', inner = .45) => { const g = x.createRadialGradient(540, 960, 1100 * inner, 540, 960, 1250); g.addColorStop(0, J.rgba(col, 0)); g.addColorStop(1, J.rgba(col, a)); x.fillStyle = g; x.fillRect(0, 0, J.W, J.H); };
/* soft cast shadow of an out-of-frame plant/blind: depth on a flat ground */
J.castOverlay = (x, a = .10) => { const c = J.memo('cast', () => { const c = cv(), g = c.getContext('2d'); g.filter = 'blur(46px)'; g.fillStyle = '#000'; g.translate(-120, -200); g.rotate(.5); for (let i = 0; i < 6; i++) g.fillRect(200 + i * 330, -900, 120 + 40 * rnd(i, 9), 3600); return c; }); x.save(); x.globalAlpha = a; x.drawImage(c, 0, 0); x.restore(); };
/* grounds: paper | dark | blue | kdark | kwhite | tint */
J.ground = (x, kind, th = J.theme) => {
  const c = J.memo('ground-' + kind + JSON.stringify(th.palette || {}), () => {
    const c = cv(), g = c.getContext('2d'), p = th.palette || {}; const fill = (a, b, d) => { const l = g.createLinearGradient(0, 0, J.W * .4, J.H); l.addColorStop(0, a); l.addColorStop(.5, b); l.addColorStop(1, d); g.fillStyle = l; g.fillRect(0, 0, J.W, J.H); };
    if (kind === 'paper') { fill('#F6F5F3', '#F2F1EF', '#E9E8E6'); J.halftone(g, '#000000', .16, 15, 2); J.cloth(g, .10); }
    else if (kind === 'kwhite') { fill('#EDEDEB', '#E6E6E3', '#DEDEDA'); J.halftone(g, '#000000', .14, 18, 2); J.grid(g, '#000000', .045, 135); }
    else if (kind === 'kdark') { fill('#141416', '#0E0E10', '#0A0A0B'); J.halftone(g, '#FFFFFF', .13, 22, 1.8); J.vignette(g, .6); }
    else if (kind === 'dark') { fill('#1E1E1F', '#161617', '#111112'); J.cloth(g, .34); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${.012 + .02 * rnd(i)})`; g.fillRect(0, i * 49, J.W, 1.5); } J.vignette(g, .55); }
    else if (kind === 'blue') { const b = p.vibrant || '#0B35F0'; g.fillStyle = b; g.fillRect(0, 0, J.W, J.H); J.cloth(g, .4); J.vignette(g, .35, '#000022'); }
    else if (kind === 'cast') { fill(p.light || '#F7F2EC', J.lerpHex(p.light || '#F7F2EC', '#FFFFFF', .5), J.lerpHex(p.light || '#F7F2EC', p.vibrant || '#C17246', .10)); J.grid(g, '#000000', .035, 135); J.castOverlay(g, .07); J.grain(g, .05, 3); }
    else { fill(p.light || '#F6EBE2', J.lerpHex(p.light || '#F6EBE2', '#FFFFFF', .55), J.lerpHex(p.light || '#F6EBE2', p.vibrant || '#C17246', .14)); J.grain(g, .06, 3); }
    return c;
  }); x.drawImage(c, 0, 0);
};

/* ---------- text ---------- */
const FAM = { sans: '"Inter Tight","Vazirmatn",sans-serif', serif: '"Playfair Display","Vazirmatn",serif', fa: '"Vazirmatn",sans-serif' };
J.isRTL = s => /[\u0600-\u06FF]/.test(s);
J.font = (x, o) => { const fam = o.family === 'serif' && !J.rtl ? FAM.serif : (J.rtl ? FAM.fa : (J.theme.fonts && J.theme.fonts.sans ? `"${J.theme.fonts.sans}",` : '') + FAM.sans); const it = o.family === 'serif' && !J.rtl ? 'italic ' : ''; x.font = `${it}${o.weight || 400} ${o.size}px ${fam}`; x.letterSpacing = J.rtl ? '0px' : `${(o.track ?? -.045) * o.size}px`; x.direction = J.rtl ? 'rtl' : 'ltr'; x.textBaseline = 'alphabetic'; };
J.width = (x, s, o) => { J.font(x, o); return x.measureText(s).width; };
/* layout boxes for QC, in frame pixels (the current camera transform is applied; off-frame items are skipped) */
const box = (kind, X, Y, W, H, extra) => { if (J._cx && J._cx.globalAlpha < .6) return; const m = J._cx ? J._cx.getTransform() : { a: 1, d: 1, e: 0, f: 0 }; const b = { kind, x: Math.round(X * m.a + m.e), y: Math.round(Y * m.d + m.f), w: Math.round(W * m.a), h: Math.round(H * m.d), ...extra }; if (b.x < J.W && b.y < J.H && b.x + b.w > 0 && b.y + b.h > 0) J.boxes.push(b); };
/* one run of text at its left edge */
J.run = (x, s, X, Y, o) => { x.save(); J.font(x, o); x.textAlign = 'left'; if (J.rtl) { x.direction = 'rtl'; x.textAlign = 'left'; } x.globalAlpha *= (o.alpha ?? 1); if (o.blur > .3) x.filter = `blur(${o.blur.toFixed(1)}px)`; if (o.glow) { x.shadowColor = J.rgba(o.glowCol || (typeof o.color === 'string' && o.color[0] === '#' ? o.color : '#ffffff'), .55); x.shadowBlur = o.glow; } else if (o.shadow) { x.shadowColor = 'rgba(0,0,0,.45)'; x.shadowBlur = 18; x.shadowOffsetY = 4; }
  let f = o.color; if (o.grad) { const g = x.createLinearGradient(X, Y - o.size * .75, X + x.measureText(s).width, Y); g.addColorStop(0, o.grad[0]); g.addColorStop(1, o.grad[1]); f = g; } x.fillStyle = f; x.fillText(s, X, Y); x.restore(); };

/* The caption/title block used everywhere: a stack of lines, each line = words with their own time.
   lines:[{words:[{w,s}], role:'light'|'special'|'serif'|'pill'|'bold', size, align}]
   o:{x,y (centre), maxW, align, anim, on:'dark'|'light', gap, out}
   Filler lines are aligned to the edges of the widest line (the "tucked" look). */
J.roles = on => { const p = J.theme.palette || {}; const D = on === 'dark'; return {
  light: { weight: 400, color: D ? '#F3F3F3' : '#1A1A1A', ratio: 1 }, thin: { weight: 300, color: D ? '#F3F3F3' : '#3A3A3A', ratio: 1 },
  bold: { weight: 700, color: D ? '#FFFFFF' : '#111111' }, special: { weight: 700, color: D ? (p.special || p.vibrant || '#FFFFFF') : (p.rich || '#111111'), grad: D ? p.grad : null, glow: D ? 16 : 0 },
  serif: { weight: 800, family: 'serif', color: D ? (p.special || '#FFFFFF') : (p.vibrant || p.rich || '#111111'), glow: D ? 14 : 0 },
  pill: { weight: 600, color: '#FFFFFF', pill: p.rich || p.vibrant || '#111111' } }; };
J.stack = (x, lines, t, o = {}) => {
  const R = J.roles(o.on || 'dark'); if (o.onAccent) for (const k of ['special', 'serif']) Object.assign(R[k], { color: '#FFFFFF', grad: null, glow: 0 }); const maxW = o.maxW || 720, cx = o.x ?? 540, anim = o.anim || 'blur';
  const L = lines.map(l => { const r = { ...R[l.role || 'light'], ...l }; r.size = l.size || (l.role && l.role !== 'light' && l.role !== 'thin' ? 104 : 46); const txt = l.words.map(w => w.w).join(' '); r.ws = k => l.words.map(w => w.role ? { ...r, ...R[w.role], glow: R[w.role].glow, pill: r.pill, size: r.size * k * (w.scale || (J.rtl ? 1.3 : 1.62)) } : { ...r, size: r.size * k }); const meas = k => { const st = r.ws(k); return l.words.reduce((a, w, i) => a + J.width(x, w.w, st[i]), 0) + J.width(x, ' ', { ...r, size: r.size * k }) * (l.words.length - 1); }; const mixed = l.words.some(w => w.role); let w = mixed ? meas(1) : J.width(x, txt, r); const lim = maxW - (r.pill ? 60 : 0); if (w > lim) { r.size *= lim / w; w = mixed ? meas(1) : J.width(x, txt, r); } r.txt = txt; r.st = mixed ? r.ws(1) : null; r.tall = mixed ? 1.45 : 1; r.w = w + (r.pill ? 56 : 0); return r; });
  const widest = Math.max(...L.map(l => l.w)); const gapOf = (a, b) => o.gap ?? 0;
  let hs = L.map(l => l.size * (l.pill ? 1.5 : (J.rtl ? 1.38 : l.size > 70 ? .92 : 1.12) * l.tall)), tot = hs.reduce((a, b) => a + b, 0) + (o.gap || 0) * (L.length - 1), y = (o.y ?? 1060) - tot / 2;
  const al = o.align || 'center', left = al === 'left' ? cx : al === 'right' ? cx - widest : cx - widest / 2; let last = 0;
  L.forEach((l, i) => {
    const a = l.align || 'center'; let X = a === 'left' ? left : a === 'right' ? left + widest - l.w : left + (widest - l.w) / 2; const base = y + hs[i] * .5 + l.size * (J.rtl ? .28 : .355); const x0 = X, first = l.words[0].s;
    const outA = o.out ? 1 - lin(t, o.out, o.out + .1) : 1;
    if (t >= first - .001 && outA > 0) { J._cx = x; box('text', x0, y, l.w, hs[i], { text: l.txt, size: Math.round(l.size), role: l.role || 'light' }); }
    if (l.pill && t >= first) { const p = J.prog(t, first, .22); x.save(); x.globalAlpha *= p * outA; x.fillStyle = l.pill; J.rr(x, X, y + 4 + (1 - p) * 10, l.w, hs[i] - 8, Math.min(24, hs[i] * .24)); x.fill(); x.restore(); X += 28; }
    const sp = J.width(x, ' ', l); let cur = J.rtl ? X + (l.w - (l.pill ? 56 : 0)) : X;
    l.words.forEach((w, k) => {
      const S = l.st ? l.st[k] : l, ww = J.width(x, w.w, S); let wx; if (J.rtl) { cur -= ww; wx = cur; cur -= sp; } else { wx = cur; cur += ww + sp; }
      if (t < w.s) return; last = Math.max(last, w.s); const c = { ...S }; const mode = l.anim || anim;
      if (mode === 'glitch' && !J.rtl) { const p = lin(t, w.s, w.s + J.T.glitch); let gx = wx; [...w.w].forEach((ch, n) => { const f = Math.floor(t * J.FPS + .001), r = rnd(f, n * 7 + k * 31 + i); const th = Math.pow(p, .7) * 1.35; const a = p >= 1 ? 1 : r < th ? (r < th * .75 ? 1 : .4) : 0; const pre = J.width(x, w.w.slice(0, n), S); if (a) J.run(x, ch, wx + pre, base, { ...c, alpha: a * outA, grad: null, color: S.grad ? J.lerpHex(S.grad[0], S.grad[1], clamp((wx + pre - x0) / l.w)) : S.color }); }); }
      else if (mode === 'glitch') { const f = Math.floor(t * J.FPS + .001), p = lin(t, w.s, w.s + .3); J.run(x, w.w, wx, base, { ...c, alpha: (p >= 1 || rnd(f, k) < p + .25 ? 1 : .25) * outA }); }
      else if (mode === 'write' && !J.rtl) { [...w.w].forEach((ch, n) => { const p = lin(t, w.s + n * .022, w.s + n * .022 + .16); if (p > 0) J.run(x, ch, wx + J.width(x, w.w.slice(0, n), S), base, { ...c, alpha: p * outA, blur: (1 - p) * 5 }); }); }
      else if (mode === 'none') J.run(x, w.w, wx, base, { ...c, alpha: outA });
      else { const p = J.prog(t, w.s, J.T.word); J.run(x, w.w, wx, base + (1 - p) * S.size * .22, { ...c, alpha: lin(t, w.s, w.s + .17) * outA, blur: (1 - p) * Math.min(11, S.size * .12) }); }
    }); y += hs[i] + gapOf(l);
  });
  return { left, width: widest, top: (o.y ?? 1060) - tot / 2, height: tot };
};
/* soft left-to-right write-on (Kallaway titles). RTL text wipes right to left. */
J.wipe = (x, s, cx, y, o, t, t0, d = J.T.titleLine) => { if (t < t0) return; const [c, g] = J.tmp('wipe', J.W, 260); const w = J.width(g, s, o), X = cx - w / 2; J.run(g, s, X, 160, o); const p = lin(t, t0, t0 + d) ; if (p < 1) { const soft = 150, e = J.rtl ? X + w + soft - p * (w + soft * 2) : X - soft + p * (w + soft * 2); const m = g.createLinearGradient(e - soft, 0, e + soft, 0); m.addColorStop(J.rtl ? 1 : 0, 'rgba(0,0,0,1)'); m.addColorStop(J.rtl ? 0 : 1, 'rgba(0,0,0,0)'); g.globalCompositeOperation = 'destination-in'; g.fillStyle = m; g.fillRect(0, 0, J.W, 260); } x.drawImage(c, 0, y - 160); box('text', X, y - o.size * .8, w, o.size, { text: s, size: Math.round(o.size), role: 'title' }); return { x: X, w }; };
J.label = (x, s, cx, y, o) => { const w = J.width(x, s, o); const X = o.align === 'left' ? cx : o.align === 'right' ? cx - w : cx - w / 2; J.run(x, s, X, y, o); J._cx = x; if ((o.alpha ?? 1) > .5) box('text', X, y - o.size * .8, w, o.size, { text: s, size: Math.round(o.size), role: 'label' }); return w; };

/* ---------- shapes ---------- */
J.rr = (x, X, Y, W, H, r) => { x.beginPath(); x.roundRect(X, Y, W, H, Math.max(0, Math.min(r, W / 2, H / 2))); };
/* depth without a heavy drop shadow: long soft diagonal cast shadow */
J.cast = (x, cx, cy, r, a = .16, len = 520, ang = .95) => { x.save(); x.translate(cx, cy); x.rotate(ang); const g = x.createLinearGradient(0, 0, len, 0); g.addColorStop(0, `rgba(60,30,15,${a})`); g.addColorStop(1, 'rgba(60,30,15,0)'); x.fillStyle = g; x.fillRect(0, -r, len, r * 2); x.restore(); };
J.card = (x, X, Y, W, H, o = {}) => { J._cx = x; x.save(); x.globalAlpha *= o.alpha ?? 1; x.shadowColor = `rgba(0,0,0,${o.sh ?? .22})`; x.shadowBlur = o.blur ?? 46; x.shadowOffsetY = o.dy ?? 20; x.fillStyle = o.fill || '#fff'; J.rr(x, X, Y, W, H, o.r ?? 28); x.fill(); x.shadowColor = 'transparent'; if (o.stroke) { x.strokeStyle = o.stroke; x.lineWidth = o.lw || 2; x.stroke(); } x.restore(); box('card', X, Y, W, H); };
/* partial poly-line; pts=[[x,y]..]; returns the tip. dash optional */
J.path = (x, pts, p, o = {}) => { let L = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d; } let rem = L * clamp(p), tip = pts[0], pa = pts[0]; x.save(); x.strokeStyle = o.color || '#fff'; x.lineWidth = o.w || 6; x.lineCap = 'round'; x.lineJoin = 'round'; if (o.dash) x.setLineDash(o.dash); if (o.glow) { x.shadowColor = o.glowCol || o.color || '#fff'; x.shadowBlur = o.glow; } x.beginPath(); x.moveTo(...pts[0]); for (let i = 0; i < seg.length && rem > 0; i++) { const q = Math.min(1, rem / (seg[i] || 1e-6)); pa = pts[i]; tip = [mix(pts[i][0], pts[i + 1][0], q), mix(pts[i][1], pts[i + 1][1], q)]; x.lineTo(...tip); rem -= seg[i]; } if (p > 0) x.stroke(); x.restore(); return { tip, ang: Math.atan2(tip[1] - pa[1], tip[0] - pa[0]) }; };
J.curve = (a, c, b, n = 40, c2) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, u = 1 - t; return c2 ? [0, 1].map(k => u * u * u * a[k] + 3 * u * u * t * c[k] + 3 * u * t * t * c2[k] + t * t * t * b[k]) : [0, 1].map(k => u * u * a[k] + 2 * u * t * c[k] + t * t * b[k]); });
J.arrow = (x, a, c, b, t, t0, o = {}) => { const p = J.prog(t, t0, o.d || .35, inOut); if (p <= 0) return; const r = J.path(x, J.curve(a, c, b, 40, o.c2), p, { color: o.color || '#fff', w: o.w || 4 }); if (p > .85) { const s = o.head || 18, h = lin(p, .85, 1); x.save(); x.strokeStyle = o.color || '#fff'; x.lineWidth = o.w || 4; x.lineCap = 'round'; x.globalAlpha *= h; x.translate(...r.tip); x.rotate(r.ang); x.beginPath(); x.moveTo(-s, -s * .7); x.lineTo(0, 0); x.lineTo(-s, s * .7); x.stroke(); x.restore(); } };
/* selector: 5 flicker frames small, then grows out over 7 frames; corners heavier, inside a touch brighter */
J.selector = (x, X, Y, W, H, t, t0, o = {}) => { J._cx = x; if (t < t0) return; const f = Math.floor((t - t0) * J.FPS + .001); if (f < 5 && f % 2) return; const p = J.prog(t, t0 + J.T.selFlicker, J.T.selGrow), k = mix(.5, 1, p), w = W * k, h = H * k, x0 = X + (W - w) / 2, y0 = Y + (H - h) / 2, c = Math.min(w, h) * .14; x.save(); x.fillStyle = 'rgba(255,255,255,.07)'; x.fillRect(x0, y0, w, h); x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = 1.5; x.strokeRect(x0, y0, w, h); x.strokeStyle = o.color || '#fff'; x.lineWidth = 5; x.beginPath(); [[x0, y0, 1, 1], [x0 + w, y0, -1, 1], [x0, y0 + h, 1, -1], [x0 + w, y0 + h, -1, -1]].forEach(([a, b, i, j]) => { x.moveTo(a + c * i, b); x.lineTo(a, b); x.lineTo(a, b + c * j); }); x.stroke(); x.restore(); box('selector', x0, y0, w, h); };
/* name card: 'block' = white label + role under it (lesson 04); 'line' = hairline draws, name rises off it (lesson 03) */
J.nameCard = (x, n, t) => { if (!n) return; const t0 = n.t ?? .1, lt = t - t0; if (lt < 0 || (n.out && t > n.out)) return; const right = n.side === 'right', y = n.y ?? 1390, m = 96; const nameO = { size: 44, weight: 600, color: '#fff' }, roleO = { size: 27, weight: 400, color: 'rgba(255,255,255,.86)' }; const wn = J.width(x, n.name, nameO), wr = J.width(x, n.role || '', roleO), w = Math.max(wn, wr);
  if (n.kind === 'line') { const p = J.prog(lt, 0, .3), q = J.prog(lt, .16, .27), W = Math.max(w + 10, 250), x0 = right ? J.W - m - W : m; x.save(); x.fillStyle = 'rgba(255,255,255,.9)'; x.fillRect(right ? x0 + W * (1 - p) : x0, y, W * p, 2.5); x.beginPath(); x.rect(0, y - 80, J.W, 80); x.clip(); J.label(x, n.name, right ? x0 + W : x0, y - 16 + (1 - q) * 46, { ...nameO, align: right ? 'right' : 'left', alpha: q }); x.restore(); J.label(x, n.role || '', right ? x0 + W : x0, y + 40, { ...roleO, align: right ? 'right' : 'left', alpha: J.prog(lt, .28, .25) }); }
  else { const p = J.prog(lt, 0, .3), W = wn + 36, x0 = right ? J.W - m - W : m; x.save(); x.globalAlpha *= lin(lt, 0, .16); x.translate(x0 + W / 2, y); x.scale(mix(1.14, 1, p), mix(1.14, 1, p)); x.translate(-x0 - W / 2, -y); if (p < 1) x.filter = `blur(${(1 - p) * 8}px)`; x.fillStyle = '#fff'; x.fillRect(x0, y - 34, W, 64); J.label(x, n.name, x0 + W / 2, y + 14, { ...nameO, color: '#111' }); J.label(x, n.role || '', right ? x0 + W : x0, y + 66, { ...roleO, align: right ? 'right' : 'left' }); x.restore(); } };
J.icon = (x, name, cx, cy, s, col = '#fff', o = {}) => { const im = J.img['icon:' + name + ':' + col] || J.img['icon:' + name]; if (!im) return; x.save(); x.globalAlpha *= o.alpha ?? 1; if (o.rot) { x.translate(cx, cy); x.rotate(o.rot); x.translate(-cx, -cy); } const c = J.memo(`ic${name}${col}${Math.round(s)}`, () => { const k = cv(Math.ceil(s), Math.ceil(s)), g = k.getContext('2d'); g.drawImage(im, 0, 0, s, s); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, s, s); return k; }); x.drawImage(c, cx - s / 2, cy - s / 2, s, s); x.restore(); };
/* solid person glyph */
J.person = (x, cx, cy, s, col) => { x.fillStyle = col; x.beginPath(); x.arc(cx, cy - s * .22, s * .24, 0, 7); x.fill(); x.beginPath(); x.moveTo(cx - s * .42, cy + s * .46); x.quadraticCurveTo(cx - s * .42, cy + s * .08, cx, cy + s * .08); x.quadraticCurveTo(cx + s * .42, cy + s * .08, cx + s * .42, cy + s * .46); x.closePath(); x.fill(); };

/* ---------- footage ---------- */
J.cover = (x, im, o = {}) => { if (!im) return; const X = o.X || 0, Y = o.Y || 0, W = o.W || J.W, H = o.H || J.H, z = o.zoom || 1, s = Math.max(W / im.width, H / im.height) * z, w = im.width * s, h = im.height * s, fx = o.fx ?? .5, fy = o.fy ?? .5; x.drawImage(im, X + (W - w) * fx, Y + (H - h) * fy, w, h); };
/* A-roll: footage, then the caption zone is darkened AND blurred so text always reads (lessons 04, 06, 08) */
J.aroll = (x, im, o = {}) => { const [c, g] = J.tmp('ar'); J.cover(g, im, o); if (o.blur > .3) { const b = J.blurCanvas(c, o.blur, 'arb'); x.drawImage(b, 0, 0, J.W, J.H); } else x.drawImage(c, 0, 0); const top = o.shade ?? .50, a = o.dark ?? .86; if (a > 0) { const bl = J.blurCanvas(c, 26, 'arz'); const [m, mg] = J.tmp('arm'); mg.drawImage(bl, 0, 0, J.W, J.H); mg.globalCompositeOperation = 'destination-in'; const gr = mg.createLinearGradient(0, J.H * top, 0, J.H * (top + .22)); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,1)'); mg.fillStyle = gr; mg.fillRect(0, 0, J.W, J.H); x.drawImage(m, 0, 0); const d = x.createLinearGradient(0, J.H * (top - .06), 0, J.H * .78), dk = J.theme.palette && J.theme.palette.dark || '#0B0B0D'; d.addColorStop(0, J.rgba(dk, 0)); d.addColorStop(1, J.rgba(dk, a)); x.fillStyle = d; x.fillRect(0, 0, J.W, J.H); } };
/* B-roll: rough texture, darkened + blurred edges so the eye goes to the subject */
J.broll = (x, im, o = {}) => { const [c, g] = J.tmp('br'); J.cover(g, im, o); x.drawImage(c, 0, 0); const b = J.blurCanvas(c, 22, 'brb'); const [m, mg] = J.tmp('brm'); mg.drawImage(b, 0, 0, J.W, J.H); mg.globalCompositeOperation = 'destination-in'; const fx = (o.focus || [.5, .45])[0] * J.W, fy = (o.focus || [.5, .45])[1] * J.H; const gr = mg.createRadialGradient(fx, fy, 420, fx, fy, 1050); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,1)'); mg.fillStyle = gr; mg.fillRect(0, 0, J.W, J.H); x.drawImage(m, 0, 0); if (o.desat) { x.save(); x.globalCompositeOperation = 'saturation'; x.globalAlpha = o.desat; x.fillStyle = '#808080'; x.fillRect(0, 0, J.W, J.H); x.restore(); } if (o.tint) { x.save(); x.globalCompositeOperation = 'soft-light'; x.globalAlpha = .5; x.fillStyle = o.tint; x.fillRect(0, 0, J.W, J.H); x.restore(); } x.fillStyle = `rgba(0,0,0,${o.dim ?? .18})`; x.fillRect(0, 0, J.W, J.H); J.vignette(x, o.vig ?? .72, '#000000', .3); J.cloth(x, o.texture ?? .10); };

/* ---------- scene frame + transitions ---------- */
J.footageAt = (key, t) => { const f = J.footage && J.footage[key]; if (!f) return J.img['asset:' + key]; return f.current; };
J.drawScene = (x, s, t) => { const fn = J.scenes[s.type]; if (!fn) throw new Error('unknown scene type ' + s.type); x.save(); fn(x, s, t - s.t0, s.t1 - s.t0, t); x.restore(); };
/* in:'pan'|'panR'|'up'|'zoom'|'blur'|'fade'|'cut'. Pan = 2 blurred frames leaving, hard cut, 7 frames decelerating in. */
J.frame = (x, spec, t) => {
  J.boxes = []; const S = spec.scenes; let i = S.findIndex(s => t >= s.t0 - 1e-6 && t < s.t1 - 1e-6); if (i < 0) i = t < S[0].t0 ? 0 : S.length - 1; const s = S[i], n = S[i + 1]; const kin = s.in || 'cut', kout = n && (n.in || 'cut'); const lt = t - s.t0, left = s.t1 - t;
  const shift = (dx, dy, bl, zoom = 1, al = 1) => { const [c, g] = J.tmp('fr'); J.drawScene(g, s, t); const N = bl > 2 ? 9 : 1; if (al === 1) { x.save(); x.translate(540, 960); x.scale(1.3, 1.3); x.drawImage(c, -540, -960); x.restore(); } /* fills the edge the move uncovers */ for (let k = 0; k < N; k++) { const q = N > 1 ? (k / (N - 1) - .5) * bl : 0; x.save(); x.globalAlpha = al / (k + 1); x.translate(540 + dx * 1 + (dy ? 0 : q), 960 + dy + (dy ? q : 0)); x.scale(zoom, zoom); x.drawImage(c, -540, -960); x.restore(); } };
  x.fillStyle = J.theme.palette && J.theme.palette.dark || '#0B0B0D'; x.fillRect(0, 0, J.W, J.H);
  const D = J.T.panIn;
  if (i > 0 && lt < D && /pan|up|zoom|blur|fade/.test(kin)) { const p = out3(lin(lt + 1 / J.FPS, 0, D)), q = 1 - p; if (kin === 'pan') shift(q * 110, 0, q * 90, 1 + q * .10 + .0); else if (kin === 'panR') shift(-q * 110, 0, q * 90, 1 + q * .10); else if (kin === 'up') shift(0, q * 110, q * 90, 1 + q * .06 + q * .06); else if (kin === 'zoom') shift(0, 0, 0, 1 + q * .10); else { const [c, g] = J.tmp('fr'); J.drawScene(g, s, t); if (kin === 'blur' && q > .02) { const b = J.blurCanvas(c, 26 * q + .1, 'inb'); x.drawImage(b, 0, 0, J.W, J.H); x.globalAlpha = p; x.drawImage(c, 0, 0); x.globalAlpha = 1; } else { x.globalAlpha = p; x.drawImage(c, 0, 0); x.globalAlpha = 1; } } }
  else if (n && left <= J.T.panOut + 1e-6 && /pan|up/.test(kout)) { const p = 1 - (left - 1 / J.FPS) / J.T.panOut; const d = 26 + 40 * p; if (kout === 'pan') shift(-d, 0, d * 1.1, 1.08); else if (kout === 'panR') shift(d, 0, d * 1.1, 1.08); else shift(0, -d, d * 1.1, 1.05); }
  else J.drawScene(x, s, t);
  if (spec.guides) J.guides(x);
};
J.guides = x => { x.save(); x.strokeStyle = 'rgba(0,255,255,.7)'; x.lineWidth = 2; for (const k of [1, 2]) { x.beginPath(); x.moveTo(J.W * k / 3, 0); x.lineTo(J.W * k / 3, J.H); x.moveTo(0, J.H * k / 3); x.lineTo(J.W, J.H * k / 3); x.stroke(); } x.strokeStyle = 'rgba(255,0,255,.8)'; x.strokeRect(60, 250, 840, 1170); x.restore(); };

/* ---------- helpers shared by every style ---------- */
/* camera: open already moving, 117 % -> 100 % decelerating; later shots settle from 108 % */
J.cam = (s, lt, d) => { const a = s.zoomFrom ?? (s.open ? 1.17 : 1.0), b = s.zoomTo ?? 1.0, settle = mix(a, b, J.prog(lt, 0, s.zoomDur || (s.open ? .9 : J.T.camSettle))); return settle * (1 + (s.drift ?? .012) * lt / Math.max(1, d) * 2); };
J.pages = (x, s, lt, o = {}) => { (s.pages || []).forEach((p, i) => { const nx = s.pages[i + 1], end = Math.min(p.end ?? 1e9, nx ? nx.at : 1e9); if (lt < p.at || lt >= end) return; J.stack(x, p.lines, lt, { y: p.y ?? s.textY ?? 1060, x: p.x, align: p.align, maxW: p.maxW, anim: p.anim, on: p.on || o.on || 'dark', onAccent: s.ground === 'blue', ...o.stack }); }); };
/* text shorthand: "what's your best advice for|*improving memory" -> lines; '*' special, '_' serif, '^' pill, '#' bold.
   Each word gets a time from s.words (matched in order) or an even spread. */
J.parse = (str, at, times, step = .16) => { let k = 0; return str.split('|').map(l => { const m = { '*': 'special', '_': 'serif', '^': 'pill', '#': 'bold', '~': 'thin', '=': 'light' }[l[0]]; const k0 = true; let align; if (m) l = l.slice(1); const am = l.match(/^\[(l|r|c)\]/); if (am) { align = { l: 'left', r: 'right', c: 'center' }[am[1]]; l = l.slice(3); } const sm = l.match(/^\{(\d+)\}/); let size; if (sm) { size = +sm[1]; l = l.slice(sm[0].length); } return { role: m || 'light', align, size, words: l.trim().split(/\s+/).map(w => { const s = times && times[k] != null ? times[k] : at + k * step; k++; const im = k0 && /^[_*#].+/.test(w) ? { _: 'serif', '*': 'special', '#': 'bold' }[w[0]] : null; return im ? { w: w.slice(1), s, role: im } : { w, s }; }) }; }); };
/* events a scene emits for the cue sheet; style files add to this table */
J.on = (type, f) => { J.events[type] = f; };

/* ---------- base scenes available in every skill ---------- */
/* A-roll + captions + optional name card + optional UI drawn by s.ui */
J.scenes.aroll = (x, s, lt, d, t) => { J.aroll(x, J.footageAt(s.src || 'speaker', t), { zoom: J.cam(s, lt, d), fx: s.fx, fy: s.fy, shade: s.shade, dark: s.dark, blur: s.blurIn ? (1 - J.prog(lt, 0, .3)) * 14 : 0 }); J.nameCard(x, s.name, lt); if (s.ui && J.ui[s.ui.type]) J.ui[s.ui.type](x, s.ui, lt, d); J.pages(x, s, lt); };
J.ui = {};
J.scenes.broll = (x, s, lt, d, t) => { J.broll(x, J.footageAt(s.src, t), { zoom: mix(s.zoomFrom ?? 1.04, s.zoomTo ?? 1.10, lt / d), fx: s.fx, fy: s.fy, focus: s.focus, desat: s.desat, tint: s.tint, texture: s.texture, dim: s.dim }); if (s.selector) { const b = s.selector; J.selector(x, b.x, b.y, b.w, b.h, lt, b.t ?? .3); } if (s.arrow) { const a = s.arrow; J.arrow(x, a.from, a.via, a.to, lt, a.t ?? .1, { c2: a.via2 }); } J.pages(x, s, lt); };
J.on('aroll', s => { const e = []; if (s.open) e.push([0, 'open zoom-out', 'whoosh_tail']); if (s.name) e.push([s.name.t ?? .1, 'name card: ' + s.name.name, 'pluck']); return e; });
J.on('broll', s => { const e = []; if (s.selector) e.push([(s.selector.t ?? .3) + .17, 'selector box expands', 'ui_click']); if (s.arrow) e.push([s.arrow.t ?? .1, 'arrow draws', 'swish']); return e; });
/* cue list for the whole spec: scene changes, page specials, scene events */
J.cues = spec => { const C = []; spec.scenes.forEach((s, i) => { if (i && s.in && s.in !== 'cut') C.push({ t: s.t0, what: `${s.in} into ${s.type}`, sound: s.inSound || 'whoosh', kind: 'movement', peak: true }); (J.events[s.type] ? J.events[s.type](s, s.t1 - s.t0) : []).forEach(([a, w, k, extra]) => C.push({ t: +(s.t0 + a).toFixed(3), what: w, sound: k, ...extra })); (s.pages || []).forEach(p => p.lines.forEach(l => { if (['special', 'serif', 'pill'].includes(l.role)) C.push({ t: +(s.t0 + l.words[0].s).toFixed(3), what: `"${l.words.map(w => w.w).join(' ')}" (${l.role})`, sound: (l.anim || p.anim) === 'glitch' ? 'gears' : l.role === 'pill' ? 'ui_confirm' : 'pop' }); })); }); return C.sort((a, b) => a.t - b.t); };
})();
