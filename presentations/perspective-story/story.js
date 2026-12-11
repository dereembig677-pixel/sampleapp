// "Journey into the picture" — 18-slide Persian story deck on Perspective.
// One continuous gallery world; each slide is a camera view of it; Morph transitions connect them.
// Usage: node story.js deck   -> perspective-story-fa.pptx (with Morph)
//        node story.js preview -> preview-frames.pptx (interpolated frames for an MP4 preview)
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const fs = require("fs");
const path = require("path");
const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js");

const MODE = process.argv[2] || "deck";
const DIR = path.join(__dirname, "renders");
const A = n => path.join(DIR, n + ".png");
function pngSize(f) { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }

const THEME = {
  name: "Perspective Gallery",
  headFontFace: "Peyda",
  bodyFontFace: "Peyda",
  colors: {
    dk1: "231A2E", lt1: "FFFFFF", dk2: "2A1B3D", lt2: "F3EDF6",
    accent1: "E0607E", accent2: "7B5EA7", accent3: "B9A3D6",
    accent4: "DCCFEA", accent5: "EFE7F5", accent6: "6E6378",
    hlink: "7B5EA7", folHlink: "6E6378",
  },
};
const HX = THEME.colors;
const SW = 13.333, SH = 7.5;
const P = 18.133;           // distance between exhibits on the wall
const FB = 0.9;             // frame border (world inches at exhibit scale)
const fd = n => String(n).replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]);

