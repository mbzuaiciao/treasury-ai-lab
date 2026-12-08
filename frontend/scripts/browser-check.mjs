import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const data = JSON.parse(await readFile(new URL('../src/data/research.json', import.meta.url), 'utf8'));
const artifacts = new URL('../../docs/screenshots/issue-26/', import.meta.url);
await mkdir(artifacts, { recursive: true });
const base = process.env.TREASURY_PREVIEW_URL || 'http://127.0.0.1:4321';
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1100 }, reducedMotion: 'reduce' });
const errors = [], external = [], checks = [];
page.on('pageerror', error => errors.push(error.message));
page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
page.on('request', request => { if (new URL(request.url()).origin !== new URL(base).origin) external.push(request.url()); });
const check = (name, condition) => { assert.ok(condition, name); checks.push(name); };
const capture = async name => page.screenshot({ path: fileURLToPath(new URL(name, artifacts)), animations: 'disabled' });
try {
  await page.goto(base, { waitUntil: 'networkidle' });
  check('Desktop has no horizontal page overflow', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  check('Landing identifies AI-assisted corporate treasury', (await page.locator('h1').textContent()).includes('AI-assisted decisions'));
  await capture('desktop-overview.png');
  await page.locator('#currency-filter').selectOption('GBP');
  check('Currency filter preserves both GBP settlement dates', await page.locator('[data-currency]:visible').count() === 2);
  check('GBP payable remains negative', (await page.locator('[data-currency]:visible').allTextContents()).some(text => text.includes('-2,000,000')));
  await page.locator('#currency-filter').selectOption('all');
  for (const scenario of data.scenarios) {
    await page.locator('#scenario-select').selectOption(scenario.id);
    const panel = page.locator(`[data-scenario="${scenario.id}"]`);
    check(`Only ${scenario.id} scenario is visible`, await page.locator('[data-scenario]:visible').count() === 1);
    const ticks = panel.locator('.axis-tick');
    check(`${scenario.id} displays scenario-scaled USD ticks`, JSON.stringify(await ticks.locator('text').allTextContents()) === JSON.stringify(scenario.axis_ticks.map(t => t.label)));
    const values = scenario.axis_ticks.map(t => Number(t.value_usd));
    check(`${scenario.id} axis bounds every archived objective`, scenario.candidates.every(c => Number(c.objective_usd) >= Math.min(...values) && Number(c.objective_usd) <= Math.max(...values)));
    for (const [index, candidate] of scenario.candidates.entries()) {
      await panel.locator(`[data-candidate="${index}"]`).click();
      const details = panel.locator(`[data-candidate-detail="${index}"]`);
      const text = await details.textContent();
      check(`${scenario.id} ${candidate.ratio_display} matches all four canonical metrics`, Object.values(candidate.display).every(value => text.includes(value)));
    }
  }
  await page.locator('#scenario-select').selectOption('economic');
  const economic = page.locator('[data-scenario="economic"]');
  await economic.locator('[data-candidate="1"]').focus();
  await page.keyboard.press('Enter');
  check('Candidate button is keyboard operable', await economic.locator('[data-candidate="1"]').getAttribute('aria-pressed') === 'true');
  await page.locator('#comparison').scrollIntoViewIfNeeded();
  await capture('desktop-comparison.png');
  await page.locator('#scenario-select').selectOption('certain_costless_unconstrained');
  await capture('desktop-control-scale.png');
  await page.locator('#scenario-select').selectOption('economic');
  for (const fixture of data.cases) {
    await page.locator('#case-select').selectOption(fixture.id);
    for (const arm of ['unaided', 'grounded']) {
      await page.locator(`input[name="arm"][value="${arm}"]`).check();
      const panel = page.locator(`[data-policy-case="${fixture.id}"][data-arm="${arm}"]`);
      check(`${fixture.id} ${arm} is the sole visible archived answer`, await page.locator('[data-policy-case]:visible').count() === 1);
      const expected = fixture.arms[arm];
      check(`${fixture.id} ${arm} verified selection matches archive`, (await panel.locator('.verified-selection').textContent()).includes(expected.selection_display));
      check(`${fixture.id} ${arm} policy evidence matches fixture`, (await panel.locator('blockquote p').allTextContents()).join('\n') === fixture.cards.map(c => c.text).join('\n'));
      const scores = await panel.locator('.score-strip').textContent();
      check(`${fixture.id} ${arm} frozen scores remain visible`, scores.includes(expected.score.complete_correct ? 'Pass' : 'Fail') && scores.includes(`${expected.score.evidence_fields_correct}/${expected.score.evidence_fields_total}`));
      if (expected.constraints_display) {
        const text = await panel.locator('.constraints').textContent();
        check(`${fixture.id} ${arm} constraints match archive`, Object.values(expected.constraints_display).every(value => text.includes(value)));
      } else check(`${fixture.id} ${arm} explicitly abstains`, await panel.locator('.abstention').isVisible());
    }
  }
  await page.locator('#case-select').selectOption('ms-fraction');
  await page.locator('input[name="arm"][value="grounded"]').focus();
  await page.keyboard.press('ArrowLeft');
  check('Arm selection supports arrow-key radio navigation', await page.locator('input[name="arm"][value="unaided"]').isChecked());
  await page.keyboard.press('ArrowRight');
  await page.locator('#policy').scrollIntoViewIfNeeded();
  await capture('desktop-policy.png');
  await page.locator('#hypothetical-toggle').focus();
  await page.keyboard.press('Space');
  check('Hypothetical switch supports keyboard Space', await page.locator('[data-audit-mode="hypothetical"]').isVisible());
  check('Hypothetical changes only displayed audit comparison', (await page.locator('[data-audit-mode="hypothetical"] .audit-result').textContent()).includes('Different feasible sets'));
  check('Hypothetical cap-boundary cost is labeled', (await page.locator('[data-audit-mode="hypothetical"] .changed').textContent()) === '$169,125');
  await page.locator('#audit').scrollIntoViewIfNeeded();
  await capture('desktop-hypothetical.png');
  await page.keyboard.press('Space');
  check('Switch restores canonical feasible-set comparison', await page.locator('[data-audit-mode="frozen"]').isVisible());
  await page.locator('#findings').scrollIntoViewIfNeeded();
  check('Both strict negative results and truncation counts remain visible', await page.locator('.research-card').count() === 2 && (await page.locator('.research-number').allTextContents()).every((text, i) => text.includes(String(data.pilots[i].truncations))));
  await capture('desktop-findings.png');
  await page.goto(base);
  await page.keyboard.press('Tab');
  check('First keyboard stop is the skip link', await page.locator('.skip-link').evaluate(el => el === document.activeElement));
  await page.keyboard.press('Enter');
  check('Skip link targets main content', new URL(page.url()).hash === '#main');
  for (const width of [390, 320, 768]) {
    await page.setViewportSize({ width, height: 844 });
    await page.goto(base, { waitUntil: 'networkidle' });
    check(`${width}px viewport has no horizontal page overflow`, await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    if (width === 390) {
      await capture('mobile-overview.png');
      await page.locator('#comparison').scrollIntoViewIfNeeded();
      check('Mobile USD ticks remain visible', await page.locator('[data-scenario="economic"] .axis-tick').first().isVisible());
      await capture('mobile-comparison.png');
      await page.locator('#case-select').selectOption('ms-minimum');
      check('Mobile archived abstention remains readable', await page.locator('[data-policy-case="ms-minimum"][data-arm="grounded"] .abstention').isVisible());
      await page.locator('#policy').scrollIntoViewIfNeeded();
      await capture('mobile-abstention.png');
      await page.locator('#hypothetical-toggle').check();
      await page.locator('#audit').scrollIntoViewIfNeeded();
      const auditTable = page.locator('[data-audit-mode="hypothetical"] .table-scroll');
      await auditTable.focus();
      await page.keyboard.press('ArrowRight');
      await page.waitForFunction(() => document.querySelector('[data-audit-mode="hypothetical"] .table-scroll').scrollLeft > 0);
      check('Mobile comparison table supports keyboard horizontal scroll', await auditTable.evaluate(el => el.scrollLeft > 0));
      await capture('mobile-audit.png');
    }
  }
  check('No browser console or page errors', errors.length === 0);
  check('No remote runtime requests, analytics or inference', external.length === 0);
  await writeFile(new URL('validation.json', artifacts), JSON.stringify({ checks, errors, external_requests: external, viewports: [1440, 768, 390, 320], screenshots: ['desktop-overview.png','desktop-comparison.png','desktop-policy.png','desktop-hypothetical.png','desktop-findings.png','desktop-control-scale.png','mobile-comparison.png','mobile-overview.png','mobile-abstention.png','mobile-audit.png'] }, null, 2) + '\n');
  console.log(`PASS: ${checks.length} browser assertions; ten screenshots; no page errors or external runtime requests.`);
} finally { await browser.close(); }
