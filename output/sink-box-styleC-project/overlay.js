// Deterministic overlay renderer: window.renderFrame(f, layer) draws frame f (30 fps) of one layer.
// Layers: 'front'  = screen-locked HUD (captions, HUD block, label bar, lens ring, 0% drop)
//         'plate'  = moves with the digital zoom of the plate (S2 «۳۰۴», S3 «گوشه‌گرد»)
//         'behind' = tracked to the scene, drawn in anchor-frame coordinates, composited behind the subject matte
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const W = 1080, H = 1920, FPS = 30;
const C = document.getElementById('c');
const ctx = C.getContext('2d');

// ---------- fonts (two families only: Yekan Bakh FaNum + Morabba) ----------
const F = {
  YB: 'YekanBakhFaNum-Black', YBC: 'YekanBakhFaNum-BlackCondensed', YBXC: 'YekanBakhFaNum-BlackExtraCondensed',
  MB: 'Morabba-Bold', MXB: 'Morabba-ExtraBold', MBL: 'Morabba-Black', MH: 'Morabba-Heavy',
};
async function loadFonts() {
  for (const n of Object.values(F)) {
    const ff = new FontFace(n, `url(/fonts/${n}.ttf)`);
    await ff.load(); document.fonts.add(ff);
  }
}

// ---------- timing constants (frames) ----------
const CUT1 = 266, CUT2 = 425, CUT3 = 579, LAST = 716;
const t2f = t => Math.round(t * FPS);

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = x => 1 - Math.pow(1 - clamp(x), 3);          // cubic ease-out (no overshoot anywhere)
const lin = x => clamp(x);
const lerp = (a, b, x) => a + (b - a) * x;
function kf(f, keys, ease = eo) {
  if (f <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [f0, v0] = keys[i], [f1, v1] = keys[i + 1];
    if (f <= f1) return lerp(v0, v1, ease((f - f0) / (f1 - f0)));
  }
  return keys[keys.length - 1][1];
}

// ---------- palette (reference palette, user-approved exception) ----------
const BLUE = { top: '#7AD8FF', mid: '#3CC4FF', bot: '#08A8F8', ext: '#084878', ext2: '#052c4c', glow: [60, 196, 255], edge: '#0a5a96' };
const GOLD = { top: '#FCE27A', mid: '#F8C820', bot: '#F8A808', ext: '#885808', ext2: '#4a3004', glow: [248, 184, 8], edge: '#a86a08' };
const RED_PILL = '#880818', RED_BAR = '#980808';

