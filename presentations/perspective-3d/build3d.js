// 18-slide Persian 3D deck on Perspective — structured pptxgenjs build
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const path = require("path");
const { applyTheme } = require(process.env.APPLY_THEME || "./apply_theme.js");

const OUT = process.argv[2] || "perspective-3d-fa.pptx";
const R = n => path.join(__dirname, "renders", n + ".png");

const THEME = {
  name: "Perspective Plum",
  headFontFace: "Morabba",
  bodyFontFace: "Peyda",
  colors: {
    dk1: "231A2E", lt1: "FFFFFF", dk2: "2A1B3D", lt2: "F6F1F8",
    accent1: "E0607E", accent2: "7B5EA7", accent3: "B9A3D6",
    accent4: "DCCFEA", accent5: "EFE7F5", accent6: "6E6378",
    hlink: "7B5EA7", folHlink: "6E6378",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "پرسپکتیو";
pres.rtlMode = true;
const C = pres.SchemeColor;
const W = 13.333, H = 7.5, M = 0.6;
const RTL = { rtlMode: true, lang: "fa-IR" };
const fd = n => String(n).replace(/\d/g, d => "۰۱۲۳۴۵۶۷۸۹"[d]);

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.72, w: W - 2 * M, h: 0.8, fontSize: 32, bold: true, color: C.text2, align: "right", valign: "middle", margin: 0, ...RTL }, text: "" } },
  ],
  slideNumber: { x: M, y: 6.95, w: 0.6, h: 0.3, fontSize: 11, color: C.accent6, fontFace: "Peyda" },
});
pres.defineSlideMaster({
  title: "HALF_IMAGE",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 7.0, y: 0.72, w: W - 7.0 - M, h: 0.8, fontSize: 32, bold: true, color: C.text2, align: "right", valign: "middle", margin: 0, ...RTL }, text: "" } },
  ],
  slideNumber: { x: W - M - 0.6, y: 6.95, w: 0.6, h: 0.3, fontSize: 11, color: C.accent6, fontFace: "Peyda", align: "right" },
});
pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 7.0, y: 2.05, w: W - 7.0 - M, h: 1.6, fontSize: 64, color: C.background1, align: "right", valign: "bottom", margin: 0, ...RTL }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 7.0, y: 3.8, w: W - 7.0 - M, h: 1.2, fontSize: 20, color: C.accent4, align: "right", valign: "top", margin: 0, ...RTL }, text: "" } },
  ],
});

// ---------- helpers ----------
function T(s, text, o) {
  return s.addText(text, Object.assign({ isTextBox: true, ...RTL, align: "right", fontSize: 16, color: C.text1, valign: "top", margin: 0, lineSpacingMultiple: 1.3, fontFace: "Peyda" }, o));
}
const shadow = () => ({ type: "outer", color: HEX.dk2, opacity: 0.16, blur: 14, offset: 4, angle: 90 });
function card(s, x, y, w, h, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: o.r || 0.16, fill: { color: o.fill || C.background1 }, line: o.line ? { color: o.line, width: 0.75 } : { type: "none" }, shadow: o.flat ? undefined : shadow(), objectName: o.name });
}
function dot(s, x, y, d, color, name) {
  s.addShape(pres.shapes.OVAL, { x: x - d / 2, y: y - d / 2, w: d, h: d, fill: { color }, line: { type: "none" }, objectName: name });
}
function badge(s, x, y, d, n, color = C.text2) {
  dot(s, x, y, d, color, "badge " + n);
  T(s, fd(n), { x: x - d / 2, y: y - d / 2, w: d, h: d, fontSize: d > 0.6 ? 20 : 15, bold: true, color: C.background1, align: "center", valign: "middle", lineSpacingMultiple: 1 });
}
function line(s, x1, y1, x2, y2, o = {}) {
  s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: (x2 - x1) * (y2 - y1) < 0, line: { color: o.color || C.accent1, width: o.width || 2, dashType: o.dash || "solid" } });
}
function kicker(s, text, x = M, w = W - 2 * M) {
  T(s, text, { x, y: 0.38, w, h: 0.32, fontSize: 13, bold: true, color: C.accent1, lineSpacingMultiple: 1 });
}
function img(s, name, x, y, w, h, o = {}) {
  s.addImage({ path: R(name), x, y, w, h, sizing: o.cover ? { type: "cover", w, h } : undefined, altText: o.alt || "", objectName: "render " + name });
}
async function icon(Comp, hex) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + hex, size: 256 }));
  return "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
}
function title(s, t) { s.addText(t, { placeholder: "title", ...RTL, align: "right" }); }
function rows(s, items, x, y0, w, step, o = {}) {
  items.forEach(([h, d], i) => {
    const y = y0 + i * step;
    badge(s, x + w - 0.3, y + 0.3, 0.6, i + 1, o.badge || C.text2);
    T(s, h, { x, y, w: w - 0.85, h: 0.55, fontSize: 21, bold: true, color: C.text2, fontFace: "Peyda", valign: "middle" });
    T(s, d, { x, y: y + 0.6, w: w - 0.85, h: step - 0.65, fontSize: 15, color: C.text1 });
  });
}

