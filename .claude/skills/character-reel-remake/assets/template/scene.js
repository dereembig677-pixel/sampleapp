// Deterministic scene: render(f) with f = 1-indexed frame number (float allowed). Stage units: 720x1280.
const C = window.COPY, DIR = C.rtl ? -1 : 1; // all wording, sizes and baselines live in copy.js
const $ = (h, p) => { const t = document.createElement('div'); t.innerHTML = h.trim(); const e = t.firstChild; (p || document.body).appendChild(e); return e; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const prog = (f, a, b) => clamp((f - a) / (b - a));
const easeOut = t => 1 - Math.pow(1 - t, 3);
const smooth = t => t * t * (3 - 2 * t);
// monotone-ish keyframe interpolation (Catmull-Rom hermite with clamped tangents)
function K(keys) {
  const n = keys.length, m = [];
  for (let i = 0; i < n; i++) {
    if (i === 0 || i === n - 1) { m.push(0); continue; }
    const d0 = (keys[i][1] - keys[i - 1][1]) / (keys[i][0] - keys[i - 1][0]), d1 = (keys[i + 1][1] - keys[i][1]) / (keys[i + 1][0] - keys[i][0]);
    m.push(d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1));
  }
  if (n > 1) { m[0] = (keys[1][1] - keys[0][1]) / (keys[1][0] - keys[0][0]); m[n - 1] = (keys[n - 1][1] - keys[n - 2][1]) / (keys[n - 1][0] - keys[n - 2][0]); }
  return f => {
    if (f <= keys[0][0]) return keys[0][1]; if (f >= keys[n - 1][0]) return keys[n - 1][1];
    let i = 0; while (f > keys[i + 1][0]) i++;
    const h = keys[i + 1][0] - keys[i][0], t = (f - keys[i][0]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * keys[i][1] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * keys[i + 1][1] + (t3 - t2) * h * m[i + 1];
  };
}
const mix = (c0, c1, t) => `rgb(${c0.map((v, i) => Math.round(lerp(v, c1[i], t))).join(',')})`;
function CK(keys) { const ch = [0, 1, 2].map(i => K(keys.map(k => [k[0], k[1][i]]))); return f => ch.map(c => clamp(c(f), 0, 255)); }
const rgb = (c, a = 1) => `rgba(${c.map(Math.round).join(',')},${a})`;
const hash = (x, y, z = 0) => { let s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };

const stage = document.getElementById('stage');
const layer = (id, z) => { const e = $(`<div class="layer" id="${id}" style="z-index:${z}"></div>`, stage); return e; };

/* ---------- words that blur in from the lower right ---------- */
function word(parent, txt, cls, x, baseline, size, spacing, opt = {}) {
  const e = $(`<div class="w ${cls}" style="font-size:${size}px;letter-spacing:${spacing || 0}em;left:${x}px;top:${baseline}px">${txt}</div>`, parent);
  e._b = baseline; const m = document.createElement('span'); m.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline'; e.appendChild(m); e._a = m.getBoundingClientRect().bottom - e.getBoundingClientRect().top; m.remove(); return e;
}
const W = (p, [t, cls, base, size, ls]) => word(p, t, cls, 0, base, size, ls);
function blurIn(e, f, a, b, o = {}) {
  const t = easeOut(prog(f, a, b)), dx = DIR * (o.dx ?? 10), dy = o.dy ?? 14, bl = o.blur ?? 7;
  const op = smooth(prog(f, a, a + (b - a) * (o.opSpan ?? .75)));
  e.style.opacity = op; e.style.transform = `${e.classList.contains('ctr') ? 'translateX(-50%) ' : ''}translate(${dx * (1 - t)}px,${dy * (1 - t)}px) translateY(${-e._a}px)`;
  e.style.filter = t < 1 ? `blur(${(bl * (1 - t)).toFixed(2)}px)` : 'none';
}

function line(words, cx, gap) { const W = words.map(w => w.offsetWidth), T = W.reduce((a, b) => a + b, 0) + gap * (words.length - 1); let x = cx + DIR * -1 * T / 2; words.forEach((w, i) => { if (C.rtl) x -= W[i]; w.style.left = x + 'px'; x += C.rtl ? -gap : W[i] + gap; }); }
/* ---------- WebGL helpers ---------- */
function GL(w, h, fs, imgs, vs) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('webgl', { alpha: true, premultipliedAlpha: true, preserveDrawingBuffer: true });
  const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(o)); return o; };
  const p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}')); g.attachShader(p, sh(g.FRAGMENT_SHADER, fs)); g.linkProgram(p); g.useProgram(p);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(p, 0, 'p'); g.vertexAttribPointer(g.getAttribLocation(p, 'p'), 2, g.FLOAT, false, 0, 0);
  imgs.forEach((im, i) => { g.activeTexture(g.TEXTURE0 + i); g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im); for (const [k, v] of [[g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE], [g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR]]) g.texParameteri(g.TEXTURE_2D, k, v); g.uniform1i(g.getUniformLocation(p, 't' + i), i); });
  return { c, draw(u) { g.viewport(0, 0, w, h); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT); for (const k in u) { const l = g.getUniformLocation(p, k), v = u[k]; Array.isArray(v) ? g['uniform' + v.length + 'fv'](l, v) : g.uniform1f(l, v); } g.drawArrays(g.TRIANGLE_STRIP, 0, 4); g.finish(); } };
}
const load = s => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = j; i.src = s; });