// ---------- text helpers ----------
function setFont(g, font, size, dir = 'rtl', align = 'right') {
  g.font = `${size}px "${font}"`; g.direction = dir; g.textAlign = align; g.textBaseline = 'alphabetic';
}
function metrics(g, txt, font, size, dir = 'rtl') {
  g.save(); setFont(g, font, size, dir, 'right'); const m = g.measureText(txt); g.restore();
  return { w: m.width, asc: m.actualBoundingBoxAscent, desc: m.actualBoundingBoxDescent };
}
// 3D face + extrusion + soft shadow + glow. (x = right edge for rtl, left edge for ltr)
function extruded(g, txt, x, y, o) {
  const depth = o.depth ?? Math.round(o.size * 0.065);
  g.save(); setFont(g, o.font, o.size, o.dir || 'rtl', o.dir === 'ltr' ? 'left' : 'right');
  const m = g.measureText(txt);
  const top = y - m.actualBoundingBoxAscent, bot = y + m.actualBoundingBoxDescent;
  // soft drop shadow: 50 %, distance 8, softness 18
  g.save(); g.shadowColor = `rgba(0,0,0,${0.5 * (o.shadowA ?? 1)})`; g.shadowBlur = 18; g.shadowOffsetY = 8;
  g.fillStyle = o.c.ext2; g.fillText(txt, x, y + depth); g.restore();
  // extrusion: stacked copies, darker with depth
  for (let i = depth; i >= 1; i--) {
    g.fillStyle = i > depth * 0.55 ? o.c.ext2 : o.c.ext;
    g.fillText(txt, x, y + i);
  }
  // face with vertical gradient and outer glow
  const gr = g.createLinearGradient(0, top, 0, bot);
  gr.addColorStop(0, o.c.top); gr.addColorStop(0.45, o.c.mid); gr.addColorStop(1, o.c.bot);
  // thin darker rim around the face (stroked first, the face fill then hides interior contour seams)
  g.save(); g.lineWidth = 3; g.lineJoin = 'round'; g.strokeStyle = o.c.edge; g.strokeText(txt, x, y); g.restore();
  g.fillStyle = gr;
  const ga = o.glowA ?? 0.25;
  if (ga > 0) { g.shadowColor = `rgba(${o.c.glow.join(',')},${ga})`; g.shadowBlur = o.glowBlur ?? 30; }
  g.fillText(txt, x, y);
  g.restore();
  return { top, bot, w: m.width };
}
// helper word: white Morabba with thin dark outline + soft shadow
function helper(g, txt, x, y, size, alpha = 1, font = F.MXB) {
  if (alpha <= 0) return;
  g.save(); g.globalAlpha = alpha; setFont(g, font, size);
  g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 10; g.shadowOffsetY = 3;
  g.lineWidth = 4; g.lineJoin = 'round'; g.strokeStyle = 'rgba(20,10,10,0.75)'; g.strokeText(txt, x, y);
  g.shadowColor = 'transparent'; g.fillStyle = '#fff'; g.fillText(txt, x, y);
  g.restore();
}
// clusters split only at non-joining boundaries -> each part keeps its correct joined shape
function clusterLayout(g, parts, font, size, xRight) {
  let x = xRight; const out = [];
  for (const p of parts) { const m = metrics(g, p, font, size); out.push({ p, xr: x, w: m.w }); x -= m.w; }
  return { items: out, left: x, width: xRight - x };
}

