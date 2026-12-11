// "Journey into the picture" v2 — cinematic Morph story deck (18 slides, Persian).
// One gallery world; paintings can contain nested paintings (zoom-through portals);
// each slide is a camera; text sits on the scenes. Usage: node story2.js deck | preview
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const fs = require("fs");
const path = require("path");
const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js");

const MODE = process.argv[2] || "deck";
const ART = process.env.ART_DIR || path.join(__dirname, "renders");
const PROP = process.env.PROP_DIR || path.join(__dirname, "props");
const file = n => (n.startsWith("p-") ? path.join(PROP, n + ".png") : path.join(ART, n + (fs.existsSync(path.join(ART, n + ".jpg")) ? ".jpg" : ".png")));
const pngSize = f => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const RECTS = JSON.parse(fs.readFileSync(path.join(ART, "rects.json")));

const THEME = {
  name: "Perspective Cinema", headFontFace: "Peyda", bodyFontFace: "Peyda",
  colors: { dk1: "231A2E", lt1: "FFFFFF", dk2: "2A1B3D", lt2: "EDE4F2", accent1: "E0607E", accent2: "7B5EA7", accent3: "B9A3D6", accent4: "DCCFEA", accent5: "EFE7F5", accent6: "6E6378", hlink: "7B5EA7", folHlink: "6E6378" },
};
const HX = THEME.colors;
const SW = 13.333, SH = 7.5, P = 18.133, FB = 0.9;
const fd = n => String(n).replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]);

// ------------------------------------------------------------ world
const world = [];
let uid = 0;
// T = exhibit transform: world = (ox + lx*k, oy + ly*k)
const wallT = (slot, dy = 0) => ({ ox: -slot * P - SW / 2, oy: dy, k: 1 });
const nestT = (parent, lx, ly, s) => ({ ox: parent.ox + lx * parent.k, oy: parent.oy + ly * parent.k, k: parent.k * s });
function put(kind, T, x, y, w, h, o = {}) {
  const far = o.far ?? (kind === "img" && !o.data);
  world.push({ kind, x: T.ox + x * T.k, y: T.oy + y * T.k, w: w * T.k, h: h * T.k, k: T.k, o, far, name: "!!" + kind + uid++ });
}
const RTL = { rtlMode: true, lang: "fa-IR", align: "right" };
const L = T => ({
  T,
  text: (x, y, w, h, t, o = {}) => put("text", T, x, y, w, h, { fontFace: "Peyda", fontSize: 16, color: HX.dk1, ...RTL, valign: "top", lineSpacingMultiple: 1.3, ...o, text: t }),
  rect: (x, y, w, h, o = {}) => put("rect", T, x, y, w, h, o),
  card: (x, y, w, h, o = {}) => put("round", T, x, y, w, h, { fill: HX.lt1, r: 0.18, shadow: true, ...o }),
  oval: (x, y, w, h, o = {}) => put("oval", T, x, y, w, h, o),
  line: (x1, y1, x2, y2, o = {}) => put("line", T, x1, y1, x2 - x1, y2 - y1, o),
  img: (n, x, y, w, h, o = {}) => { const [pw, ph] = pngSize(file(n)); put("img", T, x, y, w, h ?? w * ph / pw, { file: file(n), ...o }); },
  data: (d, x, y, w, h, o = {}) => put("img", T, x, y, w, h, { data: d, ...o }),
});
const svgPng = async svg => "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
const iconData = (Comp, hex) => svgPng(RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: 256 })));
let GLOW, SCRIM_D, SCRIM_L, EYE;

