// What the rule pack checks here. Its exemptions are the comment lines of design/theme.css (@scroll, @clamp, @min,
// @rhythm), read from site/theme.css.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { test } from '@playwright/test';
import { RULE_NAMES, verifySite } from 'toolkit/verify';

const base = process.env.VERIFY_SITE ?? 'site';   // another built folder: VERIFY_SITE=<folder> npm run verify

// Every page, as the pack lists them, but an address that moved (row 113: /work/pipeline/, its deep page, /beliefs/):
// such a page sends the browser to /method/ at once, so there is nothing on it to measure. tests/test_pages.py holds
// that each one leads to /method/.
// Nor are the old addresses of armory's documentation (tools/library.py, FOLDER): its pages lead to https://armory-kit.com/ in the same way, and
// tests/test_library.py holds that.
const NOT_OURS = 'systems/library';
function pages(dir: string, out: string[] = []): string[] {
  if (relative(base, dir).split(sep).join('/') === NOT_OURS) return out;
  for (const f of readdirSync(dir).sort()) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) pages(p, out);
    else if (f.endsWith('.html') && !readFileSync(p, 'utf8').includes('http-equiv="refresh"'))
      out.push('/' + relative(base, p).split(sep).join('/').replace(/(^|\/)index\.html$/, '$1'));
  }
  return out;
}

// Row PF-13: on a phone the three shots of a brief stand side by side, whole, and a tap opens each as wide as the screen.
// Row PF-31: and the shots of a strip have one height, each whole. So by its shape a brief's portrait shot may be 60 px wide
// (rstr, 320 px), not the pack's 200, and a deep page's 170 (rstr, 320 px; at 390 px the test below holds the 200). A landscape
// one beside portraits of --shot may be 860 px wide, not 960. Every other page keeps the pack's 200 and 960. These three numbers
// come from the shots of today and may move with them. tests/test_page_design.py holds on each strip that it is as large as it
// may be, and that a tap opens the smallest shot as wide as the screen.
// tests/test_brief.py holds the other half on each brief: from 560 px a shot has its 200 px, and each one opens its file.
const all = pages(base), brief = (p: string) => /^\/work\/[^/]+\/$/.test(p), deep = (p: string) => /^\/work\/[^/]+\/deep\/$/.test(p);
const check = (name: string, pages: string[], thresholds = {}) => test.describe(name, () => verifySite({   // a scope each: the pack sets its mode one time in a scope
  base,
  pages,
  themeSwitch: { selector: '.theme-switch', attribute: 'data-theme' },
  thresholds: { rhythm: 16, chainMax: 260, ...thresholds },
  scroll: ['.screens'],   // /systems/ with the switchboard on (row PF5): design/switchboard.css is not in theme.css
  knockout: 'svg.topo text',
  // `targets` is left out until Pedro reviews the buttons (docs/BACKLOG.md, Proposed rows)
  rules: RULE_NAMES.filter((r) => r !== 'targets'),
}));

check('pages', all.filter((p) => !brief(p) && !deep(p)));
check('deep', all.filter(deep), { shotPortrait: 170, shotLandscape: 860 });
check('briefs', all.filter(brief), { shotPortrait: 60 });
