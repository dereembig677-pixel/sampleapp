const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + path.join(__dirname, 'thumb.html'));
  console.log(JSON.stringify(await p.evaluate(() => window.draw())));
  await p.locator('#c').screenshot({ path: path.join(__dirname, '..', 'thumb_full.png') });
  await b.close();
})();
