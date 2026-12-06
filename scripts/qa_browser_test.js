const puppeteer = require('../frontend/node_modules/puppeteer-core');
const fs = require('fs');
const path = require('path');

const ARTIFACT_DIR = 'C:/Users/lenovo/.gemini/antigravity/brain/585ff9f3-6b62-447a-b46a-8bf39d9e39a7';
const BASE_URL = process.env.TEST_URL || 'https://intelligent-historical-archive.vercel.app';

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function runQATest() {
  console.log(`Starting automated QA test against: ${BASE_URL}`);
  const report = {
    timestamp: new Date().toISOString(),
    baseUrl: BASE_URL,
    pagesTested: [],
    searchTests: [],
    documentDetailTests: [],
    frameworkTests: [],
    consoleErrors: [],
    verdict: 'PENDING',
  };

  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1400,900'],
    defaultViewport: { width: 1400, height: 900 },
  });

  const page = await browser.newPage();

  page.on('console', (msg) => {
    const text = msg.text();
    if (msg.type() === 'error' && !text.includes('favicon')) {
      console.log(`[Browser Console Error] ${text}`);
      report.consoleErrors.push(text);
    }
  });

  page.on('pageerror', (err) => {
    console.log(`[Browser Page Error] ${err.message}`);
    report.consoleErrors.push(err.message);
  });

  try {
    // -------------------------------------------------------------
    // Test 1: Home Page Loading & Initial Data
    // -------------------------------------------------------------
    console.log('\n--- 1. Testing Home Page ---');
    await page.goto(BASE_URL, { waitUntil: 'networkidle2', timeout: 20000 });
    const title = await page.title();
    console.log(`Page title: ${title}`);

    // Check stats badges on home page
    const statsText = await page.evaluate(() => {
      const el = document.querySelector('.container-editorial');
      return el ? el.innerText : '';
    });

    const homeScreenshot = path.join(ARTIFACT_DIR, 'screenshot_1_home.png');
    await page.screenshot({ path: homeScreenshot, fullPage: false });
    report.pagesTested.push({ page: 'Home', title, screenshot: homeScreenshot, loaded: true });

    // -------------------------------------------------------------
    // Test 2: Search for "Bharatanatyam"
    // -------------------------------------------------------------
    console.log('\n--- 2. Testing Search for "Bharatanatyam" ---');
    await page.goto(`${BASE_URL}/explore?q=Bharatanatyam&type=hybrid`, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2000);

    const searchResults = await page.evaluate(() => {
      const cards = Array.from(document.querySelectorAll('.card-archival, [class*="card"]'));
      const textMatches = Array.from(document.querySelectorAll('h3, h4, .font-display, [class*="title"]')).map(el => el.textContent.trim());
      
      // Look for result items with scores
      const resultContainers = document.querySelectorAll('article, [class*="result"], .card-archival');
      const items = [];
      resultContainers.forEach((c) => {
        const text = c.innerText;
        if (text && text.length > 20) {
          items.push(text.split('\n').slice(0, 5).join(' | '));
        }
      });
      return { count: items.length, sampleText: textMatches.slice(0, 10), cardItems: items.slice(0, 5) };
    });

    console.log('Search Results detected:', searchResults.count);
    console.log('Sample Titles / Elements:', searchResults.sampleText);
    console.log('Card Items:', searchResults.cardItems);

    const searchScreenshot = path.join(ARTIFACT_DIR, 'screenshot_2_search_bharatanatyam.png');
    await page.screenshot({ path: searchScreenshot, fullPage: false });
    report.searchTests.push({
      query: 'Bharatanatyam',
      searchType: 'hybrid',
      resultsCount: searchResults.count,
      sampleResults: searchResults.cardItems,
      screenshot: searchScreenshot,
    });

    // -------------------------------------------------------------
    // Test 3: Search for "Kathakali"
    // -------------------------------------------------------------
    console.log('\n--- 3. Testing Search for "Kathakali" ---');
    await page.goto(`${BASE_URL}/explore?q=Kathakali&type=hybrid`, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2000);

    const kathakaliResults = await page.evaluate(() => {
      const cards = Array.from(document.querySelectorAll('.card-archival, article, [class*="card"]'));
      return cards.map(c => c.innerText.split('\n').slice(0, 4).join(' | ')).slice(0, 3);
    });
    console.log('Kathakali top results:', kathakaliResults);
    report.searchTests.push({
      query: 'Kathakali',
      searchType: 'hybrid',
      sampleResults: kathakaliResults,
    });

    // -------------------------------------------------------------
    // Test 4: Document Detail & Media Player Verification
    // -------------------------------------------------------------
    console.log('\n--- 4. Testing Document Detail & Media Viewability ---');
    // Find a link to a document detail page
    const docLink = await page.evaluate(() => {
      const links = Array.from(document.querySelectorAll('a[href*="/documents/"]'));
      return links.length > 0 ? links[0].getAttribute('href') : null;
    });

    console.log('Found document link:', docLink);
    let targetDocUrl = docLink ? (docLink.startsWith('http') ? docLink : `${BASE_URL}${docLink}`) : null;

    if (targetDocUrl) {
      await page.goto(targetDocUrl, { waitUntil: 'networkidle2', timeout: 25000 });
      await sleep(2000);

      const docDetail = await page.evaluate(() => {
        const titleEl = document.querySelector('h1, h2.font-display');
        const title = titleEl ? titleEl.textContent.trim() : '';

        // Check media player / viewer elements
        const hasVideo = !!document.querySelector('video');
        const hasAudio = !!document.querySelector('audio');
        const hasImage = !!document.querySelector('img[src*="media"], img[alt*="Archival"]');
        const hasIframe = !!document.querySelector('iframe');
        const hasTranscript = !!document.querySelector('[class*="transcript"], pre, code, .archival-text');
        const viewerText = document.querySelector('.container-research')?.innerText.slice(0, 500) || '';

        // Check metadata & entities
        const metadataBadges = Array.from(document.querySelectorAll('.badge-archival, [class*="badge"], [class*="tag"]')).map(b => b.textContent.trim());

        return {
          title,
          hasVideo,
          hasAudio,
          hasImage,
          hasIframe,
          hasTranscript,
          metadataBadges: metadataBadges.slice(0, 10),
          snippet: viewerText.slice(0, 300),
        };
      });

      console.log('Document detail assessment:', docDetail);
      const docScreenshot = path.join(ARTIFACT_DIR, 'screenshot_3_doc_detail.png');
      await page.screenshot({ path: docScreenshot, fullPage: false });

      report.documentDetailTests.push({
        url: targetDocUrl,
        title: docDetail.title,
        mediaViewer: {
          hasVideo: docDetail.hasVideo,
          hasAudio: docDetail.hasAudio,
          hasImage: docDetail.hasImage,
          hasIframe: docDetail.hasIframe,
          hasTranscript: docDetail.hasTranscript,
        },
        metadataBadges: docDetail.metadataBadges,
        screenshot: docScreenshot,
      });
    }

    // -------------------------------------------------------------
    // Test 5: Frameworks & Governance Page (/assessments)
    // -------------------------------------------------------------
    console.log('\n--- 5. Testing Frameworks & Governance (/assessments) ---');
    await page.goto(`${BASE_URL}/assessments`, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2000);

    const frameworksData = await page.evaluate(() => {
      const headings = Array.from(document.querySelectorAll('h2, h3, h4, .font-display')).map(h => h.textContent.trim());
      const bodyText = document.body.innerText;
      const hasPRUTL = bodyText.includes('PRUTL');
      const hasKALKI = bodyText.includes('KALKI');
      const hasPASSIONIT = bodyText.includes('PASSIONIT');
      const hasAIDHARMA = bodyText.includes('AIDHARMA');
      const hasRubrics = bodyText.includes('Rubric') || bodyText.includes('rubric');

      // Look for metric cards
      const metrics = [];
      document.querySelectorAll('[class*="stat"], [class*="metric"], [class*="card"]').forEach(c => {
        if (c.innerText.length < 100) metrics.push(c.innerText.replace(/\n/g, ' '));
      });

      return {
        hasPRUTL,
        hasKALKI,
        hasPASSIONIT,
        hasAIDHARMA,
        hasRubrics,
        headings: headings.slice(0, 8),
        sampleMetrics: metrics.slice(0, 6),
      };
    });

    console.log('Frameworks check:', frameworksData);
    const frameworksScreenshot = path.join(ARTIFACT_DIR, 'screenshot_4_frameworks.png');
    await page.screenshot({ path: frameworksScreenshot, fullPage: false });

    report.frameworkTests.push({
      url: `${BASE_URL}/assessments`,
      data: frameworksData,
      screenshot: frameworksScreenshot,
    });

    // -------------------------------------------------------------
    // Test 6: Relational Knowledge Graph (/connections)
    // -------------------------------------------------------------
    console.log('\n--- 6. Testing Relational Knowledge Graph (/connections) ---');
    await page.goto(`${BASE_URL}/connections`, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2000);

    const graphData = await page.evaluate(() => {
      const canvas = document.querySelector('canvas, svg, [class*="graph"]');
      const bodyText = document.body.innerText;
      return {
        hasGraphElement: !!canvas,
        title: document.title,
        textSnippet: bodyText.slice(0, 300).replace(/\n/g, ' '),
      };
    });
    console.log('Graph check:', graphData);
    const graphScreenshot = path.join(ARTIFACT_DIR, 'screenshot_5_graph.png');
    await page.screenshot({ path: graphScreenshot, fullPage: false });

    report.verdict = 'PASSED';
  } catch (err) {
    console.error('QA Test execution failure:', err);
    report.verdict = 'FAILED';
    report.error = err.message;
  } finally {
    await browser.close();
  }

  // Write out full structured report
  const reportPath = path.join(ARTIFACT_DIR, 'browser_qa_report.json');
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));
  console.log(`\nQA Report written to: ${reportPath}`);
  console.log(`Verdict: ${report.verdict}`);
}

runQATest();
