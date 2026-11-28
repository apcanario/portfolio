# Portfolio: changelog

## 2026-11-28: R5 field lengths

Bundle 3, row R5. Thin main chat Sonnet 5.5; fresh Opus 5.5 builder.

- Built: `docs/CONTRACT.md` gives six fields the brief shows a limit in words (`summary` 40 as before, `[role].me` 25, a key decision's `what` 25 and `tradeoff` 20, `[outcome].result` 30 and `not_measured` 30), in the brief paragraph and as comments in the `case.toml` block. `tools/check.py` has three new warning rules, `role.words`, `decisions.words` (key decisions only) and `outcome.words`, counted with the summary's `words()`; `summary.words` still fails. Each has a failing fixture (`fail/role-words`, `decisions-words-what`, `decisions-words-tradeoff`, `outcome-words-result`, `outcome-words-not-measured`) and the passing fixture `pass/fields-at-limits` (every field at its limit, a non-key decision of 40 words). New tests: a folder over every limit has no error and stays in the build through `tools/gate.py`; none of the five folders has a length warning.
- Three fields shortened to the wording agreed by Pedro on 28 Nov: groovebox key decision "Twenty-six tasks before my ears caught up" `what` (33 to 24 words), groovebox `not_measured` (33 to 27), rstr `not_measured` (37 to 28). A dated line in each `notes.md` lists the words removed. No other field of any folder changed (the two `case.toml` files compared field by field before and after).
- `docs/CASE-PROMPT.md`, step 2: the limits and Pedro's rule of 28 Nov (short phrases; do not state what a reader assumes; say a thing only where it is the exception).
- Findings and fixes: fresh Opus 5.5 reviewer, no majors, three minors; fresh Opus 5.5 fixer. (1) `words()` counts a number with a comma or point as two words ("1,500", "3.5") and a spaced hyphen as a word; pre-existing, and no field today has such a case, so the pattern is pinned, not changed: a test of `check.words` (end-to-end 1, A3 1, "24 vibes" 2, 1,500 2, 3.5 2, "foo - bar" 3, e.g. 2, it’s 1), and the way of counting named in `check.py`'s docstring and in `docs/CONTRACT.md` where the limits are. (2) One line of `RULES` in `check.py` ran to 164 characters; the tuple rewrapped to the file's 115, same ids in the same order. (3) This entry's findings, filled in.

Checked: `check.py` (0 errors; no length warning on any of the five folders; the 30 other warnings as before), `build.py`, the full suite, 273 tests at build and 274 after the fix, all pass (run module by module: one `unittest discover` outran a 10-minute shell limit). Not checked: `verify.py` (no page layout changed), the pages by eye; the rest of each folder's text against Pedro's rule (X24, each project's design chat).

## 2026-11-28: the case study, second cut (spec)

Design chat, Fable 5.2, no agents, nothing built. Pedro: review the backlog and specify how a case study is shown; the brief at four phone screens is still too long and still a wall of text.

- Specified: rows R5 to R9 (BACKLOG, Bundle 3) and PLAN §5 and §7. The brief returns to three phone screens (2745 px at 412; 1900 at 1024; 1600 at 1280) and at most 320 words, by letting each visual replace the text it draws: the loop as a wrapping chain in place of the AI, stack and state lines; a verdict bar in place of the list of decision titles; `[shows]`, `[outcome].evidence` and the role's other fields on the deep page only. The deep dive holds every field, one open figure per section, the rest folded. The home row gains the project's `line`.
- Backlog: R3 and R4 to Done as superseded (two pages, the tab bar and the 16 px rhythm stay). C1's brief clause replaced. The project-repo bundle (A1, A4) moves after this one. Pedro's look is split: home, method, about and CV now; case pages after the bundle. New: X20, X21, X22.
- Counted from the folders, not measured on a page: words the brief shows today (rlx 476, rstr 650, groovebox 673, academy 495, wado-ryu 456) and after the rows (220, 299, 293, 260, 237).

First cut pushed without a page in view (the live site was out of reach and a local build was held back by "no builds"). Pedro: no plans without seeing. Then, on his word: the live pages read as text, the site rendered locally (nothing committed), rlx, rstr and groovebox looked at, brief and deep, at 412 and 1280 px in dark, every cell measured. What seeing changed: the brief's ceiling at 412 is 2600, not 2745 (the cells add up to about 2150 to 2310); the shots' cell is already 250 px and only moves; a 1280 rule against the blank area under the figure; on the deep page, Decisions in review becomes a closed ledger and each insight shows once (the section is 3,425 to 5,214 px at 412 and repeats every insight); the Deep dive word count counts each figure once (both drawings are counted today); the home's budget from the measured 765 px. X22 closed, X23 new (groovebox's three commit figures).

Not checked: light theme, academy and wado-ryu, any width but 412 and 1280, a real phone. The new heights are sums of measured cells and estimates for the two drawings that do not exist yet.

## 2026-11-28: R4 fix, the brief made shorter

Pedro: the brief is squashed and a wall of text; R4 made it 4.8 phone screens, too long. Fresh Opus 5.5 fixer after a fresh review (5 majors, 3 minors).

- Fixed: the brief's diagram is a compact drawing (`viz.render(name, data, "brief")`, declared by `viz.BRIEF_FIELDS`: each role's name and the arrows, 288 units, centred; the jobs stay on the deep page's full drawing), so it fits the frame from 320 px (it was 328 units in a 292 px frame, the return arrow hidden). The shots come before the diagram; the evidence trail is on the deep page only (coverage checks its links there). The caption keeps up to two sentences and 220 characters (`build.brief_caption`), so rlx's says v1 is retired. From 1024 px the diagram has the third column (it was 700 px wide in a 976 px row at 1024 to 1279). The verdicts sit in two columns beside the outcome, the tally stays on the heading's line, the Deep dive cell is as tall as its words. The tab bar keeps one line from 320 px (11 px labels below 360). The role's labels use `--lh-label`. Words in the rstr and groovebox loops: Notes line, should-fix, twelve resumable parts, in plain words; a line in each `notes.md`. `coverage.py` also reports backlog, packets, vault, branch, pull request, Notes line and should-fix.
- Heights, tallest brief, web fonts: 412 px 4379 to 3676 (rstr); 1024 px 2833 to 2206; 1280 px 2237 to 1916 (groovebox). Budgets are now per face at 412, 1024 and 1280, each the tallest measured plus 40, under hard ceilings of 3800, 2300 and 2050.
- Tests: rhythm checks in Chrome for `--lh-label`, the stat-to-label gap, the tab bar, the pager and the diagram's fit from 320 px; each failed when its value was changed. Tests for the brief mode, the caption rule and the new report words.

Checked: build, `check.py`, `check.py --site`, contrast, coverage (0 missing), `verify.py` 14 pages x 12 widths x 2 themes 0 failures, the full suite. Looked at: rlx, rstr, groovebox briefs at 320, 412, 1024, 1280, 1920 in both themes. Not edited (fetched): rlx loop.json lines 7 to 10 (bundle, backlog, row), academy loop.json lines 8 and 11 (packets, vault), wado-ryu loop.json lines 8 and 9 (branch, Pull request, on the brief), rlx case.toml 19, 104, 191; academy case.toml 23. In this repo's other files, left as data: rstr case.toml 17 (backlog), groovebox case.toml 207 (branch), 234 and case.md 88 (Notes line, deep page). Not checked: Safari, Firefox, real phones.

## 2026-11-28: R4 room to breathe and a process diagram on the brief

Pedro, on the rlx brief at 412 px: squashed, a wall of text; more vertical room and diagrams that show the process. Fresh Opus 5.5 builder (main chat Sonnet 5.5).

- Built: one vertical rhythm for both case pages in `design/theme.css`, tokens on the existing 4 px scale: `--rh-gap` 16 (least room between two text blocks, and either side of a rule), `--rh-row` 16 (either side of a row rule), `--rh-head` 24 (under a section head; 16 left the heading's drawn text 13 to 15 px from the next line), `--rh-cell` 16 (12 below 768 px), `--lh-label` 1.6 (mono labels); phone reading text 1.27 to 1.35. Rules stay between multi-part rows (role from 600 px, key decisions, stats); one-line lists (verdicts, outcome, what this shows, links; the role below 768 px) are spaced, not ruled. Each brief draws its project's `loop` after the key decisions, as the deep page draws it, captioned FIG. 01 and the caption's first sentence; rule `build.BRIEF_KINDS` (the loop, else the first flow, states, system or decision diagram in case.md order whose phone drawing fits 328 units). From 1280 px the phone drawing sits in the third column. `verify.py` has a new rule, `rhythm` (boxes named `@rhythm` in theme.css: the brief's sheet and the deep page's bands), with a failing and a passing fixture. `coverage.py` counts the diagram as shown on the brief and reports its labels' house words.
- Heights, web fonts, before and after: 412 px 2253-2622 to 3322-4126; 1280 px 1359-1502 to 1905-2106. Over the row's 3400 and 1850 px budgets: at 412 every brief but wado-ryu, at 1280 all five. Without the diagram the briefs measure 2782-3203 px at 412. The diagram cell is 540 (wado-ryu) to 923 px (rstr) at 412.

- Fix (fresh Opus 5.5 fixer): budgets raised to the row's 4300 and 2250 px; the rhythm minimum set to the row's 16 px (tokens above, `verify.RHYTHM_MIN`, the passing fixture's gaps; the deep page's story headings keep `--rh-gap` under them). Re-measured with it, tallest per face at 412 / 1280: web fonts 4379 (rstr) / 2237 (groovebox), system fallback 4420 / 2312, Liberation Sans 4430 / 2317; over 4300 and 2250, so the budgets are 4470 and 2357 (tallest plus 40). The loops of rstr and groovebox reworded in plain words (bundle, rows, Fable, smoke, Done-when, script names), no fact, role or order changed; a line in each `notes.md`. rlx's loop is fetched and still has `bundle` and `row` (its loop.json lines 7, 9, 10), reported, not edited.

Checked: build, `check.py`, `check.py --site`, contrast, coverage (0 missing), `verify.py` 14 pages x 12 widths x 2 themes 0 failures (rhythm included). Builder's run: 256 tests, 253 pass, the 3 budget tests fail; after the fix all 256 pass. Looked at: rlx, rstr, groovebox briefs at 320, 412, 1024, 1920 in both themes (builder), at 412 and 1280 in both themes and the loop at 320 (fixer). Not checked: Safari, Firefox, real phones. Open: the budgets are above the row's 4300 and 2250 (fix line); at 320 px the loop's 328-unit drawing scrolls 36 px inside its frame, as on the deep page; rlx's loop still carries `bundle` and `row` (upstream, coverage.py lists them).

## 2026-11-28: R3 brief and deep dive

Pedro: the case pages are too long. Thin main chat Sonnet 5.5; fresh Opus 5.5 builder, reviewer, two fixers (template, brief wording).

- Built: `/work/<id>/` is now the brief (summary, four stats, role, three key decisions with trade-offs, first three shots, outcome with what is not measured, verdicts as titles, what this shows, links, a way into the deep dive) and `/work/<id>/deep/` is the full page with a Brief | Deep dive tab bar and a contents list. No script. Home, previous/next, method page and share image point to the brief. Own title, description and canonical per page. `coverage.py` covers both pages and reports internal wording on the brief (report only).
- Review: 2 majors (rstr length limit had 10 px margin and broke under font fallback; rlx brief showed mockups first with no labels), 5 minors (internal jargon in brief fields, tab focus ring, first stat at 1920, "03 / 13" count, "DEEPDIVE" spacing). All fixed. Brief limits are now 2685 px at 412 and 1560 px at 1280, tested in web fonts, system fallback and Liberation Sans; worst project is 21 px under. Real shots now come before mockups, mockups are tagged, labels shown. The jargon in rstr and groovebox brief fields was reworded (rows, bundles, Fable, APK, phases), no fact changed; each notes.md has a line.

Checked: build, `check.py`, `check.py --site`, contrast, coverage (0 missing), `verify.py` 14 pages x 12 widths x 2 themes 0 failures, 254 tests. Not checked: Safari, Firefox, real devices. Left: jargon in fetched fields (rlx decisions[4] "bundled", academy, wado-ryu) is upstream and reported, not fixed; groovebox tab bar wraps to two rows at 320 px; added height from later wording leaves little headroom. Whether the brief reads right is Pedro's call.

## 2026-11-28: first GitHub runs, rlx upstream fix

Thin main chat Sonnet 5.5; fresh Opus 5.5 fixer for the CI findings.

- The first Actions runs of the new workflow found what local runs had not: `.gitignore` had an unanchored `site/` rule that also ignored `tests/fixtures/check/site/`, so six tests failed on the runner (now `/site/`, fixtures committed); `verify.py` found an 81-character line in Academy's Problem section at 1280 px and wider that never showed locally (reading measure 32em to 30em, tables 38em to 35em, worst line 79 to 74 on the machine; the verify rule now also fails when a site font does not load and counts lines by overlapping boxes); three tests hard-coded `/usr/bin/google-chrome` (now Playwright's own Chromium); the print test needed pypdf, pypdfium2 and Pillow (installed by the workflow). One run failed at Deploy ("no artifact found" right after a successful upload; not repeated).
- Pedro: "fix rlx upstream". `apcanario/4rk4d3` `portfolio/case.toml`: `summary` moved above `[method]` (commit e81b881); the portfolio check passes it, rlx's own `tests/check.py` has 0 failures. X3 closed.

Checked: `verify.py` and the full suite pass on the runner (run 46130346373: only the rlx fetch failed). Not checked until the next run: the fetch of the fixed rlx folder, a run with no failure at all.

## 2026-11-28: R2 fully responsive

Pedro: the site is fully responsive, not phone-first with wider bands. Fresh Opus 5.5 builder, reviewer and fixer.

- Built: six width tiers (phone, small tablet, tablet, laptop, desktop, wide) in `design/theme.css`: fluid type (reading text 17 to 20 px, nothing under 11 px), content to 1440 px (1680 from 1920) with bands edge to edge, a two-column brief at laptop, a label column in the story, a two-column decisions grid, project rows on one line from 768 px, terrain scaled with readable labels, landscape shots spanning the column, headlines that never break mid-word. `tools/verify.py` now runs twelve widths (320, 360, 412, 560, 600, 768, 820, 1024, 1280, 1440, 1920, 2560) in both themes with new rules: reading measure, minimum text size, screenshot size, no broken words, sideways-scroll of any box, glyph collisions in a wrapped headline.
- Review: 3 majors (timeline rows misaligned at 1024 px and up; the method table scrolled sideways at tablet widths; the CV and about name collided with its own accent), 7 minors (habit columns, brief links crossing a divider, rules, headline rag, terrain gaps at 768+, totals touching, pager labels). All fixed, each new failure class given a verify rule.
- Also from the groovebox review: the landscape desk shot drawn at 260 px, and the case hero breaking "GROOVEBO / X" at 412 px.

Checked: 236 tests, `verify.py` 9 pages x 12 widths x 2 themes 0 failures, `check.py --site`, contrast, coverage 0 missing. Looked at by eye: the reviewer saw most pages at most tiers, not every page at every tier in both themes; the fixer looked at home, rlx, method, about and CV at most widths and the rest at selected widths. Not checked: Safari, Firefox, real tablets, widths above 2560, motion by eye. Weak spots left, by the builder's and reviewer's own account: type reads small at 2560, stat labels wrap to as many as five lines at 1920 and up, rules between method tiles stop at the content edge.

## 2026-11-28: C3 closed, `reference/` deleted

Thin main chat Sonnet 5.5; fresh Opus 5.5 builder, reviewer and fixer for `content/groovebox/`. Pedro approved reading `apcanario/groovebox` (read only) and the page was deployed from `main`.

- `content/groovebox/`: 12 decisions (6 needs work after review), 11 shots, 6 diagrams. Review: 4 major (claims only the design chat holds stated as fact, a false "builds nothing", two template findings sent to R2), 9 minor; all fixed except one (the "26 beats" figure, which the record supports; reason in notes.md). Claims the repo does not hold were removed on the same rule as RSTR and are listed in `content/groovebox/notes.md` for Pedro.
- `reference/current-site/` is deleted (45 files, kept in git history before this commit). Retired on purpose, with no replacement: its home intro (three sentences; the home is generated from `site.toml`), its method page text (the loop 01 to 06, the nine habits as worded, the Limits text and the figures 978, 321, 237 and 73; `/method/` is rebuilt from the projects' data and its habits are quoted from named fields), its about blurb (replaced by `site.toml [about]`), and rlx's "599 simulation checks" (not in rlx's record as such; the case folder's own figures stand). README and PLAN no longer point to it.

## 2026-11-27: Bundle 2, F3 and M1 built, C3 half

Thin main chat Sonnet 5.5. Per row a fresh Opus 5.5 builder, reviewer and fixer; `tools/fetch.py` got its own fresh review and fixer; a fresh Opus 5.5 agent reviewed screenshots of every page (412 and 1280 px, both themes, and the CV as A4), and a fixer applied its findings.

- F3: `tools/check.py` (48 rules; a failing fixture naming file and line and a passing one for each; `--site` scans the built output), `tools/gate.py` (a committed snapshot that fails is left out of the build and named), `tools/verify.py` (seven rules, 360 to 1440 px, both themes), `site.yml` wired (gate, tests, Playwright, `check --site` blocks the deploy; gate, tests and verify failures deploy and mark the run failed), `timeout-minutes: 20`. Review: 2 blockers and 4 majors (a failing test stopped the deploy; private terms printed in public logs; a NUL byte skipped the denylist; invalid UTF-8 crashed the gate), minors on look-alike spellings, motion and host detection; all fixed. X4 closed. Local snapshot of rlx fixed for X3 (`summary` moved to the top level); upstream fix still needed.
- fetch.py review (fresh agent): 1 blocker (symlinks copied: the runner's token file could have been committed and published), 3 majors (non-atomic swap, no timeout, no size cap), 4 minors; all fixed, 19 tests, a `check_folder` seam so a failing fetched folder keeps its old snapshot.
- C3, RSTR half: `content/rstr/`, 12 decisions (6 held, 6 need work), 13 shots, 5 diagrams, stats from the repo's own record. Review: 8 findings (reference text lost without a reason, wrong credit in one decision's evidence, two "held" verdicts without a later test, claims the repo does not hold, a rounded figure, two shots that did not show their caption); all fixed. The grv half was not started: read access to `apcanario/groovebox` was refused by the session's permission check and not worked around. `reference/` is not deleted.
- M1: `/method/` (rstr's loop, nine habits each quoted verbatim from a named field, side by side table with an empty ruled column for groovebox, limits computed), `/about/`, `/cv/` with a print stylesheet (one A4 page, 8.5 pt minimum, accent unclipped), `tools/coverage.py` extended to `site.toml` and `cv.toml`. References: four people are in `site.toml` unconfirmed with empty texts (the page was refused by the shell; a summary gave names, roles, links and one short quote each); nothing of them is in `site/`. Review: 3 majors (CV accent clipped in print, print text at 8 pt, the loop drawn was v1) and 5 minors; all fixed. Six tests broken by this bundle's content changes were rewritten to read fixtures or the data.
- Bundle review: the name breaking onto two lines with the accent touching a letter at 412 px (about, CV), the stacked method table showing a bare rule for the empty column, the orange block clipping the home headline in light, a bare number after NEEDS WORK, the rstr and wado-ryu screen strips cut mid-word at 1280 px. All fixed; see the fixer's entry below if any remains.

Checked: 232 tests, `check.py` 0 errors on all five folders, `check.py --site` and `verify.py` (8 pages, 5 widths, 2 themes) pass, contrast 0 failures, coverage 939 fields 0 missing, CV on one A4 page. Not checked: a run on GitHub (Playwright install, the gate, the live Pages URL), motion by eye, Safari and Firefox, groovebox, the reference texts, Pedro's look. F2, C1 and M1 stay open until he has looked.

## 2026-11-27: Bundle 1, F1 F2 C1 C2

Thin main chat Sonnet 5.5. Per row a fresh Opus 5.5 builder, reviewer and fixer; a fourth fresh Opus 5.5 agent reviewed screenshots of every page (412, 360, 320 and 1280 px, both themes), and a fifth fixed its findings.

- F1: `tools/build.py` (stdlib only, own markdown subset, no network), `templates/`, `.github/workflows/site.yml` (fetch, snapshot commits, tests, build, Pages deploy in one run; a failed fetch or push still deploys and marks the run failed after). Review: 9 findings (push/rebase failure skipping deploy, `*` in URLs, relative og:image, unclosed fences, removals not committed, tests needing pytest), all fixed.
- F2: `design/theme.css`, `design/fonts/` (Archivo variable, Space Mono, OFL), `tools/topo.py`, `tools/contrast.py`. Review: lines under the case hero text, a checker that measured tokens not uses, 70-82 KB of terrain per page, swell not proportional to distance; fixed (terrain 10-23 KB, 19 real contrast uses, orange cross given an ink edge at 2.64:1).
- C2: `tools/viz.py`, eight kinds. Review blocker: two wires shared a stem in the handbook's system diagram and showed an edge not in the data. Also text under 11 px, CJK width, orphan diagrams unvalidated, unknown keys; all fixed.
- C1: home and ten-part case page, `tools/coverage.py` (577 fields, 0 missing, 48 not shown with reasons, 1 data defect), provenance test. Review: 12 findings (insight dropped for an unknown section, heading order, wrapping gallery, numbering out of display order, http links, share image a rejected mockup); fixed.
- Bundle review: 5-peak home terrain crossed lines at full swell (test used 3 projects), a peak cut at 320 px, tables cut mid-word, case terrain cropped; fixed (per-group safe swell, labels kept inside, stacked rows below 560 px, whole terrain shown).

Checked: 149 tests, contrast 0 failures, brief 1.34-1.40 phone screens at 412 px, no off-site request, deterministic output. Not checked: a real Actions run and the live Pages URL (see the push entry), motion by eye, Safari and Firefox, dark-theme table screenshots, widths over 1920 px. F2 and C1 stay open until Pedro has looked.

Newest first. One entry per row: date, row, the models that ran, what was built, review findings and fixes, what was not checked.

## 2026-11-27: the CV page

Pedro: the CV should be included, and perhaps the references, on separate pages. Decided: `/cv/` is its own page, from the new `cv.toml` (drafted from his LinkedIn profile: nine roles, education, certificates), with the site's only print stylesheet. The references stay a band of `/about/`, quoted once on the home and named on the CV: three texts do not carry a page. Row M1 covers all three pages. A CV names employers, so `cv.toml` is exempt from the employer entries of the denylist.

## 2026-11-27: the handbook's folder, five featured, the stance line

Design chat, Fable 5.2, no agents.

- Pedro: the handbook is featured too, and its repo is idle, so its case study can be done now. `portfolio/` is in `apcanario/wado-ryu` (commit `0a01cab`), written by the method of `docs/CASE-PROMPT.md` from the hand-built page, his source pack and the repo as it stands: the story unchanged, nine decisions in review (five held, four that need work), five diagrams (pages from the app's routes, the scope gate, the edit rule, the phase loop, sources to file). New findings from the record: "offline after first load" was a constraint with no row in the plan (no service worker; an 11 MB first load); the plan stops at v57 and the README at v64 while the app is v73. Its CLAUDE.md lists the folder and gains a fifth rule to keep it true.
- All five projects are featured. `site.toml` gains the stance line, Pedro's wording: "Built for me. Shared with the world for free." It replaces "tested on one user: me" in the style reference, which is redrawn with five rows.
- Left out of the published decisions and given to Pedro as H5: third-party PDFs in the handbook's public repo.

## 2026-11-27: backlog readied for building

Pedro approved the style reference ("that's the style") and asked for the backlog to start building. The Queue is re-cut so each bundle ends with something he can open: bundle 1 a live site with the rlx and Academy case studies in the approved look (F1, F2, C1, C2); bundle 2 the other three cases written here for now, the checks, method and about (F3, C3, M1); bundle 3 the case prompt in grv, RSTR and the handbook (A1, A4). F1 now folds the fetch into one workflow with the build and deploy, because a commit made by a workflow starts no other workflow, so a separate fetch job would never publish what it fetched. RUN.md: the bundle's reply sends phone screenshots in both themes, and a visual row is not closed against Pedro's word.

## 2026-11-27: S2 the look, four featured, the degree

Design chat, Fable 5.2, no agents.

Pedro: RSTR is featured too; the site is brutalist Swiss in the style of Nike ACG, orange, off-black and off-white, with topographic elements, light and dark; an example JPG; and his studies are an MA in editorial and graphic design with a thesis in type design.

- PLAN §6 rewritten: three colours, both themes, one heavy grotesque with a width axis plus Space Mono, bands and rules, technical labels, verdict tags. This replaces the dark-only scheme and the one-accent-per-project rule. `docs/style-reference.jpg` is the example (home and a case brief on a phone, both themes, real numbers); `docs/reference/style/make-example.py` drew it, with the terrain as a height field and marching-squares contours.
- Research on the reference, text only: its history and voice (dry, tongue in cheek; a motto in the form of a spec line; lettered principles; a topographic print from 1991; orange as the identity's colour). I did not look at the posters themselves, so the layout is my reading of "brutalist Swiss" and of that voice, not a study of the originals. No mark of the brand is used.
- `site.toml`: four featured (Academy, grv, RSTR, rlx); education line. `docs/reference/profile.md` and the hand-built site's two mentions follow his wording.

Not checked: contrast of orange text at small sizes in both themes (F2 measures it); the example against the real posters.

## 2026-11-27: S1 the format, A1a rlx's folder, the profile

Design chat, Fable 5.2, no agents.

Pedro: define a page structure that shows the projects as case studies for a product strategist and orchestrator; research what works with interviewers; decide the format, how it is replicated and what each project must provide. Then his LinkedIn profile and earlier site as reference.

- Research (`docs/RESEARCH.md`): eight findings from hiring managers' accounts and two surveys, each with the decision it drove. The gap it exposed: outcome is the weakest part of all five projects.
- Format (`docs/CONTRACT.md`, PLAN §1, §5, §7): a brief that stands alone (result, role, four numbers, three key decisions with trade-offs, link), then Problem, Strategy, Product, Leadership, Orchestration, Where it went wrong, then Decisions in review, Outcome, What this shows and the evidence trail. New in `case.toml`: `summary`, `[outcome]` with a required `not_measured`, `[[orchestration]]`, `[[checks]]`, `[[decisions]]` (verdict, trade-off, evidence, insight, the section its insight shows in), `[[evidence]]`. New diagram kind `decision`. `site.toml` features three projects on the home.
- Replication (`docs/CASE-PROMPT.md`): one prompt, run in each project's repo, creates or refreshes the folder. A decision counts as held only if the record shows it surviving a later test.
- rlx's folder is in `apcanario/4rk4d3` (`portfolio/`, its row PF1) and is the reference; `examples/` is removed. Its test for shipped files needed `portfolio` added to what it leaves out.
- Profile (`docs/reference/profile.md`, `site.toml` draft, row R1): from the LinkedIn PDF and https://www.pedrocanario.info/. The degree is recorded as on LinkedIn, Graphic and Editorial Design; the hand-built site says type design.

Not checked: the format against a real reviewer; the LinkedIn posts' original authors.

## 2026-11-27: A2a connect the five repos

Pedro: `learning` is now public; connect all repos to fetch automatically. Built in the design chat (Fable 5.2), no agents, no independent review: A2 keeps that as open work.

Added: `tools/fetch.py` (blobless clone per source; `content/<id>/facts.json` from git; the repo's `portfolio/` folder replaces `content/<id>/` when its `case.toml` parses and carries the source's id; a failing source keeps what it had and the run exits 1 after the others), `.github/workflows/fetch.yml` (daily at 04:23 UTC, the Run button, and pushes that change the sources or the fetcher; one commit per changed project; no token). `sources.toml` lost its `kind` key and Academy's source is `apcanario/learning`. PLAN §3.2, §3.3 and the Academy decision updated.

Checked: a local run against the five public repos (256, 87, 1979, 28 and 44 commits; none has a `portfolio/` folder yet); a fixture repo with a folder (folder copied, a stale file in the old snapshot removed, files outside the folder not copied, a wrong id rejected). Not checked here: `check.py` and the denylist on fetched folders (they do not exist yet), and that no project repo was changed: none was.

## 2026-11-27: seed

Plan, contract, run rules, backlog, the worked example and the hand-built first version (`reference/current-site/`), designed in a Fable 5.2 chat. No code.