// ---------- 3D sink (three.js) ----------
let R3, scene3, cam3, sink3;
const S3W = 520, S3H = 420;
function rrect(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}
function initThree() {
  const cv = document.createElement('canvas'); cv.width = S3W; cv.height = S3H;
  R3 = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, preserveDrawingBuffer: true });
  R3.setPixelRatio(1); R3.setSize(S3W, S3H, false);
  R3.outputColorSpace = THREE.SRGBColorSpace; R3.toneMapping = THREE.ACESFilmicToneMapping; R3.toneMappingExposure = 1.05;
  scene3 = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(R3);
  scene3.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture;
  cam3 = new THREE.PerspectiveCamera(28, S3W / S3H, 0.1, 100);
  cam3.position.set(0, 3.3, 4.9); cam3.lookAt(0, -0.3, 0);
  const steel = new THREE.MeshStandardMaterial({ color: 0x8e959e, metalness: 1, roughness: 0.22, side: THREE.DoubleSide });
  const steelIn = new THREE.MeshStandardMaterial({ color: 0x5f666f, metalness: 1, roughness: 0.38, side: THREE.DoubleSide });
  const gold = new THREE.MeshStandardMaterial({ color: 0xe6b45c, metalness: 1, roughness: 0.3 });
  const goldDark = new THREE.MeshStandardMaterial({ color: 0x9a6a2a, metalness: 1, roughness: 0.4 });
  const white = new THREE.MeshStandardMaterial({ color: 0xf2f2f2, metalness: 0, roughness: 0.5 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x1c1e22, metalness: 0.5, roughness: 0.5 });
  sink3 = new THREE.Group();
  // "sink box": gold-fronted drawer cabinet with a steel twin-bowl sink set into its top (the product in the footage)
  const BXW = 2.2, BXH = 0.78, BXD = 1.36, DEPTH = 0.42;
  const body = new THREE.Mesh(new THREE.BoxGeometry(BXW, BXH, BXD), [goldDark, goldDark, steel, goldDark, gold, goldDark]);
  body.position.y = -BXH / 2 - 0.02; sink3.add(body);
  const handle = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.05, 0.05), dark); handle.position.set(0, -0.2, BXD / 2 + 0.03); sink3.add(handle);
  const rail = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.08, BXD * 0.9), white); rail.position.set(BXW / 2 + 0.016, -0.5, 0); sink3.add(rail);
  const rail2 = rail.clone(); rail2.position.x = -BXW / 2 - 0.016; sink3.add(rail2);
  const top = rrect(BXW + 0.04, BXD + 0.04, 0.06);
  const bowls = [[-0.47, 0.98], [0.58, 0.78]];                // [centre x, width]
  for (const [bx, bw] of bowls) { const hp = new THREE.Path(rrect(bw, 0.98, 0.14).getPoints(10).map(p => new THREE.Vector2(p.x + bx, p.y))); top.holes.push(hp); }
  const rim = new THREE.Mesh(new THREE.ExtrudeGeometry(top, { depth: 0.04, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 2, curveSegments: 10 }), steel);
  rim.rotation.x = -Math.PI / 2; sink3.add(rim);
  for (const [bx, bw] of bowls) {
    const pts = rrect(bw, 0.98, 0.14).getPoints(10);
    const pos = [], idx = [];
    pts.forEach(p => { pos.push(p.x + bx, 0, -p.y, p.x * 0.96 + bx, -DEPTH, -p.y * 0.95); });
    for (let i = 0; i < pts.length - 1; i++) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
    const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); wg.setIndex(idx); wg.computeVertexNormals();
    sink3.add(new THREE.Mesh(wg, steelIn));
    const fl = new THREE.Mesh(new THREE.ShapeGeometry(rrect(bw * 0.96, 0.98 * 0.95, 0.13), 10), steelIn);
    fl.rotation.x = -Math.PI / 2; fl.position.set(bx, -DEPTH, 0); sink3.add(fl);
    const drain = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.01, 32), dark); drain.position.set(bx, -DEPTH + 0.006, 0.05); sink3.add(drain);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.014, 10, 32), steel); ring.rotation.x = Math.PI / 2; ring.position.copy(drain.position); sink3.add(ring);
  }
  const trim = new THREE.Mesh(new THREE.BoxGeometry(BXW + 0.06, 0.035, 0.035), gold); trim.position.set(0, 0.0, BXD / 2 + 0.03); sink3.add(trim);
  sink3.scale.setScalar(0.92);
  scene3.add(sink3);
  const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(2, 4, 3); scene3.add(key);
  const rimL = new THREE.DirectionalLight(0x9fdcff, 1.4); rimL.position.set(-3, 1.5, -2); scene3.add(rimL);
  const fill = new THREE.DirectionalLight(0xffe2b0, 0.8); fill.position.set(-2, 0.5, 3); scene3.add(fill);
}
function sinkImage(angleDeg) {
  sink3.rotation.y = THREE.MathUtils.degToRad(angleDeg);
  sink3.rotation.x = 0.0;
  R3.render(scene3, cam3);
  return R3.domElement;
}

