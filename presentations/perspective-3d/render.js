// Bundle scenes.js and render each 3D image to PNG with headless Chromium
const { chromium } = require("playwright");
const esbuild = require("esbuild");
const fs = require("fs");
const path = require("path");

const OUTDIR = path.join(__dirname, "renders");
fs.mkdirSync(OUTDIR, { recursive: true });

const JOBS = [
  ["cover", "cover", 1280, 1500, 0],
  ["thanks", "cover", 1280, 1500, 1],
  ["spheres", "spheres", 1200, 1000],
  ["baptistery", "baptistery", 1200, 1000],
  ["window", "window", 1200, 1000],
  ["elements", "elements", 1200, 1000],
  ["corridor", "corridor", 1200, 1000],
  ["twopoint", "twopoint", 1200, 1000],
  ["threepoint", "threepoint", 1200, 1000],
  ["h-high", "heights", 800, 760, 4.2],
  ["h-eye", "heights", 800, 760, 1.1],
  ["h-low", "heights", 800, 760, 0.18],
  ["mountains", "mountains", 1200, 1000],
  ["iso", "iso", 900, 900],
  ["lens-wide", "lens", 1000, 760, true],
  ["lens-tele", "lens", 1000, 760, false],
  ["frustum", "frustum", 1200, 1000],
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
  for (const [out, name, w, h, arg] of JOBS) {
    if (only.length && !only.includes(out)) continue;
    const t = Date.now();
    const url = await page.evaluate(([n, w, h, a]) => window.renderScene(n, w, h, a), [name, w, h, arg]);
    fs.writeFileSync(path.join(OUTDIR, out + ".png"), Buffer.from(url.split(",")[1], "base64"));
    console.log(out, Date.now() - t, "ms");
  }
  await browser.close();
})();
