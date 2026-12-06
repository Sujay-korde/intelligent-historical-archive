const puppeteer = require('../frontend/node_modules/puppeteer-core');
const fs = require('fs');
const path = require('path');

const ARTIFACT_DIR = 'C:/Users/lenovo/.gemini/antigravity/brain/585ff9f3-6b62-447a-b46a-8bf39d9e39a7';
const BASE_URL = process.env.TEST_URL || 'https://intelligent-historical-archive.vercel.app';
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function testVideoAndMetrics() {
  console.log(`Starting targeted Video & Metrics QA test against: ${BASE_URL}`);

  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1400,1000'],
    defaultViewport: { width: 1400, height: 1000 },
  });

  const page = await browser.newPage();

  const results = {
    videoTest: {},
    audioTest: {},
    manuscriptTest: {},
    metricsTest: {},
  };

  try {
    // -------------------------------------------------------------
    // Test A: Mohiniyattam Video Document
    // -------------------------------------------------------------
    console.log('\n--- Testing Mohiniyattam Video (ID: 7d590f29-afe1-456c-8ca0-379f132ca09a) ---');
    const videoUrl = `${BASE_URL}/documents/7d590f29-afe1-456c-8ca0-379f132ca09a`;
    await page.goto(videoUrl, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2500);

    const videoInfo = await page.evaluate(() => {
      const title = document.querySelector('h1, h2')?.textContent.trim() || '';
      const videoEl = document.querySelector('video');
      const videoSource = videoEl?.querySelector('source')?.getAttribute('src') || videoEl?.getAttribute('src') || '';
      const hasControls = videoEl?.hasAttribute('controls') || false;
      const metadataBadges = Array.from(document.querySelectorAll('.badge-archival, [class*="tag"], [class*="badge"]')).map(b => b.textContent.trim());
      const pageText = document.body.innerText;

      return {
        title,
        hasVideoElement: !!videoEl,
        videoSource,
        hasControls,
        metadataBadges,
        hasCreators: pageText.includes('Centre for Cultural Resources and Training'),
        hasRecordTypeVideo: pageText.toLowerCase().includes('video'),
        hasKeyPoints: pageText.includes('lasya') || pageText.includes('devadasis') || pageText.includes('Prakriti'),
      };
    });

    console.log('Video Info:', videoInfo);
    const videoScreenshot = path.join(ARTIFACT_DIR, 'screenshot_video_viewer.png');
    await page.screenshot({ path: videoScreenshot, fullPage: false });
    results.videoTest = { ...videoInfo, screenshot: videoScreenshot };

    // -------------------------------------------------------------
    // Test B: Post Prayer Speech Audio (ID: a92a0fa1-a1a3-428d-b1e9-664e538a8459)
    // -------------------------------------------------------------
    console.log('\n--- Testing Audio Document (ID: a92a0fa1-a1a3-428d-b1e9-664e538a8459) ---');
    const audioUrl = `${BASE_URL}/documents/a92a0fa1-a1a3-428d-b1e9-664e538a8459`;
    await page.goto(audioUrl, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2000);

    const audioInfo = await page.evaluate(() => {
      const title = document.querySelector('h1, h2')?.textContent.trim() || '';
      const audioEl = document.querySelector('audio');
      const audioSource = audioEl?.querySelector('source')?.getAttribute('src') || audioEl?.getAttribute('src') || '';
      const hasControls = audioEl?.hasAttribute('controls') || false;
      return {
        title,
        hasAudioElement: !!audioEl,
        audioSource,
        hasControls,
      };
    });
    console.log('Audio Info:', audioInfo);
    const audioScreenshot = path.join(ARTIFACT_DIR, 'screenshot_audio_viewer.png');
    await page.screenshot({ path: audioScreenshot, fullPage: false });
    results.audioTest = { ...audioInfo, screenshot: audioScreenshot };

    // -------------------------------------------------------------
    // Test C: Tanjore Quartet Bharatanatyam Manuscript
    // -------------------------------------------------------------
    console.log('\n--- Testing Manuscript Document (Search top result) ---');
    await page.goto(`${BASE_URL}/explore?q=bharatanatyam&type=hybrid`, { waitUntil: 'networkidle2', timeout: 25000 });
    await sleep(2000);

    const firstDocHref = await page.evaluate(() => {
      const link = document.querySelector('a[href*="/documents/"]');
      return link ? link.getAttribute('href') : null;
    });

    if (firstDocHref) {
      console.log('Navigating to top Bharatanatyam doc:', firstDocHref);
      await page.goto(`${BASE_URL}${firstDocHref}`, { waitUntil: 'networkidle2', timeout: 25000 });
      await sleep(2000);

      const manuscriptInfo = await page.evaluate(() => {
        const title = document.querySelector('h1, h2')?.textContent.trim() || '';
        const hasIframe = !!document.querySelector('iframe');
        const textContent = document.querySelector('.container-research, main')?.innerText || '';
        return {
          title,
          hasIframe,
          hasAbhinayaDarpana: textContent.includes('Abhinaya') || textContent.includes('Tanjore') || textContent.includes('Margam') || textContent.includes('Varnam'),
          previewSnippet: textContent.slice(0, 300),
        };
      });
      console.log('Manuscript Info:', manuscriptInfo);
      const manuscriptScreenshot = path.join(ARTIFACT_DIR, 'screenshot_manuscript_viewer.png');
      await page.screenshot({ path: manuscriptScreenshot, fullPage: false });
      results.manuscriptTest = { ...manuscriptInfo, screenshot: manuscriptScreenshot };
    }

    // -------------------------------------------------------------
    // Test D: Observability & System Metrics
    // -------------------------------------------------------------
    console.log('\n--- Testing System Metrics & Observability Endpoints ---');
    // Fetch stats via API directly
    const statsUrl = 'https://relation-caution-andreas-stays.trycloudflare.com/api/v1/stats';
    const healthUrl = 'https://relation-caution-andreas-stays.trycloudflare.com/api/v1/health';

    await page.goto(healthUrl, { waitUntil: 'networkidle2' });
    const healthJson = await page.evaluate(() => JSON.parse(document.body.innerText));

    await page.goto(statsUrl, { waitUntil: 'networkidle2' });
    const statsJson = await page.evaluate(() => JSON.parse(document.body.innerText));

    console.log('System Health:', healthJson);
    console.log('System Stats:', statsJson);

    results.metricsTest = {
      health: healthJson,
      stats: statsJson,
    };

  } catch (err) {
    console.error('Error during test:', err);
  } finally {
    await browser.close();
  }

  const outputPath = path.join(ARTIFACT_DIR, 'video_metrics_report.json');
  fs.writeFileSync(outputPath, JSON.stringify(results, null, 2));
  console.log(`\nDetailed report written to: ${outputPath}`);
}

testVideoAndMetrics();