// ---------- captions ----------
const PH = window.PHRASES;
// section limits: captions never on a flash frame; first clean frame of a new shot is empty
const SEC = { 1: [0, CUT1 - 2], 2: [269, CUT2 - 2], 3: [429, CUT3 - 2], 4: [580, LAST] };
function phraseWindow(i) {
  const p = PH[i];
  const [a, b] = SEC[p.sec];
  let s = Math.max(t2f(p.words[0].s) - 1, a);
  let e = Math.min(Math.round(p.e * FPS) - 1, b);
  if (i + 1 < PH.length && PH[i + 1].sec === p.sec) e = Math.min(e, Math.max(t2f(PH[i + 1].words[0].s) - 1, SEC[p.sec][0]) - 1);
  return [s, e];
}
function drawCaption(g, f, opt) {
  for (let i = 0; i < PH.length; i++) {
    const p = PH[i]; if (!opt.secs.includes(p.sec)) continue;
    const [s, e] = phraseWindow(i);
    if (f < s || f > e) continue;
    setFont(g, opt.font, opt.size);
    const sp = g.measureText(' ').width;
    const ws = p.words.map(w => g.measureText(w.w).width);
    const total = ws.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
    let xr = opt.cx + total / 2;
    p.words.forEach((w, k) => {
      const ws0 = Math.max(t2f(w.s) - 1, s);
      if (f >= ws0) {
        const x = clamp((f - ws0) / 3);            // 3-frame settle
        const a = lerp(0.3, 1, eo(x)), dy = lerp(10, 0, eo(x));
        g.save(); g.globalAlpha = a; setFont(g, opt.font, opt.size);
        if (opt.shadow) {   // plain white caption: wide soft shadow + thin dark outline so it holds on bright steel
          g.shadowColor = 'rgba(0,0,0,0.75)'; g.shadowBlur = 22; g.shadowOffsetY = 4;
          g.lineWidth = 5; g.lineJoin = 'round'; g.strokeStyle = 'rgba(0,0,0,0.55)'; g.strokeText(w.w, xr, opt.y + dy);
          g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 4; g.shadowOffsetY = 2;
        }
        g.fillStyle = '#fff'; g.fillText(w.w, xr, opt.y + dy); g.restore();
      }
      xr -= ws[k] + sp;
    });
    return true;
  }
  return false;
}

// ---------- element geometry ----------
const HUD = { cx: 540, kwBase: 1312, kwSize: 230, pillY: 1342, pillH: 72, capSize: 46 };
const KW1_PARTS = ['خط\u200c', 'و', 'خش'];              // «خط‌وخش» split at non-joining boundaries (R→L)
const KW1_F0 = 44, KW1_STAG = 3.5;                       // spoken 1.51 s = f45
const SINK_F0 = 62;                                      // «سینکتو» 2.07 s
const BEJASH = { txt: 'بــه\u200cجــاش', size: 196, cx: 522, base: 505, f0: t2f(3.36) };   // tracked, anchor f101
const VALI = { txt: 'ولــی', size: 175, xr: 900, base: 372, f0: t2f(21.73) };              // tracked, anchor f650
const INJA = { txt: 'اینــجا', size: 172, xr: 492, base: 632, f0: t2f(21.93) };
const N304 = { digits: ['۳', '۰', '۴'], order: [1, 2, 0], f0: 292, stag: 3.5, size: 330, cx: 540, base: 640 };
const GOOSH = { parts: ['گو', 'شه\u200c', 'گر', 'د'], frames: [440, 444, 456, 460], size: 220, cx: 540, base: 520 };
const BAR = { txt: 'سایز ۶۰ تا ۱۲۰', f0: 343, typeF0: 346, typeF1: 355, y: 1336, h: 72, size: 54 };
export const LENS = { cx: 540, cy: 880, r: 185, f0: 506, f1: CUT3 - 1 };
const ZERO = { txt: '۰٪', f0: 685, size: 280, x: 96, base: 1075 };

let PILL_W = 0, KW1 = null;

function precompute() {
  // pill width = widest section-1 phrase + padding
  setFont(ctx, F.YB, HUD.capSize);
  const sp = ctx.measureText(' ').width;
  let mx = 0;
  for (const p of PH) if (p.sec === 1) {
    const w = p.words.reduce((a, w) => a + ctx.measureText(w.w).width, 0) + sp * (p.words.length - 1);
    mx = Math.max(mx, w);
  }
  PILL_W = Math.round(mx + 64);
  const full = metrics(ctx, KW1_PARTS.join(''), F.YBC, HUD.kwSize);
  const xr = HUD.cx + full.w / 2;
  KW1 = clusterLayout(ctx, KW1_PARTS, F.YBC, HUD.kwSize, xr);
  KW1.asc = full.asc; KW1.desc = full.desc;
}

