/* Does the page agree with itself?
 *
 * data/build-timeline-pages.py bakes a status and a week line into each entry,
 * and the dating script in the page works the same four states out again at
 * load. THAT IS TWO COPIES OF ONE RULE, and it is unavoidable: the markup has
 * to be right before any JavaScript runs, and the page cannot import Python.
 *
 * So the two are compared rather than trusted. This loads every built page,
 * reads the statuses out of the file as shipped, reads them out of the DOM
 * after the script has run, and fails on any difference. A second copy nobody
 * compares is how the dashboard once lost six hours to a clock.
 *
 * Needs Playwright, which is not installed on the Mac -- run it from a session
 * that has it, the same as pw/ in the dashboard repo:
 *
 *     python3 -m http.server 8881 &
 *     node data/check-timeline-pages.js
 */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const baked = (file) => {
  const s = fs.readFileSync(file, 'utf8');
  const out = [];
  const re = /<article class="(tl__week[^"]*)"([^>]*)>[\s\S]*?class="tl__status[^"]*">([^<]*)<[\s\S]*?class="tl__date"([^>]*)>([^<]*)</g;
  let m;
  while ((m = re.exec(s))) out.push({
    status: m[3].replace(/&middot;/g, '\u00b7').trim(),
    date: / hidden/.test(m[4]) ? '' : m[5].trim(),
    hidden: / hidden/.test(m[2]),
  });
  return out;
};

(async () => {
  const b = await chromium.launch();
  const files = fs.readdirSync('property').filter(d =>
    fs.existsSync(path.join('property', d, 'inside-the-design/index.html')));
  let bad = 0, errs = 0;
  for (const slug of files) {
    const p = await b.newPage({ viewport:{width:1280,height:1000} });
    const pageErrs = [];
    p.on('pageerror', e => pageErrs.push(e.message));
    await p.goto(`http://localhost:8881/property/${slug}/inside-the-design/`,
                 {waitUntil:'domcontentloaded'});
    await p.waitForTimeout(500);
    const after = await p.evaluate(() => [...document.querySelectorAll('.tl__week')].map(w => ({
      status: w.querySelector('.tl__status')?.textContent.trim(),
      date: w.querySelector('.tl__date')?.hasAttribute('hidden') ? ''
            : w.querySelector('.tl__date')?.textContent.trim(),
      hidden: w.hasAttribute('hidden'),
    })));
    const before = baked(path.join('property', slug, 'inside-the-design/index.html'));
    const same = JSON.stringify(before) === JSON.stringify(after);
    if (!same) {
      bad++;
      console.log(`   DISAGREE  ${slug}`);
      before.forEach((x, i) => {
        const y = after[i] || {};
        if (JSON.stringify(x) !== JSON.stringify(y))
          console.log(`      [${i}] baked ${JSON.stringify(x)}\n          js    ${JSON.stringify(y)}`);
      });
    } else {
      console.log(`   agree     ${slug.padEnd(22)} ${before.length} entries, ` +
                  `${before.filter(x=>!x.hidden).length} shown`);
    }
    if (pageErrs.length) { errs++; console.log(`      PAGE ERRORS: ${pageErrs.join(' | ')}`); }
    await p.close();
  }
  console.log(`\n   ${files.length} pages | ${bad} disagreed | ${errs} with page errors`);
  await b.close();
  process.exit(bad || errs ? 1 : 0);
})();
