// Renderiza cada arquivo HTML da lista em um PDF de mesmo nome (Chromium via Playwright).
// Uso: node render.js pagina1.html pagina2.html ...
const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const f of process.argv.slice(2)) {
    await page.goto("file://" + require("path").resolve(f), { waitUntil: "networkidle" });
    await page.pdf({ path: f.replace(/\.html$/, ".pdf"), preferCSSPageSize: true, printBackground: true });
  }
  await browser.close();
})();
