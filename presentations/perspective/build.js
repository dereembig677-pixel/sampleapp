// Persian deck on Perspective — structured pptxgenjs build
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js");

const OUT = process.argv[2] || "perspective-fa.pptx";

const THEME = {
  name: "Perspective Ink",
  headFontFace: "Vazirmatn",
  bodyFontFace: "Vazirmatn",
  colors: {
    dk1: "1B1F2A", lt1: "FFFFFF", dk2: "14213D", lt2: "EEF2F7",
    accent1: "F28C28", accent2: "2E5E8C", accent3: "7FA7C9",
    accent4: "B9CFE2", accent5: "DCE7F1", accent6: "5C6B7A",
    hlink: "2E5E8C", folHlink: "5C6B7A",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "پرسپکتیو";
pres.author = "Claude";
pres.rtlMode = true;
const C = pres.SchemeColor;
const W = 13.333, M = 0.6;

const RTL = { rtlMode: true, lang: "fa-IR" };

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "COVER_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 6.2, y: 2.2, w: 6.53, h: 1.6, fontSize: 66, bold: true, color: C.background1, align: "right", valign: "bottom", margin: 0, ...RTL }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 6.2, y: 3.95, w: 6.53, h: 1.4, fontSize: 22, color: C.accent4, align: "right", valign: "top", margin: 0, ...RTL }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.45, w: W - 2 * M, h: 0.85, fontSize: 34, bold: true, color: C.text2, align: "right", valign: "middle", margin: 0, ...RTL }, text: "" } },
  ],
  slideNumber: { x: M, y: 6.95, w: 0.6, h: 0.3, fontSize: 11, color: C.accent6, fontFace: "Vazirmatn" },
});

// ---------- helpers ----------
function T(s, text, o) {
  return s.addText(text, Object.assign({ isTextBox: true, ...RTL, align: "right", fontSize: 16, color: C.text1, valign: "top", margin: 0, lineSpacingMultiple: 1.25 }, o));
}
function line(s, x1, y1, x2, y2, o = {}) {
  s.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: (x2 - x1) * (y2 - y1) < 0,
    line: { color: o.color || C.text2, width: o.width || 1.25, dashType: o.dash || "solid" },
  });
}
function poly(s, pts, o = {}) {
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const x0 = Math.min(...xs), y0 = Math.min(...ys);
  const points = pts.map(p => ({ x: p[0] - x0, y: p[1] - y0 }));
  points.push({ close: true });
  s.addShape(pres.shapes.CUSTOM_GEOMETRY, {
    x: x0, y: y0, w: Math.max(...xs) - x0, h: Math.max(...ys) - y0, points,
    fill: { color: o.fill || C.accent5, transparency: o.transparency || 0 },
    line: o.line ? { color: o.line, width: o.lw || 1 } : { type: "none" },
    objectName: o.name,
  });
}
function dot(s, x, y, d, color, name) {
  s.addShape(pres.shapes.OVAL, { x: x - d / 2, y: y - d / 2, w: d, h: d, fill: { color }, line: { type: "none" }, objectName: name });
}
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
function inter(p1, p2, p3, p4) {
  const d = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0]);
  const a = p1[0] * p2[1] - p1[1] * p2[0], b = p3[0] * p4[1] - p3[1] * p4[0];
  return [(a * (p3[0] - p4[0]) - (p1[0] - p2[0]) * b) / d, (a * (p3[1] - p4[1]) - (p1[1] - p2[1]) * b) / d];
}
async function icon(Comp, hex) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}
function panel(s, x, y, w, h, color = C.background2, name) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color }, line: { type: "none" }, objectName: name });
}

