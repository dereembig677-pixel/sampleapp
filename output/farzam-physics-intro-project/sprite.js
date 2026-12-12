// node sprite.js specs.json  -> renders each spec {id, html, css} to sprites/<id>.png with transparent bg
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const specs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const fontDir = process.env.HOME + '/.fonts/morabba/';
  const ff = ['Black','Heavy','ExtraBold','Bold','SemiBold','Medium','Regular','Light'].map((w,i)=>
    `@font-face{font-family:'M${w}';src:url('file://${fontDir}Morabba-${w}.ttf');}`).join('\n')
    + `@font-face{font-family:'Bebas';src:url('file://${fontDir}BebasNeue.ttf');}` + `@font-face{font-family:'MUltraLight';src:url('file://${fontDir}Morabba-UltraLight.otf');}`;
  for (const s of specs) {
    fs.writeFileSync(__dirname+'/_s.html',`<html><head><style>${ff}
      html,body{margin:0;background:transparent;}
      #c{display:inline-block;padding:${s.pad ?? 40}px;direction:rtl;color:#fff;white-space:nowrap;}
      ${s.css || ''}</style></head><body><div id="c">${s.html}</div></body></html>`); await page.goto('file://'+__dirname+'/_s.html',{waitUntil:'load'});
    await page.evaluate(() => document.fonts.ready);
    const el = await page.$('#c');
    await el.screenshot({ path: `sprites/${s.id}.png`, omitBackground: true });
  }
  await browser.close();
})();
