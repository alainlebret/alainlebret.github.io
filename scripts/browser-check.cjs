/* Optional browser checks. Set PLAYWRIGHT_MODULE and BROWSER_EXECUTABLE via make.
   Uses an isolated headless profile, never the owner's open browser session. */
const fs = require('node:fs/promises');
const path = require('node:path');
const assert = require('node:assert/strict');
const {performance} = require('node:perf_hooks');
const {chromium} = require(process.env.SITE_QA_PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const base = process.env.SITE_QA_BASE_URL || 'http://127.0.0.1:8765';
const evidence = path.resolve(root, '../tmp/review-20261214');

(async () => {
  await fs.mkdir(path.join(evidence, 'screenshots'), {recursive: true});
  const browser = await chromium.launch({
    headless: true,
    ...(process.env.SITE_QA_BROWSER ? {executablePath: process.env.SITE_QA_BROWSER} : {}),
  });
  const errors = [], results = [], captures = [];
  try {
    const context = await browser.newContext({deviceScaleFactor: 1, colorScheme: 'light', reducedMotion: 'reduce'});
    await context.route('**/*', route => {
      const url = new URL(route.request().url());
      return url.origin === base ? route.continue() : route.abort();
    });
    const page = await context.newPage();
    page.on('pageerror', error => errors.push(error.message));
    const sitemap = await fs.readFile(path.join(root, 'sitemap.xml'), 'utf8');
    const routes = [...sitemap.matchAll(/<loc>https:\/\/alainlebret\.com([^<]*)<\/loc>/g)].map(m => m[1]);
    routes.push('/404.html', '/en/404.html');
    for (const width of [320, 390, 768, 1440]) {
      await page.setViewportSize({width, height: 1000});
      for (const route of routes) {
        const start = performance.now();
        const response = await page.goto(base + route, {waitUntil: 'load'});
        assert.equal(response.status(), 200, route);
        await page.evaluate(async () => {
          await Promise.all([...document.images].map(image => {
            image.loading = 'eager';
            return image.decode().catch(() => null);
          }));
        });
        const state = await page.evaluate(() => ({
          width: document.documentElement.clientWidth,
          scrollWidth: document.documentElement.scrollWidth,
          brokenImages: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src),
          h1: document.querySelectorAll('h1').length,
          scheme: getComputedStyle(document.documentElement).colorScheme,
        }));
        assert.ok(state.scrollWidth <= state.width + 1, `Overflow ${width}px ${route}: ${state.scrollWidth}/${state.width}`);
        assert.deepEqual(state.brokenImages, [], `Images ${route}`);
        assert.equal(state.h1, 1, `Heading ${route}`);
        assert.equal(state.scheme, 'light', `Light theme ${route}`);
        results.push({route, width, ...state, loadMs: Math.round(performance.now() - start)});
      }
    }
    for (const [url, expected] of [['/resume.html', '/en/about/'], ['/teaching.html', '/en/training/'], ['/projects.html', '/en/projects/'], ['/publications.html', '/en/publications/']]) {
      await page.goto(base + url);
      await page.waitForURL(base + expected);
    }
    for (const suffix of ['/a-page-that-does-not-exist/', '/en/a-page-that-does-not-exist/']) {
      const response = await page.goto(base + suffix);
      assert.equal(response.status(), 404);
      assert.equal(await page.locator('h1').count(), 1);
    }
    await page.goto(base + '/');
    await page.keyboard.press('Tab');
    assert.equal(await page.evaluate(() => document.activeElement.className), 'skip-link');
    await page.keyboard.press('Enter');
    assert.equal(await page.evaluate(() => document.activeElement.id), 'contenu');
    for (const [fr, en] of [['/', '/en/'], ['/livres/du-pixel-a-la-mesure/', '/en/books/from-pixel-to-measurement/'], ['/livres/du-processus-au-systeme/', '/en/books/from-process-to-system/']]) {
      await page.goto(base + fr);
      await page.locator('.language-nav a[lang="en"]').click();
      assert.equal(new URL(page.url()).pathname, en);
      await page.locator('.language-nav a[lang="fr"]').click();
      assert.equal(new URL(page.url()).pathname, fr);
    }
    const teachingManuals = [
      ['/formations/', '/livres/du-processus-au-systeme/', '/livres/du-pixel-a-la-mesure/'],
      ['/en/training/', '/en/books/from-process-to-system/', '/en/books/from-pixel-to-measurement/'],
    ];
    for (const [training, ...manuals] of teachingManuals) {
      for (const manual of manuals) {
        await page.goto(base + training);
        assert.match(await page.locator('main').innerText(), /Moodle/);
        assert.equal(await page.locator('a[href^="/courses/"]').count(), 0);
        await page.locator(`main a[href="${manual}"]`).click();
        assert.equal(new URL(page.url()).pathname, manual);
      }
    }
    const shots = [
      ['home-fr-desktop', '/', 1440], ['home-en-desktop', '/en/', 1440],
      ['home-fr-mobile', '/', 390], ['home-en-mobile', '/en/', 390],
      ['home-fr-320', '/', 320], ['training-fr-desktop', '/formations/', 1440],
      ['training-en-mobile', '/en/training/', 390],
      ['manual-fr-mobile', '/livres/du-pixel-a-la-mesure/', 390],
      ['manual-system-fr-desktop', '/livres/du-processus-au-systeme/', 1440],
    ];
    for (const [name, route, width] of shots) {
      await page.setViewportSize({width, height: 1000});
      await page.goto(base + route);
      const filename = path.join(evidence, 'screenshots', name + '.png');
      await page.screenshot({path: filename, fullPage: true});
      captures.push({route, width, file: path.relative(evidence, filename)});
    }
    assert.deepEqual(errors, [], 'Browser errors');
    const report = {date: new Date().toISOString(), browser: browser.version(), origin: base,
      viewportChecks: results, captures, errors, checks: ['legacy redirects', '404 responses', 'keyboard skip link',
        'equivalent language navigation', 'teaching and manuals links']};
    await fs.writeFile(path.join(evidence, 'browser-check.json'), JSON.stringify(report, null, 2) + '\n');
    console.log(`OK: ${results.length} page/viewport checks, ${captures.length} screenshots, keyboard and language journeys, redirects and 404s.`);
    console.log(evidence);
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