// ---------- layer renderers ----------
function front(f) {
  const g = ctx; let drawn = false;
  // ===== Section 1: HUD keyword block (mirrors Style C's SHIRAZ block, raised into the safe zone) =====
  if (f < CUT1) {
    drawn = true;
    // soft darkening of the lower frame so the block reads (Style C outdoor shot)
    const gr = g.createLinearGradient(0, 1020, 0, 1920);
    gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.45, 'rgba(0,0,0,0.30)'); gr.addColorStop(1, 'rgba(0,0,0,0.50)');
    g.fillStyle = gr; g.fillRect(0, 1020, W, 900);

    // rotating 3D sink: behind the letters, at the word's end (left side for RTL)
    if (f >= SINK_F0) {
      const a = kf(f, [[SINK_F0, 0], [SINK_F0 + 5, 1]], lin);
      const img = sinkImage(-25 + (f - SINK_F0) * 2);      // 60°/s at 30 fps
      const sw = 440, sh = sw * S3H / S3W;
      g.save(); g.globalAlpha = a; g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 24; g.shadowOffsetY = 10;
      g.drawImage(img, Math.max(30, KW1.left - sw * 0.6), HUD.kwBase - KW1.asc * 0.55 - sh * 0.55, sw, sh);
      g.restore();
    }
    // keyword «خط‌وخش»: R→L cluster pop, 3.5 f stagger, 4 f each (scale 30→100 %, blur 10→0, glow 60→25 %)
    const kwLayer = document.createElement('canvas'); kwLayer.width = W; kwLayer.height = 600;
    const k = kwLayer.getContext('2d'); const oy = 950;
    KW1.items.forEach((it, i) => {
      const s0 = KW1_F0 + i * KW1_STAG; if (f < s0) return;
      const x = clamp((f - s0) / 4), e = eo(x);
      const sc = lerp(0.3, 1, e), bl = lerp(10, 0, e), ga = lerp(0.9, 0.5, e);
      const cx = it.xr - it.w / 2, cy = HUD.kwBase - oy - KW1.asc * 0.45;
      k.save(); k.globalAlpha = e; k.translate(cx, cy); k.scale(sc, sc); k.translate(-cx, -cy);
      if (bl > 0.3) k.filter = `blur(${bl.toFixed(1)}px)`;
      extruded(k, it.p, it.xr, HUD.kwBase - oy, { font: F.YBC, size: HUD.kwSize, c: BLUE, glowA: ga, glowBlur: 44 });
      k.restore();
    });
    // light sweep (R→L, follows reading direction): f75–98 and a short one after «ضدِ» lands
    const sweep = (fa, fb) => {
      if (f < fa || f > fb) return;
      const p = (f - fa) / (fb - fa);
      const x = lerp(KW1.items[0].xr + 40, KW1.left - 40, eo(p));
      k.save(); k.globalCompositeOperation = 'source-atop';
      k.translate(x, 300); k.rotate(15 * Math.PI / 180);
      const sg = k.createLinearGradient(-40, 0, 40, 0);
      sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(0.5, 'rgba(255,255,255,0.6)'); sg.addColorStop(1, 'rgba(255,255,255,0)');
      k.fillStyle = sg; k.fillRect(-40, -400, 80, 800); k.restore();
    };
    sweep(75, 98); sweep(159, 166);
    g.drawImage(kwLayer, 0, oy);

    // helper words above the keyword, right-aligned to it
    const hx = KW1.items[0].xr - 6, hy = HUD.kwBase - KW1.asc - 26;
    const out1 = kf(f, [[78, 1], [82, 0]], lin);
    if (f >= 2 && f < 82) {
      // «هیــچ» at f2, «ترفنــدی» on its spoken word (0.89 s), whole helper fades out f78–82
      const a1 = kf(f, [[2, 0], [5, 1]], lin) * out1;
      helper(g, 'هیــچ', hx, hy, 64, a1);
      const w1 = metrics(g, 'هیــچ ', F.MXB, 64).w;
      const a2 = kf(f, [[26, 0], [29, 1]], lin) * out1;
      helper(g, 'ترفنــدی', hx - w1, hy, 64, a2);
    }
    // «ضــدِ» typed R→L (wipe + soft leading edge) on «ضدخش» 4.89 s
    const zf0 = t2f(4.89) - 1;
    if (f >= zf0) {
      const p = eo((f - zf0) / 8);
      const zw = metrics(g, 'ضــدِ', F.MXB, 72).w + 24;
      g.save(); g.beginPath(); g.rect(hx - zw * p, hy - 120, zw * p + 20, 200); g.clip();
      if (p < 1) g.filter = `blur(${lerp(6, 0, p).toFixed(1)}px)`;
      helper(g, 'ضــدِ', hx, hy + 4, 72, 1);
      g.restore();
    }
    // red pill: width 2 px → full over f2–f20, ease-out
    if (f >= 2) {
      const pw = lerp(2, PILL_W, eo((f - 2) / 18));
      const x0 = HUD.cx - pw / 2;
      const pg = g.createLinearGradient(0, HUD.pillY, 0, HUD.pillY + HUD.pillH);
      pg.addColorStop(0, '#9a0a1c'); pg.addColorStop(1, '#780816');
      g.save(); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 12; g.shadowOffsetY = 4;
      g.fillStyle = pg; g.beginPath(); g.roundRect(x0, HUD.pillY, pw, HUD.pillH, Math.min(HUD.pillH / 2, pw / 2)); g.fill(); g.restore();
      g.save(); g.beginPath(); g.rect(x0, HUD.pillY, pw, HUD.pillH); g.clip();
      drawCaption(g, f, { secs: [1], font: F.YB, size: HUD.capSize, cx: HUD.cx, y: HUD.pillY + HUD.pillH / 2 + 17, shadow: false });
      g.restore();
    }
  }
  // ===== Section 2: red label bar «سایز ۶۰ تا ۱۲۰» (pops in 1 f, text wipes R→L over 9 f) =====
  if (f >= BAR.f0 && f < CUT2) {
    drawn = true;
    const m = metrics(g, BAR.txt, F.YBC, BAR.size);
    const bw = m.w + 64, x0 = 540 - bw / 2;
    g.save(); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 14; g.shadowOffsetY = 5;
    g.fillStyle = RED_BAR; g.fillRect(x0, BAR.y, bw, BAR.h); g.restore();
    if (f >= BAR.typeF0) {
      const p = clamp((f - BAR.typeF0) / (BAR.typeF1 - BAR.typeF0));
      const xr = 540 + m.w / 2;
      g.save(); g.beginPath(); g.rect(xr - m.w * p - 2, BAR.y, m.w * p + 40, BAR.h); g.clip();
      setFont(g, F.YBC, BAR.size); const by = BAR.y + BAR.h / 2 + 19;
      g.lineWidth = 6; g.lineJoin = 'round'; g.strokeStyle = '#000'; g.strokeText(BAR.txt, xr, by);
      g.fillStyle = '#fff'; g.fillText(BAR.txt, xr, by); g.restore();
    }
  }
  // ===== plain captions, sections 2–4 =====
  if (drawCaption(g, f, { secs: [2, 3, 4], font: F.YB, size: 58, cx: 540, y: 1270, shadow: true })) drawn = true;
  // ===== Section 3: magnifier ring over the embossed anti-scratch floor (content filled by the compositor) =====
  if (f >= LENS.f0 && f <= LENS.f1) {
    drawn = true;
    const s = lensScale(f), a = lensAlpha(f), r = LENS.r * s;
    g.save(); g.globalAlpha = a;
    // inner edge shading (inside the ring, over the magnified plate)
    const ig = g.createRadialGradient(LENS.cx, LENS.cy, r * 0.78, LENS.cx, LENS.cy, r);
    ig.addColorStop(0, 'rgba(0,0,0,0)'); ig.addColorStop(1, 'rgba(0,0,0,0.35)');
    g.fillStyle = ig; g.beginPath(); g.arc(LENS.cx, LENS.cy, r, 0, Math.PI * 2); g.fill();
    g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 24; g.shadowOffsetY = 6;
    g.lineWidth = 10; g.strokeStyle = '#ffffff'; g.beginPath(); g.arc(LENS.cx, LENS.cy, r + 3, 0, Math.PI * 2); g.stroke();
    g.shadowColor = `rgba(${BLUE.glow.join(',')},0.7)`; g.shadowBlur = 18; g.shadowOffsetY = 0;
    g.lineWidth = 3; g.strokeStyle = BLUE.mid; g.beginPath(); g.arc(LENS.cx, LENS.cy, r + 11, 0, Math.PI * 2); g.stroke();
    // small glint
    g.shadowColor = 'transparent'; g.globalAlpha = a * 0.5; g.lineWidth = 6; g.strokeStyle = '#fff'; g.lineCap = 'round';
    g.beginPath(); g.arc(LENS.cx, LENS.cy, r - 22, Math.PI * 1.08, Math.PI * 1.32); g.stroke();
    g.restore();
  }
  // ===== Section 4: «۰٪» big blue drop (4 f from above the frame, motion blur) + helper «سود» =====
  if (f >= ZERO.f0) {
    drawn = true;
    const p = clamp((f - ZERO.f0) / 4), e = eo(p);
    const y = lerp(-ZERO.size * 1.4, ZERO.base, e);
    const vel = p < 1 ? (ZERO.base + ZERO.size * 1.4) * (eo(clamp((f - ZERO.f0 + 0.5) / 4)) - eo(clamp((f - ZERO.f0 - 0.5) / 4))) : 0;
    const m = metrics(g, ZERO.txt, F.YBC, ZERO.size, 'ltr');
    const xr = ZERO.x + m.w;                         // drawn rtl, right-aligned
    if (vel > 2) {                                   // motion-blur ghosts along the fall
      const off = document.createElement('canvas'); off.width = W; off.height = H; const o = off.getContext('2d');
      const NG = 14;
      for (let i = NG; i >= 1; i--) {
        o.save(); o.globalAlpha = 0.09; extruded(o, ZERO.txt, xr, y - vel * 0.5 * i / NG, { font: F.YBC, size: ZERO.size, c: BLUE, glowA: 0, shadowA: 0 }); o.restore();
      }
      g.save(); g.filter = 'blur(2px)'; g.drawImage(off, 0, 0); g.restore();
    }
    extruded(g, ZERO.txt, xr, y, { font: F.YBC, size: ZERO.size, c: BLUE, glowA: 0.35, glowBlur: 40 });
    const ha = kf(f, [[t2f(22.94) - 1, 0], [t2f(22.94) + 2, 1]], lin);
    if (ha > 0) helper(g, 'ســود', xr + 18 + metrics(g, 'ســود', F.MXB, 84).w, y - m.asc * 0.42, 84, ha);
  }
  return drawn;
}
function lensScale(f) { return f >= LENS.f1 ? 1 : kf(f, [[LENS.f0, 0.6], [LENS.f0 + 4, 1]]); }
function lensAlpha(f) { return kf(f, [[LENS.f0, 0], [LENS.f0 + 2, 1]], lin); }
window.LENS_FN = f => (f >= LENS.f0 && f <= LENS.f1) ? { cx: LENS.cx, cy: LENS.cy, r: LENS.r * lensScale(f), a: lensAlpha(f) } : null;

