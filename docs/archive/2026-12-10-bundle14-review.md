# Bundle 14: fresh review (rows T2a, T2b, T2c, T2d)

10 Dec 2026. Reviewer: a fresh Opus 5.5 agent that did not see the build. Read the working tree of `/home/claude/portfolio` (uncommitted changes on 2885436). Nothing fixed, committed or pushed; this file is the one file written. The builder's report (`2026-12-10-bundle14-build-report.md`) was read only after the findings below were formed.

## What was run

- `python3 tools/check.py`: exit 0; 7 folders, 0 errors, 106 warnings (tone.words 63, image.phone 15, shows.sentence 8, md.words 7, md.shots 6, summary.words 2, why.pending 2, cleared.cited 1, decisions.words 1, kind 1).
- `python3 tools/check.py tests/fixtures/pilot/content/groovebox`: 0 errors, 3 warnings (result 54 of 30 words, learned 44 of 40, changes[0] 52 of 50).
- `python3 tools/build.py`: exit 0. `python3 tools/check.py --site site`: 0 errors, 0 warnings.
- Fast suite: 374 tests, OK (60 skipped), 48 s.
- `git diff -- content`: empty. No existing file under `docs/archive/` changed.
- The removed test `test_no_folder_over_a_length_limit`, run at HEAD in a temporary worktree (removed after): it already failed there (rstr `decisions[1].what`, 29 words).
- Own Playwright render (Playwright's Chromium, web fonts), screenshots in `/home/claude/shots/review/` (not in the repo): the pilot site (built in `/tmp` with the fixture in place of `content/groovebox/`) and the old rstr and wado-ryu pages, 412 and 1280, both themes measured, dark looked at.
  - Pilot brief 1491 px at 412, 1218 at 1280; pilot deep 6038 px at 412 (6.6 screens), 5846 at 1280. Same in both themes. No sideways scroll.
  - Old rstr brief 1998 / 1169, deep 14330 / 11638; old wado-ryu brief 1957 / 1179, deep 11701 / 9968.
- A scan of the visible text of every built page for the removed labels.

Not run: the browser tier (`BROWSER_TESTS=1`) and `tools/verify.py`. My own measurements match the builder's figures to 2 px, so I did not doubt the claim. Not looked at: light-theme screenshots; widths other than 412 and 1280; ram, rdr, rlx, academy pages by eye (rstr and wado-ryu only, and wado-ryu only by measure).

## Row by row

**T2a.** Each new rule (changes.count, changes.words, md.shots, tone.words, a call's text at 45, learned at 40, case.md at 250, the new required keys) has a failing fixture that fires the rule at the expected line (limit plus one), and `pass/new-shape` passes with no warning. `check.new_shape` and `build.new_shape` are the same test, and `tests/test_check.py` holds them equal. The seven folders check with warnings only. An old folder keeps every old rule, and nothing new fails it. Met.

**T2b.** Deep page in the five parts, in order, in both shapes. No verdict tag, verdict bar, Held/Needs work ledger, "Not measured", "Where it went wrong" heading, evidence trail, "Decisions in review" or "Limits" label on any built page. "verdict", "verified", "the record" remain only inside old `case.md` text and diagram captions (content, for the T3 rows). The pilot is within budget in both themes at 412 and 1280. The pilot brief is 198 words. Met, with the deviation in finding 1.

**T2c.** The RULE line comes right after the clone line. TONE.md is named first as required reading. "go looking for the ones that did not" and "held only if" are gone. The sourcing rule is kept. The RESEARCH.md note is dated and says the paragraph is superseded. Met.

**T2d.** The page opens on "One way of building, one common tool, 7 products in different fields." (N computed). "Limits" is gone. `[[lessons]]` is read from site.toml, empty, so no band shows. No lesson was invented. No "not measured" list. Met.

**Hard rules.** The pilot fixture is a faithful copy: `why`, result, learned, the four calls, the three changes and the case.md paragraphs are byte-for-byte substrings of the pilot, and the shot titles are content/groovebox's. `use` is absent. BACKLOG rows are marked BUILT and the Next line is unchanged. No change under content/.

## Findings

1. **SHOULD-FIX · T2b · The brief shows the key calls as titles only, against the row's wording.** The row says "Brief: result, stats, three shots, the three key calls, learned". TONE.md says a call is "two or three sentences". The builder cut the texts to stay under 200 words (301 with texts, 198 without) and wrote the change into CONTRACT.md and the BACKLOG row as "Spec change by the builder". The conflict is real: the row's own lists cannot fit in 200 words. But which side gives (titles only, `why` off the brief, a higher cap, or shorter call texts in T3) is Pedro's decision (RUN.md: "decisions only Pedro can make" are Proposed rows). On the brief, a title such as "No samples." carries no call and no cost. Change: log a Proposed row naming the options, and show the measured 198 / 301. Keep titles-only until Pedro decides.

2. **SHOULD-FIX · T2b (TONE.md rules 7 and the length table) · The new-shape deep page still shows file names, commit hashes and repo-record detail, and runs to 1,013 words.** Under FIG. 01 on the pilot's How it was built: "Source: docs/RUN.md §1 to §6 and CLAUDE.md, read at 5df76e7 on 29 Nov 2026; thirteen parts from PARTS in tools/smoke.py (RUN.md §1 lists twelve, no kick)". After the text: Repository, Commits 654, First/Last commit, "Head 47e684f". TONE rule 7: "No row codes, file names, 'the record', no process words". This works as a residual evidence trail. The page's word count is 1,013 (the deep-dive link says so) against TONE's "about 450, 600 at most". The excess is the loop's eight role descriptions, `[role].ai` and `stack`, the source line and the record list, on top of the pilot's roughly 430 words. Change: in the new shape, do not print a diagram's `source` and drop "Head" (and consider the commit list). Then either bring the page toward 600 words or record the gap for Pedro. The row checks only screens (6.6 of 9 passes), so this does not block.

3. **SHOULD-FIX · T2b · On old folders, "What I took from it" holds only `next`.** All seven old deep pages show "What I took from it" over "Next …", for example rstr's "A design chat on the signature look (R40). Then phase 2 …" and wado-ryu's "Nothing planned." A plan under the heading for what was learned misreads, and rstr's carries a row code. CONTRACT.md says "A part the case has nothing for is left off the page". An old folder has no `learned`. Change: on an old folder, leave the part off (or show Next under a Next label inside How it was built). Do not relabel a plan as a lesson.

4. **SHOULD-FIX · T2b (look) · The new brief at 1280 has a blank right third in the shots row.** Seen in `pilot-brief-1280-dark.png`: three shots fill about 2/3, and the right about 460 px is empty. The old brief puts Who did what there, and the new shape removed that cell. The builder flagged it. `tools/sheet.py`'s blank rule measures only vertical blank, so no test catches it. Change: let the shots fill the row at 1280 (four shots or wider frames), or set What I took from it beside them. It is Pedro's look, but the gap is a layout fault, not a taste call.

5. **SHOULD-FIX · T2a · PLAN §5 still requires an `ia` sitemap and a decision tree in every project. The new contract and prompt drop both.** CONTRACT.md: "The new shape requires one `loop` … `ia`, if there is one". CASE-PROMPT.md no longer asks for `ia` or a decision tree. PLAN.md §5 ("Every project carries at least: one `sitemap` named `ia` …, one `decision` tree …, one `loop`") is not annotated, although the builder annotated other PLAN lines. The drop follows from the five parts, which have no place for them, but the row does not say it. Change: add a dated T2a note under that PLAN §5 line, and list it for Pedro as a consequence of the row.

6. **NIT · T2b · The brief height budgets are now loose and their derivation is stale.** `BUDGETS` (412: 2561) is "the tallest brief measured plus 40". Briefs are now 1491 to 1998 px at 412, so a new brief can grow by more than 1,000 px before a test fails. The row asks only for the nine-screen deep budget, which is in place and scales correctly. Change: re-measure (tallest plus 40) or add a new-shape brief budget. Note it in the comment.

7. **NIT · T2a · The passing fixtures do not sit at the limits.** `pass/new-shape` has an 8-word call, 15-word learned, 10-word change, 43-word case.md and 2 shots. The failing fixtures are at limit plus one, so a `>=` slip would go unseen. Change: add a `new-shape-at-limits` pass fixture (45, 50, 40, 250 words, six shots), as `fields-at-limits` does for the old shape.

8. **NIT · T2b · Three of the pilot's stat labels are assembled by the builder from the pilot's sentences**, for example "errors the reviewers caught before they reached me". They are first person, so they are near Pedro's voice, but each is a rearrangement of a pilot sentence and names its source. Acceptable for a fixture. T3a should take the labels from Pedro or the live folder.

9. **NIT · T2b · Dead names remain.** `design/theme.css` keeps the `.timeline` rules (lines about 581 to 586) and a "decisions and verdicts" header. `tools/verify.py` still names `viz-verdicts` (the builder's report says so). The pilot's contents grid at 412 has an empty sixth cell. Change: remove them in passing.

Not findings (judged allowed):
- The removal of `test_no_folder_over_a_length_limit`: it already failed at HEAD on content fetched after it was written, and it pinned the folders' words (RUN.md: no test pins a figure that moves with content). Its replacement asserts warnings-only on every folder.
- Taking the timeline and the insights off the pages: T2a says an old folder's calls show `what` and "the rest not shown", and T2b fixes the deep page as five parts, none of which holds a timeline.
- Dropping the stamp and Who did what from a new brief: they are not in the row's list of brief contents.

## Builder's report against what I measured

Every figure in the report matches mine: 106 warnings by rule, pilot 198 words, 1491 / 1218 / 6038 / 5846 px, 374 tests OK, 0 site warnings. Its claim about the removed test is true (it failed at HEAD). The report raises the 1280 blank and the pilot's three over-limit fields. It does not raise findings 2 (it mentions 1,013 words but not TONE's 600 or the file names), 3, 5, 6 or 7. It says the old folders were not looked at by eye. I looked at rstr: finding 3 is what eyes on it show.

## Verdict

**FIX.** No BLOCKING item: every row's done-when holds. SHOULD-FIX: 1 (titles-only brief to Pedro as a Proposed row), 2 (file names, hashes and length on the new deep page), 3 (old "What I took from it" holds only Next), 4 (1280 blank third), 5 (PLAN §5 versus the new contract on `ia` and the decision tree).
