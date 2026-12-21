# Verify agreement: old `tools/verify.py` against the toolkit rule pack (restructure step C2)

Run 2026-12-21 on the laptop (Windows 11), Claude Sonnet 5.5. Portfolio `main` at `e699a76`. Pack: `apcanario/toolkit` tag `v0.5.0` (`62ccb01`), installed from `npm pack` into a scratch harness outside this repo, with Playwright Test 1.66.1 (Chrome Headless Shell 161). The old tool ran on the Python Playwright Chromium 1243. Nothing in `tools/`, `tests/` or the workflow was changed.

Pack config (the harness `verify.spec.ts`): `themeSwitch` `.theme-switch` on `data-theme`, `rhythm` 16 px (the old tool's value), `chainMax` 260 (`viz.CHAIN_MAX_H`), `knockout` `svg.topo text`, exemptions read from `site/theme.css`; the other thresholds are the pack's defaults, equal to the old ones (80, 11 px, 200/960 px, 600 ms).

## What was run
1. `python3 tools/build.py`, then the old tool and the pack on the same `site/` (23 pages, 5 widths, both themes, switch path included).
2. A copy `site-faults/` of the built site: the `/about/` page cloned 18 times as `/f-<rule>/`, each clone with the snippet of the pack's fixture for that rule (`verify/fixtures/<rule>.html`) added to `<main>`, plus `/f-control/` with nothing added. The rhythm snippet sits in `<div class="sheet">`, because the site's `@rhythm` exemption line limits that rule to `.sheet` and a few band boxes. Both tools ran on it.

## Agreement table

"Old finds" and "New finds": the tool reports the rule on the page that carries its planted fault. Extra findings on that page are other rules. The real-site counts are findings over all pages, widths, themes and paths; old counts are two runs.

| Rule | Old finds the planted fault | New finds it | Old: other rules on that page | New: other rules on that page | Real site, old (run 1 / run 2) | Real site, new |
|---|---|---|---|---|---|---|
| overflow | yes | yes | - | - | 0 / 0 | 0 |
| clipped | yes | yes | - | - | 0 / 0 | 0 |
| images | yes | yes | - | - | 55 / 12 | 0 |
| contrast | yes | yes | - | - | 0 / 0 | 0 |
| diagram | yes | yes | - | - | 0 / 0 | 0 |
| motion | yes | yes | overflow 2 | - | 0 / 0 | 0 |
| measure | yes | yes | - | - | 2 / 1 | 0 |
| small | yes | yes | - | - | 0 / 0 | 0 |
| shots | yes | yes | - | - | 0 / 0 | 0 |
| cover | yes | yes | contrast 87, measure 20 | - | 0 / 0 | 0 |
| words | yes | yes | - | - | 0 / 0 | 0 |
| collide | yes | yes | words 20 | words 20 | 0 / 0 | 0 |
| rhythm | yes | yes | - | - | 0 / 0 | 0 |
| hosts | yes | yes | - | - | 0 / 0 | 0 |
| targets | no: the old tool has no such rule | yes | - | - | n/a | 6,072 |
| console | no: no such rule | yes | - | - | n/a | 0 |
| print | no: no such rule | yes | - | - | n/a | 0 |

**No row is "old yes, new no".** The old tool has 14 rules; `targets`, `console` and `print` are the pack's three new ones, so "old no" there means "not checked", not a miss. `/f-control/` has no finding from either tool (the pack's `targets` aside, see below).

## Time (wall clock, same laptop, one run each unless said)
| Run | Old tool | Pack |
|---|---|---|
| Real site, 23 pages x 5 widths x 2 themes | 1 min 49 s; second run 1 min 37 s | 1 min 18 s (all 17 rules) |
| Planted copy, 19 pages | 1 min 40 s | 1 min 40 s |

The old tool builds and serves with `http.server` and runs `--workers` default; the pack ran 4 workers. The two are of the same order; the pack is not slower.

## Where they disagree, and which is right
1. **Old `images`, 55 and 12 findings on the real site; the pack, 0.** Not a real fault. The files exist (`site/work/academy/shots/course.jpg` is a valid 720 x 1600 JPEG), the findings differ between two runs of the same unchanged site, and they sit on scattered pages and widths. The old tool reads an image as failed while the page is still loading under load. The pack's `images` found the planted missing image (40 findings in both) and 0 on the real site.
2. **Old `measure`, 2 and 1 findings; the pack, 0.** "The web font Space Mono did not load" at 1024 and 1440 px in dark, and, on the planted copy, a line of "158" and "223" characters on `/f-clipped/` and `/f-cover/` that the same page does not show in any other run. Same cause: lines counted in a fallback face while the font was still loading. Old tool wrong.
3. **Old `contrast`, 87 findings on `/f-cover/`** (for example `header.bar > nav > a "Method"` is `#9E9EFF` on `#FFFFFF`, 2.39:1): the dark theme's colour on a light ground, read mid-transition after the theme switch. The pack reads 0 on that page. Old tool wrong (a race on the switch path).
4. **Old `overflow` 2 on `/f-motion/`**: 1 finding in the first run of the copy and 2 in the second, none of the pack's; the page's only animation moves 4 px. Not a fault of the page: a layout read while the animation moved. Old tool wrong.
5. **`targets`: 6,072 findings on the real site, none from the old tool.** The rule is new, 44 x 44 px (WCAG 2.5.5, the pack's default). The finding is real, not a flake: it is the same on every run. 77 distinct elements, mostly the header bar (`a.bar-home` 35 px tall, the four nav links 35 px, the theme switch 28 px: 480 findings each over the run), the Brief / Deep dive tabs (35 px) and the contents list. C3 must decide before it switches: raise those targets, exempt them with `@target <selector>` lines in `theme.css` (the pack reads them, no site file changes), set `thresholds.targets` lower, or leave the rule out of the site's config. That is a design call for Pedro; this step does not make it.
6. **Contrast threshold** (C1's ruling): the pack uses axe `color-contrast`, which accepts 3:1 for large text, the old tool 4.5:1. On this site no real or planted page differs. Both found the planted 2.32:1 text. If a later page has large text between 3:1 and 4.5:1, the old tool would have failed it and the pack would not.
7. `not_measured`: the pack lists 328 contrast checks it could not measure (text over an image, a drawing under another element); the old tool lists none (its "not measured" list was empty on this site). Both examine the text; the old one skips these silently. No decision needed for C3.

## Fixes to the pack
None. No planted-fault row is "old yes, new no", so no new toolkit tag. One note for C3 about packaging: a site's own `package.json` needs `"type": "module"`, or Playwright cannot load `playwright.config.ts` (`Cannot use 'import.meta' outside a module`). Also `npx playwright install chromium` must run; the pack does not use the old tool's Chromium.

## Not verified
- The pack under Playwright 1.66.1's CI Chromium on Linux (the workflow): not run here. The laptop ran Chrome Headless Shell 161 on Windows.
- The planted faults use the pack's own fixtures, so "new finds" is not independent of C1. The old tool had never seen those snippets, and it found 14 of 14 of its own rules.
- Nothing was run twice for timing except the real-site old tool.
