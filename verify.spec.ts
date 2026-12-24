// What the rule pack checks here. Its exemptions are the comment lines of design/theme.css (@scroll, @clamp, @min,
// @rhythm), read from site/theme.css.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { RULE_NAMES, verifySite } from 'toolkit/verify';

const base = process.env.VERIFY_SITE ?? 'site';   // another built folder: VERIFY_SITE=<folder> npm run verify

// Every page, as the pack lists them, but an address that moved (row 113: /work/pipeline/, its deep page, /beliefs/):
// such a page sends the browser to /method/ at once, so there is nothing on it to measure. tests/test_pages.py holds
// that each one leads to /method/.
// Nor is the library's documentation here (tools/library.py, FOLDER): its pages are the toolkit's, with a theme and a check of their own.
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

verifySite({
  base,
  pages: pages(base),
  themeSwitch: { selector: '.theme-switch', attribute: 'data-theme' },
  thresholds: { rhythm: 16, chainMax: 260 },
  scroll: ['.screens'],   // /systems/ with the switchboard on (row PF5): design/switchboard.css is not in theme.css
  knockout: 'svg.topo text',
  // `targets` is left out until Pedro reviews the buttons (docs/BACKLOG.md, Proposed rows)
  rules: RULE_NAMES.filter((r) => r !== 'targets'),
});