// ------------------------------------------------------------------ world model
const world = [];
let uid = 0;
const EX = i => -i * P - (i >= 16 ? 6 : 0);
const ex = i => ({ ox: EX(i) - SW / 2, oy: 0 });     // exhibit-local -> world offset
function put(kind, i, x, y, w, h, o = {}) {
  const e = i === null ? { ox: 0, oy: 0 } : ex(i);
  const far = o.far ?? (kind === "img" && !o.data);
  world.push({ kind, x: x + e.ox, y: y + e.oy, w, h, o, far, name: "!!" + (o.id || kind + (uid++)) });
}
const RTL = { rtlMode: true, lang: "fa-IR", align: "right" };
const L = i => ({
  text: (x, y, w, h, t, o = {}) => put("text", i, x, y, w, h, { fontFace: "Peyda", fontSize: 16, color: HX.dk1, ...RTL, valign: "top", lineSpacingMultiple: 1.3, ...o, text: t }),
  rect: (x, y, w, h, o = {}) => put("rect", i, x, y, w, h, o),
  card: (x, y, w, h, o = {}) => put("round", i, x, y, w, h, { fill: HX.lt1, r: 0.18, shadow: true, ...o }),
  oval: (x, y, w, h, o = {}) => put("oval", i, x, y, w, h, o),
  line: (x1, y1, x2, y2, o = {}) => put("line", i, x1, y1, x2 - x1, y2 - y1, o),
  img: (name, x, y, w, h, o = {}) => put("img", i, x, y, w, h ?? w * pngSize(A(name))[1] / pngSize(A(name))[0], { file: A(name), ...o }),
  data: (data, x, y, w, h, o = {}) => put("img", i, x, y, w, h, { data, ...o }),
});
async function iconData(Comp, hex) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: 256 }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}
async function glowData() {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="520"><defs><radialGradient id="g" cx="50%" cy="0%" r="100%" fx="50%" fy="0%"><stop offset="0" stop-color="#FFF7F2" stop-opacity="0.95"/><stop offset="0.55" stop-color="#FFF7F2" stop-opacity="0.35"/><stop offset="1" stop-color="#FFF7F2" stop-opacity="0"/></radialGradient></defs><rect width="800" height="520" fill="url(#g)"/></svg>`;
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}

// ------------------------------------------------------------------ building blocks
let GLOW;
function badge(l, cx, cy, d, n, color = HX.dk2) {
  l.oval(cx - d / 2, cy - d / 2, d, d, { fill: color });
  l.text(cx - d / 2, cy - d / 2, d, d, fd(n), { fontSize: d * 30, bold: true, color: HX.lt1, align: "center", valign: "middle", lineSpacingMultiple: 1 });
}
function framed(l, art, x, y, w, o = {}) {        // art (16:9) + 3D frame scaled to it
  const h = w * SH / SW, k = w / SW, b = FB * k;
  l.rect(x - b, y - b, w + 2 * b, h + 2 * b, { far: true, fill: HX.dk2, shadow: { blur: 18 * k + 6, offset: 6 * k + 2, opacity: 0.35 } });
  l.img(art, x, y, w, h);
  l.img("p-frame", x - b, y - b, w + 2 * b, h + 2 * b);
}
function artExhibit(i, art, label) {
  const l = L(i);
  l.data(GLOW, -1.8, -2.8, SW + 3.6, 8.2, { far: true });
  l.img("p-lamp", SW / 2 - 1.9, -2.55, 3.8);
  framed(l, art, 0, 0, SW);
  l.img("p-stanchion", SW / 2 - 3.6, 10.9, 7.2);
  if (label) {
    l.card(14.5, 4.6, 2.0, 1.9, { r: 0.08 });
    l.text(14.65, 4.75, 1.7, 0.5, fd(String(i).padStart(2, "0")), { fontSize: 20, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
    l.text(14.65, 5.25, 1.7, 1.1, label, { fontSize: 12, bold: true, color: HX.dk2, lineSpacingMultiple: 1.2 });
  }
  return l;
}
// glass text card on the right side of a painting
function glass(l, h = 6.0, dark = false, y = 0.75) {
  l.card(7.45, y, 5.35, h, { fill: dark ? HX.dk2 : HX.lt1, transparency: dark ? 12 : 8, r: 0.22 });
}
function head(l, kick, title, dark = false, x = 7.8, w = 4.7, y = 1.0) {
  l.text(x, y, w, 0.4, kick, { fontSize: 13, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
  l.text(x, y + 0.4, w, 0.95, title, { fontFace: "Peyda Black", fontSize: 30, color: dark ? HX.lt1 : HX.dk2, valign: "middle", lineSpacingMultiple: 1.1 });
}
function rows(l, items, x, y0, w, step, o = {}) {
  items.forEach(([h, d], k) => {
    const y = y0 + k * step;
    badge(l, x + w - 0.27, y + 0.27, 0.54, k + 1, o.badge || HX.accent2);
    l.text(x, y, w - 0.75, 0.5, h, { fontSize: 19, bold: true, color: o.dark ? HX.lt1 : HX.dk2, valign: "middle", lineSpacingMultiple: 1 });
    l.text(x, y + 0.52, w - 0.75, step - 0.55, d, { fontSize: 14.5, color: o.dark ? HX.accent4 : HX.dk1 });
  });
}
function panelHead(l, kick, title) {
  l.text(0.6, 0.38, SW - 1.2, 0.35, kick, { fontSize: 13, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
  l.text(0.6, 0.72, SW - 1.2, 0.85, title, { fontFace: "Peyda Black", fontSize: 32, color: HX.dk2, valign: "middle", lineSpacingMultiple: 1.1 });
}

async function buildWorld() {
  GLOW = await glowData();
  // gallery architecture spanning the whole wall
  const X0 = -17 * P - 20, X1 = 40;
  const nSeg = Math.ceil((X1 - X0) / 12);
  for (let k = 0; k < nSeg; k++) {
    const x = X0 + k * 12;
    put("rect", null, x, 10.55, 12.02, 2.9, { fill: HX.dk2, id: "wainscot" + k, far: true });
    put("rect", null, x, 13.45, 12.02, 8, { fill: "1C1229", id: "floor" + k, far: true });
    put("rect", null, x, 10.55, 12.02, 0.09, { fill: "E2A98F", id: "rail" + k, far: true });
    put("rect", null, x + 6, 11.0, 0.05, 2.0, { fill: "3A2752", id: "seam" + k, far: true });
  }

  // ---------- cover title on the wall, to the right of the first painting
  {
    const l = L(0);
    const F = { far: true };
    l.text(15.6, -0.2, 12.0, 0.8, "ارائه‌ی کلاسی · هنر و طراحی", { ...F, fontSize: 30, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
    l.text(15.6, 0.6, 12.0, 3.4, "پرسپکتیو", { ...F, fontFace: "Peyda Black", fontSize: 175, color: HX.dk2, valign: "middle", lineSpacingMultiple: 1 });
    l.text(15.6, 4.1, 12.0, 1.4, "سفری به درون تصویر: چطور جهان سه‌بعدی روی یک سطح صاف جان می‌گیرد", { ...F, fontFace: "Morabba Medium", fontSize: 40, color: HX.accent2, lineSpacingMultiple: 1.2 });
    l.text(15.6, 6.3, 12.0, 0.8, "ارائه‌دهنده: نام و نام خانوادگی", { ...F, fontSize: 34, bold: true, color: HX.dk2, lineSpacingMultiple: 1 });
    l.text(15.6, 7.1, 12.0, 0.7, "کلاس / رشته · آذر ۱۴۰۵", { ...F, fontSize: 28, color: HX.accent6, lineSpacingMultiple: 1 });
    l.img("p-cube", 25.4, -3.2, 2.2);
    l.img("p-sphere", 18.0, 8.3, 1.4);
  }

  // ---------- 0 hero
  {
    const l = artExhibit(0, "a-hero", null);
    glass(l, 6.0, true);
    head(l, "شروع سفر", "سفر به درون تصویر", true);
    l.text(7.8, 2.4, 4.7, 1.2, "از دیوار یک گالری وارد تابلوها می‌شویم و قدم‌به‌قدم می‌بینیم عمق چطور ساخته می‌شود.", { fontSize: 15, color: HX.accent4 });
    ["مفهوم پرسپکتیو", "تاریخچه", "پرسپکتیو خطی", "عمق بدون خط", "کاربرد امروز"].forEach((t, k) => {
      const y = 3.75 + k * 0.56;
      badge(l, 12.23, y + 0.22, 0.4, k + 1, k === 0 ? HX.accent1 : HX.accent2);
      l.text(7.8, y, 4.1, 0.44, t, { fontSize: 16, bold: true, color: HX.lt1, valign: "middle", lineSpacingMultiple: 1 });
    });
    l.img("p-torus", -1.4, 5.6, 2.0);
  }
  // ---------- 1 spheres
  {
    const l = artExhibit(1, "a-spheres", "پرسپکتیو چیست؟");
    glass(l, 6.0);
    head(l, "۰۱ · مفهوم", "پرسپکتیو چیست؟");
    l.text(7.8, 2.45, 4.7, 1.3, "شبیه‌سازیِ آنچه چشم از فاصله می‌بیند، روی کاغذ یا صفحه. هرچه چیزی دورتر باشد:", { fontSize: 15.5 });
    [["کوچک‌تر", HX.dk2, 0.5], ["محوتر", HX.accent2, 0.42], ["آبی‌تر", HX.accent3, 0.34]].forEach(([t, c, d], k) => {
      const x = 11.15 - k * 1.65, y = 4.0;
      l.card(x, y, 1.45, 1.75, { fill: HX.lt2, shadow: false, r: 0.14 });
      l.oval(x + 0.725 - d / 2, y + 0.55 - d / 2, d, d, { fill: c });
      l.text(x, y + 1.05, 1.45, 0.5, t, { fontSize: 16, bold: true, color: HX.dk2, align: "center", lineSpacingMultiple: 1 });
    });
    l.text(7.8, 5.95, 4.7, 0.5, "سه اثری که لئوناردو داوینچی از هم جدا کرد.", { fontSize: 13, color: HX.accent6 });
    l.img("p-sphere", -1.3, -1.6, 2.2);
  }
  // ---------- 2 uses (wall panel)
  {
    const l = L(2);
    panelHead(l, "۰۱ · مفهوم", "پرسپکتیو همه‌جا هست");
    const items = [[fa.FaPaintBrush, "نقاشی و تصویرسازی", "عمق، فضا و باورپذیری صحنه"], [fa.FaBuilding, "معماری و داخلی", "نمایش طرح، پیش از ساخته شدن"], [fa.FaFilm, "عکاسی و سینما", "زاویه‌ی دوربین، احساس صحنه را می‌سازد"], [fa.FaGamepad, "بازی و سه‌بعدی", "هر دوربین مجازی یک ماشین پرسپکتیو است"]];
    for (let k = 0; k < 4; k++) {
      const [Ic, t, d] = items[k], cw = 2.85, x = SW - 0.6 - cw - k * (cw + 0.24), y = 2.0;
      l.card(x, y, cw, 4.4);
      l.oval(x + cw / 2 - 0.6, y + 0.45, 1.2, 1.2, { fill: k === 0 ? HX.accent1 : HX.accent2 });
      l.data(await iconData(Ic, HX.lt1), x + cw / 2 - 0.3, y + 0.75, 0.6, 0.6);
      l.text(x + 0.2, y + 1.95, cw - 0.4, 0.9, t, { fontSize: 19, bold: true, color: HX.dk2, align: "center", valign: "middle" });
      l.text(x + 0.25, y + 2.85, cw - 0.5, 1.3, d, { fontSize: 14.5, align: "center" });
    }
    l.img("p-cube2", 0.2, 0.3, 1.5);
    l.img("p-cone", 1.9, 6.55, 1.0);
  }
  // ---------- 3 timeline (wall panel)
  {
    const l = L(3);
    panelHead(l, "۰۲ · تاریخچه", "دوهزار سال جست‌وجوی عمق");
    const ev = [["حدود ۳۰ پ.م", "دیوارنگاره‌های پمپئی؛ پرسپکتیو جوی"], ["قرن ۸ میلادی", "منظره‌نگاران چینی، استادان مه و دوری"], ["حدود ۱۴۱۵", "برونلسکی و آزمایش آینه"], ["۱۴۳۵", "آلبرتی، کتاب «درباره‌ی نقاشی»"], ["دهه‌ی ۱۴۷۰", "پیرو دلا فرانچسکا، ریاضیِ دقیق"], ["۱۵۰۵", "ویاتور، دو و سه‌نقطه‌ای"]];
    const y = 3.35, xR = 11.6, xL = 1.7, st = (xR - xL) / 5, bw = 1.85;
    l.rect(xL - 0.9, y - 0.03, xR - xL + 1.8, 0.06, { fill: HX.accent3 });
    ev.forEach(([yr, d], k) => {
      const cx = xR - k * st, key = k === 2;
      l.card(cx - bw / 2, y + 0.45, bw, 2.0, { fill: key ? HX.dk2 : HX.lt1 });
      l.oval(cx - (key ? 0.22 : 0.14), y - (key ? 0.22 : 0.14), key ? 0.44 : 0.28, key ? 0.44 : 0.28, { fill: key ? HX.accent1 : HX.accent2 });
      l.text(cx - bw / 2 - 0.1, y - 1.0, bw + 0.2, 0.55, yr, { fontSize: key ? 21 : 17, bold: true, color: key ? HX.accent1 : HX.dk2, align: "center", valign: "bottom", lineSpacingMultiple: 1 });
      l.text(cx - bw / 2 + 0.15, y + 0.62, bw - 0.3, 1.7, d, { fontSize: 14, color: key ? HX.lt1 : HX.dk1, align: "center" });
    });
    l.img("p-pyramid", 0.3, 0.25, 1.3);
    l.img("p-torus", 11.7, 6.25, 1.2);
  }
  // ---------- 4 Brunelleschi
  {
    const l = artExhibit(4, "a-baptistery", "برونلسکی");
    glass(l, 6.0);
    head(l, "۰۲ · تاریخچه · حدود ۱۴۱۵", "برونلسکی و آزمایش آینه");
    rows(l, [["نقاشی دقیق", "تعمیدگاه فلورانس را روی تخته‌ای کوچک کشید."], ["سوراخ در نقطه‌ی گریز", "در نقطه‌ی گریز تخته، سوراخی ریز ایجاد کرد."], ["مقایسه با واقعیت", "از پشت تخته در آینه، نقاشی بر بنای واقعی منطبق می‌شد."]], 7.8, 2.6, 4.7, 1.3);
  }
  // ---------- 5 Alberti
  {
    const l = artExhibit(5, "a-window", "آلبرتی");
    glass(l, 6.0);
    head(l, "۰۲ · تاریخچه · ۱۴۳۵", "آلبرتی و پنجره‌ی گشوده");
    l.card(7.8, 2.5, 4.7, 1.75, { fill: HX.dk2, shadow: false, r: 0.14 });
    l.text(8.0, 2.6, 4.3, 1.25, "«سطح نقاشی را پنجره‌ای گشوده بدان که از آن به صحنه نگاه می‌کنی.»", { fontFace: "Morabba Medium", fontSize: 18, color: HX.lt1, valign: "middle", lineSpacingMultiple: 1.2 });
    l.text(8.0, 3.85, 4.3, 0.35, "برداشت آزاد از «درباره‌ی نقاشی»", { fontSize: 11, color: HX.accent3, lineSpacingMultiple: 1 });
    ["نخستین متن مکتوب درباره‌ی قواعد پرسپکتیو", "نقطه‌ی گریز را «نقطه‌ی مرکزی» نامید", "تصویر = برشی از هرمِ دیدِ چشم"].forEach((t, k) => {
      l.oval(12.38, 4.62 + k * 0.62, 0.14, 0.14, { fill: HX.accent1 });
      l.text(7.8, 4.45 + k * 0.62, 4.45, 0.5, t, { fontSize: 15, valign: "middle", lineSpacingMultiple: 1 });
    });
  }
  // ---------- 6 three elements (overlay lines on the painting)
  {
    const l = artExhibit(6, "a-elements", "سه عنصر پایه");
    const vx = SW * (0.5 - 0.2), vy = SH / 2;
    l.line(0, vy, SW, vy, { color: HX.accent1, width: 2.5 });
    [-0.6, 0.0, 1.4, 3.4, 5.6, 7.3].forEach(bx => l.line(vx, vy, bx, SH, { color: HX.accent1, width: 1.25, dash: "dash" }));
    l.oval(vx - 0.16, vy - 0.16, 0.32, 0.32, { fill: HX.accent1 });
    badge(l, 0.55, vy - 0.42, 0.44, 1, HX.accent1); badge(l, vx, vy - 0.55, 0.44, 2, HX.accent1); badge(l, 6.2, 6.6, 0.44, 3, HX.accent1);
    glass(l, 6.0);
    head(l, "۰۳ · پرسپکتیو خطی", "سه عنصر پایه");
    rows(l, [["خط افق", "هم‌ارتفاع با چشم بیننده؛ یک خط برای کل صحنه."], ["نقطه‌ی گریز", "جایی روی افق که خطوط موازی به هم می‌رسند."], ["خطوط همگرا", "لبه‌های موازی که به نقطه‌ی گریز می‌روند."]], 7.8, 2.6, 4.7, 1.3, { badge: HX.accent1 });
  }
  // ---------- 7–9 three types
  const types = [
    [7, "a-corridor", "یک‌نقطه‌ای", "پرسپکتیو یک‌نقطه‌ای", [["روبه‌روی صحنه", "سطح جلویی جسم با صفحه‌ی تصویر موازی است."], ["یک نقطه‌ی گریز", "همه‌ی خطوط عمق به یک نقطه می‌روند."], ["کاربرد", "راهرو، جاده، ریل؛ صحنه‌های متقارن و آرام."]], "p-cube"],
    [8, "a-twopoint", "دونقطه‌ای", "پرسپکتیو دونقطه‌ای", [["از گوشه نگاه می‌کنیم", "دو وجه جسم به دو سو می‌روند."], ["دو نقطه روی یک افق", "هر دسته خط موازی، نقطه‌ی خودش را دارد."], ["عمودی‌ها صاف", "تا وقتی دوربین افقی است."]], "p-cone"],
    [9, "a-threepoint", "سه‌نقطه‌ای", "پرسپکتیو سه‌نقطه‌ای", [["نگاه به بالا یا پایین", "نمای «چشم مورچه» یا «چشم پرنده»."], ["نقطه‌ی سوم", "عمودی‌ها هم در آسمان یا زیر زمین به هم می‌رسند."], ["حس دراماتیک", "ارتفاع و هیجان؛ محبوب در کمیک و سینما."]], "p-pyramid"],
  ];
  types.forEach(([i, art, lab, t, items, prop]) => {
    const l = artExhibit(i, art, lab);
    if (i === 7) {
      const vx = SW * 0.3, vy = SH / 2 - 0.25;
      l.oval(vx - 0.13, vy - 0.13, 0.26, 0.26, { fill: HX.accent1 });
      l.text(vx - 1.0, vy - 0.62, 2.0, 0.4, "نقطه‌ی گریز", { fontSize: 13, bold: true, color: HX.accent1, align: "center", lineSpacingMultiple: 1 });
    }
    glass(l, 6.0);
    head(l, "۰۳ · پرسپکتیو خطی", t);
    rows(l, items, 7.8, 2.6, 4.7, 1.3);
    l.img(prop, i % 2 ? -1.2 : 11.9, i % 2 ? 5.7 : -1.3, 1.9);
  });
  // ---------- 10 horizon height (wall panel with three small frames)
  {
    const l = L(10);
    panelHead(l, "۰۳ · پرسپکتیو خطی", "خط افق همیشه هم‌قدِ چشم شماست");
    [["a-h-high", "از بالا", "افق بالای اشیاست؛ رویه‌شان پیداست."], ["a-h-eye", "هم‌سطح چشم", "افق از میان اشیا می‌گذرد."], ["a-h-low", "از پایین", "افق پایین است؛ اشیا باشکوه‌اند."]].forEach(([art, t, d], k) => {
      const w = 3.45, x = SW - 0.64 - w - k * (w + 0.85), y = 2.45, h = w * SH / SW;
      framed(l, art, x, y, w);
      l.line(x, y + h / 2, x + w, y + h / 2, { color: HX.accent1, width: 2 });
      l.text(x, y + h + 0.5, w, 0.5, t, { fontSize: 20, bold: true, color: HX.dk2, lineSpacingMultiple: 1 });
      l.text(x, y + h + 1.0, w, 0.8, d, { fontSize: 14.5 });
    });
    l.text(0.6, 6.55, SW - 1.45, 0.4, "خط صورتی در هر تصویر = خط افق", { fontSize: 13, bold: true, color: HX.accent1, lineSpacingMultiple: 1 });
    l.img("p-cube2", 0.5, 0.35, 1.1);
  }
  // ---------- 11 atmospheric
  {
    const l = artExhibit(11, "a-mountains", "پرسپکتیو جوی");
    glass(l, 6.0);
    head(l, "۰۴ · عمق بدون خط", "پرسپکتیو جوی");
    const items = [[fa.FaAdjust, "کنتراست کمتر", "دورها به رنگ هوا نزدیک می‌شوند."], [fa.FaSnowflake, "رنگ سردتر", "گرم جلو می‌آید، سرد عقب می‌رود."], [fa.FaWater, "جزئیات کمتر", "لبه‌ی تیز فقط برای جلوی صحنه."]];
    for (let k = 0; k < 3; k++) {
      const [Ic, h, d] = items[k], y = 2.6 + k * 1.15;
      l.oval(12.0, y, 0.54, 0.54, { fill: HX.accent2 });
      l.data(await iconData(Ic, HX.lt1), 12.12, y + 0.12, 0.3, 0.3);
      l.text(7.8, y, 4.0, 0.5, h, { fontSize: 19, bold: true, color: HX.dk2, valign: "middle", lineSpacingMultiple: 1 });
      l.text(7.8, y + 0.52, 4.0, 0.55, d, { fontSize: 14.5 });
    }
    l.text(7.8, 6.05, 4.7, 0.5, "همه‌ی کوه‌ها هم‌رنگ‌اند؛ فقط «مه» فرقشان را می‌سازد.", { fontSize: 13, color: HX.accent6 });
  }
  // ---------- 12 other systems (isometric painting)
  {
    const l = artExhibit(12, "a-iso", "ایزومتریک");
    l.card(0.6, 6.25, 2.6, 0.7, { fill: HX.dk2, r: 0.12, shadow: false });
    l.text(0.7, 6.25, 2.4, 0.7, "ایزومتریک: بدون نقطه‌ی گریز", { fontSize: 13, bold: true, color: HX.lt1, align: "center", valign: "middle", lineSpacingMultiple: 1 });
    glass(l, 6.0);
    head(l, "۰۴ · عمق بدون خط", "راه‌های دیگرِ نمایش فضا");
    rows(l, [["نگارگری ایرانی", "لایه‌لایه از پایین به بالا: دورتر یعنی بالاتر، نه کوچک‌تر."], ["پرسپکتیو معکوس", "خطوط به سمت بیننده همگرا می‌شوند؛ در شمایل‌نگاری."], ["پرسپکتیو اجباری", "بازی با فاصله‌ی دوربین؛ ترفند عکاسی و سینما."]], 7.8, 2.6, 4.7, 1.3, { badge: HX.accent1 });
  }
  // ---------- 13 lens (wall panel with two frames)
  {
    const l = L(13);
    panelHead(l, "۰۵ · کاربرد امروز", "یک سوژه، دو لنز، دو حس");
    [["a-lens-wide", "لنز واید، از نزدیک", "پس‌زمینه دور و کوچک؛ فضا باز و عمیق."], ["a-lens-tele", "لنز تله، از دور", "پس‌زمینه فشرده و بزرگ؛ همه‌چیز نزدیک."]].forEach(([art, t, d], k) => {
      const w = 5.0, x = k === 0 ? SW - 1.0 - w : 1.0, y = 2.1, h = w * SH / SW;
      framed(l, art, x, y, w);
      l.text(x, y + h + 0.5, w, 0.5, t, { fontSize: 20, bold: true, color: HX.dk2, lineSpacingMultiple: 1 });
      l.text(x, y + h + 1.0, w, 0.5, d, { fontSize: 14.5 });
    });
    l.img("p-sphere", 0.5, 0.3, 1.0);
  }
  // ---------- 14 virtual camera
  {
    const l = artExhibit(14, "a-frustum", "دوربین مجازی");
    glass(l, 6.0);
    head(l, "۰۵ · کاربرد امروز", "دوربین مجازی");
    rows(l, [["هرم دید", "دوربین فقط آنچه درون این هرم است را می‌بیند."], ["میدان دید (FOV)", "زاویه‌ی هرم؛ باز مثل واید، بسته مثل تله."], ["همین ارائه", "همه‌ی تصاویر با موتور سه‌بعدی ساخته شده‌اند."]], 7.8, 2.6, 4.7, 1.3);
  }
  // ---------- 15 mistakes (wall panel)
  {
    const l = L(15);
    panelHead(l, "۰۵ · کاربرد امروز", "چهار اشتباه رایج و راه درستش");
    const rowsD = [["نقطه‌های گریز خیلی نزدیک به هم", "دورشان بگذارید، حتی بیرون از کادر"], ["هر جسم با خط افق خودش", "یک خط افق برای کل صحنه"], ["آدم‌های دور و نزدیک، هم‌اندازه", "بیننده ایستاده؟ سر همه روی خط افق"], ["دایره‌ها بدون تغییر شکل", "در پرسپکتیو، دایره بیضی می‌شود"]];
    const x = await iconData(fa.FaTimes, HX.accent6), ok = await iconData(fa.FaCheck, HX.accent1), ar = await iconData(fa.FaArrowLeft, HX.accent1);
    rowsD.forEach(([bad, good], k) => {
      const y = 1.95 + k * 1.22;
      l.card(0.6, y, SW - 1.2, 1.0);
      l.data(x, SW - 1.15, y + 0.36, 0.28, 0.28);
      l.text(SW - 6.45, y, 5.2, 1.0, bad, { fontSize: 17, color: HX.accent6, valign: "middle", lineSpacingMultiple: 1 });
      l.data(ar, SW / 2 - 0.17, y + 0.33, 0.34, 0.34);
      l.data(ok, SW / 2 - 0.75, y + 0.36, 0.28, 0.28);
      l.text(0.9, y, 4.9, 1.0, good, { fontSize: 17, bold: true, color: HX.dk2, valign: "middle", lineSpacingMultiple: 1 });
    });
  }
  // ---------- 16 thank-you wall (seen from far away: large sizes)
  {
    const l = L(16);
    l.text(-6.0, -0.6, 25.3, 0.9, "پایان سفر", { far: true, fontSize: 32, bold: true, color: HX.accent1, align: "center", lineSpacingMultiple: 1 });
    l.text(-6.0, 0.4, 25.3, 3.0, "سپاس از توجه شما", { far: true, fontFace: "Peyda Black", fontSize: 120, color: HX.dk2, align: "center", valign: "middle", lineSpacingMultiple: 1 });
    l.text(-6.0, 3.5, 25.3, 1.0, "آماده‌ی پرسش‌های شما هستم", { far: true, fontFace: "Morabba Medium", fontSize: 42, color: HX.accent2, align: "center", lineSpacingMultiple: 1 });
    l.text(-6.0, 5.0, 25.3, 2.2, "پرسپکتیو یعنی انتخاب جای بیننده · خط افق، نقطه‌ی گریز و رنگِ هوا · از برونلسکی تا موتورهای سه‌بعدی", { far: true, fontSize: 26, color: HX.accent6, align: "center", lineSpacingMultiple: 1.4 });
    l.text(-6.0, 7.6, 25.3, 0.8, "منابع: Britannica · National Gallery, London · MacTutor, St Andrews · Lumen Learning", { far: true, fontSize: 20, color: HX.accent6, align: "center", rtlMode: false, lang: "en-US", lineSpacingMultiple: 1 });
    l.img("p-cube", -5.5, -2.6, 2.8); l.img("p-torus", 16.4, -2.2, 2.6); l.img("p-sphere", -4.2, 7.2, 1.9); l.img("p-cone", 17.0, 7.0, 1.8);
    l.img("p-stanchion", SW / 2 - 3.6, 10.9, 7.2);
  }
}

// ------------------------------------------------------------------ cameras (one per slide)
const CAMS = [{ cx: 7.3, cy: 5.6, z: 0.42 }];
for (let i = 0; i <= 15; i++) CAMS.push({ cx: EX(i), cy: SH / 2, z: 1 });
CAMS.push({ cx: EX(16), cy: 5.3, z: 0.42 });
const SECTIONS = ["شروع", "شروع", "مفهوم", "مفهوم", "تاریخچه", "تاریخچه", "تاریخچه", "پرسپکتیو خطی", "پرسپکتیو خطی", "پرسپکتیو خطی", "پرسپکتیو خطی", "پرسپکتیو خطی", "عمق بدون خط", "عمق بدون خط", "کاربرد", "کاربرد", "کاربرد", "پایان"];
const NOTES = [
  "سلام. موضوع ارائه‌ی من پرسپکتیو است. این ارائه مثل یک سفر است: از دیوار یک گالری شروع می‌کنیم و وارد تابلوها می‌شویم.",
  "وارد اولین تابلو شدیم. در این سفر پنج ایستگاه داریم: مفهوم، تاریخچه، پرسپکتیو خطی، عمق بدون خط و کاربرد امروز.",
  "پرسپکتیو یعنی تقلید از دیدن. همه‌ی کره‌ها هم‌اندازه‌اند؛ فقط فاصله‌شان فرق دارد. لئوناردو سه اثر فاصله را کوچک‌شدن، محوشدن و آبی‌شدن نامید.",
  "پرسپکتیو فقط مخصوص نقاشی نیست: معماری، عکاسی و سینما، و هر بازی سه‌بعدی با همین قواعد تصویر می‌سازد.",
  "پرسپکتیو جوی از دوران باستان شناخته شده بود، اما پرسپکتیو خطیِ هندسی محصول رنسانس است. تاریخ دقیق کشف برونلسکی محل بحث است، بین ۱۴۱۴ تا ۱۴۲۰.",
  "برونلسکی تعمیدگاه فلورانس را نقاشی کرد، در نقطه‌ی گریز سوراخی زد و بیننده از پشت تخته در آینه نگاه می‌کرد؛ نقاشی دقیقاً بر بنای واقعی منطبق می‌شد.",
  "آلبرتی در ۱۴۳۵ نخستین بار قواعد را نوشت. ایده‌ی اصلی او: تابلو پنجره‌ای است که از آن به صحنه نگاه می‌کنیم.",
  "خط صورتی خط افق است و دقیقاً در ارتفاع دوربین قرار دارد. خطوط زمین همه به یک نقطه روی افق می‌رسند: نقطه‌ی گریز.",
  "در پرسپکتیو یک‌نقطه‌ای روبه‌روی صحنه ایستاده‌ایم؛ همه‌ی خطوط عمق به یک نقطه در افق می‌رسند. حس نظم و کشش به عمق می‌دهد.",
  "از گوشه نگاه می‌کنیم؛ دو وجه ساختمان به دو نقطه‌ی گریز می‌روند. حرفه‌ای‌ها نقطه‌ها را دور و اغلب بیرون کادر می‌گذارند.",
  "وقتی به برج‌ها از پایین نگاه می‌کنیم، لبه‌های عمودی هم همگرا می‌شوند و نقطه‌ی سوم پیدا می‌شود؛ تصویر دراماتیک می‌شود.",
  "هر سه تصویر یک صحنه‌اند؛ فقط ارتفاع دوربین عوض شده. خط افق همیشه در ارتفاع چشم ماست.",
  "پرسپکتیو جوی با رنگ و وضوح عمق می‌سازد. همه‌ی کوه‌ها یک رنگ دارند؛ مهِ موتور سه‌بعدی آن‌ها را مثل هوای واقعی کم‌رنگ کرده است.",
  "پرسپکتیو خطی تنها راه نیست: ایزومتریک خطوط را موازی نگه می‌دارد و نگارگری ایرانی صحنه را لایه‌لایه می‌چیند تا همه‌چیز دیده شود.",
  "دو تصویر از یک صحنه: لنز واید از نزدیک پس‌زمینه را دور می‌کند و لنز تله از دور آن را فشرده و نزدیک نشان می‌دهد.",
  "در بازی‌ها و انیمیشن، دوربین مجازی همان کار برونلسکی و آلبرتی را با ریاضی انجام می‌دهد. همه‌ی تصاویر این ارائه همین‌طور ساخته شده‌اند.",
  "چهار اشتباه رایج: نقطه‌های گریز نزدیک، چند خط افق، هم‌اندازه کشیدن آدم‌های دور و نزدیک، و دایره‌ای که بیضی نشده.",
  "از گالری بیرون می‌آییم. سپاس از توجه شما. منابع: Britannica، National Gallery لندن، MacTutor دانشگاه سنت اندروز، Lumen Learning.",
];

// ------------------------------------------------------------------ emit
function toSlide(o, c) {
  return { x: (o.x - c.cx) * c.z + SW / 2, y: (o.y - c.cy) * c.z + SH / 2, w: o.w * c.z, h: o.h * c.z, z: c.z };
}
const vis = r => { const x0 = Math.min(r.x, r.x + r.w), x1 = Math.max(r.x, r.x + r.w), y0 = Math.min(r.y, r.y + r.h), y1 = Math.max(r.y, r.y + r.h); return x1 > -0.2 && x0 < SW + 0.2 && y1 > -0.2 && y0 < SH + 0.2; };
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

function emit(pres, s, o, r) {
  const z = r.z, O = o.o;
  const shadow = O.shadow ? { type: "outer", color: HX.dk2, opacity: O.shadow.opacity ?? 0.16, blur: Math.max(1, (O.shadow.blur ?? 14) * z), offset: Math.max(0.5, (O.shadow.offset ?? 4) * z), angle: 90 } : undefined;
  if (o.kind === "rect" || o.kind === "round" || o.kind === "oval") {
    const shape = o.kind === "rect" ? pres.shapes.RECTANGLE : o.kind === "oval" ? pres.shapes.OVAL : pres.shapes.ROUNDED_RECTANGLE;
    const opt = { x: r.x, y: r.y, w: r.w, h: r.h, fill: { color: O.fill || HX.lt1, transparency: O.transparency || 0 }, line: { type: "none" }, objectName: o.name };
    if (o.kind === "round") opt.rectRadius = (O.r ?? 0.18) * z;
    if (shadow) opt.shadow = shadow;
    s.addShape(shape, opt);
  } else if (o.kind === "line") {
    s.addShape(pres.shapes.LINE, { x: Math.min(r.x, r.x + r.w), y: Math.min(r.y, r.y + r.h), w: Math.abs(r.w), h: Math.abs(r.h), flipH: r.w * r.h < 0, line: { color: O.color || HX.accent1, width: Math.max(0.25, (O.width || 1.5) * z), dashType: O.dash || "solid" }, objectName: o.name });
  } else if (o.kind === "img") {
    const opt = { x: r.x, y: r.y, w: r.w, h: r.h, objectName: o.name };
    if (O.file) opt.path = O.file; else opt.data = O.data;
    s.addImage(opt);
  } else if (o.kind === "text") {
    const { text, fontSize, ...rest } = O;
    s.addText(text, { ...rest, isTextBox: true, x: r.x, y: r.y, w: r.w, h: r.h, fontSize: Math.max(1, Math.round(fontSize * z * 10) / 10), margin: 0, objectName: o.name });
  }
}

function slideFrom(pres, rectsFor, section, notes) {
  const s = pres.addSlide({ sectionTitle: section });
  s.background = { color: HX.lt2 };
  for (const o of world) { const r = rectsFor(o); if (r) emit(pres, s, o, r); }
  if (notes) s.addNotes(notes);
  return s;
}

async function main() {
  await buildWorld();
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "پرسپکتیو: سفری به درون تصویر";
  pres.rtlMode = true;
  let lastSection = null;
  const sec = t => { if (t !== lastSection) { pres.addSection({ title: t }); lastSection = t; } return t; };

  if (MODE === "deck") {
    CAMS.forEach((c, k) => {
      const near = [CAMS[k - 1], c, CAMS[k + 1]].filter(Boolean);
      slideFrom(pres, o => ((o.far || c.z > 0.9) && near.some(cc => (o.far || cc.z > 0.9) && vis(toSlide(o, cc))) ? toSlide(o, c) : null), sec(SECTIONS[k]), NOTES[k]);
    });
    const OUT = "perspective-story-fa.pptx";
    await pres.writeFile({ fileName: OUT });
    await applyTheme(OUT, THEME);
    console.log("wrote", OUT);
  } else {
    const N = Number(process.env.FRAMES || 14);
    CAMS.forEach((c, k) => {
      slideFrom(pres, o => ((o.far || c.z > 0.9) && vis(toSlide(o, c)) ? toSlide(o, c) : null), sec("preview"), null);
      const d = CAMS[k + 1];
      if (!d) return;
      for (let f = 1; f < N; f++) {
        const t = ease(f / N);
        slideFrom(pres, o => {
          const a = toSlide(o, c), b = toSlide(o, d);
          if (!vis(a) && !vis(b)) return null;
          if (!o.far && lerp(c.z, d.z, t) < 0.9) return null;
          return { x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), w: lerp(a.w, b.w, t), h: lerp(a.h, b.h, t), z: lerp(a.z, b.z, t) };
        }, sec("preview"), null);
      }
    });
    await pres.writeFile({ fileName: "preview-frames.pptx" });
    console.log("wrote preview-frames.pptx");
  }
}
main();