/* ---------- studio backdrop, painted in code ---------- */
function studio(parent) {
  const c = document.createElement('canvas'); c.width = 1080; c.height = 1920; c.className = 'full'; parent.appendChild(c); const g = c.getContext('2d'); g.scale(1.5, 1.5);
  const v = g.createLinearGradient(0, 0, 0, 1280);[[0, '#061835'], [.12, '#081e3f'], [.35, '#081c3b'], [.62, '#05152f'], [.75, '#061733'], [.768, '#0a2242'], [.79, '#04142f'], [.83, '#091d42'], [.88, '#14305c'], [.95, '#1c3a66'], [1, '#17305a']].forEach(([a, b]) => v.addColorStop(a, b)); g.fillStyle = v; g.fillRect(0, 0, 720, 1280);
  let r = g.createRadialGradient(200, 260, 20, 200, 260, 460); r.addColorStop(0, 'rgba(20,58,104,.30)'); r.addColorStop(1, 'rgba(20,58,104,0)'); g.fillStyle = r; g.fillRect(0, 0, 720, 1280);
  r = g.createLinearGradient(430, 0, 720, 0); r.addColorStop(0, 'rgba(0,6,24,0)'); r.addColorStop(1, 'rgba(0,6,24,.52)'); g.fillStyle = r; g.fillRect(0, 0, 720, 1280);
  r = g.createLinearGradient(0, 0, 140, 0); r.addColorStop(0, 'rgba(0,6,24,.28)'); r.addColorStop(1, 'rgba(0,6,24,0)'); g.fillStyle = r; g.fillRect(0, 560, 720, 500);
  // soft paper mottling + film grain so the gradients never band
  g.setTransform(1, 0, 0, 1, 0, 0); const n = document.createElement('canvas'); n.width = 54; n.height = 96; const ng = n.getContext('2d'), nd = ng.createImageData(54, 96);
  for (let i = 0; i < 54 * 96; i++) { const q = hash(i % 54, i / 54 | 0) * 255; nd.data.set([q * .35, q * .6, q, 255], i * 4); } ng.putImageData(nd, 0, 0); g.globalAlpha = .028; g.filter = 'blur(16px)'; g.imageSmoothingQuality = 'high'; g.drawImage(n, 0, 0, 1080, 1920); g.globalAlpha = 1; g.filter = 'none';
  const d = g.getImageData(0, 0, 1080, 1920), a = d.data; let s = 7; for (let i = 0; i < a.length; i += 4) { s = (s * 16807) % 2147483647; const q = (s / 2147483647 - .5) * 5; a[i] += q; a[i + 1] += q; a[i + 2] += q; } g.putImageData(d, 0, 0);
  return c;
}

/* ---------- the character (own layer, puppet-warped) ---------- */
const CH = window.CHAR; // {x,y,w,h in stage units, neck:[u,v], chest..., eyes}
const charFS = `precision highp float;varying vec2 v;uniform sampler2D t0,t1,t2;uniform vec2 neck;uniform vec2 tilt;uniform float breath,mixB,blink,sweepT,gain,asp;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float band(float y,float c,float w){return exp(-pow((y-c)/w,2.));}
void main(){vec2 u=v;
 // head: rotate + nod around the neck, falling off into the collar
 float k=1.-smoothstep(neck.y-.035,neck.y+.045,u.y);
 vec2 d=(u-neck)*vec2(1.,asp);float a=tilt.x*k;d=mat2(cos(a),sin(a),-sin(a),cos(a))*d;u=neck+d/vec2(1.,asp);u.y+=tilt.y*k;
 // breathing: shoulders and chest rise, seat stays planted
 float b=smoothstep(.0,neck.y+.05,u.y)*0.+(1.-smoothstep(neck.y+.02,.52,v.y));
 u.y+=breath*b;u.x+=(u.x-neck.x)*-breath*2.2*smoothstep(neck.y,neck.y+.1,v.y)*(1.-smoothstep(.36,.52,v.y));
 vec4 c=mix(texture2D(t0,u),texture2D(t1,u),mixB);c=mix(c,texture2D(t2,u),blink);
 // light sweep: blocky, frosted, runs over the figure as the camera settles
 float l=dot(c.rgb,vec3(.3,.59,.11));
 if(sweepT>0.&&sweepT<1.){
  vec2 g1=floor(v*vec2(30.,30.*asp)),g2=floor(v*vec2(15.,15.*asp));float n=h(g1)*.5+h(g2+7.)*.5;
  float y=v.y+(n-.5)*.075+(v.x-.5)*-.10;
  float cen=mix(-.12,1.15,sweepT);float m=band(y,cen,.10)*(.72+.3*n);
  vec3 fro=c.a*vec3(.80,.83,.87)*(.34+.78*pow(max(l/max(c.a,.01),0.),.5));
  c.rgb=mix(c.rgb,fro,clamp(m,0.,.9));}
 gl_FragColor=vec4(c.rgb*gain,c.a);}`;

