// Renders report.html to a PDF with the pre-installed Chromium:  node make_pdf.js
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(__dirname, 'report.html'), { waitUntil: 'networkidle' });
  await page.pdf({
    path: path.resolve(__dirname, 'CIE337_Phase2_Progress_Report.pdf'),
    format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="width:100%;font-family:Arial,FreeSans,sans-serif;font-size:8px;color:#666;text-align:center;">' +
      'CIE 337 | AM Communication System &nbsp;·&nbsp; <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
  });
  await browser.close();
  console.log('PDF written');
})();