function plate(f) {
  const g = ctx; let drawn = false;
  // ===== Section 2: «استیــل» helper + gold «۳۰۴», digits drop 40 px in random order =====
  if (f >= 286 && f < CUT2) {
    drawn = true;
    setFont(g, F.YBC, N304.size, 'ltr', 'left');
    const ws = N304.digits.map(d => g.measureText(d).width);
    const tw = ws.reduce((a, b) => a + b, 0);
    let x = N304.cx - tw / 2; const xs = ws.map(w => { const r = x; x += w; return r; });
    const m = metrics(g, '۳۰۴', F.YBC, N304.size, 'ltr');
    N304.order.forEach((di, k) => {
      const s0 = N304.f0 + k * N304.stag; if (f < s0) return;
      const p = clamp((f - s0) / 4), e = eo(p);
      const dy = lerp(-40, 0, e), a = clamp((f - s0) / 2);
      g.save(); g.globalAlpha = a;
      if (p < 1) g.filter = `blur(${lerp(5, 0, e).toFixed(1)}px)`;
      extruded(g, N304.digits[di], xs[di], N304.base + dy, { font: F.YBC, size: N304.size, c: GOLD, dir: 'ltr', glowA: 0.2 });
      g.restore();
    });
    helper(g, 'استیــل', N304.cx + tw / 2, N304.base - m.asc - 22, 70, kf(f, [[286, 0], [289, 1]], lin));
  }
  // ===== Section 3: blue «گوشه‌گرد», parts land from above R→L =====
  if (f >= GOOSH.frames[0] && f < CUT3) {
    drawn = true;
    const full = metrics(g, GOOSH.parts.join(''), F.YBC, GOOSH.size);
    const L = clusterLayout(g, GOOSH.parts, F.YBC, GOOSH.size, GOOSH.cx + full.w / 2);
    L.items.forEach((it, i) => {
      const s0 = GOOSH.frames[i]; if (f < s0) return;
      const p = clamp((f - s0) / 4), e = eo(p);
      g.save(); g.globalAlpha = clamp((f - s0) / 2);
      if (p < 1) g.filter = `blur(${lerp(5, 0, e).toFixed(1)}px)`;
      extruded(g, it.p, it.xr, GOOSH.base + lerp(-60, 0, e), { font: F.YBC, size: GOOSH.size, c: BLUE, glowA: lerp(0.5, 0.25, e) });
      g.restore();
    });
  }
  return drawn;
}

