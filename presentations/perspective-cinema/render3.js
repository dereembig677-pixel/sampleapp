// Render the cinematic scenes (scenes3.js) to renders3/*.png (+ rects.json for portals)
const { chromium } = require("playwright");
const esbuild = require("esbuild");
const fs = require("fs");
const path = require("path");
const OUT = path.join(__dirname, "renders3");
fs.mkdirSync(OUT, { recursive: true });
const JOBS = [
  ["w-street", "street", 2400, 1350, 0, 0.2],
  ["w-spheres", "spheres", 2400, 1350, 0, 0.2],
  ["w-baptistery", "baptistery", 2400, 1350, 0, 0.2],
  ["w-room", "room", 2400, 1350, 0, 0],
  ["w-elements", "elements", 2400, 1350, 0, 0.2],
  ["w-colonnade", "colonnade", 2400, 1350, 0, 0.2],
  ["w-corner", "corner", 2400, 1350, 0, 0.18],
  ["w-towers", "towers", 2400, 1350, 0, 0.2],
  ["w-mountains", "mountains", 2400, 1350, 0, 0],
  ["w-island", "island", 2400, 1350, 0, 0.2],
  ["w-frustum", "frustum", 2400, 1350, 0, 0.12],
  ["s-h-high", "heights", 1200, 675, 4.2, 0],
  ["s-h-eye", "heights", 1200, 675, 1.1, 0],
  ["s-h-low", "heights", 1200, 675, 0.18, 0],
  ["s-lens-wide", "lens", 1200, 675, true, 0],
  ["s-lens-tele", "lens", 1200, 675, false, 0],
];
(async () => {
  const only = process.argv.slice(2);
  const js = esbuild.buildSync({ entryPoints: [path.join(__dirname, "scenes3.js")], bundle: true, format: "iife", write: false, minify: true }).outputFiles[0].text;
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const page = await browser.newPage();
  page.on("pageerror", e => console.log("pageerror:", e.message));
  page.on("console", m => m.type() === "error" && console.log("console:", m.text()));
  await page.setContent("<html><body></body></html>");
  await page.addScriptTag({ content: js });
  await page.waitForFunction("window.ready === true");
  const rf = path.join(OUT, "rects.json");
  const rects = fs.existsSync(rf) ? JSON.parse(fs.readFileSync(rf)) : {};
  for (const [out, name, w, h, arg, shift] of JOBS) {
    if (only.length && !only.includes(out)) continue;
    const t = Date.now();
    let res = await page.evaluate(([n, w, h, a, sh]) => window.renderScene(n, w, h, a, sh), [name, w, h, arg, shift]);
    if (typeof res !== "string") { rects[out] = res.rect; res = res.url; }
    fs.writeFileSync(path.join(OUT, out + ".png"), Buffer.from(res.split(",")[1], "base64"));
    console.log(out, Date.now() - t, "ms");
  }
  fs.writeFileSync(rf, JSON.stringify(rects, null, 1));
  await browser.close();
})();
