# Bundle 14: build report (rows T2a, T2b, T2c, T2d)

10 Dec 2026. Builder: a fresh Opus 5.5 agent, unattended, in a shallow clone of `apcanario/portfolio` at 2885436. Nothing committed or pushed; the work is in the working tree for the main chat. No `content/` folder was edited. No text in Pedro's voice was written: the pilot fixture copies the pilot and `content/groovebox/` word for word, and `[outcome].use` is left absent.

## The switch between the shapes

A folder is in the **new shape** once its `case.toml` has `[[changes]]` or `[outcome].learned` (`check.new_shape`, `build.new_shape`, the same test; `tests/test_check.py` holds them equal). Otherwise it is read in the **old shape** and nothing the new shape adds fails it.

- Decided: the switch is the presence of a new key, not a version field. Why: a T3 row only has to write the new fields; it does not have to know a version number, and an old folder needs no edit.
- Rejected: a `shape = 2` key (one more field to get wrong, and the folder already says it by what it holds).

## T2a The fields (`docs/CONTRACT.md`, `tools/check.py`)

Built:
- `docs/CONTRACT.md` rewritten to the new shape: the pages it makes (five parts, the brief's cells), `case.toml` and `case.md` of the new shape, the words rule, and a closing section "The old shape" saying what an old folder holds and how the pages read it now.
- `tools/check.py`: `NEW_REQUIRED` (the old required keys less summary, `[role].state`, the outcome's evidence, not_measured and next, the timeline, orchestration, checks, evidence trail and `[shows]`; plus `[outcome].learned`), `OPTIONAL` keys (`outcome.use`, `outcome.learned`, `changes`) typed in both shapes, a call's keys (`title`, `key`, `text`) with the old ones (verdict, section, what, tradeoff, evidence, insight) allowed and never unknown.
- New rules: `changes.count` (two or three, warning), `changes.words` (50, warning), `md.shots` (six distinct shots, warning, both shapes), `tone.words` (TONE.md's list, warning, both shapes). `decisions.words` reads a call's `text` (45) in the new shape; `outcome.words` reads `learned` (40); `decisions.count` warns above four in the new shape; `md.words` warns above 250 (was 1,200; above 1,500 still fails) in both shapes. The old shape keeps its rules (6 to 12 decisions, two needs work, the fixed headings, diagram placement, not_measured).
- Fixtures: failing `tone-words`, `tone-words-md`, `changes-count`, `changes-words`, `outcome-words-learned`, `decisions-words-text`, `decisions-count-new`, `toml-required-learned`, `toml-required-call-text`, `md-shots`; passing `new-shape`, `new-shape-old-fields` (a new folder that keeps verdicts, evidence and not_measured "Nothing."), `new-shape-use`. Each failing fixture raises exactly its rule.
- `tests/test_check.py`: class `Shape` (TONE.md's list equals `check.TONE_WORDS`, parsed from TONE.md; whole-word matching; the builder and the check agree on the shape; an old folder with `use` stays old and clean). `test_no_folder_over_a_length_limit` replaced by `test_every_folder_builds_with_warnings_only`: it pinned the folders' words (it failed before this bundle on rstr's `decisions[1].what`, 29 words), which RUN.md forbids; the new one asserts 0 errors and that the soft rules only warn, on every folder.

Decided:
- `md.words` (250) and `md.shots` (6) apply to both shapes, as warnings: the row says "case.md has at most 250 words and at most six shots; above either check.py warns" without a shape, and old folders publish anyway.
- `tone.words` skips the fields no page shows (TONE_SKIP: verdict values, sources, cleared names, an old folder's evidence, trade-offs, insights, sections, not_measured, the evidence trail), so the warnings point at published text. It matches a word and its plural (`rows`, `verdicts`), whole words only.
- "failure (as a label)" is in the list as `failure`: a script cannot tell a label from a sentence, so it warns as a pointer. "negligence words in general" is no word and is not matched.
- `decisions.key` (exactly three) stays an error in both shapes.

Measured: `python3 tools/check.py`, the seven folders as fetched: 0 errors, 106 warnings (academy 15, groovebox 14, ram 22, rdr 9, rlx 16, rstr 16, wado-ryu 14): tone.words 63, image.phone 15, shows.sentence 8, md.words 7, md.shots 6, summary.words 2, why.pending 2, cleared.cited 1, decisions.words 1, kind 1. The pilot fixture: 0 errors, 3 warnings (outcome.words result 54 of 30, outcome.words learned 44 of 40, changes.words changes[0] 52 of 50): the pilot itself is over three limits, for row T3a.

Not checked: whether each tone.words hit is a real label (that is each folder's T3 row).

## T2b The pages (`templates/`, `tools/build.py`, `tools/viz.py`, `tests/`)

Built:
- The deep page in five parts, both shapes: What I got (What it is, result, use when present, the shots), The calls that shaped it (at most four: the key ones, then the first others, in the folder's order; title and one text), How it was built (`[role]`, the loop, the `case.md` text, then the dates and the repo's record), What changed along the way (`[[changes]]`), What I took from it (learned, next). A part with nothing is left off the page and the contents.
- An old folder in the same parts: its Product section under What I got, its "Where it went wrong" under the heading What changed along the way (`#what-changed`), its other sections as their own bands under How it was built (each title an h3; row R8's one-open-figure rule kept per section), its orchestration table and checks with its Orchestration section; its calls are four of its decisions, title and `what`.
- The brief: the opening cell is `why` then the result (old: summary); stats; three shots; an old folder's Who did what; The calls that shaped it (the three key calls); What I took from it (new) or What I got (old, its result); the deep-dive link.
- Removed from every page: verdict tags, the verdict bar (also `viz.render_verdicts` and its CSS, contrast entries and tests), the Held / Needs work ledger, "Not measured", "Where it went wrong" as a heading, the evidence trail, What this shows, the deep page's timeline, insights. The home's totals no longer count "decisions held / need work" (a verdict on a page). The stamp's middle word is Key, not the verdict.
- `tools/coverage.py`: the five parts, `shape_reason` and new NOT_SHOWN reasons for what left the pages, the new brief fields, `SHEET_NEW_MAX_WORDS = 200`.
- `tools/sheet.py`: the order rule takes the cells a shape has (`NEEDED` plus the optional ones in `ORDER`); its fixtures renamed `c-bar` to `c-learned`.
- `design/theme.css`: the brief's grid without the bar (an `end` area; a new-shape brief's shots take the full row from 1024 px), the calls and changes as `article.decision`, the record and Next as term-beside-value lists, the method's argument and lessons; the dead ledger, verdict, insight and limits rules removed; the header comments updated.
- The pilot fixture `tests/fixtures/pilot/content/groovebox/` (source archived as `2026-12-10-bundle14-pilot-fixture.md`), `tests/test_coverage.py` classes `Pilot` (fast) and `PilotBrowser` (Chrome), `NEW_DEEP_SCREENS = 9`.

Decided:
- **The new brief shows the three key calls as titles only** (each a link to the call on the deep page). Why: the 200-word brief cannot hold three texts. Measured on the pilot: 301 words with the texts, 198 with titles and no stamp. At the contract's limits (passage 60, result 30, stats about 32, three titles about 10, learned 40, three shot labels, head) a brief is about 185. Rejected: full texts (301); first sentences (about 227 on the pilot); dropping `why` from the brief (NARRATIVE.md still binds the opening passage, and row N2 put it first on both pages).
- **No stamp on a new-shape brief**: its ring repeats the first call's title, which the calls cell shows, and its words count against the 200. The old brief keeps it with Key in the middle.
- **No Who did what on the new brief**: the row's list is result, stats, three shots, the key calls, learned. `[role]` and the loop are on the deep page's How it was built.
- **`summary` is not shown in the new shape** (optional there): the result opens the pages. It stays the description tag when present.
- **What leaves the pages, by shape**: in the new shape `[[timeline]]`, `[[orchestration]]`, `[[checks]]`, `[[evidence]]` and `[shows]` are optional and shown on no case page (`[shows]` still feeds the home's tiles). For old folders the timeline and the evidence trail are not shown either; the orchestration table and checks stay with their Orchestration section (not a removed label).
- The repo's record (status, dates, repository, commits, head) moved from What this shows to the end of How it was built.
- A landscape shot that shares the new single strip with others was drawn 3 px under the column (the strip's edge rule took it): `theme.css` keeps the rule on such a strip at every width and gives the shot the rule's width back. Found by `tools/verify.py` on the pilot (rule shots, 320 to 1024 px); an old folder never had a landscape shot in a shared strip.
- `build.check_sections` (a decision's section must be a heading, else the build stops) is removed: it existed to place insights, and no page shows an insight. check.py still reports a bad section on an old folder (`decisions.section`).

Measured (pilot, web fonts, Playwright's Chromium, in both themes, the same in each):
- Brief: 198 words read from the folder (ceiling 200); 1491 px at 412 (budget 2561, ceiling 2600), 1218 px at 1280 (budget 1486, ceiling 1600).
- Deep page: 6038 px at 412, 6.6 screens of 915 (ceiling 9); 5846 px at 1280, 7.3 screens of 800 (the builder's ceiling there, 9); the deep-dive link counts 1,013 words (head, stats, the loop's labels and the record included).
- `tools/verify.py` on a site with the pilot in place of `content/groovebox/`: 18 pages x 5 widths x 2 themes, 0 failures (after the landscape fix; 4 before it).
- The seven old folders: briefs 187 to 269 words (ceiling 360); The calls that shaped it at 412 is 561 to 713 px (the ledger's old ceiling, 1,500, kept for it).

Screenshots (not in the repo): `/home/claude/shots/pilot-brief-412-dark.png`, `pilot-brief-1280-dark.png`, `pilot-deep-412-dark.png`, `pilot-deep-1280-dark.png`.

Not checked: the old folders' pages by eye (only by the tests and verify.py); light-theme screenshots (measured only); widths other than verify.py's five for the pilot.

## T2c The case prompt (`docs/CASE-PROMPT.md`, `docs/RESEARCH.md`)

Built: the prompt now carries the RULE line after its clone line (RUN.md requires it; the old prompt had none), names `docs/TONE.md` as required reading first, with CONTRACT, NARRATIVE and the pilot; step 2 keeps the sourcing rule ("every number, date, name and quote comes from the record ... nothing is rounded up") and adds "tone changes what is chosen and how it is said, never the facts"; step 3 asks for four calls (three key, 45 words, no label) and two or three changes of course (50 words, ending in what changed) and sends build-process lessons to /method/; step 4 asks for result, learned, next, and leaves `use` to Pedro word for word; step 7's reply lists the calls, the changes, the process lessons and what only Pedro can write. Gone: "go looking for the ones that did not", "held only if", "6 to 12, at least two that need work", the not_measured field. `docs/RESEARCH.md` has a dated note under "The gap this exposed": superseded by TONE.md, the paragraph kept as written.

Decided: the prompt names the previous version by its commit (2885436), as archive files are not edited.

Not checked: the prompt run in a project repo (Bundles 15 to 21 do that).

## T2d Method (`/method/`)

Built: the page opens under its name on `One way of building, one common tool, N products in different fields.` (N computed: the projects with a case study, 7 today; the fixed words are `build.UI`). "Limits" (each project's not_measured and needs-work count) is gone. What the process learned is a band from `site.toml` `[[lessons]]` (`title`, `text`, `from` = a project id with a case study; `build.check_lessons` stops the build on a row without one). `site.toml` holds `lessons = []` with a comment: no lesson was written or moved by this chat. With an empty list the band is left out; `tests/test_pages.py` builds it from a one-row list to check it, and coverage lists the empty list as "not shown, no lesson has moved yet".

Rejected: showing the band with a heading and nothing under it (an empty band); writing lessons from the pilot's "What left the page" list (they are not in Pedro's words or a project's, and T3 rows move them).

## BACKLOG

Rows T2a to T2d marked BUILT 10 Dec with a one-line state each. The Next line is not changed (the main chat moves it).

## Checks

- `python3 tools/check.py`: exit 0; 7 folders, 0 errors, 106 warnings.
- `python3 tools/build.py`: exit 0.
- `python3 tools/check.py --site site`: 0 errors, 0 warnings.
- `python3 tools/coverage.py site`: 1597 fields, 656 shown, 941 not shown with a reason, 0 missing.
- Fast suite: 374 tests, OK (60 skipped).
- Browser suite (`BROWSER_TESTS=1 python3 -m unittest discover -s tests`, Playwright's Chromium): 374 tests, OK, none skipped, 646 s. The first full run failed two tests still written for the ledger and the old anchors (`Browser.test_the_ledger_closed_within_its_height`, `Landing.test_the_links_followed`); both were rewritten to the five parts and the final run passed.
- `python3 tools/verify.py` on the final build: 18 pages x 5 widths x 2 themes, 0 failures; on the site with the pilot in place of groovebox, 0 failures.

## For the main chat and Pedro

- The pilot is over three of the contract's limits (result 54 of 30 words, learned 44 of 40, the first change 52 of 50) and its third change of course does not yet end in what changed (the bracket is Pedro's). Row T3a.
- `site.toml`'s habits quote decisions' insights and other old fields of rlx, academy, wado-ryu and rstr (`from = "rlx / decisions[1].insight"` and others). When a T3 row removes those fields, `build.check_habits` stops the build. Each T3 row must move or re-source the habits that quote its folder.
- The new-shape brief at 1280: the three shots take the left two thirds of their row, the right third is blank (no rule flags a blank beside, only under). A look call.
- `viz.render_verdicts` was removed with its tests; `tools/verify.py` still names `viz-verdicts` in a list of drawings to measure (harmless, no page draws one).

## Fixes after review (10 Dec 2026)

The review (`2026-12-10-bundle14-review.md`, verdict FIX, nothing blocking). The coordinator's nine items, each one:

1. **Titles-only key calls**: kept as built. Proposed row P-brief-calls added to `docs/BACKLOG.md`, with the options (titles only, `why` off the brief, a higher cap, shorter call texts in T3) and the figures (301 words with texts, 198 without). The T2b row and CONTRACT.md now say it is a builder's choice waiting on that row; "spec change by the builder" is gone.
2. **File names and hashes on the new deep page**: a new-shape page prints no diagram `source` line and no Head hash (`build.diagram_html(sources=False)`; coverage lists both as not shown with the reason). Repository, commits and the dates stay. Measured after: the pilot's deep page reads 983 words (1,013 before). By part: head 85, contents 29, What I got 173 (What it is 34, result 54, six shot captions), calls 141, How it was built 378 (the loop's figure 204, `[role]` 80, the record 17, the pilot's text), What changed 120, What I took 49. The pilot's own text is about 430; the rest is the loop's role descriptions and caption, `[role].ai` and `stack`, `line` and the captions. Nothing of Pedro's or the pilot's text was cut. Proposed row P-deep-words.
3. **Old "What I took from it" held only `next`**: the part is now left off an old folder (it has no `learned`); its `next` is shown on no page (coverage: "an old folder has no learned, and a plan alone is not What I took from it"). In the new shape `next` keeps its own label, Next, inside the part. CONTRACT.md says so.
4. **The 1280 blank beside the new brief's shots**: from 1024 px a new-shape brief's three shots share the whole row (`theme.css`). New `tools/sheet.py` rule `beside` (at 1280: no cell leaves more than BESIDE_MAX, 160 px, blank to the right of its images and drawings), failing fixture `tests/fixtures/sheet/fail-beside/`, the other sheet fixtures' drawings widened so each breaks only its own rule; `PilotBrowser.test_the_sheet_rules_hold` runs every sheet rule on the pilot at 412, 1024 and 1280. Measured: the pilot's shots row left 472 px at 1280 and 224 at 1024 before, under 50 after; the old briefs leave at most 48 (Who did what's chain). The pilot brief at 1280 is 1428 px (1218 before: the shots are larger), under the 1600 ceiling.
5. **PLAN §5**: a dated T2a note under its list of required diagrams; Proposed row P-diagrams.
6. **Brief budgets**: re-measured in Playwright's Chromium, tallest of "as they are" and "passages in" plus 40, per face, each shape apart. Old shape (`BUDGETS`): web 2136 / 1295 / 1290, system 2155 / 1291 / 1287, Liberation 2162 / 1297 / 1292 at 412 / 1024 / 1280. New shape (`NEW_BUDGETS`, the pilot): web 1531 / 1346 / 1468, system 1526 / 1324 / 1465, Liberation 1531 / 1329 / 1470. `budget_for` picks the table by the folder's shape. The comment records the measures.
7. **Fixtures at the limits**: passing `tests/fixtures/check/pass/new-shape-at-limits/` (a call's text 45 words, a change 50, learned 40, result 30, case.md 250 words, six shots); failing `fail/md-words-new/` (case.md 251 words). The other limit-plus-one fixtures were there already.
8. **Builder-composed stat labels**: recorded in a new file, `2026-12-10-bundle14-pilot-fixture-notes.md` (the earlier archive file is not edited), and in the fixture's own `notes.md`.
9. **Leftover names**: the `.timeline`, `.evidence` and `#timeline` rules and the `#outcome` / `#what-this-shows` selectors removed from `theme.css`; its "decisions and verdicts" header renamed; `viz-verdicts` gone from `tools/verify.py` (and its comments). The contents grid at 412: an odd last part now takes the whole row, so five parts leave no empty sixth cell.

Checks after the fixes:
- `python3 tools/check.py`: exit 0; 7 folders, 0 errors, 106 warnings (unchanged).
- `python3 tools/build.py`: exit 0. `python3 tools/check.py --site site`: 0 errors, 0 warnings.
- `python3 tools/coverage.py site`: 1597 fields, 649 shown, 948 not shown with a reason, 0 missing.
- Fast suite: 375 tests OK (61 skipped). Browser suite (`BROWSER_TESTS=1`): 375 tests OK, none skipped, 649 s.
- `python3 tools/verify.py`: 18 pages x 5 widths x 2 themes, 0 failures; the pilot variant, 0 failures.
- Pilot, both themes: brief 1491 px at 412, 1428 at 1280, 198 words; deep page 5925 px at 412 (6.5 screens), 5738 at 1280. Screenshots regenerated in `/home/claude/shots/` (dark, 412 and 1280).

Not checked: light-theme screenshots by eye; the old folders' deep pages by eye after the What I took change (by the tests and verify.py only).
