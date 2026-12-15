const { chromium } = require('playwright');
(async () => {
  const [html, outdir, n] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
  for (let i = 1; i <= +n; i++) { const el = await p.$('#s' + i); await el.screenshot({ path: `${outdir}/slide_${i}.png` }); }
  await b.close();
})();