async function build() {
  const I = Object.fromEntries(await Promise.all(Object.entries(window.ASSETS).map(async ([k, s]) => [k, await load(s)])));
  await Promise.all(['300 40px IT', '400 40px IT', '500 40px IT', '800 40px IT', '900 40px IT', '400 40px Script'].map(s => document.fonts.load(s)));
  const S1 = layer('s1', 1), S2 = layer('s2', 2), S3 = layer('s3', 3), S4 = layer('s4', 4);

  /* ================= SHOT 1 : You are Growing ================= */
  const cam1 = $('<div class="cam"></div>', S1), bg1 = $('<div class="full"></div>', cam1); studio(bg1).style.transform = 'scale(1.6)';
  bg1.innerHTML = ''; const st1 = studio(bg1); st1.style.cssText += 'left:0;top:0';
  const pnl = $('<div class="cam"></div>', cam1);
  $(`<div class="panel"><div class="pfill"></div><div class="pedge"></div></div>`, pnl);
  const text1 = $('<div class="cam"></div>', pnl);
  const sq = $(`<svg class="abs" style="left:328px;top:${C.s1.squiggleTop}px" width="66" height="54" viewBox="0 0 66 54"><path id="sq" d="M4 47 C16 45 27 33 29 18 C30 7 24 3 19.5 8 C14 14 20 33 27 41 C32 47 38 42 43 33 C48 24 44 17 39 21 C34 26 36 42 45 46 C51 48.5 57 46 62 46.5" fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" pathLength="100" stroke-dasharray="100 200"/></svg>`, text1);
  const w1 = C.s1.small.map(a => W(text1, a)), w1b = W(text1, C.s1.big); w1b.style.left = '360px';
  w1b.classList.add('ctr'); line(w1, 360, 9); [...w1, w1b].forEach(e => e.style.top = e._b + 'px');
  const chip = $(`<div class="chip"><svg width="34" height="34" viewBox="0 0 34 34"><path d="${badge(17, 17, 15.5, 13.2, 10)}" fill="#fff"/><path d="M11.8 17.4 L15.6 21 L22.4 13.6" fill="none" stroke="#04184a" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`, pnl);
  const pill = $(`<div class="pill"><svg width="22" height="22" viewBox="0 0 22 22"><path d="M4 18 L18 4 M6.5 4 H18 V15.5" fill="none" stroke="#fff" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`, pnl);
  const glowBack = $('<div class="charglow"></div>', cam1);
  const shadow1 = $(shadowSVG(), cam1);
  const cg = GL(CH.pw, CH.ph, charFS, [I.char, I.char2, I.blink]); cg.c.className = 'char'; Object.assign(cg.c.style, { left: CH.x + 'px', top: CH.y + 'px', width: CH.w + 'px', height: CH.h + 'px' }); cam1.appendChild(cg.c);
  const isl = $('<canvas class="full" width="1080" height="1920"></canvas>', S1), ig = isl.getContext('2d');
  const Z1 = K([[1, 2.08], [2, 1.78], [3, 1.6], [4, 1.48], [5, 1.4], [6, 1.333], [7, 1.285], [8, 1.25], [9, 1.215], [10, 1.185], [11, 1.16], [12, 1.137], [13, 1.116], [15, 1.088], [17, 1.064], [19, 1.044], [23, 1.018], [27, 1.004], [32, 1], [40, 1.0], [44, 1.002], [47, 1.006], [50, 1.018], [53, 1.034], [56, 1.067], [58, 1.102], [59, 1.125], [60, 1.152], [61, 1.19], [62, 1.235], [63, 1.29]]);
  const X1 = K([[41, 0], [44, -.4], [47, -1.9], [50, -6.2], [53, -15.5], [56, -33.3], [58, -53], [59, -66.5], [60, -82.5], [61, -110], [62, -146], [63, -190]]);
  const Y1 = K([[1, 104], [2, 88], [3, 73], [4, 61], [5, 51], [6, 43], [8, 32], [10, 22.5], [12, 16], [15, 9.8], [17, 7.3], [20, 4.6], [23, 2.2], [29, 0], [56, 1.6], [62, 0]]);
  const PY = K([[1, 108], [2, 105], [3, 99], [4, 92], [6, 76], [8, 64], [10, 56], [12, 44], [15, 34], [17, 27], [20, 19], [23, 12], [26, 6], [29, .5], [32, -2.8], [35, -6], [38, -9], [41, -11.8], [44, -14], [50, -17], [56, -19.5], [62, -21]]);
  // island pill: position / heading / length of the travelling streak (screen space)
  const IP = [[1, 360, 66], [2, 360, 122], [3, 360, 150], [4, 360, 164], [6, 360, 180], [9, 360, 190], [13, 360, 197], [20, 360, 199], [24, 358, 197], [28, 355, 195], [31, 347, 192], [34, 331, 189], [37, 304, 187], [40, 267, 189], [43, 219, 200], [46, 157, 224], [49, 91, 272], [52, 35, 368], [55, 20, 512], [57, 55, 628], [58, 100, 684], [59, 170, 716], [60, 246, 726], [61, 385, 708], [62, 590, 676], [63, 860, 640]];
  const IX = K(IP.map(a => [a[0], a[1]])), IY = K(IP.map(a => [a[0], a[2]]));
  const IL = K([[24, 77], [28, 78], [34, 88], [40, 110], [46, 126], [52, 146], [56, 170], [58, 190], [60, 230], [61, 260], [62, 330]]), IW = K([[1, 58], [2, 50], [3, 44], [5, 37], [9, 31], [14, 28], [30, 27], [40, 27], [52, 26], [58, 24], [60, 25], [62, 25]]);
  function island(f) {
    ig.setTransform(1.5, 0, 0, 1.5, 0, 0); ig.clearRect(0, 0, 720, 1280); if (f > 62.9) return;
    ig.strokeStyle = '#fff'; ig.lineCap = 'round'; ig.lineJoin = 'round';
    const w = IW(f); let L = f < 24 ? 77 * Z1(f) : IL(f);
    if (f < 35.5) { ig.fillStyle = '#fff'; const x = IX(f), y = IY(f); ig.translate(x, y); ig.rotate(-.085 * Math.pow(prog(f, 27, 36), 1.4)); ig.beginPath(); ig.roundRect(-L / 2, -w / 2, L, w, 13.5 * Math.min(1.25, Z1(f))); ig.fill(); return; }
    // walk the path both ways from the current centre so the body bends along the arc
    const pt = q => [IX(q), IY(q)];
    const walk = (dir, len) => { const o = []; let q = f, [px, py] = pt(f), acc = 0; while (acc < len && q > -90 && q < 63.9) { q += dir * .05; let [x, y] = q > 35 ? pt(q) : [pt(35)[0] + (35 - q) * 4, pt(35)[1] - .42 * (35 - q)]; acc += Math.hypot(x - px, y - py); px = x; py = y; o.push([x, y]); } return o; };
    const inner = Math.max(0, L / 2 - w / 2), P = [...walk(-1, inner).reverse(), pt(f), ...walk(1, inner)];
    ig.lineWidth = w; ig.beginPath(); P.forEach((p, i) => i ? ig.lineTo(...p) : ig.moveTo(...p)); ig.stroke();
  }
  function shot1(f) {
    const z = Z1(f), x = X1(f); cam1.style.transform = `translate(${x}px,${Y1(f)}px) scale(${z})`;
    bg1.style.transform = `scale(1.34,1.05)`;
    pnl.style.transform = `translateY(${PY(f)}px)`;
    const s = easeOut(prog(f, 1.5, 21)); document.getElementById('sq').setAttribute('stroke-dasharray', `${(s * 100).toFixed(2)} 300`); sq.style.opacity = prog(f, 1.5, 2.5);
    blurIn(w1[0], f, 5.5, 10, { dx: -12, dy: 10 }); blurIn(w1[1], f, 10, 16, { dx: 8, dy: 12 }); blurIn(w1b, f, 14, 21.5, { dx: 0, dy: 12, blur: 9 });
    const cr = lerp(20, 14, easeOut(prog(f, 1, 24))), par = 1 + .10 * (1 - easeOut(prog(f, 1, 22)));
    chip.style.transform = `translate(${(par - 1) * 60}px,${(par - 1) * 10}px) rotate(${cr}deg) scale(${par})`;
    pill.style.transform = `translate(${-(par - 1) * 160}px,${-(par - 1) * 60}px) scale(${par})`;
    puppet(f, 0, prog(f, 1.6, 20)); island(f);
    const bl = f < 59.4 ? 0 : lerp(0, 9, Math.pow(prog(f, 59.4, 62.2), 1)), br = lerp(1, 1.3, prog(f, 60, 62.5));
    S1.style.filter = bl > .05 ? `blur(${bl}px) brightness(${br}) saturate(${lerp(1, 1.12, prog(f, 60, 62.5))})` : (f < 6 ? `blur(${lerp(7, 0, easeOut(prog(f, 1, 6.5)))}px)` : 'none');
  }
  function puppet(f, moodB, sweep) {
    const t = f / 30, tl = .016 * Math.sin(t * 2.1 + .4) + .008 * Math.sin(t * 4.3 + 1.), nod = .0016 * Math.sin(t * 2.7), br = .0022 * (0.5 + .5 * Math.sin(t * 3.3));
    let bk = 0; for (const b of [33, 50, 203, 226]) { const d = f - b; if (d >= 0 && d < 5) bk = Math.max(bk, [.45, 1, 1, .8, .35][Math.floor(d)]); }
    cg.draw({ neck: CH.neck, tilt: [tl, nod], breath: br, mixB: moodB, blink: bk, sweepT: sweep, gain: 1, asp: CH.h / CH.w });
  }

  /* ================= SHOT 2 : Your profits aren't ================= */
  const bg2 = $('<div class="full" style="background:#010205"></div>', S2), zz = $('<canvas class="full" width="1080" height="1920" style="filter:blur(13px)"></canvas>', S2), zg = zz.getContext('2d');
  const trail = $('<canvas class="full" width="1080" height="1920"></canvas>', S2), tg = trail.getContext('2d');
  const card2 = $(`<div class="card2"><div class="c2fill"></div><div class="c2edge"></div><svg class="abs" style="left:0;top:0;overflow:visible" width="464" height="464" viewBox="0 0 464 464"><g id="arrow"><path d="M-84 0 H84 M-4.5 -88 L84 0 L-4.5 88" fill="none" stroke-width="20" stroke-linecap="round" stroke-linejoin="miter"/></g></svg></div>`, S2);
  const w2 = C.s2.map(a => W(card2, a));
  line(w2, 232, 7.5);
  const ang = K([[62, -58], [63, -45], [64, -28], [65, -17], [66, -7.5], [67, -1], [68, 3.5], [69, 8], [70, 12], [72, 17.5], [75, 25], [78, 31], [82, 37], [86, 41], [92, 44], [97, 45]]);
  const cx2 = K([[63, 428], [64, 408], [65, 398], [66, 393], [68, 387], [72, 374], [75, 367], [78, 364], [82, 360], [86, 351], [90, 349], [96, 348], [110, 346]]), cs2 = K([[63, 398], [66, 406], [68, 414], [72, 436], [78, 451], [86, 462], [92, 464], [96, 454], [99, 428], [102, 404], [106, 380], [110, 366]]);
  const RED = [255, 14, 14], arrowC = CK([[72, [255, 255, 255]], [75, [255, 184, 188]], [78, [255, 74, 78]], [81, [255, 12, 12]], [84, [255, 40, 42]], [87, [255, 92, 98]], [89, [255, 140, 146]], [92, [255, 220, 224]], [94, [255, 255, 255]]]);
  const zzC = CK([[63, [22, 74, 112]], [66, [42, 88, 122]], [69, [66, 78, 98]], [72, [84, 82, 92]], [75, [122, 82, 88]], [78, [140, 62, 66]], [82, [208, 8, 12]], [86, [150, 2, 4]], [97, [134, 0, 2]]]);
  const edgeL = CK([[63, [18, 58, 96]], [68, [52, 66, 92]], [72, [60, 62, 82]], [76, [112, 72, 90]], [80, [150, 40, 58]], [84, [158, 14, 34]], [92, [184, 8, 24]], [97, [170, 6, 20]]]), edgeR = CK([[63, [10, 42, 84]], [68, [26, 38, 92]], [76, [44, 32, 84]], [84, [68, 24, 62]], [92, [66, 12, 28]], [97, [50, 8, 14]]]), edgeB = CK([[63, [8, 48, 104]], [68, [28, 50, 118]], [76, [66, 40, 104]], [84, [120, 24, 60]], [92, [150, 10, 28]], [97, [120, 10, 20]]]);
  const keyP = o => { const k = o.map(([f, ...v]) => [f, v]); return [0, 1].map(i => K(k.map(([f, v]) => [f, v[i]]))); };
  // big out-of-focus chart line behind the glass card
  const Z = [keyP([[63, 300, 566], [68, 200, 566], [82, 190, 545], [97, 190, 548]]), keyP([[63, 262, 566], [64, 210, 545], [66, 120, 500], [68, 70, 474], [72, 32, 425], [78, -4, 330], [84, -18, 265], [97, -22, 268]]), keyP([[63, 250, 640], [64, 170, 640], [66, 60, 640], [68, 0, 640], [72, -95, 640], [80, -230, 640], [97, -260, 640]]), keyP([[63, 290, 720], [66, 190, 790], [68, 160, 842], [72, 128, 878], [78, 100, 925], [84, 80, 965], [97, 66, 985]]), keyP([[63, 330, 740], [68, 280, 790], [84, 260, 830], [97, 250, 830]])];
  const g2 = [CK([[63, [2, 40, 98]], [70, [8, 26, 84]], [76, [24, 10, 62]], [84, [32, 4, 42]], [92, [8, 1, 6]], [97, [3, 0, 2]]]), CK([[63, [2, 10, 24]], [72, [4, 6, 18]], [80, [14, 2, 14]], [88, [26, 0, 8]], [97, [38, 0, 2]]]), CK([[63, [4, 8, 14]], [72, [10, 8, 14]], [80, [40, 2, 8]], [88, [92, 2, 6]], [97, [104, 3, 5]]])];
  function shot2(f) {
    const a = f => f.map(Math.round).join(',');
    bg2.style.background = `radial-gradient(420px 330px at 520px 905px, rgba(${a(g2[0](f))},.52), transparent 100%),radial-gradient(620px 760px at 560px 180px, rgba(${a(g2[1](f))},.85), transparent 100%),radial-gradient(430px 520px at 60px 610px, rgba(${a(g2[2](f))},.62), transparent 100%),radial-gradient(520px 520px at 40px 1260px, rgba(24,24,25,.95), transparent 100%),#010103`;
    zg.setTransform(1.5, 0, 0, 1.5, 0, 0); zg.clearRect(0, 0, 720, 1280); zg.strokeStyle = rgb(zzC(f), .95 * prog(f, 62.6, 65)); zg.lineWidth = lerp(32, 62, prog(f, 64, 84)); zg.lineJoin = 'round'; zg.lineCap = 'round'; zg.beginPath(); const P = Z.map(k => [k[0](f), k[1](f)]);
    zg.moveTo(...P[0]); for (let i = 1; i < 4; i++) zg.arcTo(...P[i], ...P[i + 1], 34); zg.lineTo(...P[4]); zg.stroke();
    // the white streak slams into the card then breaks into fading pixels
    tg.setTransform(1.5, 0, 0, 1.5, 0, 0); tg.clearRect(0, 0, 720, 1280); const ex = cx2(f) - cs2(f) / 2;
    const fz = K([[63, 11], [64, 8.5], [65, 6], [66, 4], [67, 2.4], [69, .9], [70, .3]])(f); trail.style.filter = `blur(${fz}px)`;
    if (f < 72.5) { const n = 7; for (let i = 0; i < n; i++) { const x = ex + (f < 64 ? -46 : 0) - 47 * i * .98 - 47 + 6; const life = K([[63, 1], [65.4 - i * .05, 1], [66.2 + (n - i) * .5 - 2.2 + (i == 0 ? 2.8 : i == 1 ? 1 : 0), i < 2 ? .75 : .35], [68.2 + (i == 0 ? 4.2 : i == 1 ? 1.9 : i == 2 ? .8 : 0), 0]])(f); if (life <= 0) continue; const g = K([[65, 0], [68, 1]])(f); tg.fillStyle = `rgba(${lerp(255, 175, prog(f, 67, 70))},${lerp(255, 175, prog(f, 67, 70))},${lerp(255, 182, prog(f, 67, 70))},${life})`; tg.beginPath(); tg.roundRect(x, lerp(626, 617, g), 48, lerp(28, 46, g), lerp(0, 9, prog(f, 67, 69))); tg.fill(); } }
    const s = cs2(f) / 464; card2.style.transform = `translate(${cx2(f) - 232}px,${640 - 232}px) scale(${s})`;
    const cb = K([[63, 12], [64, 9], [65, 6.6], [66, 4.6], [67, 3], [68, 1.5], [69.5, 0]])(f); card2.style.filter = cb > .02 ? `blur(${cb}px)` : 'none';
    card2.firstChild.style.backgroundColor = `rgba(3,8,16,${.78 * (1 - prog(f, 68, 72))})`; card2.style.setProperty('--l', rgb(edgeL(f), lerp(.72, .95, prog(f, 74, 82)))); card2.style.setProperty('--r', rgb(edgeR(f), .8)); card2.style.setProperty('--b', rgb(edgeB(f), lerp(.62, .95, prog(f, 74, 82)))); card2.style.setProperty('--g', rgb(g2[2](f), .5));
    const ar = document.getElementById('arrow'); ar.setAttribute('transform', `translate(${232 + lerp(-3, 2, prog(f, 68, 88))} ${199}) rotate(${ang(f)}) scale(${lerp(.95, 1, prog(f, 66, 84))})`); ar.firstChild.setAttribute('stroke', rgb(arrowC(f)));
    blurIn(w2[0], f, 66, 70.5, { blur: 6, dx: 6, dy: 4 }); blurIn(w2[1], f, 70, 75.5, { blur: 6, dx: -14, dy: 2 }); blurIn(w2[2], f, 73.5, 80.5, { blur: 6, dx: -14, dy: 2 });
    const fd = 1 - smooth(prog(f, 103.5, 109)); card2.style.opacity = fd; zz.style.opacity = 1 - smooth(prog(f, 102.5, 108));
  }

  /* ================= SHOT 3 : More customers mean more tasks ================= */
  const bg3 = $('<div class="full bg3"></div>', S3), top3 = $('<div class="full top3"></div>', S3), cam3 = $('<div class="cam" style="transform-origin:360px 651px"></div>', S3);
  const ring = $(`<svg class="abs" style="left:0;top:291px;overflow:visible" width="720" height="720" viewBox="-360 -360 720 720"><defs><linearGradient id="rg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a0bc4e"/><stop offset=".5" stop-color="#adbd5a"/><stop offset="1" stop-color="#bdc970"/></linearGradient><linearGradient id="rm" x1="0" y1="1" x2="0" y2="0"><stop id="rm1" offset="0" stop-color="#fff"/><stop id="rm2" offset=".5" stop-color="#000"/></linearGradient><mask id="rk"><rect x="-360" y="-360" width="720" height="720" fill="url(#rm)"/></mask></defs><g mask="url(#rk)"><circle r="225" fill="none" stroke="url(#rg)" stroke-width="25"/><circle r="203" fill="rgba(70,86,30,.13)" stroke="#94ad3a" stroke-width="1.2"/></g></svg>`, cam3);
  const mossFS = `precision highp float;varying vec2 v;uniform sampler2D t0;uniform float rot,thr,ex,soft;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
  void main(){vec2 p=(v-.5)/${window.MOSS.r.toFixed(4)};float r=length(p);vec2 u=v;
   if(r<.93){float z=sqrt(1.-r*r);float k=1.-smoothstep(.72,.93,r);float a=rot*k;vec3 q=vec3(p.x*cos(a)-z*sin(a),p.y,0.);u=.5+q.xy*${window.MOSS.r.toFixed(4)};}
   vec4 c=texture2D(t0,u);float l=dot(c.rgb,vec3(.35,.55,.1))/max(c.a,.01);
   vec3 q=c.rgb/max(c.a,.01);q=pow(q,vec3(.92))*vec3(1.02,1.06,.92);
   float mL=0.;for(int i=0;i<8;i++){float a2=float(i)*.7854;vec4 cc=texture2D(t0,clamp(u+.035*vec2(cos(a2),sin(a2)),.02,.98));mL+=dot(cc.rgb,vec3(.35,.55,.1))/8.;}
   float w=.10+clamp((l-mL)*1.25+.32,0.,.62)+.20*(p.x*.5+.5)+.20*n(v*8.);float m=smoothstep(thr,thr+soft,w);
   float hot=(1.-smoothstep(thr+soft,thr+soft+.34,w))*m*smoothstep(.34,.72,thr);
   vec3 o=q*ex+hot*vec3(.80,.84,.24)*.80+max(0.,ex-1.)*l*vec3(.9,.95,.5)*1.2;
   float al=c.a*m;gl_FragColor=vec4(min(o,1.)*al,al);}`;
  const mg = GL(I.moss.width, I.moss.height, mossFS, [I.moss]), MR = 166 / window.MOSS.r; mg.c.className = 'abs';
  const mossWrap = $(`<div class="abs" style="left:${360 - MR / 2}px;top:${651 - MR / 2}px;width:${MR}px;height:${MR}px"></div>`, cam3); mg.c.style.cssText = 'left:0;top:0;width:100%;height:100%'; const halo = $('<div class="abs" style="left:50%;top:50%;width:360px;height:360px;margin:-180px;border-radius:50%;background:radial-gradient(closest-side,rgba(214,232,96,.55) 80%,rgba(214,232,96,.0) 100%)"></div>', mossWrap); mossWrap.appendChild(mg.c);
  const mgl = document.createElement('canvas'); mgl.width = mgl.height = 384; mgl.className = 'abs'; mgl.style.cssText = 'left:0;top:0;width:100%;height:100%;mix-blend-mode:screen'; mossWrap.appendChild(mgl); const mglc = mgl.getContext('2d');
  const text3 = $('<div class="cam"></div>', cam3); 
  const w3 = C.s3.line1.map(a => W(text3, a)), w3b = C.s3.line2.map(o => Object.assign(W(text3, o.word), { o }));
  line(w3, 360, 8); line(w3b, 360, C.s3.gap2);
  const px = $('<canvas class="full" width="1080" height="1920"></canvas>', S3), pg = px.getContext('2d');
  const S = K([[98, 1.72], [101, 1.62], [103, 1.5], [105, 1.4], [107, 1.325], [109, 1.275], [111, 1.235], [113, 1.21], [116, 1.18], [119, 1.158], [122, 1.137], [125, 1.119], [128, 1.1], [131, 1.08], [134, 1.057], [137, 1.03], [140, 1], [143, .96], [146, .92], [149, .872], [152, .825], [155, .792], [158, .765], [161, .748], [165, .74], [170, .745], [174, .754], [178, .768], [182, .786], [184, .806], [185, .82]]);
  const CARDS = [ // x, y on screen when S=.768, scale, pop frame, priority index; the labels come from copy.js
    [150.5, 508, 1, 144.5, 0], [585, 569, 1, 146.8, 1], [79, 695.5, 1, 148.8, 0], [247, 872, 1, 150.8, 2], [557, 810, 1, 153, 2], [518, 932, .62, 158.9, 3], [415, 980, .62, 159.8, 3], [120, 946, .62, 160.6, 2], [64, 420.5, .62, 161.4, 3], [663, 460, .62, 162.4, 2], [629, 654, .46, 163.4, 3], [182, 633, .46, 164.4, 2], [229, 760, .37, 165.3, 3], [588, 741, .37, 166.2, 2], [621, 1026, .37, 167.2, 3]].map((c, i) => [...c.slice(0, 4), C.priorities[c[4]], C.tasks[i]]);
  const PC = Object.fromEntries(C.priorities.map((p, i) => [p, ['#ffb083', '#c9ff70', '#ffe873', '#ffe873'][i]]));
  const veil = $('<div class="abs" style="left:0;top:0;width:100%;height:100%;border-radius:50%;transform:scale(.88);background:rgba(220,232,150,.55)"></div>', mossWrap);
  const cards = CARDS.map(([x, y, s, t0, p, l], i) => { const e = $(`<div class="task ${s < 1 ? 'sm' : ''}"><div class="tb"></div><span class="pr" style="background:${PC[p]};box-shadow:0 0 10px ${PC[p]}">${p}</span><span class="tl">${l}</span></div>`, cam3); return Object.assign(e, { d: { x: 360 + (x - 360) / .768, y: 651 + (y - 649) / .768, s: s / .768, t0, l, p, i } }); });
  const LB = C.tasks, PB = C.priorities;
  // joined scripts (Persian/Arabic) shuffle whole words; Latin decodes letter by letter
  const scr = (t, k, seed, pool) => C.rtl ? (k >= .5 ? t : pool[Math.floor(hash(seed, Math.floor(k * 11), 5) * pool.length)]) : [...t].map((c, j) => c === ' ' || hash(j, seed, 3) < k * 1.6 ? c : String.fromCharCode((/[A-Z]/.test(c) ? 65 : 97) + Math.floor(hash(j, seed, Math.floor(k * 60)) * 26))).join('');
  // pixel clusters: [col,row, on, peak, off] in a grid riding the camera
  const PXC = [[-5, -9, 111, 117, 125], [-4, -9, 111.5, 114, 122], [-4, -8, 113, 119, 126.5], [-3, -6, 109, 112, 121], [-2, -6, 112.5, 115, 122], [-1, -6, 114.5, 118, 123], [0, -6, 117, 119, 121.5], [-4, -6, 115, 122, 126], [-5, -6, 118, 123, 129.5], [2, -5, 108.5, 112, 117.5], [3, -4, 109, 113, 119.5], [3, -5, 112, 117, 122], [4, -5, 115, 120, 128], [2, -4, 114.5, 118, 124], [2, -3, 113, 117, 125], [1, -5, 116.5, 118, 120.5], [1, -4, 118, 121, 126], [1, -3, 120, 123, 128.5], [3, -10, 112.5, 118, 121.5], [3, -9, 113.5, 118, 124], [4, -10, 116, 121, 127], [4, -11, 118, 123, 130.5], [5, -11, 121, 125, 128]];
  function shot3(f) {
    const s = S(f), dz = smooth(prog(f, 98, 105)); cam3.style.transform = `scale(${s})`;
    const ap = smooth(prog(f, 101.5, 110)), hot = 1 - smooth(prog(f, 106, 117));
    // lime light floods up from the floor
    const e = lerp(1500, -260, smooth(prog(f, 100.5, 109.5)));
    bg3.style.webkitMaskImage = f < 110 ? `linear-gradient(to bottom, transparent ${e - 260}px, #000 ${e + 420}px)` : 'none';
    bg3.style.filter = `brightness(${1 + .34 * hot}) saturate(${1 - .12 * hot})`; bg3.style.opacity = prog(f, 100, 103);
    top3.style.opacity = smooth(prog(f, 103, 111)); top3.style.transform = `translate(${lerp(0, -8, prog(f, 105, 188))}px,${lerp(-30, 0, easeOut(prog(f, 104, 122)))}px) scale(${lerp(1.15, 1.04, prog(f, 104, 188))})`;
    const wh = $wash(f); wash.style.opacity = wh;
    const rq = smooth(prog(f, 100, 105)); document.getElementById('rm1').setAttribute('offset', clamp(rq * 1.35 - .28)); document.getElementById('rm2').setAttribute('offset', clamp(rq * 1.35 + .02)); ring.querySelector('g').style.display = rq <= 0 ? 'none' : ''; if (rq >= 1) { document.getElementById('rm2').setAttribute('stop-color', '#fff'); } else document.getElementById('rm2').setAttribute('stop-color', '#000');
    ring.style.filter = hot > 0 ? `brightness(${1 + .16 * hot}) saturate(${1 - .42 * hot}) drop-shadow(0 0 ${8 * hot}px rgba(232,240,160,${.55 * hot}))` : 'none';
    const thr = K([[97.5, 1.12], [98.5, 1.01], [99, .985], [100, .93], [101, .86], [102, .77], [103, .67], [104, .58], [105, .49], [106, .38], [107, .22], [108, .02], [109, -.3]])(f);
    mg.draw({ rot: lerp(.16, -.22, prog(f, 98, 188)), thr, ex: 1 + .16 * hot, soft: .10 }); mossWrap.style.display = f < 97.5 ? 'none' : '';
    veil.style.opacity = K([[104, 0], [106.5, .36], [109, .34], [113, .16], [118, 0]])(f); halo.style.opacity = K([[105, 0], [109, .55], [120, .32], [188, .28]])(f);
    mglc.globalCompositeOperation = 'source-over'; mglc.filter = 'none'; mglc.clearRect(0, 0, 384, 384); const gl = Math.max(hot, .14); mglc.filter = `blur(${f < 107 ? 4 : 7}px) brightness(1.15)`; mglc.globalAlpha = gl * .5; mglc.drawImage(mg.c, 0, 0, 384, 384); mglc.filter = 'none'; if (f < 108) { mglc.filter = 'blur(13px) brightness(1.0)'; mglc.drawImage(mg.c, 0, 0, 384, 384); mglc.filter = 'none'; }
    mglc.globalAlpha = 1;
    pg.setTransform(1.5, 0, 0, 1.5, 0, 0); pg.clearRect(0, 0, 720, 1280);
    if (f > 108 && f < 131) { const g = 39.5 * s / 1.08, ox = 376 + (f - 108) * .9, oy = 452 - (f - 108) * .6; for (const [c, r, a, p, z] of PXC) { const o = f < p ? smooth(prog(f, a, p - 1)) : 1 - smooth(prog(f, p, z)); if (o <= 0) continue; const q = lerp(1, .62, 1 - o); pg.fillStyle = `rgba(${lerp(196, 246, o)},${lerp(200, 255, o)},${lerp(96, 108, o)},${o * .98})`; pg.fillRect(ox + c * g, oy + r * g + g, g + .35, g + .35); } }
    blurIn(w3[0], f, 111.5, 118, { dx: 0, dy: 14, blur: 7 }); blurIn(w3[1], f, 116, 123, { dx: 26, dy: 4, blur: 7 }); blurIn(w3[2], f, 119, 127, { dx: 34, dy: 4, blur: 7 }); w3b.forEach(e => blurIn(e, f, ...e.o.in, e.o));
    cards.forEach(c => {
      const { x, y, s: cs, t0, l, p, i } = c.d; const q = f - t0; if (q < -2.5) { c.style.display = 'none'; return; } c.style.display = '';
      const k = K([[-2.5, .08], [-1, .42], [0, .78], [1, 1.12], [2, 1.27], [3, 1.25], [5, 1.12], [8, 1.03], [12, 1]])(q), bl = K([[-2.5, 7], [-1, 6], [0, 4], [1, 2], [2.2, 0]])(q);
      const fl = Math.sin(f * .09 + i * 1.7) * 2; c.style.opacity = K([[-2.5, 0], [-1, .55], [1, 1]])(q); c.style.transform = `translate(${x - 136}px,${y - 83.5 + fl}px) scale(${cs * .768 * k})`; c.style.filter = q < 12 ? `blur(${bl}px) brightness(${1 + .08 * clamp(1 - (q - 2) / 10)})` : 'none';
      if (cs < 1.2) { const kk = clamp((q - 1) / 13); c.querySelector('.pr').textContent = scr(p, kk, i, PB); c.querySelector('.tl').textContent = scr(l, kk, i + 9, LB); }
    });
    const o = prog(f, 182.1, 184.4); S3.style.filter = o > 0 ? `blur(${11.5 * o}px) brightness(${1 + .32 * o})` : 'none';
  }
  const wash = $('<div class="full" style="background:linear-gradient(to bottom,rgba(214,226,150,.06),rgba(226,235,176,.75))"></div>', S3); S3.insertBefore(wash, cam3); const $wash = f => K([[103, 0], [106, .85], [108, .75], [112, .35], [117, 0]])(f);

  /* ================= SHOT 4 : more operational costs ================= */
  const bg4 = $('<div class="cam"></div>', S4); studio(bg4); const txt4 = $('<div class="cam"></div>', S4), cam4 = $('<div class="cam"></div>', S4);
  const w4 = C.s4.small.map(a => W(txt4, a)), w4c = W(txt4, C.s4.big); w4c.style.left = '360px'; w4c.classList.add('ctr'); line(w4, 360, 8);
  const bub = $(`<div class="cam"><div class="dot" style="left:191.1px;top:309.5px;width:13px;height:13px"></div><div class="dot" style="left:172.4px;top:292.4px;width:19.2px;height:19.2px"></div><div class="dot big" style="left:109.6px;top:225px;width:88px;height:88px"></div></div>`, txt4), dots = [...bub.children]; const em = new Image(); em.src = I.money.src; em.className = 'em'; dots[2].appendChild(em);
  const shadow4 = $(shadowSVG(), cam4);
  const Z4 = K([[185, .893], [188, .904], [190, .912], [192, .921], [194, .931], [196, .941], [198, .95], [200, .957], [202, .964], [204, .97], [206, .975], [208, .979], [210, .983], [212, .986], [217, .991], [222, .995], [227, .997], [234, .9995], [243, 1]]);
  function shot4(f) {
    const z = Z4(f); cam4.style.transform = `scale(${z})`; bg4.style.transform = `translateY(${(z - 1) * 345}px) scale(${1.3 * (.6 + .4 * z)})`; bg4.style.transformOrigin = '360px 985px'; txt4.style.transform = `scale(${lerp(z, 1, .6)})`; cam4.appendChild(cg.c); puppet(f, smooth(prog(f, 206, 214)), 0);
    blurIn(w4[0], f, 192.5, 199, { dx: 8, dy: 14, blur: 7 }); blurIn(w4[1], f, 198, 205.5, { dx: 4, dy: 12, blur: 7 });
    const t = easeOut(prog(f, 202.5, 215)); w4c.style.opacity = K([[202.5, 0], [204, .1], [206, .42], [208, .58], [210, .74], [212, .86], [215, .95], [221, 1]])(f); w4c.style.transform = `translateX(-50%) translateY(${26 * (1 - t)}px) translateY(${-w4c._a}px)`; w4c.style.filter = t < 1 ? `blur(${9 * Math.pow(1 - prog(f, 203, 215), 1.2)}px)` : 'none';
    const pop = [K([[212.6, 0], [214, .8], [215.5, 1.15], [218, 1]]), K([[214.8, 0], [216, .8], [218, 1.45], [221, 1.2], [226, 1]]), K([[216.6, 0], [218, .42], [219, .75], [220, 1.02], [222, 1.13], [224, 1.03], [227, .98], [231, 1]])];
    dots.forEach((d, i) => { d.style.transform = `scale(${pop[i](f)})`; d.style.opacity = pop[i](f) > .01 ? 1 : 0; }); dots[2].style.filter = `blur(${K([[217, 7], [219, 4], [220.5, 1.4], [222, 0]])(f)}px)`; em.style.transform = `rotate(${K([[217, -40], [222, 6], [226, -3], [231, 0], [243, 0]])(f) + 2.2 * Math.sin((f - 222) * .22) * prog(f, 224, 230)}deg)`;
    const b = K([[185, 11.5], [186, 9], [187, 7], [188, 5.2], [189, 3.6], [190, 2.4], [191.5, 1.2], [193.5, 0]])(f); S4.style.filter = b > .05 ? `blur(${b}px)` : 'none';
  }

  window.render = f => {
    const v = { s1: f < 62.99, s2: f >= 62.99 && f < 110, s3: f >= 97.5 && f < 184.7, s4: f >= 184.7 };
    if (window.ONLY) for (const k in v) v[k] = window.ONLY === k;
    S1.style.display = v.s1 ? '' : 'none'; S2.style.display = v.s2 ? '' : 'none'; S3.style.display = v.s3 ? '' : 'none'; S4.style.display = v.s4 ? '' : 'none';
    if (v.s1) { if (cg.c.parentNode !== cam1) cam1.appendChild(cg.c); shot1(f); } if (v.s2) shot2(f); if (v.s3) shot3(f); if (v.s4) shot4(f);
    return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  };
  window.ready = true;
}
function badge(cx, cy, R, r, n) { let d = ''; const N = 90; for (let i = 0; i <= N; i++) { const a = i / N * Math.PI * 2, q = (R + r) / 2 + (R - r) / 2 * Math.cos(a * n); d += (i ? 'L' : 'M') + (cx + q * Math.cos(a)).toFixed(2) + ' ' + (cy + q * Math.sin(a)).toFixed(2); } return d + 'Z'; }
function shadowSVG() { return `<svg class="full" viewBox="0 0 720 1280" style="filter:blur(7px)">${(CH.shadows || []).map(([x, y, rx, ry, o]) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="#000818" opacity="${o}"/>`).join('')}</svg>`; }
build().catch(e => { window.err = String(e && e.stack || e); console.error(window.err); });