// ---------- diagrams ----------
function onePoint(s, px, py, pw, ph) {
  const hy = py + ph * 0.42, vp = [px + pw / 2, hy];
  line(s, px + 0.15, hy, px + pw - 0.15, hy, { color: C.accent3, width: 1 });
  const fq = [[px + 0.55, py + ph * 0.58], [px + 1.5, py + ph * 0.58], [px + 1.5, py + ph * 0.88], [px + 0.55, py + ph * 0.88]];
  const bq = fq.map(p => lerp(p, vp, 0.45));
  fq.forEach((p, i) => line(s, ...bq[i], ...vp, { color: C.accent3, width: 0.75, dash: "dash" }));
  poly(s, [fq[0], fq[1], bq[1], bq[0]], { fill: C.accent4 });
  poly(s, [fq[1], fq[2], bq[2], bq[1]], { fill: C.accent3 });
  poly(s, fq, { fill: C.accent2 });
  dot(s, ...vp, 0.16, C.accent1);
}
function twoPoint(s, px, py, pw, ph, step = 4) {
  const hy = py + ph * 0.36, v1 = [px + 0.2, hy], v2 = [px + pw - 0.2, hy];
  line(s, px + 0.1, hy, px + pw - 0.1, hy, { color: C.accent3, width: 1 });
  dot(s, ...v1, 0.14, C.accent1); dot(s, ...v2, 0.14, C.accent1);
  if (step < 2) return;
  const T0 = [px + pw * 0.47, py + ph * 0.52], B0 = [px + pw * 0.47, py + ph * 0.86];
  const tl = lerp(T0, v1, 0.42), bl = lerp(B0, v1, 0.42), tr = lerp(T0, v2, 0.34), br = lerp(B0, v2, 0.34);
  const back = inter(tl, v2, tr, v1);
  if (step >= 3) {
    [T0, B0].forEach(p => { line(s, ...p, ...v1, { color: C.accent3, width: 0.75, dash: "dash" }); line(s, ...p, ...v2, { color: C.accent3, width: 0.75, dash: "dash" }); });
  }
  if (step === 3) {
    [[T0, tl], [B0, bl], [T0, tr], [B0, br], [tl, bl], [tr, br]].forEach(([a, b]) => line(s, ...a, ...b, { color: C.text2, width: 1.5 }));
  }
  if (step >= 4) {
    line(s, ...tl, ...v2, { color: C.accent3, width: 0.75, dash: "dash" });
    line(s, ...tr, ...v1, { color: C.accent3, width: 0.75, dash: "dash" });
    poly(s, [tl, T0, B0, bl], { fill: C.accent2 });
    poly(s, [T0, tr, br, B0], { fill: C.accent3 });
    poly(s, [tl, back, tr, T0], { fill: C.accent4 });
  }
  line(s, ...T0, ...B0, { color: C.text2, width: 2 });
}
function threePoint(s, px, py, pw, ph) {
  const hy = py + ph * 0.9, v1 = [px + 0.15, hy], v2 = [px + pw - 0.15, hy], v3 = [px + pw / 2, py + 0.15];
  line(s, px + 0.1, hy, px + pw - 0.1, hy, { color: C.accent3, width: 1 });
  const B = [px + pw / 2, py + ph * 0.84];
  const bl = lerp(B, v1, 0.38), br = lerp(B, v2, 0.34), Tp = lerp(B, v3, 0.62);
  const tl = inter(bl, v3, Tp, v1), tr = inter(br, v3, Tp, v2);
  [tl, tr, Tp].forEach(p => line(s, ...p, ...v3, { color: C.accent3, width: 0.75, dash: "dash" }));
  poly(s, [tl, Tp, B, bl], { fill: C.accent2 });
  poly(s, [Tp, tr, br, B], { fill: C.accent3 });
  dot(s, ...v1, 0.14, C.accent1); dot(s, ...v2, 0.14, C.accent1); dot(s, ...v3, 0.14, C.accent1);
}