// tracked words: keyframes relative to the spoken word (−2 f: Y −40, 90 %, 0 %, blur 8 | +1: −8, 98 %, 85 %, 2 | +3: 0, 100 %, 100 %, 0)
function trackedWord(g, f, w, align) {
  const r = f - w.f0;            // w.f0 = spoken frame
  if (r < -2) return false;
  const y = kf(r, [[-2, -40], [1, -8], [3, 0]]), s = kf(r, [[-2, 0.9], [1, 0.98], [3, 1]]);
  const a = kf(r, [[-2, 0], [1, 0.85], [3, 1]], lin), b = kf(r, [[-2, 8], [1, 2], [3, 0]]);
  const m = metrics(g, w.txt, F.MBL, w.size);
  const xr = align === 'center' ? w.cx + m.w / 2 : w.xr;
  const cx = xr - m.w / 2, cy = w.base - m.asc / 2;
  g.save(); g.globalAlpha = a; g.translate(cx, cy + y); g.scale(s, s); g.translate(-cx, -cy);
  if (b > 0.3) g.filter = `blur(${b.toFixed(1)}px)`;
  extruded(g, w.txt, xr, w.base, { font: F.MBL, size: w.size, c: GOLD, glowA: 0.18, depth: 12 });
  g.restore();
  return true;
}
function behind(f) {
  const g = ctx; let drawn = false;
  if (f >= 99 && f <= 215) drawn = trackedWord(g, f, BEJASH, 'center') || drawn;
  if (f >= 579) { drawn = trackedWord(g, f, VALI, 'right') || drawn; drawn = trackedWord(g, f, INJA, 'right') || drawn; }
  return drawn;
}

window.renderFrame = (f, layer) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, W, H); ctx.filter = 'none'; ctx.globalAlpha = 1;
  const fn = { front, plate, behind }[layer];
  return fn(f);
};

(async () => {
  await loadFonts();
  initThree();
  precompute();
  window.READY = true;
})().catch(e => { window.READY_ERR = String(e && e.stack || e); });
