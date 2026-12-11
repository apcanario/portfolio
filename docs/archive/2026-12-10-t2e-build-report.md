# Row T2e: build report

10 Dec 2026. Builder: a fresh Opus 5.5 agent, unattended, in `/home/claude/portfolio` (working tree on 052bcba). Nothing committed or pushed. No file under `content/` edited (`git diff -- content` is empty). The pilot fixture was not edited either: no text of Pedro's or the pilot's was cut or reworded. Figures in full: `2026-12-10-t2e-measurements.md`.

## (1) P-brief-calls: the brief shows each key call's title and text

Built:
- `tools/build.py` `brief_body`: the new-shape brief shows each of the three key calls as its title (a link to it on the deep page) and its `text`, whole, as the old brief does with `what`.
- `tools/coverage.py`: `SHEET_NEW_MAX_WORDS` 200 to 300; a key call's text is now checked on the brief in both shapes; `brief_fields` lists it.
- `tests/test_coverage.py`: `Pilot.test_the_brief_is_the_new_one` checks the three texts, whole, in order. `NEW_BUDGETS` re-measured, tallest plus 40 per face: web 1769 / 1486 / 1570, system 1764 / 1464 / 1567, Liberation 1769 / 1469 / 1572 at 412 / 1024 / 1280. The comment records the measures. Old-shape `BUDGETS` not touched (the old brief did not change).
- `docs/TONE.md` brief line: about 300 at most. `docs/CONTRACT.md`, `docs/PLAN.md` §7 and `docs/CASE-PROMPT.md` step 3 say the same.

Measured: pilot brief 296 words (198 before); 1729 px at 412, 1446 at 1024, 1530 at 1280.

Decided:
- The ceiling is 300, not "about 300" as a range: the pilot fits (296). Why: a test needs a number, and 300 is Pedro's figure.
- "Short" in Pedro's pick ("Titles plus short text") is read as the call texts being short, not as the page cutting them. Why: the brief shows the whole `text` (45 words at most), and a cut text would be a sentence he did not approve. At every field's limit a brief would come to about 320 words, over 300, so `CASE-PROMPT.md` asks the T3 writer to keep the key calls short. Rejected: rendering only the first sentence (that would cut his text, and the earlier measure put it at about 227 words, which needs no 300 cap).

## (2) P-deep-words: the loop by names only, `[role]` shortened

Built:
- `tools/viz.py`: mode `"names"` of `render`. A loop is drawn as the chain of its roles' `who` (row R6's drawing) at the phone width (NARROW, `viz-n`) and the wide width (WIDE, `viz-w`), class `viz-names` (not `viz-chain`, so the brief's chain height rule stays the brief's). Its desc is the names. Any other kind draws as in `"full"`.
- `tools/build.py`: `diagram_html(..., names=True)` on a new-shape page; `[role]` shows `ROLE_NEW = ("me",)` on a new-shape page, `ROLE_OLD` (me, ai, stack, state) on an old one.
- `tools/check.py`: `role.ai` and `role.stack` join `OLD_ONLY` (optional in the new shape, typed when present). Passing fixture `tests/fixtures/check/pass/new-shape-role-me/`.
- `tools/coverage.py`: new reasons `role (new shape)` and `loop jobs (new shape)`; the pilot's `role.ai`, `role.stack` and the loop's jobs are listed as not shown with that reason.
- Tests: `tests/test_viz.py` class `NamesMode` (both widths, names only in order, no job or order number, desc, the same bytes twice; other kinds as full; a bad loop still fails). `Pilot.test_the_deep_page_is_five_parts` checks `[role]` shows Me alone and the loop draws the names and no job.

Measured: the pilot's deep page counts 765 words on its Deep dive cell (983 before); 4994 px at 412 (5.5 screens), 5029 at 1280. The loop's figure fell from 208 to 49 words, `[role]` from 80 to 21.

Decided:
- Names only by drawing the existing chain, not by the old column of boxes without jobs. Why: row R6 removed that column as "mostly empty boxes"; the chain is already Pedro's look on the brief.
- `[role]` keeps `me` only. Why: the contract needs what he owned; the loop's names say what the models did (`ai`), and `stack` is not asked for anywhere in TONE.md. Both stay in the folder. Rejected: keeping `stack` (26 more words; a stack line is process detail TONE rule 7 sends away).
- The page is 765, not 700. The remaining words that are not the pilot's story: the head and contents (about 120, of which `why` and the stats are his), the loop's caption (31), the repo's record (17). Not cut: the caption is the diagram's text, and the record and contents were not in Pedro's pick. If he wants nearer 700, the record list is the next candidate (his call).

## (3) P-diagrams: the loop only

`docs/PLAN.md` §5 now says every project carries one `loop` and every other diagram is optional; the old requirement (ia sitemap, decision tree, system) is kept as what an old folder holds until its T3 row. `docs/CONTRACT.md` (diagrams section), `docs/CASE-PROMPT.md` (step 2) and `docs/TONE.md` (length row) say the same. No code change: `check.py` already required only the loop in the new shape (row T2a).

## Backlog

Row T2e marked BUILT with its figures. The Proposed rows P-brief-calls, P-deep-words and P-diagrams were already gone from Proposed (the main chat moved them on 10 Dec); T2b's line about P-brief-calls now says it was answered by T2e. The Next line is not changed.

## Checks

- `python3 tools/check.py`: exit 0 (7 folders, 0 errors). Pilot: 0 errors, the same 3 warnings as before (result 54 of 30, learned 44 of 40, changes[0] 52 of 50; for T3a).
- `python3 tools/build.py`: exit 0. `python3 tools/check.py --site site`: 0 errors, 0 warnings.
- `python3 tools/coverage.py site`: 1597 fields, 649 shown, 948 not shown with a reason, 0 missing. The pilot (Pilot test): 0 missing.
- Fast suite: 378 tests OK (61 skipped).
- Browser suite (`BROWSER_TESTS=1`): 378 tests OK, 701 s. Includes the pilot within the new budgets at 412 and 1280 in both themes and the sheet rules at 412, 1024 and 1280.
- `python3 tools/verify.py`: 18 pages x 5 widths x 2 themes, 0 failures; the same on the site built with the pilot in place of groovebox, 0 failures.
- Screenshots: the pilot's brief and deep page at 412 and 1280, dark and light, in `/home/claude/shots/` (list in the measurements file). Looked at by this builder: dark at 412 and 1280. The calls read as title and text in three columns at 1280; the chain sits under `Me` at both widths.

## Not checked

- Light screenshots by eye (taken and measured, not looked at).
- The chain at 1280 draws its 700 units at 12 px labels in a wider column; whether it reads small is Pedro's look.
- Old-shape pages by eye (by the tests and verify.py only; their code path did not change).
- `docs/CHANGELOG.md`: left to the main chat.