(async () => {
  let s;
  // ===== 1. Cover =====
  pres.addSection({ title: "شروع" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "شروع" });
  img(s, "cover", 0, 0, 6.4, H, { alt: "ردیفی از مکعب‌ها و کره‌های سه‌بعدی که به یک نقطه‌ی گریز در افق می‌رسند" });
  T(s, "ارائه‌ی کلاسی · هنر و طراحی", { x: 7.0, y: 1.45, w: W - 7.6, h: 0.4, fontSize: 15, bold: true, color: C.accent1 });
  s.addText("پرسپکتیو", { placeholder: "title", ...RTL, align: "right", fontFace: "Morabba Black", fontSize: 80 });
  s.addText("چطور جهان سه‌بعدی روی یک سطح صاف جان می‌گیرد", { placeholder: "body", ...RTL, align: "right" });
  T(s, [
    { text: "ارائه‌دهنده: نام و نام خانوادگی", options: { breakLine: true, bold: true, color: C.background1 } },
    { text: "کلاس / رشته · آذر ۱۴۰۵", options: { color: C.accent3 } },
  ], { x: 7.0, y: 5.6, w: W - 7.6, h: 0.9, fontSize: 15 });
  s.addNotes("سلام. موضوع ارائه‌ی من پرسپکتیو است: مجموعه‌ای از قواعد که با آن جهان سه‌بعدی را روی سطح دوبعدی نشان می‌دهیم. همه‌ی تصاویر این ارائه با یک موتور سه‌بعدی ساخته شده‌اند تا قواعد را در عمل ببینیم.");

  // ===== 2. Agenda =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "شروع" });
  kicker(s, "نقشه‌ی راه");
  title(s, "در این ارائه");
  {
    const items = [
      ["مفهوم پرسپکتیو", "چیست و چرا مهم است"],
      ["تاریخچه", "از دیوارنگاره‌های رومی تا رنسانس"],
      ["پرسپکتیو خطی", "خط افق، نقطه‌ی گریز و سه نوع اصلی"],
      ["عمق بدون خط", "پرسپکتیو جوی و نظام‌های دیگر"],
      ["کاربرد امروز", "عکاسی، سینما و دنیای سه‌بعدی"],
    ];
    const x = 5.6, w = W - M - x, h = 0.86, g = 0.17, y0 = 1.8;
    items.forEach(([t, d], i) => {
      const y = y0 + i * (h + g);
      card(s, x, y, w, h, { name: "agenda " + (i + 1) });
      badge(s, x + w - 0.55, y + h / 2, 0.56, i + 1, i === 0 ? C.accent1 : C.text2);
      T(s, t, { x: x + 3.0, y, w: w - 3.95, h, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
      T(s, d, { x: x + 0.3, y, w: 2.9, h, fontSize: 13, color: C.accent6, valign: "middle" });
    });
    img(s, "iso", M, 1.7, 4.6, 4.6, { alt: "پلکانی از مکعب‌ها در نمای ایزومتریک" });
  }
  s.addNotes("ارائه پنج بخش دارد: مفهوم، تاریخچه، پرسپکتیو خطی، عمق بدون خط، و کاربردهای امروز.");

  // ===== 3. What is it =====
  pres.addSection({ title: "مفهوم" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "مفهوم" });
  kicker(s, "۰۱ · مفهوم پرسپکتیو");
  title(s, "پرسپکتیو چیست؟");
  img(s, "spheres", M, 1.75, 6.0, 5.0, { alt: "ردیف کره‌هایی که با دور شدن کوچک‌تر و کم‌رنگ‌تر می‌شوند" });
  T(s, "پرسپکتیو یعنی شبیه‌سازیِ آنچه چشم از فاصله می‌بیند، روی کاغذ یا صفحه‌ی نمایش.", { x: 7.1, y: 1.85, w: W - M - 7.1, h: 1.3, fontSize: 20 });
  T(s, "لئوناردو داوینچی سه اثرِ فاصله را از هم جدا کرد. هرچه چیزی دورتر باشد:", { x: 7.1, y: 3.25, w: W - M - 7.1, h: 0.9, fontSize: 16, color: C.accent6 });
  {
    const chips = [["کوچک‌تر", C.text2], ["محوتر", C.accent2], ["آبی‌تر", C.accent3]];
    const cw = 1.72, g = 0.2;
    chips.forEach(([t, col], i) => {
      const x = W - M - cw - i * (cw + g), y = 4.35;
      card(s, x, y, cw, 1.45, { name: "chip " + t });
      dot(s, x + cw / 2, y + 0.45, 0.42 - i * 0.06, col);
      T(s, t, { x, y: y + 0.8, w: cw, h: 0.5, fontSize: 19, bold: true, color: C.text2, align: "center" });
    });
    T(s, "این سه اثر، پایه‌ی پرسپکتیو خطی و پرسپکتیو جوی‌اند.", { x: 7.1, y: 6.1, w: W - M - 7.1, h: 0.5, fontSize: 14, color: C.accent6 });
  }
  s.addNotes("در تصویر، همه‌ی کره‌ها هم‌اندازه‌اند؛ فقط فاصله‌شان فرق دارد. ببینید چطور با دور شدن کوچک‌تر و کم‌رنگ‌تر می‌شوند. لئوناردو این سه اثر را کوچک‌شدن، محوشدن و آبی‌شدن نامید.");

  // ===== 4. Why it matters =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "مفهوم" });
  kicker(s, "۰۱ · مفهوم پرسپکتیو");
  title(s, "پرسپکتیو همه‌جا هست");
  {
    const items = [
      [fa.FaPaintBrush, "نقاشی و تصویرسازی", "عمق، فضا و باورپذیری صحنه"],
      [fa.FaBuilding, "معماری و داخلی", "نمایش طرح، پیش از ساخته شدن"],
      [fa.FaFilm, "عکاسی و سینما", "زاویه‌ی دوربین، احساس صحنه را می‌سازد"],
      [fa.FaGamepad, "بازی و سه‌بعدی", "هر دوربین مجازی یک ماشین پرسپکتیو است"],
    ];
    const cw = 2.8, g = 0.3, y = 1.95, h = 4.3;
    for (let i = 0; i < 4; i++) {
      const [Ic, t, d] = items[i];
      const x = W - M - cw - i * (cw + g);
      card(s, x, y, cw, h, { name: "use " + t });
      dot(s, x + cw / 2, y + 1.05, 1.1, i === 0 ? C.accent1 : C.accent2);
      s.addImage({ data: await icon(Ic, HEX.lt1), x: x + cw / 2 - 0.27, y: y + 0.78, w: 0.54, h: 0.54 });
      T(s, t, { x: x + 0.25, y: y + 1.95, w: cw - 0.5, h: 0.9, fontSize: 20, bold: true, color: C.text2, align: "center", valign: "middle" });
      T(s, d, { x: x + 0.25, y: y + 2.9, w: cw - 0.5, h: 1.2, fontSize: 15, color: C.text1, align: "center" });
    }
  }
  s.addNotes("پرسپکتیو فقط مخصوص نقاشی نیست. معمار با آن طرحش را نشان می‌دهد، فیلم‌ساز با آن احساس می‌سازد و هر بازی سه‌بعدی با همین قواعد تصویر می‌سازد.");

  // ===== 5. Timeline =====
  pres.addSection({ title: "تاریخچه" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "تاریخچه" });
  kicker(s, "۰۲ · تاریخچه");
  title(s, "دوهزار سال جست‌وجوی عمق");
  {
    const ev = [
      ["حدود ۳۰ پ.م", "دیوارنگاره‌های پمپئی؛ نمونه‌های نخستین پرسپکتیو جوی"],
      ["قرن ۸ میلادی", "منظره‌نگاران چینی، استادان مه و دوری"],
      ["حدود ۱۴۱۵", "برونلسکی نقطه‌ی گریز را با آزمایش آینه نشان داد"],
      ["۱۴۳۵", "آلبرتی قواعد را در کتاب «درباره‌ی نقاشی» نوشت"],
      ["دهه‌ی ۱۴۷۰", "پیرو دلا فرانچسکا ریاضیِ آن را دقیق کرد"],
      ["۱۵۰۵", "ویاتور پرسپکتیو دو و سه‌نقطه‌ای را شرح داد"],
    ];
    const y = 3.55, xR = 11.6, xL = 1.7, step = (xR - xL) / 5, bw = 1.85;
    line(s, xL - 0.9, y, xR + 0.9, y, { color: C.accent4, width: 3 });
    ev.forEach(([yr, d], i) => {
      const cx = xR - i * step, key = i === 2;
      card(s, cx - bw / 2, y + 0.45, bw, 2.05, { name: "event " + (i + 1), fill: key ? C.text2 : C.background1 });
      dot(s, cx, y, key ? 0.44 : 0.28, key ? C.accent1 : C.accent2);
      T(s, yr, { x: cx - bw / 2 - 0.1, y: y - 1.0, w: bw + 0.2, h: 0.55, fontSize: key ? 22 : 18, bold: true, color: key ? C.accent1 : C.text2, align: "center", valign: "bottom" });
      T(s, d, { x: cx - bw / 2 + 0.15, y: y + 0.6, w: bw - 0.3, h: 1.8, fontSize: 14, color: key ? C.background1 : C.text1, align: "center" });
    });
  }
  s.addNotes("پرسپکتیو جوی از دوران باستان شناخته شده بود، اما پرسپکتیو خطیِ هندسی محصول رنسانس است. تاریخ دقیق کشف برونلسکی محل بحث است، بین ۱۴۱۴ تا ۱۴۲۰، و او خودش روشش را مکتوب نکرد.");

  // ===== 6. Brunelleschi =====
  s = pres.addSlide({ masterName: "HALF_IMAGE", sectionTitle: "تاریخچه" });
  img(s, "baptistery", 0, 0, 6.4, H, { cover: true, alt: "مدل سه‌بعدی ساده‌شده‌ی یک تعمیدگاه هشت‌ضلعی در میدانی شطرنجی" });
  kicker(s, "۰۲ · تاریخچه", 7.0, W - 7.0 - M);
  title(s, "برونلسکی و آزمایش آینه");
  rows(s, [
    ["نقاشی دقیق", "تعمیدگاه فلورانس را روی یک تخته‌ی کوچک نقاشی کرد."],
    ["سوراخ در نقطه‌ی گریز", "در نقطه‌ی گریز تخته سوراخی کوچک ایجاد کرد."],
    ["مقایسه با واقعیت", "بیننده از پشت تخته در آینه نگاه می‌کرد؛ نقاشی بر بنای واقعی منطبق می‌شد."],
  ], 7.0, 1.9, W - 7.0 - M, 1.55);
  T(s, "حدود ۱۴۱۵ میلادی، فلورانس", { x: 7.0, y: 6.6, w: W - 7.6 - 0.8, h: 0.35, fontSize: 13, color: C.accent6 });
  s.addNotes("فیلیپو برونلسکی، معمار فلورانسی، برای اثبات روشش تعمیدگاه فلورانس را نقاشی کرد، در نقطه‌ی گریز سوراخی زد و از بیننده خواست از پشت تخته و از طریق آینه به نقاشی نگاه کند. وقتی آینه را برمی‌داشت، بنای واقعی دقیقاً همان‌جا دیده می‌شد.");

  // ===== 7. Alberti =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "تاریخچه" });
  kicker(s, "۰۲ · تاریخچه");
  title(s, "آلبرتی: نقاشی، پنجره‌ای گشوده است");
  img(s, "window", M, 1.75, 6.0, 5.0, { alt: "قاب پنجره‌ای در جلو و صحنه‌ای از مکعب‌ها پشت آن" });
  card(s, 7.1, 1.85, W - M - 7.1, 2.35, { fill: C.text2, name: "quote" });
  T(s, "«سطح نقاشی را پنجره‌ای گشوده بدان که از آن به آنچه می‌خواهی بکشی نگاه می‌کنی.»", { x: 7.45, y: 2.05, w: W - M - 7.8, h: 1.55, fontSize: 20, bold: true, color: C.background1, valign: "middle" });
  T(s, "برداشت آزاد از «درباره‌ی نقاشی»، ۱۴۳۵", { x: 7.45, y: 3.65, w: W - M - 7.8, h: 0.4, fontSize: 12, color: C.accent3 });
  T(s, [
    { text: "نخستین متن مکتوب درباره‌ی قواعد پرسپکتیو", options: { breakLine: true } },
    { text: "نقطه‌ی گریز را «نقطه‌ی مرکزی» نامید", options: { breakLine: true } },
    { text: "تصویر = برشی از هرمِ دیدِ چشم", options: {} },
  ], { x: 7.1, y: 4.55, w: W - M - 7.1, h: 1.8, fontSize: 16, paraSpaceAfter: 8 });
  s.addNotes("لئون باتیستا آلبرتی در ۱۴۳۵ نخستین بار قواعد را نوشت. ایده‌ی اصلی او این بود که تابلو مثل پنجره‌ای است که از آن به صحنه نگاه می‌کنیم؛ هر نقطه‌ی صحنه جایی روی شیشه‌ی این پنجره ثبت می‌شود.");

  // ===== 8. Elements =====
  pres.addSection({ title: "پرسپکتیو خطی" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "پرسپکتیو خطی" });
  kicker(s, "۰۳ · پرسپکتیو خطی");
  title(s, "سه عنصری که هر پرسپکتیو خطی دارد");
  {
    const ix = M, iy = 1.75, iw = 6.0, ih = 5.0, cx = ix + iw / 2, cy = iy + ih / 2;
    img(s, "elements", ix, iy, iw, ih, { alt: "مکعب و کره روی زمین شطرنجی؛ خط افق در وسط تصویر" });
    line(s, ix, cy, ix + iw, cy, { color: C.accent1, width: 2 });
    line(s, cx, cy, ix, iy + ih, { color: C.accent1, width: 1.25, dash: "dash" });
    line(s, cx, cy, ix + iw, iy + ih, { color: C.accent1, width: 1.25, dash: "dash" });
    line(s, cx, cy, ix + iw * 0.3, iy + ih, { color: C.accent1, width: 1.25, dash: "dash" });
    line(s, cx, cy, ix + iw * 0.7, iy + ih, { color: C.accent1, width: 1.25, dash: "dash" });
    dot(s, cx, cy, 0.26, C.accent1, "vanishing point");
    badge(s, ix + iw - 0.4, cy - 0.4, 0.42, 1, C.accent1);
    badge(s, cx, cy - 0.5, 0.42, 2, C.accent1);
    badge(s, ix + iw * 0.82, iy + ih - 0.45, 0.42, 3, C.accent1);
    rows(s, [
      ["خط افق", "هم‌ارتفاع با چشم بیننده؛ همیشه یک خط برای کل صحنه."],
      ["نقطه‌ی گریز", "جایی روی افق که خطوط موازی در دوردست به هم می‌رسند."],
      ["خطوط همگرا", "لبه‌هایی که در واقعیت موازی‌اند و در تصویر به نقطه‌ی گریز می‌روند."],
    ], 7.1, 1.85, W - M - 7.1, 1.6, { badge: C.accent1 });
  }
  s.addNotes("این تصویر با دوربینی کاملاً افقی ساخته شده، پس خط افق دقیقاً از وسط تصویر می‌گذرد. خطوط زمین شطرنجی همه به یک نقطه در وسط افق می‌رسند: نقطه‌ی گریز.");

  // ===== 9-11. Three types (half image) =====
  const types = [
    ["corridor", "پرسپکتیو یک‌نقطه‌ای", "راهرویی از ستون‌ها که به یک نقطه‌ی گریز در مرکز می‌رسد", [
      ["روبه‌روی صحنه", "سطح جلویی جسم با صفحه‌ی تصویر موازی است."],
      ["یک نقطه‌ی گریز", "همه‌ی خطوطِ عمق به یک نقطه در مرکز می‌روند."],
      ["کجا به کار می‌رود؟", "راهرو، جاده، ریل، اتاق؛ و صحنه‌های متقارن و آرام."],
    ], "در پرسپکتیو یک‌نقطه‌ای روبه‌روی صحنه ایستاده‌ایم. خطوط افقی و عمودیِ روبه‌رو صاف می‌مانند و فقط خطوط عمق به یک نقطه می‌رسند. این نما حس نظم، تقارن و کشش به عمق می‌دهد."],
    ["twopoint", "پرسپکتیو دونقطه‌ای", "ساختمانی که از گوشه دیده می‌شود و دو وجهش به دو نقطه‌ی گریز می‌روند", [
      ["از گوشه نگاه می‌کنیم", "هیچ وجهی روبه‌روی ما نیست؛ دو وجه به دو سو می‌روند."],
      ["دو نقطه روی یک افق", "هر دسته خطوط موازی، نقطه‌ی گریز خودش را دارد."],
      ["خطوط عمودی صاف", "تا وقتی دوربین افقی است، لبه‌های عمودی عمودی می‌مانند."],
    ], "رایج‌ترین نوع برای ساختمان و اشیا. نکته‌ی حرفه‌ای: دو نقطه را دور از هم و اغلب بیرون از کادر بگذارید تا جسم کش نیاید."],
    ["threepoint", "پرسپکتیو سه‌نقطه‌ای", "برج‌هایی که از پایین دیده می‌شوند و لبه‌هایشان به سمت آسمان همگرا می‌شود", [
      ["سر را بالا یا پایین می‌بریم", "دوربین دیگر افقی نیست؛ نمای «چشم مورچه» یا «چشم پرنده»."],
      ["نقطه‌ی سوم", "خطوط عمودی هم به یک نقطه در آسمان یا زیر زمین می‌رسند."],
      ["حس دراماتیک", "بزرگی، ارتفاع و هیجان؛ محبوب در کمیک و سینما."],
    ], "وقتی به یک برج بلند از پایین نگاه می‌کنیم، لبه‌های عمودی هم همگرا می‌شوند. این نقطه‌ی سوم، تصویر را پرهیجان و دراماتیک می‌کند."],
  ];
  types.forEach(([r, t, alt, items, note]) => {
    s = pres.addSlide({ masterName: "HALF_IMAGE", sectionTitle: "پرسپکتیو خطی" });
    img(s, r, 0, 0, 6.4, H, { cover: true, alt });
    kicker(s, "۰۳ · پرسپکتیو خطی", 7.0, W - 7.0 - M);
    title(s, t);
    rows(s, items, 7.0, 1.95, W - 7.0 - M, 1.6);
    s.addNotes(note);
  });

  // ===== 12. Horizon height =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "پرسپکتیو خطی" });
  kicker(s, "۰۳ · پرسپکتیو خطی");
  title(s, "خط افق همیشه هم‌قدِ چشم شماست");
  {
    const set = [["h-high", "از بالا", "افق بالای اشیاست؛ سطح رویی‌شان را می‌بینیم."], ["h-eye", "هم‌سطح چشم", "افق از میان اشیا می‌گذرد؛ نگاه طبیعی و بی‌طرف."], ["h-low", "از پایین", "افق پایین است؛ اشیا بزرگ و باشکوه دیده می‌شوند."]];
    const iw = 3.85, ih = iw * 760 / 800, g = 0.29, y = 1.75;
    set.forEach(([r, t, d], i) => {
      const x = W - M - iw - i * (iw + g);
      img(s, r, x, y, iw, ih, { alt: "یک صحنه از ارتفاع " + t });
      line(s, x, y + ih / 2, x + iw, y + ih / 2, { color: C.accent1, width: 2 });
      T(s, "خط افق", { x: x + 0.1, y: y + ih / 2 - 0.34, w: 1.0, h: 0.3, fontSize: 11, bold: true, color: C.accent1, align: "left" });
      T(s, t, { x, y: y + ih + 0.2, w: iw, h: 0.5, fontSize: 21, bold: true, color: C.text2 });
      T(s, d, { x, y: y + ih + 0.72, w: iw, h: 0.8, fontSize: 15 });
    });
  }
  s.addNotes("هر سه تصویر از یک صحنه‌اند؛ فقط ارتفاع دوربین عوض شده. خط صورتی خط افق است و همیشه در ارتفاع چشم ماست. این یعنی با جابه‌جا کردن خط افق، جای بیننده را انتخاب می‌کنیم.");

  // ===== 13. Atmospheric =====
  pres.addSection({ title: "عمق بدون خط" });
  s = pres.addSlide({ masterName: "HALF_IMAGE", sectionTitle: "عمق بدون خط" });
  img(s, "mountains", 0, 0, 6.4, H, { cover: true, alt: "رشته‌کوه‌هایی که هرچه دورتر، کم‌رنگ‌تر و هم‌رنگ آسمان می‌شوند" });
  kicker(s, "۰۴ · عمق بدون خط", 7.0, W - 7.0 - M);
  title(s, "پرسپکتیو جوی");
  {
    const items = [
      [fa.FaAdjust, "کنتراست کمتر", "دورها به رنگ هوا نزدیک می‌شوند؛ تیره‌ها روشن‌تر."],
      [fa.FaSnowflake, "رنگ سردتر", "گرم جلو می‌آید، سرد عقب می‌رود."],
      [fa.FaWater, "جزئیات کمتر", "بافت و لبه‌ی تیز فقط برای جلوی صحنه است."],
    ];
    const x = 7.0, w = W - M - x;
    for (let i = 0; i < 3; i++) {
      const [Ic, h, d] = items[i], y = 1.95 + i * 1.6;
      dot(s, x + w - 0.3, y + 0.3, 0.6, C.accent2);
      s.addImage({ data: await icon(Ic, HEX.lt1), x: x + w - 0.48, y: y + 0.12, w: 0.36, h: 0.36 });
      T(s, h, { x, y, w: w - 0.85, h: 0.55, fontSize: 21, bold: true, color: C.text2, valign: "middle" });
      T(s, d, { x, y: y + 0.6, w: w - 0.85, h: 0.9, fontSize: 15 });
    }
    T(s, "همه‌ی کوه‌ها هم‌رنگ‌اند؛ فقط «مه» فرقشان را می‌سازد.", { x, y: 6.45, w: w - 0.8, h: 0.4, fontSize: 13, color: C.accent6 });
  }
  s.addNotes("پرسپکتیو جوی با رنگ و وضوح عمق می‌سازد. نکته‌ی جالب: در این تصویر همه‌ی رشته‌کوه‌ها دقیقاً یک رنگ دارند؛ فقط مهِ موتور سه‌بعدی آن‌ها را با فاصله کم‌رنگ کرده، درست مثل هوای واقعی. لئوناردو نخستین کسی بود که برای این پدیده قاعده نوشت.");

  // ===== 14. Other systems =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "عمق بدون خط" });
  kicker(s, "۰۴ · عمق بدون خط");
  title(s, "راه‌های دیگرِ نمایش فضا");
  {
    card(s, M, 1.75, 4.7, 4.95, { name: "iso card" });
    img(s, "iso", M + 0.45, 1.85, 3.8, 3.8, { alt: "پلکان مکعب‌ها در نمای ایزومتریک" });
    T(s, "ایزومتریک", { x: M + 0.3, y: 5.65, w: 4.1, h: 0.45, fontSize: 20, bold: true, color: C.text2 });
    T(s, "بدون نقطه‌ی گریز؛ خطوط موازی موازی می‌مانند.", { x: M + 0.3, y: 6.1, w: 4.1, h: 0.5, fontSize: 14 });
    const items = [
      ["نگارگری ایرانی", "فضا لایه‌لایه از پایین به بالا چیده می‌شود: دورتر یعنی بالاتر، نه کوچک‌تر. چند زاویه‌ی دید در یک تصویر تا همه‌چیز خوانا بماند."],
      ["پرسپکتیو معکوس", "خطوط به سمت بیننده همگرا می‌شوند؛ در شمایل‌نگاری بیزانسی و روسی."],
      ["پرسپکتیو اجباری", "بازی با فاصله‌ی دوربین تا چیزی بزرگ‌تر یا کوچک‌تر از واقع دیده شود؛ ترفند عکاسی و سینما."],
    ];
    const x = 5.65, w = W - M - x, h = 1.5, g = 0.225;
    items.forEach(([t, d], i) => {
      const y = 1.75 + i * (h + g);
      card(s, x, y, w, h, { name: "card " + t });
      T(s, t, { x: x + 0.3, y: y + 0.18, w: w - 0.6, h: 0.45, fontSize: 19, bold: true, color: i === 0 ? C.accent1 : C.text2 });
      T(s, d, { x: x + 0.3, y: y + 0.65, w: w - 0.6, h: 0.8, fontSize: 14 });
    });
  }
  s.addNotes("پرسپکتیو خطی تنها راه نیست. ایزومتریک خطوط را موازی نگه می‌دارد و در بازی و اینفوگرافیک محبوب است. نگارگری ایرانی آگاهانه از یک نقطه‌ی دید پیروی نمی‌کند تا همه‌ی اجزای داستان دیده شوند. پرسپکتیو معکوس و اجباری هم دو انتخاب دیگرند.");

  // ===== 15. Lens =====
  pres.addSection({ title: "کاربرد" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "کاربرد" });
  kicker(s, "۰۵ · کاربرد امروز");
  title(s, "یک سوژه، دو لنز، دو حس متفاوت");
  {
    const iw = 5.3, ih = iw * 760 / 1000, y = 1.75, x0 = (W - 2 * iw - 0.4) / 2;
    [["lens-wide", "لنز واید، از نزدیک", "پس‌زمینه دور و کوچک می‌شود؛ فضا باز و عمیق است."], ["lens-tele", "لنز تله، از دور", "پس‌زمینه فشرده و بزرگ می‌شود؛ همه‌چیز نزدیک به هم."]].forEach(([r, t, d], i) => {
      const x = i === 0 ? W - x0 - iw : x0;
      img(s, r, x, y, iw, ih, { alt: t });
      T(s, t, { x, y: y + ih + 0.2, w: iw, h: 0.5, fontSize: 21, bold: true, color: C.text2 });
      T(s, d, { x, y: y + ih + 0.68, w: iw, h: 0.45, fontSize: 15 });
    });
  }
  s.addNotes("این دو تصویر یک صحنه‌اند. در اولی دوربین نزدیک است و لنز زاویه‌ی باز دارد؛ ساختمان‌ها کوچک و دور به نظر می‌رسند. در دومی دوربین خیلی عقب رفته و زاویه‌ی دید بسته است؛ ساختمان‌ها درست پشت سوژه دیده می‌شوند. فیلم‌سازها با همین ترفند حس فضا را کنترل می‌کنند.");

  // ===== 16. 3D world =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "کاربرد" });
  kicker(s, "۰۵ · کاربرد امروز");
  title(s, "دوربین مجازی: پرسپکتیو با ریاضی");
  img(s, "frustum", M, 1.75, 6.0, 5.0, { alt: "یک دوربین مجازی و هرم دید آن در صحنه‌ای سه‌بعدی" });
  rows(s, [
    ["هرم دید", "هر دوربین مجازی فقط آنچه درون این هرم است را می‌بیند؛ همان «پنجره»‌ی آلبرتی."],
    ["میدان دید (FOV)", "زاویه‌ی هرم؛ باز مثل لنز واید، بسته مثل تله."],
    ["تصاویر همین ارائه", "همه با موتور سه‌بعدی و همین قواعد ساخته شده‌اند."],
  ], 7.1, 1.85, W - M - 7.1, 1.6);
  s.addNotes("در بازی‌ها، انیمیشن و نرم‌افزارهای معماری، کامپیوتر همان کار برونلسکی و آلبرتی را با ریاضی انجام می‌دهد. دوربین مجازی یک هرم دید دارد و هر نقطه‌ی صحنه روی صفحه‌ی جلوی این هرم تصویر می‌شود. همه‌ی تصاویر این ارائه هم همین‌طور ساخته شده‌اند.");

  // ===== 17. Mistakes =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "کاربرد" });
  kicker(s, "۰۵ · کاربرد امروز");
  title(s, "چهار اشتباه رایج و راه درستش");
  {
    const rowsD = [
      ["نقطه‌های گریز خیلی نزدیک به هم", "آن‌ها را دور بگذارید، حتی بیرون از کادر"],
      ["هر جسم با خط افق خودش", "یک خط افق برای کل صحنه"],
      ["آدم‌ها در فاصله‌های مختلف، هم‌اندازه", "بیننده ایستاده؟ سر همه روی خط افق"],
      ["دایره‌ها بدون تغییر شکل", "در پرسپکتیو، دایره بیضی می‌شود"],
    ];
    const rw = W - 2 * M, rh = 1.0, g = 0.25, y0 = 2.0;
    T(s, "اشتباه", { x: W - M - 5.6, y: 1.6, w: 5.3, h: 0.32, fontSize: 13, bold: true, color: C.accent6 });
    T(s, "راه درست", { x: M + 0.3, y: 1.6, w: 4.9, h: 0.32, fontSize: 13, bold: true, color: C.accent1 });
    const arrow = await icon(fa.FaArrowLeft, HEX.accent1), xIc = await icon(fa.FaTimes, HEX.accent6), ok = await icon(fa.FaCheck, HEX.accent1);
    rowsD.forEach(([bad, good], i) => {
      const y = y0 + i * (rh + g);
      card(s, M, y, rw, rh, { name: "row " + (i + 1) });
      s.addImage({ data: xIc, x: W - M - 0.55, y: y + rh / 2 - 0.14, w: 0.28, h: 0.28 });
      T(s, bad, { x: W - M - 5.85, y, w: 5.2, h: rh, fontSize: 17, color: C.accent6, valign: "middle" });
      s.addImage({ data: arrow, x: W / 2 - 0.17, y: y + rh / 2 - 0.17, w: 0.34, h: 0.34 });
      s.addImage({ data: ok, x: W / 2 - 0.75, y: y + rh / 2 - 0.14, w: 0.28, h: 0.28 });
      T(s, good, { x: M + 0.3, y, w: 4.9, h: rh, fontSize: 17, bold: true, color: C.text2, valign: "middle" });
    });
  }
  s.addNotes("چهار اشتباه رایج: نقطه‌های گریز نزدیک که اعوجاج می‌سازند؛ چند خط افق در یک صحنه؛ هم‌اندازه کشیدن آدم‌های دور و نزدیک؛ و فراموش کردن اینکه دایره در پرسپکتیو بیضی می‌شود.");

  // ===== 18. Thanks =====
  pres.addSection({ title: "پایان" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "پایان" });
  img(s, "thanks", 0, 0, 6.4, H, { alt: "صحنه‌ی سه‌بعدی مکعب‌ها و کره‌ها از زاویه‌ای بالاتر" });
  s.addText("سپاس از توجه شما", { placeholder: "title", ...RTL, align: "right", fontSize: 40, bold: true });
  s.addText("آماده‌ی پرسش‌های شما هستم", { placeholder: "body", ...RTL, align: "right" });
  T(s, "جمع‌بندی", { x: 7.0, y: 4.75, w: W - 7.6, h: 0.35, fontSize: 14, bold: true, color: C.accent1 });
  T(s, [
    { text: "پرسپکتیو یعنی انتخاب جای بیننده.", options: { breakLine: true } },
    { text: "خط افق، نقطه‌ی گریز و رنگِ هوا، سه ابزار اصلی‌اند.", options: { breakLine: true } },
    { text: "از برونلسکی تا موتورهای سه‌بعدی، قاعده همان است.", options: {} },
  ], { x: 7.0, y: 5.15, w: W - 7.6, h: 1.4, fontSize: 15, color: C.accent4, paraSpaceAfter: 4 });
  T(s, "منابع: Britannica (Linear & Aerial perspective) · National Gallery, London · MacTutor, St Andrews · Lumen Learning", { x: 7.0, y: 6.8, w: W - 7.6, h: 0.4, fontSize: 10, color: C.accent3, rtlMode: false, lang: "en-US", align: "right" });
  s.addNotes("جمع‌بندی و تشکر. منابع: Britannica — Linear perspective و Aerial perspective؛ واژه‌نامه‌ی National Gallery لندن؛ MacTutor دانشگاه سنت اندروز (Mathematics and art: perspective)؛ Lumen Learning (Early applications of linear perspective).");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