(async () => {
  // ================= 1. Cover =================
  pres.addSection({ title: "مقدمه" });
  let s = pres.addSlide({ masterName: "COVER_DARK", sectionTitle: "مقدمه" });
  s.addText("پرسپکتیو", { placeholder: "title", ...RTL, align: "right" });
  s.addText("هنرِ نشان دادنِ عمق روی یک سطح صاف", { placeholder: "body", ...RTL, align: "right" });
  {
    const vp = [3.1, 3.75];
    line(s, 0, vp[1], 5.9, vp[1], { color: C.accent3, width: 1 });
    for (let i = 0; i <= 8; i++) line(s, ...vp, -0.2 + i * 0.78, 7.5, { color: C.accent2, width: 1 });
    for (let i = 0; i <= 4; i++) line(s, ...vp, 0, 3.75 - (i + 1) * 0.9 < 0 ? 0 : 3.75 - (i + 1) * 0.9, { color: C.accent2, width: 0.75 });
    dot(s, ...vp, 0.32, C.accent1, "vanishing point");
    T(s, "نقطه‌ی گریز", { x: 2.2, y: 3.05, w: 1.8, h: 0.4, fontSize: 14, color: C.accent1, align: "center" });
  }
  s.addNotes("پرسپکتیو مجموعه‌ای از روش‌هاست که با آن جهان سه‌بعدی را روی سطح دوبعدی نشان می‌دهیم. در این ارائه از تعریف و تاریخچه شروع می‌کنیم، سه نوع پرسپکتیو خطی، پرسپکتیو جوی و دیدگاه‌های غیرغربی را می‌بینیم و در پایان کاربردش در طراحی، عکاسی و ویدیو را مرور می‌کنیم.");

  // ================= 2. What is it =================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "مقدمه" });
  s.addText("پرسپکتیو چیست؟", { placeholder: "title", ...RTL, align: "right" });
  T(s, [
    { text: "پرسپکتیو یعنی شبیه‌سازی آنچه چشم از فاصله می‌بیند، روی کاغذ یا صفحه‌ی نمایش.", options: { breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 8 } },
    { text: "لئوناردو داوینچی سه اثرِ فاصله را از هم جدا کرد: هرچه چیزی دورتر باشد، کوچک‌تر، محوتر و آبی‌تر دیده می‌شود.", options: {} },
  ], { x: 7.1, y: 1.75, w: 5.63, h: 2.6, fontSize: 20, color: C.text1 });
  T(s, "این سه اثر، پایه‌ی دو خانواده‌ی اصلی پرسپکتیو هستند: خطی (اندازه) و جوی (رنگ و وضوح).", { x: 7.1, y: 4.6, w: 5.63, h: 1.2, fontSize: 16, color: C.accent6 });
  {
    const cards = [
      { t: "کوچک‌تر", d: "پرسپکتیو خطی", kind: "size" },
      { t: "محوتر", d: "پرسپکتیو ناپدیدشدن", kind: "fade" },
      { t: "آبی‌تر", d: "پرسپکتیو رنگی / جوی", kind: "blue" },
    ];
    const cw = 1.95, gap = 0.3, x0 = M;
    cards.forEach((c, i) => {
      const x = x0 + (2 - i) * (cw + gap), y = 1.75;
      panel(s, x, y, cw, 4.05, C.background2, "card " + c.t);
      const sizes = [0.56, 0.44, 0.32, 0.22];
      sizes.forEach((d, k) => {
        const cy = y + 0.75 + k * 0.62;
        let color = C.text2, tr = 0;
        if (c.kind === "size") { color = C.text2; }
        if (c.kind === "fade") { d = 0.5; tr = k * 25; }
        if (c.kind === "blue") { d = 0.5; color = [C.text2, C.accent2, C.accent3, C.accent4][k]; }
        if (c.kind === "size") d = sizes[k];
        s.addShape(pres.shapes.OVAL, { x: x + cw / 2 - d / 2, y: cy - d / 2, w: d, h: d, fill: { color, transparency: tr }, line: { type: "none" } });
      });
      T(s, c.t, { x, y: y + 3.0, w: cw, h: 0.45, fontSize: 20, bold: true, color: C.text2, align: "center" });
      T(s, c.d, { x, y: y + 3.45, w: cw, h: 0.4, fontSize: 12, color: C.accent6, align: "center" });
    });
  }
  s.addNotes("تعریف ساده: پرسپکتیو یعنی تقلید از دیدن. لئوناردو در یادداشت‌هایش سه اثر فاصله را از هم جدا کرد: کوچک شدن (پرسپکتیو خطی)، محو شدن جزئیات (پرسپکتیو ناپدیدشدن) و آبی‌تر شدن رنگ (پرسپکتیو رنگی یا جوی).");

  // ================= 3. Timeline =================
  pres.addSection({ title: "تاریخچه" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "تاریخچه" });
  s.addText("از دیوارنگاره‌های رومی تا رنسانس", { placeholder: "title", ...RTL, align: "right" });
  {
    const ev = [
      ["حدود ۳۰ پ.م", "دیوارنگاره‌های پمپئی؛ نخستین نمونه‌های پرسپکتیو جوی"],
      ["قرن ۸ میلادی", "نقاشان منظره‌ی چین، استادان مه و دوری"],
      ["حدود ۱۴۱۵", "برونلسکی در فلورانس نقطه‌ی گریز را با آزمایش آینه نشان داد"],
      ["۱۴۳۵", "آلبرتی قواعد را در کتاب «درباره‌ی نقاشی» نوشت"],
      ["دهه‌ی ۱۴۷۰", "پیرو دلا فرانچسکا ریاضیِ پرسپکتیو را دقیق کرد"],
      ["۱۵۰۵", "ویاتور پرسپکتیو دو و سه‌نقطه‌ای را شرح داد"],
    ];
    const y = 3.35, xR = 11.75, xL = 1.55, step = (xR - xL) / 5, bw = 1.95;
    line(s, xL - 0.6, y, xR + 0.6, y, { color: C.accent4, width: 2 });
    ev.forEach(([yr, d], i) => {
      const cx = xR - i * step, key = i === 2;
      dot(s, cx, y, key ? 0.42 : 0.26, key ? C.accent1 : C.text2, "event " + yr);
      T(s, yr, { x: cx - bw / 2, y: y - 1.05, w: bw, h: 0.5, fontSize: key ? 22 : 18, bold: true, color: key ? C.accent1 : C.text2, align: "center", valign: "bottom" });
      T(s, d, { x: cx - bw / 2, y: y + 0.45, w: bw, h: 1.9, fontSize: 14, color: C.text1, align: "center" });
    });
    T(s, "تاریخ دقیق کشف برونلسکی محل بحث است (۱۴۱۴ تا ۱۴۲۰)؛ او خودش روشش را مکتوب نکرد.", { x: M, y: 6.3, w: W - 2 * M - 0.8, h: 0.4, fontSize: 12, color: C.accent6, italic: true });
  }
  s.addNotes("پرسپکتیو جوی از دوران باستان شناخته شده بود؛ در دیوارنگاره‌های سبک دوم پمپئی و از حدود قرن هشتم در منظره‌نگاری چینی. اما پرسپکتیو خطیِ هندسی محصول رنسانس است: برونلسکی حدود ۱۴۱۵ آن را نشان داد، آلبرتی در ۱۴۳۵ نوشتش، پیرو دلا فرانچسکا ریاضی‌اش را کامل کرد و ژان پلرن (ویاتور) در ۱۵۰۵ دو و سه‌نقطه‌ای را شرح داد.");

  // ================= 4. Core elements =================
  pres.addSection({ title: "پرسپکتیو خطی" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "پرسپکتیو خطی" });
  s.addText("سه عنصری که هر پرسپکتیو خطی دارد", { placeholder: "title", ...RTL, align: "right" });
  {
    const px = M, py = 1.65, pw = 6.2, ph = 5.05;
    panel(s, px, py, pw, ph, C.background2, "diagram panel");
    const hy = py + 1.9, vp = [px + pw * 0.5, hy];
    line(s, px + 0.2, hy, px + pw - 0.2, hy, { color: C.accent1, width: 2 });
    for (let i = 0; i <= 6; i++) line(s, ...vp, px + 0.25 + i * (pw - 0.5) / 6, py + ph - 0.15, { color: C.accent3, width: 1 });
    const fq = [[px + 1.0, py + 2.6], [px + 2.3, py + 2.6], [px + 2.3, py + 3.9], [px + 1.0, py + 3.9]];
    const bq = fq.map(p => lerp(p, vp, 0.4));
    poly(s, [fq[0], fq[1], bq[1], bq[0]], { fill: C.accent4 });
    poly(s, [fq[1], fq[2], bq[2], bq[1]], { fill: C.accent3 });
    poly(s, fq, { fill: C.accent2 });
    dot(s, ...vp, 0.3, C.accent1, "vanishing point");
    T(s, "۱", { x: px + pw - 0.75, y: hy - 0.5, w: 0.4, h: 0.4, fontSize: 18, bold: true, color: C.accent1, align: "center" });
    T(s, "۲", { x: vp[0] - 0.2, y: hy - 0.62, w: 0.4, h: 0.4, fontSize: 18, bold: true, color: C.accent1, align: "center" });
    T(s, "۳", { x: px + pw - 1.05, y: py + ph - 0.75, w: 0.4, h: 0.4, fontSize: 18, bold: true, color: C.accent1, align: "center" });
  }
  {
    const items = [
      ["خط افق", "هم‌ارتفاع با چشم بیننده. بالا بردنش یعنی از بالا نگاه کردن، پایین آوردنش یعنی از پایین."],
      ["نقطه‌ی گریز", "جایی روی خط افق که خطوط موازی در دوردست به هم می‌رسند. آلبرتی آن را «نقطه‌ی مرکزی» می‌نامید."],
      ["خطوط همگرا", "لبه‌هایی که در واقعیت موازی‌اند و در تصویر به سمت نقطه‌ی گریز می‌روند."],
    ];
    items.forEach(([h, d], i) => {
      const y = 1.75 + i * 1.65;
      dot(s, 12.38, y + 0.3, 0.6, C.text2, "number " + (i + 1));
      T(s, ["۱", "۲", "۳"][i], { x: 12.08, y: y + 0.03, w: 0.6, h: 0.55, fontSize: 20, bold: true, color: C.background1, align: "center", valign: "middle" });
      T(s, h, { x: 7.3, y, w: 4.6, h: 0.5, fontSize: 22, bold: true, color: C.text2 });
      T(s, d, { x: 7.3, y: y + 0.55, w: 4.6, h: 1.0, fontSize: 15, color: C.text1 });
    });
  }
  s.addNotes("سه عنصر پایه: خط افق که همیشه در ارتفاع چشم بیننده است؛ نقطه‌ی گریز که خطوط موازی به آن می‌رسند؛ و خطوط همگرا یا اورتوگونال. با جابه‌جا کردن خط افق، زاویه‌ی دید بیننده عوض می‌شود.");

  // ================= 5. Three types =================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "پرسپکتیو خطی" });
  s.addText("یک، دو یا سه نقطه‌ی گریز", { placeholder: "title", ...RTL, align: "right" });
  {
    const cw = 3.7, gap = 0.5, py = 1.65, ph = 3.0;
    const cols = [
      ["یک‌نقطه‌ای", "روبه‌روی جسم ایستاده‌ایم. برای جاده، راهرو، ریل و اتاق.", onePoint],
      ["دونقطه‌ای", "از گوشه نگاه می‌کنیم. رایج‌ترین حالت برای ساختمان و اشیا.", twoPoint],
      ["سه‌نقطه‌ای", "از خیلی پایین یا خیلی بالا. برای برج‌ها و نماهای دراماتیک.", threePoint],
    ];
    cols.forEach(([t, d, fn], i) => {
      const x = W - M - cw - i * (cw + gap);
      panel(s, x, py, cw, ph, C.background2, "panel " + t);
      fn(s, x, py, cw, ph);
      T(s, t, { x, y: py + ph + 0.3, w: cw, h: 0.55, fontSize: 24, bold: true, color: C.text2 });
      T(s, d, { x, y: py + ph + 0.9, w: cw, h: 1.1, fontSize: 15, color: C.text1 });
    });
  }
  s.addNotes("تعداد نقطه‌های گریز به این بستگی دارد که نسبت به جسم کجا ایستاده‌ایم. روبه‌رو: یک نقطه. از گوشه: دو نقطه. وقتی سر را بالا یا پایین می‌گیریم، خطوط عمودی هم همگرا می‌شوند و نقطه‌ی سوم پیدا می‌شود.");

  // ================= 6. How to draw a two-point cube =================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "پرسپکتیو خطی" });
  s.addText("کشیدن یک مکعب در پرسپکتیو دونقطه‌ای", { placeholder: "title", ...RTL, align: "right" });
  {
    const cw = 2.8, gap = 0.3, py = 1.7, ph = 2.9;
    const steps = [
      ["افق و دو نقطه", "دو نقطه‌ی گریز را تا جای ممکن از هم دور بگذارید."],
      ["لبه‌ی نزدیک", "یک خط عمودی؛ این نزدیک‌ترین لبه‌ی جسم است."],
      ["وصل به نقطه‌ها", "دو سر لبه را به هر دو نقطه وصل کنید و ضلع‌ها را ببُرید."],
      ["بستن سطح بالا", "خطوط را ضربدری وصل کنید و سطح‌ها را سایه بزنید."],
    ];
    steps.forEach(([t, d], i) => {
      const x = W - M - cw - i * (cw + gap);
      panel(s, x, py, cw, ph, C.background2, "step " + (i + 1));
      twoPoint(s, x, py, cw, ph, i + 1);
      dot(s, x + cw - 0.32, py + ph + 0.48, 0.5, C.text2);
      T(s, ["۱", "۲", "۳", "۴"][i], { x: x + cw - 0.57, y: py + ph + 0.23, w: 0.5, h: 0.5, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle" });
      T(s, t, { x, y: py + ph + 0.25, w: cw - 0.7, h: 0.5, fontSize: 19, bold: true, color: C.text2, valign: "middle" });
      T(s, d, { x, y: py + ph + 0.9, w: cw, h: 1.2, fontSize: 14, color: C.text1 });
    });
  }
  s.addNotes("تمرین پایه‌ی پرسپکتیو: خط افق و دو نقطه‌ی گریز، یک لبه‌ی عمودی، وصل کردن دو سر لبه به هر دو نقطه، و در نهایت بستن سطح بالا با خطوط ضربدری. اگر نقطه‌ها خیلی نزدیک هم باشند، مکعب کش می‌آید و غیرطبیعی می‌شود.");

  // ================= 7. Atmospheric =================
  pres.addSection({ title: "فراتر از خطوط" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "فراتر از خطوط" });
  s.addText("پرسپکتیو جوی: عمق با رنگ و هوا", { placeholder: "title", ...RTL, align: "right" });
  {
    const px = M, py = 1.65, pw = 6.2, ph = 5.05, b = py + ph;
    panel(s, px, py, pw, ph, C.background2, "sky");
    const ridges = [
      [C.accent5, [[0, 2.3], [0.9, 1.5], [1.8, 2.0], [2.9, 1.2], [4.0, 1.9], [5.0, 1.4], [6.2, 2.1]]],
      [C.accent4, [[0, 2.9], [1.2, 2.1], [2.2, 2.7], [3.4, 2.0], [4.6, 2.6], [5.5, 2.2], [6.2, 2.7]]],
      [C.accent3, [[0, 3.5], [0.8, 3.0], [2.0, 3.4], [3.0, 2.8], [4.2, 3.5], [5.3, 3.0], [6.2, 3.3]]],
      [C.accent2, [[0, 4.1], [1.4, 3.6], [2.6, 4.0], [3.8, 3.5], [5.0, 4.0], [6.2, 3.8]]],
      [C.text2, [[0, 4.6], [1.0, 4.3], [2.4, 4.6], [3.6, 4.2], [4.8, 4.6], [6.2, 4.4]]],
    ];
    ridges.forEach(([col, pts], i) => {
      const P = pts.map(([x, y]) => [px + x, py + y]);
      P.push([px + pw, b], [px, b]);
      poly(s, P, { fill: col, name: "ridge " + (i + 1) });
    });
  }
  {
    const items = [
      [fa.FaAdjust, "کنتراست کمتر", "تیره‌ها روشن‌تر و روشن‌ها تیره‌تر می‌شوند؛ همه به رنگ هوا نزدیک می‌شوند."],
      [fa.FaSnowflake, "رنگ سردتر", "رنگ‌های دور به سمت آبی می‌روند؛ گرم جلو می‌آید و سرد عقب می‌رود."],
      [fa.FaBlur || fa.FaWater, "جزئیات کمتر", "بافت و لبه‌های تیز فقط برای جلوی صحنه است."],
    ];
    for (let i = 0; i < items.length; i++) {
      const [Ic, h, d] = items[i];
      const y = 1.75 + i * 1.65;
      dot(s, 12.38, y + 0.3, 0.6, C.text2);
      s.addImage({ data: await icon(Ic, HEX.lt1), x: 12.2, y: y + 0.12, w: 0.36, h: 0.36 });
      T(s, h, { x: 7.3, y, w: 4.6, h: 0.5, fontSize: 22, bold: true, color: C.text2 });
      T(s, d, { x: 7.3, y: y + 0.55, w: 4.6, h: 1.0, fontSize: 15, color: C.text1 });
    }
  }
  s.addNotes("پرسپکتیو جوی به خطوط کاری ندارد؛ با رنگ و وضوح عمق می‌سازد. هوا، گرد و غبار و رطوبت نور را پخش می‌کنند، پس چیزهای دور کم‌کنتراست‌تر، آبی‌تر و کم‌جزئیات‌تر دیده می‌شوند. لئوناردو نخستین کسی بود که برایش قاعده نوشت.");

  // ================= 8. Other systems =================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "فراتر از خطوط" });
  s.addText("راه‌های دیگرِ نشان دادن فضا", { placeholder: "title", ...RTL, align: "right" });
  {
    const cw = 5.9, ch = 2.35, gx = 0.33, gy = 0.3, y0 = 1.65;
    const cards = [
      ["نگارگری ایرانی", "فضا لایه‌لایه روی هم چیده می‌شود: دورتر یعنی بالاتر، نه کوچک‌تر. چند زاویه‌ی دید در یک تصویر تا همه‌چیز خوانا بماند.", "persian"],
      ["ایزومتریک", "بدون نقطه‌ی گریز؛ خطوط موازی، موازی می‌مانند. محبوب در اینفوگرافیک، بازی و نقشه.", "iso"],
      ["پرسپکتیو معکوس", "خطوط به سمت بیننده همگرا می‌شوند و سطح‌ها در دوردست پهن‌تر می‌شوند؛ در شمایل‌نگاری بیزانسی.", "rev"],
      ["پرسپکتیو اجباری", "بازی با فاصله‌ی دوربین تا چیزی بزرگ‌تر یا کوچک‌تر از واقع دیده شود؛ ترفند رایج عکاسی و سینما.", "forced"],
    ];
    cards.forEach(([h, d, k], i) => {
      const col = i % 2, row = Math.floor(i / 2);
      const x = col === 0 ? W - M - cw : M, y = y0 + row * (ch + gy);
      panel(s, x, y, cw, ch, C.background2, "card " + h);
      const dx = x + 0.3, dy = y + 0.35, ds = 1.65;
      if (k === "iso") {
        const c = [dx + ds / 2, dy + ds / 2], r = 0.78, a = Math.PI / 6;
        const top = [c[0], c[1] - r], tr = [c[0] + r * Math.cos(a), c[1] - r * Math.sin(a)], br = [c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)];
        const bot = [c[0], c[1] + r], bl = [c[0] - r * Math.cos(a), c[1] + r * Math.sin(a)], tl = [c[0] - r * Math.cos(a), c[1] - r * Math.sin(a)];
        poly(s, [top, tr, c, tl], { fill: C.accent4 });
        poly(s, [tl, c, bot, bl], { fill: C.accent2 });
        poly(s, [c, tr, br, bot], { fill: C.accent3 });
      } else if (k === "rev") {
        poly(s, [[dx, dy + 0.35], [dx + ds, dy + 0.35], [dx + ds - 0.4, dy + 1.25], [dx + 0.4, dy + 1.25]], { fill: C.accent3 });
        line(s, dx + 0.4, dy + 1.25, dx + ds / 2, dy + 1.65, { color: C.accent1, width: 1, dash: "dash" });
        line(s, dx + ds - 0.4, dy + 1.25, dx + ds / 2, dy + 1.65, { color: C.accent1, width: 1, dash: "dash" });
        dot(s, dx + ds / 2, dy + 1.65, 0.14, C.accent1);
      } else if (k === "persian") {
        [[C.accent5, 0], [C.accent4, 0.55], [C.accent3, 1.1]].forEach(([col2, o]) => {
          s.addShape(pres.shapes.RECTANGLE, { x: dx, y: dy + o, w: ds, h: 0.55, fill: { color: col2 }, line: { type: "none" } });
          [0.35, 0.85, 1.3].forEach(fx => dot(s, dx + fx, dy + o + 0.27, 0.2, C.text2));
        });
      } else {
        s.addShape(pres.shapes.OVAL, { x: dx + 0.05, y: dy + 0.55, w: 1.55, h: 1.1, fill: { color: C.accent3 }, line: { type: "none" } });
        dot(s, dx + 0.82, dy + 0.22, 0.16, C.text2);
        s.addShape(pres.shapes.RECTANGLE, { x: dx + 0.76, y: dy + 0.31, w: 0.12, h: 0.28, fill: { color: C.text2 }, line: { type: "none" } });
      }
      T(s, h, { x: x + 2.2, y: y + 0.3, w: cw - 2.5, h: 0.5, fontSize: 21, bold: true, color: C.text2 });
      T(s, d, { x: x + 2.2, y: y + 0.85, w: cw - 2.5, h: 1.4, fontSize: 14, color: C.text1 });
    });
  }
  s.addNotes("پرسپکتیو خطی تنها راه نشان دادن فضا نیست. نگارگری ایرانی عمداً از یک نقطه‌ی دید پیروی نمی‌کند و صحنه را لایه‌لایه از پایین به بالا می‌چیند تا همه‌ی اجزا دیده شوند. ایزومتریک خطوط را موازی نگه می‌دارد. پرسپکتیو معکوس در شمایل‌ها، بیننده را مرکز تصویر قرار می‌دهد. پرسپکتیو اجباری هم ترفند عکاسی و سینماست.");

  // ================= 9. Applications =================
  pres.addSection({ title: "کاربرد" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "کاربرد" });
  s.addText("پرسپکتیو در طراحی، عکاسی و ویدیو", { placeholder: "title", ...RTL, align: "right" });
  {
    const items = [
      [fa.FaArrowUp, "نمای پایین", "سوژه بزرگ و قدرتمند دیده می‌شود."],
      [fa.FaArrowDown, "نمای بالا", "سوژه کوچک‌تر و آسیب‌پذیرتر دیده می‌شود."],
      [fa.FaEye, "هم‌سطح چشم", "بی‌طرف و صمیمی؛ پیش‌فرض گفت‌وگو."],
      [fa.FaRoad, "خطوط راهنما", "جاده، نرده یا قفسه چشم را به سوژه می‌برد."],
      [fa.FaLayerGroup, "لایه‌های عمق", "جلو، وسط و پس‌زمینه؛ صحنه را سه‌بعدی می‌کند."],
      [fa.FaCameraRetro, "انتخاب لنز", "واید فاصله‌ها را اغراق می‌کند و تله آن‌ها را فشرده."],
    ];
    const cw = 5.9, rh = 1.55;
    for (let i = 0; i < items.length; i++) {
      const [Ic, h, d] = items[i];
      const col = i % 2, row = Math.floor(i / 2);
      const xr = col === 0 ? W - M : M + cw, y = 1.75 + row * rh;
      dot(s, xr - 0.4, y + 0.4, 0.8, i < 3 ? C.accent1 : C.text2, "icon " + h);
      s.addImage({ data: await icon(Ic, HEX.lt1), x: xr - 0.64, y: y + 0.16, w: 0.48, h: 0.48 });
      T(s, h, { x: xr - cw, y: y + 0.02, w: cw - 1.05, h: 0.5, fontSize: 21, bold: true, color: C.text2 });
      T(s, d, { x: xr - cw, y: y + 0.55, w: cw - 1.05, h: 0.8, fontSize: 15, color: C.text1 });
    }
  }
  s.addNotes("در کار روزمره، پرسپکتیو یعنی تصمیم درباره‌ی جای دوربین. نمای پایین قدرت می‌دهد، نمای بالا سوژه را کوچک می‌کند و نمای هم‌سطح چشم بی‌طرف است. سه ابزار دیگر: خطوط راهنما که چشم را هدایت می‌کنند، چیدن لایه‌های عمق، و انتخاب لنز که فاصله‌ها را کش می‌دهد یا فشرده می‌کند.");

  // ================= 10. Mistakes =================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "کاربرد" });
  s.addText("چهار اشتباه رایج و راه درستش", { placeholder: "title", ...RTL, align: "right" });
  {
    const rows = [
      ["نقطه‌های گریز خیلی نزدیک به هم", "آن‌ها را دور بگذارید، حتی بیرون از کادر"],
      ["هر جسم با خط افق خودش", "یک خط افق برای کل صحنه"],
      ["آدم‌ها در فاصله‌های مختلف، هم‌اندازه", "بیننده ایستاده؟ سر همه روی خط افق"],
      ["دایره‌ها بدون تغییر شکل", "در پرسپکتیو، دایره بیضی می‌شود"],
    ];
    const rw = W - 2 * M, rh = 1.05, g = 0.22, y0 = 1.85;
    T(s, "اشتباه", { x: W - M - 5.6, y: 1.4, w: 5.3, h: 0.35, fontSize: 14, bold: true, color: C.accent6 });
    T(s, "راه درست", { x: M + 0.3, y: 1.4, w: 5.3, h: 0.35, fontSize: 14, bold: true, color: C.accent1 });
    const arrow = await icon(fa.FaArrowLeft, HEX.accent1);
    const xIc = await icon(fa.FaTimes, HEX.accent6);
    const ok = await icon(fa.FaCheck, HEX.accent1);
    rows.forEach(([bad, good], i) => {
      const y = y0 + i * (rh + g);
      panel(s, M, y, rw, rh, C.background2, "row " + (i + 1));
      s.addImage({ data: xIc, x: W - M - 0.55, y: y + rh / 2 - 0.15, w: 0.3, h: 0.3 });
      T(s, bad, { x: W - M - 5.85, y, w: 5.2, h: rh, fontSize: 17, color: C.accent6, valign: "middle" });
      s.addImage({ data: arrow, x: W / 2 - 0.17, y: y + rh / 2 - 0.17, w: 0.34, h: 0.34 });
      s.addImage({ data: ok, x: W / 2 - 0.75, y: y + rh / 2 - 0.15, w: 0.3, h: 0.3 });
      T(s, good, { x: M + 0.3, y, w: 4.9, h: rh, fontSize: 17, bold: true, color: C.text2, valign: "middle" });
    });
  }
  s.addNotes("نقطه‌های گریز نزدیک باعث اعوجاج می‌شوند؛ حرفه‌ای‌ها اغلب آن‌ها را بیرون کادر می‌گذارند. کل صحنه فقط یک خط افق دارد. وقتی بیننده و آدم‌های صحنه روی یک زمین ایستاده‌اند، سر همه تقریباً روی خط افق می‌افتد. و دایره‌ها در پرسپکتیو به بیضی تبدیل می‌شوند.");

  // ================= 11. Closing =================
  pres.addSection({ title: "جمع‌بندی" });
  s = pres.addSlide({ masterName: "COVER_DARK", sectionTitle: "جمع‌بندی" });
  s.addText("پرسپکتیو یعنی زاویه‌ی دید", { placeholder: "title", ...RTL, align: "right", fontSize: 44 });
  s.addText("هر تصویر از جایی دیده می‌شود. انتخاب آن «جا»، نخستین تصمیم طراح است.", { placeholder: "body", ...RTL, align: "right" });
  {
    const vp = [3.1, 3.75];
    line(s, 0, vp[1], 5.9, vp[1], { color: C.accent3, width: 1 });
    for (let i = 0; i <= 8; i++) line(s, ...vp, -0.2 + i * 0.78, 7.5, { color: C.accent2, width: 1 });
    dot(s, ...vp, 0.32, C.accent1, "vanishing point");
  }
  s.addNotes("جمع‌بندی: پرسپکتیو فقط یک تکنیک نقاشی نیست؛ تصمیمی است درباره‌ی اینکه بیننده از کجا ببیند. همین تصمیم احساس تصویر را می‌سازد.");

  // ================= 12. Sources =================
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "جمع‌بندی" });
  s.addText("منابع", { placeholder: "title", ...RTL, align: "right" });
  {
    const src = [
      ["Britannica — Linear perspective", "https://www.britannica.com/art/linear-perspective"],
      ["Britannica — Aerial perspective", "https://www.britannica.com/art/aerial-perspective"],
      ["National Gallery — Aerial perspective (glossary)", "https://www.nationalgallery.org.uk/paintings/glossary/aerial-perspective"],
      ["MacTutor, St Andrews — Mathematics and art: perspective", "https://mathshistory.st-andrews.ac.uk/HistTopics/Art/"],
      ["Lumen Learning — Early applications of linear perspective", "https://courses.lumenlearning.com/suny-arthistory2/chapter/early-applications-of-linear-perspective/"],
      ["Discovering Da Vinci — Aerial perspective in Leonardo's words", "https://discoveringdavinci.com/learn/perspective/perspective/aerial-perspective.html"],
    ];
    panel(s, M, 1.65, W - 2 * M, 4.9, C.background2, "sources");
    s.addText(src.map(([t, u], i) => ({ text: t, options: { hyperlink: { url: u }, bullet: true, breakLine: i < src.length - 1, paraSpaceAfter: 10 } })),
      { isTextBox: true, x: M + 0.4, y: 1.95, w: W - 2 * M - 0.8, h: 4.3, fontSize: 16, color: C.accent2, align: "left", valign: "top", lang: "en-US" });
  }
  s.addNotes("منابع اصلی این ارائه. همه‌ی پیوندها قابل کلیک هستند.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
