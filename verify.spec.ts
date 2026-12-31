// What the rule pack checks here. Its exemptions are the comment lines of design/theme.css (@scroll, @clamp, @min,
// @rhythm), read from site/theme.css.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { test } from '@playwright/test';
import { RULE_NAMES, verifySite } from 'toolkit/verify';

const base = process.env.VERIFY_SITE ?? 'site';   // another built folder: VERIFY_SITE=<folder> npm run verify

// Every page, as the pack lists them, but an address that moved (rows 113 and PF-37: /beliefs/, /work/suite/,
// each /work/<id>/deep/): such a page sends the browser on at once, so there is nothing on it to measure. tests/test_project.py
// holds that each one leads to its page.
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

const all = pages(base), project = (p: string) => /^\/work\/[^/]+\/$/.test(p);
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

check('pages', all.filter((p) => !project(p)));
// Row PF-37: the page of a project, one form for all, approved as drawn. Its own thresholds, each the least or the most of that drawing:
// rhythm 8: a head and its text are one thing (10 px), and so are the name of a technical detail and its words on a phone (8.7).
//   The boxes are design/theme.css's (@rhythm): every part under the first screen.
// shots 90 and 200: two screens share the picture of a call, on a tablet a third of the page wide; they show a look, not a text to read.
//   tests/test_project.py holds the screens that are to be read, those of the row: whole, and 180 px wide or more.
// measure 86: the texts of this page and of /work/ are 34 em wide; six lines of them have 82 to 84 letters.
check('projects', all.filter(project), { rhythm: 8, shotPortrait: 90, shotLandscape: 200, measure: 86 });