// ------------------------------------------------------------ blocks
function badge(l, cx, cy, d, n, color = HX.accent1, o = {}) {
  l.oval(cx - d / 2, cy - d / 2, d, d, { fill: color, ...o });
  l.text(cx - d / 2, cy - d / 2, d, d, fd(n), { fontSize: d * 30, bold: true, color: HX.lt1, align: "center", valign: "middle", lineSpacingMultiple: 1, ...o });
}
function framed(l, art, x, y, w, o = {}) {
  const h = w * SH / SW, kk = w / SW, b = FB * kk;
  l.rect(x - b, y - b, w + 2 * b, h + 2 * b, { far: true, fill: HX.dk2, shadow: { blur: 18 * kk + 6, offset: 6 * kk + 2, opacity: 0.35 } });
  l.img(art, x, y, w, h);
  l.img("p-frame", x - b, y - b, w + 2 * b, h + 2 * b);
}
function painting(T, art, label, n, o = {}) {
  const l = L(T);
  l.data(GLOW, -1.8, -2.8, SW + 3.6, 8.2, { far: true });
  if (!o.noLamp) l.img("p-lamp", SW / 2 - 1.9, -2.55, 3.8);
  framed(l, art, 0, 0, SW);
  if (!o.noRope) l.img("p-stanchion", SW / 2 - 3.6, 10.9 - T.oy, 7.2);
  if (label) {
    l.card(14.5, 4.6, 2.0, 1.9, { r: 0.08 });
    l.text(14.65, 4.75, 1.7, 0.5, fd(String(n).padStart(2, "0")), { fontSize: 20, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
    l.text(14.65, 5.25, 1.7, 1.1, label, { fontSize: 12, bold: true, color: HX.dk2, lineSpacingMultiple: 1.2 });
  }
  return l;
}
// text on the scene: gradient scrim from the right edge + film-title typography
function onScene(l, { dark = false, kick, title, body, items, itemsY, w = 5.2 }) {
  l.data(dark ? SCRIM_D : SCRIM_L, 4.6, 0, SW - 4.6, SH);
  const x = SW - 0.7 - w, tc = dark ? HX.lt1 : HX.dk2, bc = dark ? "EDE4F2" : HX.dk1;
  l.text(x, 0.85, w, 0.4, kick, { fontSize: 14, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
  l.text(x, 1.25, w, 1.2, title, { fontFace: "Peyda Black", fontSize: 38, color: tc, valign: "middle", lineSpacingMultiple: 1.05 });
  let y = 2.6;
  if (body) { l.text(x, y, w, 1.1, body, { fontSize: 17, color: bc }); y += 1.25; }
  if (items) items.forEach(([h, d], k) => {
    const yy = (itemsY ?? y) + k * 1.12;
    badge(l, x + w - 0.24, yy + 0.24, 0.48, k + 1, k === 0 ? HX.accent1 : HX.accent2);
    l.text(x, yy, w - 0.7, 0.46, h, { fontSize: 19, bold: true, color: tc, valign: "middle", lineSpacingMultiple: 1 });
    l.text(x, yy + 0.47, w - 0.7, 0.6, d, { fontSize: 15, color: bc, lineSpacingMultiple: 1.2 });
  });
}
function wallHead(l, kick, title) {
  l.text(0.7, 0.45, SW - 1.4, 0.4, kick, { fontSize: 14, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
  l.text(0.7, 0.85, SW - 1.4, 0.95, title, { fontFace: "Peyda Black", fontSize: 36, color: HX.dk2, valign: "middle", lineSpacingMultiple: 1.05 });
}

// ------------------------------------------------------------ build the world
const T = {};
async function buildWorld() {
  GLOW = await svgPng(`<svg xmlns="http://www.w3.org/2000/svg" width="800" height="520"><defs><radialGradient id="g" cx="50%" cy="0%" r="100%"><stop offset="0" stop-color="#FFF4EA" stop-opacity="0.95"/><stop offset="0.55" stop-color="#FFF4EA" stop-opacity="0.32"/><stop offset="1" stop-color="#FFF4EA" stop-opacity="0"/></radialGradient></defs><rect width="800" height="520" fill="url(#g)"/></svg>`);
  const scrim = (c, a) => svgPng(`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="400" preserveAspectRatio="none"><defs><linearGradient id="g" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="${c}" stop-opacity="${a}"/><stop offset="0.45" stop-color="${c}" stop-opacity="${a * 0.85}"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></linearGradient></defs><rect width="1200" height="400" fill="url(#g)"/></svg>`);
  SCRIM_D = await scrim("#1B1030", 0.82); SCRIM_L = await scrim("#F7F1FA", 0.88);

  // architecture: wall panels, rail, floor (segments)
  const X0 = -14 * P - 30, X1 = 40;
  for (let k = 0; k * 12 < X1 - X0; k++) {
    const x = X0 + k * 12;
    put("rect", { ox: 0, oy: 0, k: 1 }, x, 10.55, 12.02, 2.9, { fill: HX.dk2, far: true });
    put("rect", { ox: 0, oy: 0, k: 1 }, x, 13.45, 12.02, 8, { fill: "1C1229", far: true });
    put("rect", { ox: 0, oy: 0, k: 1 }, x, 10.55, 12.02, 0.09, { fill: "E2A98F", far: true });
    put("rect", { ox: 0, oy: 0, k: 1 }, x + 6, 11.0, 0.05, 2.0, { fill: "3A2752", far: true });
  }

  // ---- slot 0: W0 street at dusk + cover title on the wall
  T.W0 = wallT(0);
  {
    const l = painting(T.W0, "w-street", null, 0);
    const F = { far: true };
    l.text(15.6, -0.2, 12.0, 0.8, "ارائه‌ی کلاسی · هنر و طراحی", { ...F, fontSize: 30, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
    l.text(15.6, 0.6, 12.0, 3.4, "پرسپکتیو", { ...F, fontFace: "Peyda Black", fontSize: 175, color: HX.dk2, valign: "middle", lineSpacingMultiple: 1 });
    l.text(15.6, 4.1, 12.0, 1.4, "سفری به درون تصویر: چطور جهان سه‌بعدی روی یک سطح صاف جان می‌گیرد", { ...F, fontFace: "Morabba Medium", fontSize: 40, color: HX.accent2, lineSpacingMultiple: 1.2 });
    l.text(15.6, 6.3, 12.0, 0.8, "ارائه‌دهنده: نام و نام خانوادگی", { ...F, fontSize: 34, bold: true, color: HX.dk2, lineSpacingMultiple: 1 });
    l.text(15.6, 7.1, 12.0, 0.7, "کلاس / رشته · آذر ۱۴۰۵", { ...F, fontSize: 28, color: HX.accent6, lineSpacingMultiple: 1 });
    l.img("p-cube", 25.4, -3.2, 2.2); l.img("p-sphere", 18.0, 8.3, 1.4); l.img("p-torus", -1.6, 5.9, 2.0);
    onScene(l, { dark: true, kick: "شروع سفر", title: "سفر به درون تصویر", body: "در انتهای این خیابان، یک تابلو منتظر ماست. با هم واردش می‌شویم.", items: null });
    ["مفهوم پرسپکتیو", "تاریخچه", "پرسپکتیو خطی", "عمق بدون خط", "کاربرد امروز"].forEach((t, k) => {
      const y = 4.0 + k * 0.56, x = SW - 0.7 - 5.2;
      badge(l, x + 5.2 - 0.2, y + 0.2, 0.4, k + 1, k === 0 ? HX.accent1 : HX.accent2);
      l.text(x, y, 4.6, 0.42, t, { fontSize: 17, bold: true, color: HX.lt1, valign: "middle", lineSpacingMultiple: 1 });
    });
  }
  // ---- N1 nested at the street's vanishing point: spheres on a sunset terrace
  {
    const s = 0.1, vx = SW * 0.3, vy = SH / 2 - 0.05;
    T.N1 = nestT(T.W0, vx - SW * s / 2, vy - SH * s / 2, s);
    const lp = L(T.W0);
    lp.data(GLOW, vx - 1.3, vy - 0.9, 2.6, 1.6, { far: true });
    const l = L(T.N1);
    framed(l, "w-spheres", 0, 0, SW);
    onScene(l, { kick: "۰۱ · مفهوم", title: "پرسپکتیو چیست؟", body: "شبیه‌سازیِ آنچه چشم از فاصله می‌بیند. همه‌ی این کره‌ها هم‌اندازه‌اند؛ فقط فاصله‌شان فرق دارد. هرچه دورتر:" });
    [["کوچک‌تر", HX.dk2, 0.5], ["محوتر", HX.accent2, 0.42], ["آبی‌تر", HX.accent3, 0.34]].forEach(([t, c, d], k) => {
      const x = SW - 0.7 - 1.6 - k * 1.8, y = 4.25;
      l.card(x, y, 1.6, 1.75, { r: 0.16 });
      l.oval(x + 0.8 - d / 2, y + 0.55 - d / 2, d, d, { fill: c });
      l.text(x, y + 1.05, 1.6, 0.5, t, { fontSize: 17, bold: true, color: HX.dk2, align: "center", lineSpacingMultiple: 1 });
    });
  }
  // ---- slot 1: uses (wall lettering)
  T.U = wallT(1);
  {
    const l = L(T.U);
    wallHead(l, "۰۱ · مفهوم", "پرسپکتیو همه‌جا هست");
    const items = [[fa.FaPaintBrush, "نقاشی و تصویرسازی", "عمق، فضا و باورپذیری"], [fa.FaBuilding, "معماری و داخلی", "دیدن طرح پیش از ساخت"], [fa.FaFilm, "عکاسی و سینما", "زاویه‌ی دوربین = احساس صحنه"], [fa.FaGamepad, "بازی و سه‌بعدی", "هر دوربین مجازی یک ماشین پرسپکتیو"]];
    for (let k = 0; k < 4; k++) {
      const [Ic, t, d] = items[k], cw = 2.9, x = SW - 0.7 - cw - k * (cw + 0.15), y = 2.3;
      l.oval(x + cw / 2 - 0.8, y, 1.6, 1.6, { fill: k === 0 ? HX.accent1 : HX.accent2, shadow: { blur: 16, offset: 6, opacity: 0.25 } });
      l.data(await iconData(Ic, HX.lt1), x + cw / 2 - 0.4, y + 0.4, 0.8, 0.8);
      l.text(x, y + 1.95, cw, 0.6, t, { fontSize: 21, bold: true, color: HX.dk2, align: "center", lineSpacingMultiple: 1 });
      l.text(x + 0.15, y + 2.6, cw - 0.3, 1.0, d, { fontSize: 15.5, align: "center", color: HX.accent6 });
    }
    l.img("p-cube2", 0.5, 0.4, 1.5); l.img("p-cone", 1.3, 6.2, 1.0); l.img("p-torus", 11.6, 6.3, 1.1);
  }
  // ---- slot 2: timeline (wall lettering)
  T.H = wallT(2);
  {
    const l = L(T.H);
    wallHead(l, "۰۲ · تاریخچه", "دوهزار سال جست‌وجوی عمق");
    const ev = [["۳۰ پ.م", "دیوارنگاره‌های پمپئی"], ["قرن ۸", "منظره‌نگاران چینی"], ["۱۴۱۵", "برونلسکی و آزمایش آینه"], ["۱۴۳۵", "آلبرتی، «درباره‌ی نقاشی»"], ["دهه‌ی ۱۴۷۰", "پیرو دلا فرانچسکا"], ["۱۵۰۵", "ویاتور، دو و سه‌نقطه‌ای"]];
    const y = 3.9, xR = 11.75, xL = 1.6, st = (xR - xL) / 5;
    l.rect(xL - 0.9, y - 0.035, xR - xL + 1.8, 0.07, { fill: HX.accent3 });
    ev.forEach(([yr, d], k) => {
      const cx = xR - k * st, key = k === 2, dd = key ? 0.5 : 0.3;
      l.oval(cx - dd / 2, y - dd / 2, dd, dd, { fill: key ? HX.accent1 : HX.accent2, shadow: key ? { blur: 12, offset: 3, opacity: 0.3 } : undefined });
      l.text(cx - 1.0, y - 1.25, 2.0, 0.8, yr, { fontFace: "Peyda Black", fontSize: key ? 30 : 24, color: key ? HX.accent1 : HX.dk2, align: "center", valign: "bottom", lineSpacingMultiple: 1 });
      l.text(cx - 0.95, y + 0.45, 1.9, 1.2, d, { fontSize: 15, align: "center", color: HX.dk1 });
    });
    l.text(0.7, 6.3, SW - 1.4, 0.5, "پرسپکتیو جوی از دوران باستان شناخته بود؛ پرسپکتیو خطیِ هندسی محصول رنسانس است.", { fontSize: 14, color: HX.accent6, align: "center" });
    l.img("p-pyramid", 0.5, 0.35, 1.3);
  }
  // ---- slot 3: W1 baptistery
  T.W1 = wallT(3);
  {
    const l = painting(T.W1, "w-baptistery", "برونلسکی", 3);
    onScene(l, { kick: "۰۲ · تاریخچه · حدود ۱۴۱۵", title: "برونلسکی و آزمایش آینه", items: [["نقاشی دقیق", "تعمیدگاه فلورانس را روی تخته‌ای کوچک کشید."], ["سوراخ در نقطه‌ی گریز", "در نقطه‌ی گریز تخته، سوراخی ریز زد."], ["مقایسه با واقعیت", "از پشت تخته در آینه: نقاشی بر بنا منطبق شد."]], itemsY: 2.75 });
  }
  // ---- slot 4: W2 Alberti's room (window = portal into N2)
  T.W2 = wallT(4);
  {
    const l = painting(T.W2, "w-room", "آلبرتی", 4);
    onScene(l, { kick: "۰۲ · تاریخچه · ۱۴۳۵", title: "آلبرتی: تابلو یک پنجره است", body: "«سطح نقاشی را پنجره‌ای گشوده بدان که از آن به صحنه نگاه می‌کنی.» — برداشت آزاد از «درباره‌ی نقاشی»", items: [["نخستین متن مکتوب", "قواعد پرسپکتیو برای اولین بار نوشته شد."], ["از این پنجره عبور کنیم…", "ببینیم بیرونش چه قاعده‌ای هست."]], itemsY: 4.15 });
    const [rx, ry, rw] = RECTS["w-room"];
    T.N2 = nestT(T.W2, rx * SW, ry * SH, rw);
  }
  // ---- N2 outside the window: the three elements, with overlay lines
  {
    const l = L(T.N2);
    l.img("w-elements", 0, 0, SW, SH);
    const vx = SW * 0.3, vy = SH / 2;
    l.line(0, vy, SW, vy, { color: HX.accent1, width: 2.5 });
    [-0.6, 0.0, 1.4, 3.4, 5.6, 7.6].forEach(bx => l.line(vx, vy, bx, SH, { color: HX.accent1, width: 1.25, dash: "dash" }));
    l.oval(vx - 0.16, vy - 0.16, 0.32, 0.32, { fill: HX.accent1 });
    badge(l, 0.55, vy - 0.42, 0.44, 1); badge(l, vx, vy - 0.55, 0.44, 2); badge(l, 2.6, 6.7, 0.44, 3);
    onScene(l, { kick: "۰۳ · پرسپکتیو خطی", title: "سه عنصر پایه", items: [["خط افق", "هم‌ارتفاع با چشم بیننده؛ یک خط برای کل صحنه."], ["نقطه‌ی گریز", "جایی روی افق که خطوط موازی به هم می‌رسند."], ["خطوط همگرا", "لبه‌های موازی که به نقطه‌ی گریز می‌روند."]], itemsY: 2.75 });
  }
  // ---- slots 5–6 and W5 above W4
  T.W3 = wallT(5);
  {
    const l = painting(T.W3, "w-colonnade", "یک‌نقطه‌ای", 5);
    l.oval(SW * 0.3 - 0.13, SH / 2 - 0.4, 0.26, 0.26, { fill: HX.accent1 });
    l.text(SW * 0.3 - 1.0, SH / 2 - 0.9, 2.0, 0.4, "نقطه‌ی گریز", { fontSize: 14, bold: true, color: HX.accent1, align: "center", lineSpacingMultiple: 1 });
    onScene(l, { kick: "۰۳ · پرسپکتیو خطی", title: "پرسپکتیو یک‌نقطه‌ای", items: [["روبه‌روی صحنه", "سطح جلویی با صفحه‌ی تصویر موازی است."], ["یک نقطه‌ی گریز", "همه‌ی خطوط عمق به یک نقطه می‌روند."], ["حس نظم و کشش", "راهرو، جاده، ریل؛ صحنه‌های متقارن."]], itemsY: 2.75 });
  }
  T.W4 = wallT(6);
  {
    const l = painting(T.W4, "w-corner", "دونقطه‌ای", 6, { noLamp: true });
    onScene(l, { kick: "۰۳ · پرسپکتیو خطی", title: "پرسپکتیو دونقطه‌ای", items: [["از گوشه نگاه می‌کنیم", "دو وجه ساختمان به دو سو می‌روند."], ["دو نقطه روی یک افق", "معمولاً بیرون از کادر، دور از هم."], ["عمودی‌ها صاف می‌مانند", "تا وقتی سر را بالا نبریم… (بالا را ببینید)"]], itemsY: 2.75 });
  }
  T.W5 = wallT(6, -11.0);
  {
    const l = painting(T.W5, "w-towers", null, 7, { noRope: true });
    onScene(l, { kick: "۰۳ · پرسپکتیو خطی", title: "پرسپکتیو سه‌نقطه‌ای", items: [["سر را بالا بردیم", "نمای «چشم مورچه»؛ یا از بالا «چشم پرنده»."], ["نقطه‌ی سوم", "عمودی‌ها هم در آسمان به هم می‌رسند."], ["حس دراماتیک", "ارتفاع، عظمت و هیجان."]], itemsY: 2.75 });
  }
  // ---- slot 7: horizon heights (three frames + eye line on the wall)
  T.HZ = wallT(7);
  {
    const l = L(T.HZ);
    wallHead(l, "۰۳ · پرسپکتیو خطی", "خط افق همیشه هم‌قدِ چشم شماست");
    const set = [["s-h-high", "از بالا", "افق بالای اشیا؛ رویه‌شان پیداست."], ["s-h-eye", "هم‌سطح چشم", "افق از میان اشیا می‌گذرد."], ["s-h-low", "از پایین", "افق پایین؛ اشیا باشکوه‌اند."]];
    set.forEach(([art, t, d], k) => {
      const w = 3.45, x = SW - 0.64 - w - k * (w + 0.85), y = 2.35, h = w * SH / SW;
      framed(l, art, x, y, w);
      l.line(x, y + h / 2, x + w, y + h / 2, { color: HX.accent1, width: 2.2 });
      l.text(x, y + h + 0.45, w, 0.5, t, { fontSize: 21, bold: true, color: HX.dk2, lineSpacingMultiple: 1 });
      l.text(x, y + h + 0.95, w, 0.8, d, { fontSize: 15, color: HX.accent6 });
    });
    l.text(0.7, 6.6, SW - 1.4, 0.4, "خط صورتی در هر تابلو = خط افق = ارتفاع دوربین", { fontSize: 14, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
    l.img("p-cube2", 0.5, 0.45, 1.2);
  }
  // ---- slot 8: mountains
  T.W6 = wallT(8);
  {
    const l = painting(T.W6, "w-mountains", "پرسپکتیو جوی", 8);
    onScene(l, { kick: "۰۴ · عمق بدون خط", title: "پرسپکتیو جوی", body: "همه‌ی این کوه‌ها هم‌رنگ‌اند؛ فقط «هوا» فرقشان را می‌سازد.", items: [["کنتراست کمتر", "دورها به رنگ آسمان نزدیک می‌شوند."], ["رنگ سردتر", "گرم جلو می‌آید، سرد عقب می‌رود."], ["جزئیات کمتر", "لبه‌ی تیز فقط برای جلوی صحنه."]], itemsY: 3.85 });
  }
  // ---- slot 9: isometric island
  T.W7 = wallT(9);
  {
    const l = painting(T.W7, "w-island", "ایزومتریک", 9);
    onScene(l, { kick: "۰۴ · عمق بدون خط", title: "راه‌های دیگرِ نمایش فضا", items: [["ایزومتریک (این تابلو)", "بدون نقطه‌ی گریز؛ خطوط موازی می‌مانند."], ["نگارگری ایرانی", "لایه‌لایه از پایین به بالا: دورتر یعنی بالاتر."], ["معکوس و اجباری", "شمایل‌نگاری؛ و ترفندهای عکاسی و سینما."]], itemsY: 2.75 });
  }
  // ---- slot 10: lens (two frames on the wall)
  T.LN = wallT(10);
  {
    const l = L(T.LN);
    wallHead(l, "۰۵ · کاربرد امروز", "یک سوژه، دو لنز، دو حس");
    [["s-lens-wide", "لنز واید، از نزدیک", "پس‌زمینه دور و کوچک؛ فضا باز و عمیق."], ["s-lens-tele", "لنز تله، از دور", "پس‌زمینه فشرده و بزرگ؛ همه‌چیز نزدیک."]].forEach(([art, t, d], k) => {
      const w = 5.0, x = k === 0 ? SW - 1.0 - w : 1.0, y = 2.25, h = w * SH / SW;
      framed(l, art, x, y, w);
      l.text(x, y + h + 0.45, w, 0.5, t, { fontSize: 21, bold: true, color: HX.dk2, lineSpacingMultiple: 1 });
      l.text(x, y + h + 0.95, w, 0.5, d, { fontSize: 15, color: HX.accent6 });
    });
    l.img("p-sphere", 0.5, 0.4, 1.0);
  }
  // ---- slot 11: virtual camera
  T.W8 = wallT(11);
  {
    const l = painting(T.W8, "w-frustum", "دوربین مجازی", 11);
    onScene(l, { kick: "۰۵ · کاربرد امروز", title: "دوربین مجازی", items: [["هرم دید", "دوربین فقط درون این هرم را می‌بیند؛ همان «پنجره»ی آلبرتی."], ["میدان دید (FOV)", "زاویه‌ی هرم؛ باز مثل واید، بسته مثل تله."], ["همین ارائه", "همه‌ی تابلوها با موتور سه‌بعدی ساخته شده‌اند."]], itemsY: 2.75 });
  }
  // ---- slot 12: mistakes (wall lettering)
  T.MS = wallT(12);
  {
    const l = L(T.MS);
    wallHead(l, "۰۵ · کاربرد امروز", "چهار اشتباه رایج");
    const rowsD = [["نقطه‌های گریز خیلی نزدیک به هم", "دورشان بگذارید، حتی بیرون از کادر"], ["هر جسم با خط افق خودش", "یک خط افق برای کل صحنه"], ["آدم‌های دور و نزدیک، هم‌اندازه", "بیننده ایستاده؟ سر همه روی خط افق"], ["دایره‌ها بدون تغییر شکل", "در پرسپکتیو، دایره بیضی می‌شود"]];
    const xI = await iconData(fa.FaTimes, HX.lt1), ok = await iconData(fa.FaCheck, HX.lt1);
    l.text(SW - 6.2, 1.95, 5.5, 0.4, "اشتباه", { fontSize: 14, bold: true, color: HX.accent6, lineSpacingMultiple: 1 });
    l.text(0.7, 1.95, 5.5, 0.4, "راه درست", { fontSize: 14, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
    rowsD.forEach(([bad, good], k) => {
      const y = 2.5 + k * 1.05;
      l.oval(SW - 1.2, y + 0.12, 0.5, 0.5, { fill: HX.accent6 }); l.data(xI, SW - 1.06, y + 0.26, 0.22, 0.22);
      l.text(SW - 6.9, y, 5.55, 0.75, bad, { fontSize: 18, color: HX.accent6, valign: "middle", lineSpacingMultiple: 1 });
      l.oval(6.15, y + 0.12, 0.5, 0.5, { fill: HX.accent1 }); l.data(ok, 6.29, y + 0.26, 0.22, 0.22);
      l.text(0.7, y, 5.3, 0.75, good, { fontSize: 18, bold: true, color: HX.dk2, valign: "middle", lineSpacingMultiple: 1 });
      if (k < 3) l.rect(0.7, y + 0.93, SW - 1.4, 0.015, { fill: HX.accent3 });
    });
    l.img("p-torus", 0.4, 0.35, 1.2);
  }
  // ---- slot 13 (+6 gap): the end wall, seen from far away
  T.END = { ox: -13 * P - 6 - SW / 2, oy: 0, k: 1 };
  {
    const l = L(T.END), F = { far: true };
    l.text(-6.0, -0.6, 25.3, 0.9, "پایان سفر", { ...F, fontSize: 32, bold: true, color: HX.accent1, align: "center", lineSpacingMultiple: 1 });
    l.text(-6.0, 0.4, 25.3, 3.0, "سپاس از توجه شما", { ...F, fontFace: "Peyda Black", fontSize: 120, color: HX.dk2, align: "center", valign: "middle", lineSpacingMultiple: 1 });
    l.text(-6.0, 3.5, 25.3, 1.0, "آماده‌ی پرسش‌های شما هستم", { ...F, fontFace: "Morabba Medium", fontSize: 42, color: HX.accent2, align: "center", lineSpacingMultiple: 1 });
    l.text(-6.0, 5.0, 25.3, 1.4, "پرسپکتیو یعنی انتخاب جای بیننده · خط افق، نقطه‌ی گریز و رنگِ هوا · از برونلسکی تا موتورهای سه‌بعدی", { ...F, fontSize: 26, color: HX.accent6, align: "center", lineSpacingMultiple: 1.4 });
    l.text(-6.0, 7.6, 25.3, 0.8, "منابع: Britannica · National Gallery, London · MacTutor, St Andrews · Lumen Learning", { ...F, fontSize: 20, color: HX.accent6, align: "center", rtlMode: false, lang: "en-US", lineSpacingMultiple: 1 });
    l.img("p-cube", -5.5, -2.6, 2.8); l.img("p-torus", 16.4, -2.2, 2.6); l.img("p-sphere", -4.2, 7.2, 1.9); l.img("p-cone", 17.0, 7.0, 1.8);
    l.img("p-stanchion", SW / 2 - 3.6, 10.9, 7.2);
  }
}

// ------------------------------------------------------------ cameras
const inside = t => ({ cx: t.ox + SW / 2 * t.k, cy: t.oy + SH / 2 * t.k, z: 1 / t.k });
function cams() {
  return [
    { cx: 7.3, cy: 5.6, z: 0.42 },          // 1 cover
    inside(T.W0), inside(T.N1), inside(T.U), inside(T.H), inside(T.W1), inside(T.W2), inside(T.N2),
    inside(T.W3), inside(T.W4), inside(T.W5), inside(T.HZ), inside(T.W6), inside(T.W7), inside(T.LN), inside(T.W8), inside(T.MS),
    { cx: T.END.ox + SW / 2, cy: 5.3, z: 0.42 }, // 18 end
  ];
}
const SECTIONS = ["شروع", "شروع", "مفهوم", "مفهوم", "تاریخچه", "تاریخچه", "تاریخچه", "پرسپکتیو خطی", "پرسپکتیو خطی", "پرسپکتیو خطی", "پرسپکتیو خطی", "پرسپکتیو خطی", "عمق بدون خط", "عمق بدون خط", "کاربرد", "کاربرد", "کاربرد", "پایان"];
const NOTES = [
  "سلام. موضوع ارائه‌ی من پرسپکتیو است. این ارائه یک سفر است: از دیوار یک گالری شروع می‌کنیم و وارد تابلوها می‌شویم.",
  "وارد اولین تابلو شدیم: خیابانی در غروب. همه‌ی خطوط خیابان به یک نقطه در انتهایش می‌رسند؛ همان‌جا تابلوی بعدی منتظر ماست. پنج ایستگاه داریم: مفهوم، تاریخچه، پرسپکتیو خطی، عمق بدون خط و کاربرد امروز.",
  "از نقطه‌ی گریز عبور کردیم. پرسپکتیو یعنی تقلید از دیدن. همه‌ی کره‌ها هم‌اندازه‌اند؛ فقط فاصله‌شان فرق دارد. لئوناردو سه اثر فاصله را کوچک‌شدن، محوشدن و آبی‌شدن نامید.",
  "پرسپکتیو فقط مخصوص نقاشی نیست: معماری، عکاسی و سینما، و هر بازی سه‌بعدی با همین قواعد تصویر می‌سازد.",
  "پرسپکتیو جوی از دوران باستان شناخته شده بود، اما پرسپکتیو خطیِ هندسی محصول رنسانس است. تاریخ دقیق کشف برونلسکی محل بحث است، بین ۱۴۱۴ تا ۱۴۲۰.",
  "برونلسکی تعمیدگاه فلورانس را نقاشی کرد، در نقطه‌ی گریز سوراخی زد و بیننده از پشت تخته در آینه نگاه می‌کرد؛ نقاشی دقیقاً بر بنای واقعی منطبق می‌شد.",
  "آلبرتی در ۱۴۳۵ نخستین بار قواعد را نوشت. ایده‌ی اصلی او: تابلو پنجره‌ای است که از آن به صحنه نگاه می‌کنیم. حالا از همین پنجره عبور می‌کنیم.",
  "بیرون پنجره سه عنصر پایه را می‌بینیم: خط افق در ارتفاع چشم، نقطه‌ی گریز روی افق، و خطوط زمین که همه به آن می‌رسند.",
  "در پرسپکتیو یک‌نقطه‌ای روبه‌روی صحنه ایستاده‌ایم؛ همه‌ی خطوط عمق به یک نقطه در افق می‌رسند. حس نظم و کشش به عمق می‌دهد.",
  "از گوشه نگاه می‌کنیم؛ دو وجه ساختمان به دو نقطه‌ی گریز می‌روند. حالا سرمان را بالا می‌بریم…",
  "…و خطوط عمودی هم همگرا می‌شوند: نقطه‌ی سوم در آسمان. تصویر دراماتیک و پرهیجان می‌شود.",
  "هر سه تابلو یک صحنه‌اند؛ فقط ارتفاع دوربین عوض شده. خط افق همیشه در ارتفاع چشم ماست.",
  "پرسپکتیو جوی با رنگ و وضوح عمق می‌سازد. همه‌ی کوه‌ها یک رنگ دارند؛ مهِ موتور سه‌بعدی آن‌ها را مثل هوای واقعی کم‌رنگ کرده است.",
  "پرسپکتیو خطی تنها راه نیست: ایزومتریک خطوط را موازی نگه می‌دارد و نگارگری ایرانی صحنه را لایه‌لایه می‌چیند تا همه‌چیز دیده شود.",
  "دو تابلو از یک صحنه: لنز واید از نزدیک پس‌زمینه را دور می‌کند و لنز تله از دور آن را فشرده و نزدیک نشان می‌دهد.",
  "در بازی‌ها و انیمیشن، دوربین مجازی همان کار برونلسکی و آلبرتی را با ریاضی انجام می‌دهد. همه‌ی تابلوهای این ارائه همین‌طور ساخته شده‌اند.",
  "چهار اشتباه رایج: نقطه‌های گریز نزدیک، چند خط افق، هم‌اندازه کشیدن آدم‌های دور و نزدیک، و دایره‌ای که بیضی نشده.",
  "از گالری بیرون می‌آییم. سپاس از توجه شما. منابع: Britannica، National Gallery لندن، MacTutor دانشگاه سنت اندروز، Lumen Learning.",
];

// ------------------------------------------------------------ emit
const toSlide = (o, c) => ({ x: (o.x - c.cx) * c.z + SW / 2, y: (o.y - c.cy) * c.z + SH / 2, w: o.w * c.z, h: o.h * c.z, s: o.k * c.z });
const vis = r => { const x0 = Math.min(r.x, r.x + r.w), x1 = Math.max(r.x, r.x + r.w), y0 = Math.min(r.y, r.y + r.h), y1 = Math.max(r.y, r.y + r.h); return x1 > -0.05 && x0 < SW + 0.05 && y1 > -0.05 && y0 < SH + 0.05; };
const sane = r => Math.abs(r.x) < 160 && Math.abs(r.y) < 160 && Math.abs(r.w) < 170 && Math.abs(r.h) < 170;
const near = (o, r) => o.far || r.s > 0.85;
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

function emit(pres, sl, o, r) {
  const s = r.s, O = o.o;
  const shadow = O.shadow ? { type: "outer", color: HX.dk2, opacity: O.shadow.opacity ?? 0.16, blur: Math.max(1, (O.shadow.blur ?? 14) * s), offset: Math.max(0.5, (O.shadow.offset ?? 4) * s), angle: 90 } : undefined;
  if (o.kind === "rect" || o.kind === "round" || o.kind === "oval") {
    const shape = o.kind === "rect" ? pres.shapes.RECTANGLE : o.kind === "oval" ? pres.shapes.OVAL : pres.shapes.ROUNDED_RECTANGLE;
    const opt = { x: r.x, y: r.y, w: r.w, h: r.h, fill: { color: O.fill || HX.lt1, transparency: O.transparency || 0 }, line: { type: "none" }, objectName: o.name };
    if (o.kind === "round") opt.rectRadius = (O.r ?? 0.18) * s;
    if (shadow) opt.shadow = shadow;
    sl.addShape(shape, opt);
  } else if (o.kind === "line") {
    sl.addShape(pres.shapes.LINE, { x: Math.min(r.x, r.x + r.w), y: Math.min(r.y, r.y + r.h), w: Math.abs(r.w), h: Math.abs(r.h), flipH: r.w * r.h < 0, line: { color: O.color || HX.accent1, width: Math.max(0.25, (O.width || 1.5) * s), dashType: O.dash || "solid" }, objectName: o.name });
  } else if (o.kind === "img") {
    const opt = { x: r.x, y: r.y, w: r.w, h: r.h, objectName: o.name };
    if (O.file) opt.path = O.file; else opt.data = O.data;
    sl.addImage(opt);
  } else if (o.kind === "text") {
    const { text, fontSize, far, shadow: _s, ...rest } = O;
    const fs2 = Math.round(fontSize * s * 10) / 10;
    if (fs2 < 1 || fs2 > 1500) return;
    sl.addText(text, { ...rest, isTextBox: true, x: r.x, y: r.y, w: r.w, h: r.h, fontSize: fs2, margin: 0, objectName: o.name });
  }
}
function slideFrom(pres, pick, section, notes) {
  const sl = pres.addSlide({ sectionTitle: section });
  sl.background = { color: HX.lt2 };
  for (const o of world) { const r = pick(o); if (r) emit(pres, sl, o, r); }
  if (notes) sl.addNotes(notes);
}

async function main() {
  await buildWorld();
  const C = cams();
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "پرسپکتیو: سفری به درون تصویر";
  pres.rtlMode = true;
  let last = null;
  const sec = t => { if (t !== last) { pres.addSection({ title: t }); last = t; } return t; };
  if (MODE === "deck") {
    C.forEach((c, k) => {
      const nb = [C[k - 1], C[k + 1]].filter(Boolean);
      slideFrom(pres, o => {
        const r = toSlide(o, c);
        if (!near(o, r) || !sane(r)) return null;
        if (vis(r)) return r;
        return nb.some(cc => { const q = toSlide(o, cc); return near(o, q) && vis(q); }) ? r : null;
      }, sec(SECTIONS[k]), NOTES[k]);
    });
    const OUT = "perspective-cinema-fa.pptx";
    await pres.writeFile({ fileName: OUT });
    await applyTheme(OUT, THEME);
    console.log("wrote", OUT);
  } else {
    const N = Number(process.env.FRAMES || 14);
    C.forEach((c, k) => {
      slideFrom(pres, o => { const r = toSlide(o, c); return near(o, r) && sane(r) && vis(r) ? r : null; }, sec("p"), null);
      const d = C[k + 1];
      if (!d) return;
      for (let f = 1; f < N; f++) {
        const t = ease(f / N);
        slideFrom(pres, o => {
          const a = toSlide(o, c), b = toSlide(o, d);
          const r = { x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), w: lerp(a.w, b.w, t), h: lerp(a.h, b.h, t), s: lerp(a.s, b.s, t) };
          return near(o, r) && sane(r) && vis(r) ? r : null;
        }, sec("p"), null);
      }
    });
    await pres.writeFile({ fileName: "preview2-frames.pptx" });
    console.log("wrote preview2-frames.pptx");
  }
}
main();
