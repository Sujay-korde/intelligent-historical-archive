const puppeteer = require('../frontend/node_modules/puppeteer-core');
const path = require('path');

const ARTIFACT_DIR = 'C:/Users/lenovo/.gemini/antigravity/brain/585ff9f3-6b62-447a-b46a-8bf39d9e39a7';
const BASE_URL = process.env.TEST_URL || 'https://intelligent-historical-archive.vercel.app';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function verify() {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1400,900'],
    defaultViewport: { width: 1400, height: 900 },
  });

  const page = await browser.newPage();

  try {
    // 1. Verify Home & Live status pill
    await page.goto(BASE_URL, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(1500);
    const homeHeaders = await page.evaluate(() => document.querySelectorAll('header').length);
    const statusText = await page.evaluate(() => document.querySelector('header')?.innerText || '');
    console.log('Home <header> count:', homeHeaders, '| Contains Live:', statusText.includes('Live'));
    await page.screenshot({ path: path.join(ARTIFACT_DIR, 'verified_home.png'), fullPage: false });

    // 2. Verify Single Navbar on previously duplicated pages
    for (const route of ['/assessments', '/curate', '/deposit', '/institutions']) {
      await page.goto(`${BASE_URL}${route}`, { waitUntil: 'networkidle2', timeout: 25000 });
      await sleep(1000);
      const count = await page.evaluate(() => document.querySelectorAll('header').length);
      console.log(`Route ${route} -> <header> count: ${count}`);
      if (route === '/assessments') {
        await page.screenshot({ path: path.join(ARTIFACT_DIR, 'verified_assessments.png'), fullPage: false });
      }
    }

    // 3. Verify non-null framework scores on document detail page
    const docUrl = `${BASE_URL}/documents/9909f134-57b5-4dda-b45d-8bb86d764d9d`;
    await page.goto(docUrl, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2000);
    const docEval = await page.evaluate(() => {
      const text = document.body.innerText;
      const hasNull = text.includes('Score Suppressed') || /\bNULL\b/.test(text);
      const hasScores = /\b\d{2}\.\d\b/.test(text);
      return { hasNull, hasScores, snippet: text.slice(text.indexOf('Analytical Frameworks'), text.indexOf('Analytical Frameworks') + 400) };
    });
    console.log('Document Frameworks Eval:', docEval);
    await page.screenshot({ path: path.join(ARTIFACT_DIR, 'verified_doc_frameworks.png'), fullPage: true });
  } finally {
    await browser.close();
  }
}

verify();
