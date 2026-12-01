// node src/render_mocks.js  → site/assets/img/ew-caregiver.webp, ew-manager.webp (via png)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  for (const [n, w, h, s] of [['caregiver', 300, 649, 2], ['manager', 1440, 900, 1]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: s });
    await p.goto('file://' + path.join(__dirname, 'mocks', n + '.html'));
    await p.screenshot({ path: path.join(__dirname, 'mocks', n + '.png') });
  }
  await b.close();
})();
