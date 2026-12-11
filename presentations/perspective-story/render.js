// Bundle scenes.js and render each 3D image to PNG with headless Chromium
const { chromium } = require("playwright");
const esbuild = require("esbuild");
const fs = require("fs");
const path = require("path");

const OUTDIR = path.join(__dirname, "renders");
fs.mkdirSync(OUTDIR, { recursive: true });

const JOBS = [
  ["a-hero", "cover", 2400, 1350, 0, 0.17],
  ["a-spheres", "spheres", 2400, 1350, 0, 0.2],
  ["a-baptistery", "baptistery", 2400, 1350, 0, 0.2],
  ["a-window", "window", 2400, 1350, 0, 0.2],
  ["a-elements", "elements", 2400, 1350, 0, 0.2],
  ["a-corridor", "corridor", 2400, 1350, 0, 0.2],
  ["a-twopoint", "twopoint", 2400, 1350, 0, 0.18],
  ["a-threepoint", "threepoint", 2400, 1350, 0, 0.2],
  ["a-mountains", "mountains", 2400, 1350, 0, 0],
  ["a-iso", "iso", 2400, 1350, 0, 0.2],
  ["a-frustum", "frustum", 2400, 1350, 0, 0.12],
  ["a-h-high", "heights", 1200, 675, 4.2, 0],
  ["a-h-eye", "heights", 1200, 675, 1.1, 0],
  ["a-h-low", "heights", 1200, 675, 0.18, 0],
  ["a-lens-wide", "lens", 1200, 675, true, 0],
  ["a-lens-tele", "lens", 1200, 675, false, 0],
  ["p-frame", "frame", 3026, 1860, 0, 0],
  ["p-stanchion", "stanchion", 1800, 640, 0, 0],
  ["p-lamp", "lamp", 1200, 420, 0, 0],
  ["p-cube", "shape", 700, 700, "cube", 0],
  ["p-cube2", "shape", 700, 700, "cube2", 0],
  ["p-sphere", "shape", 700, 700, "sphere", 0],
  ["p-cone", "shape", 700, 700, "cone", 0],
  ["p-torus", "shape", 700, 700, "torus", 0],
  ["p-pyramid", "shape", 700, 700, "pyramid", 0],
];

(async () => {
  const only = process.argv.slice(2);
  const bundle = esbuild.buildSync({ entryPoints: [path.join(__dirname, "scenes.js")], bundle: true, format: "iife", write: false, minify: true });
  const js = bundle.outputFiles[0].text;
  const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const page = await browser.newPage();
  page.on("console", m => m.type() === "error" && console.log("console:", m.text()));
  page.on("pageerror", e => console.log("pageerror:", e.message));
  await page.setContent("<html><body></body></html>");
  await page.addScriptTag({ content: js });
  await page.waitForFunction("window.ready === true");
  for (const [out, name, w, h, arg, shift] of JOBS) {
    if (only.length && !only.includes(out)) continue;
    const t = Date.now();
    const url = await page.evaluate(([n, w, h, a, sh]) => window.renderScene(n, w, h, a, sh), [name, w, h, arg, shift]);
    fs.writeFileSync(path.join(OUTDIR, out + ".png"), Buffer.from(url.split(",")[1], "base64"));
    console.log(out, Date.now() - t, "ms");
  }
  await browser.close();
})();
