// node rendre.js DOSSIER : rend en PNG (échelle 2) chaque HTML listé dans DOSSIER/liste.json.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dossier = process.argv[2];
  const liste = JSON.parse(fs.readFileSync(path.join(dossier, 'liste.json'), 'utf8'));
  const nav = await chromium.launch();
  for (const [html, w, h] of liste) {
    const page = await nav.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    await page.goto('file://' + html);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: html.replace(/\.html$/, '.png') });
    await page.close();
  }
  await nav.close();
})();
