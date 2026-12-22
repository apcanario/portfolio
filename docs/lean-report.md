# Lean report: portfolio

Measured 2026-12-22. Stack: TypeScript/JavaScript, Python. This report changes no code; the test gate proves each deletion.

Excluded: `tools/vendor/*` (pinned copies of the toolkit), `content/*` (fetched copies of the projects' folders) and `tests/fixtures/*` (test data); the tool itself leaves out `docs/`. Command, after `npm ci`: `python3 lean/report.py . --exclude 'tools/vendor/*' --exclude 'content/*' --exclude 'tests/fixtures/*'` (toolkit `lean/`). **Read "Checked by hand" before the table: most flagged lines are false.**

Tools: knip 6.53.0, jscpd 5.4.3, size-limit 14.3.0, ruff 0.17.6 (F401, F811, F841), vulture 2.16, deptry 0.25.1 (only those that fit the stack).
Duplication threshold: the jscpd default, a clone of at least 5 lines and 50 tokens (mild mode, no percent limit).

## Findings

priority = (impact + risk) x (6 - effort). Each score is 1 to 5, set by rule for the kind of finding. Risk is the harm of keeping the code.

| what | where | lines | impact | risk | effort | priority |
|---|---|---:|---:|---:|---:|---:|
| unused class 'Browser' (60% sure) | tests/test_coverage.py:689 | 508 | 5 | 3 | 2 | 32 |
| unused class 'R3' (60% sure) | tests/test_brief.py:103 | 405 | 5 | 3 | 2 | 32 |
| unused class 'R8' (60% sure) | tests/test_brief.py:540 | 145 | 4 | 3 | 2 | 28 |
| unused class 'Coverage' (60% sure) | tests/test_coverage.py:210 | 112 | 4 | 3 | 2 | 28 |
| unused class 'Passage' (60% sure) | tests/test_coverage.py:93 | 105 | 4 | 3 | 2 | 28 |
| unused class 'Landing' (60% sure) | tests/test_brief.py:737 | 103 | 4 | 3 | 2 | 28 |
| unused class 'C1Fixes' (60% sure) | tests/test_build.py:320 | 103 | 4 | 3 | 2 | 28 |
| unused class 'Markdown' (60% sure) | tests/test_build.py:79 | 101 | 4 | 3 | 2 | 28 |
| unused class 'PassageBrowser' (60% sure) | tests/test_coverage.py:1243 | 93 | 3 | 3 | 2 | 24 |
| unused class 'Browser' (60% sure) | tests/test_viz.py:1059 | 93 | 3 | 3 | 2 | 24 |
| unused class 'Routing' (60% sure) | tests/test_viz.py:758 | 93 | 3 | 3 | 2 | 24 |
| unused class 'Swell' (60% sure) | tests/test_theme.py:303 | 90 | 3 | 3 | 2 | 24 |
| unused class 'Gate' (60% sure) | tests/test_ledger.py:33 | 84 | 3 | 3 | 2 | 24 |
| unused class 'Pilot' (60% sure) | tests/test_coverage.py:1380 | 83 | 3 | 3 | 2 | 24 |
| unused class 'Content' (60% sure) | tests/test_check.py:463 | 82 | 3 | 3 | 2 | 24 |
| unused class 'Fixtures' (60% sure) | tests/test_sheet.py:96 | 79 | 3 | 3 | 2 | 24 |
| unused class 'Print' (60% sure) | tests/test_pages.py:526 | 74 | 3 | 3 | 2 | 24 |
| unused class 'Openings' (60% sure) | tests/test_check.py:118 | 71 | 3 | 3 | 2 | 24 |
| unused class 'Ring' (60% sure) | tests/test_viz.py:578 | 70 | 3 | 3 | 2 | 24 |
| unused class 'Peaks' (60% sure) | tests/test_theme.py:66 | 66 | 3 | 3 | 2 | 24 |
| unused class 'Frame' (60% sure) | tests/test_viz.py:241 | 65 | 3 | 3 | 2 | 24 |
| unused class 'BriefMode' (60% sure) | tests/test_viz.py:400 | 65 | 3 | 3 | 2 | 24 |
| unused class 'ContentsGrid' (60% sure) | tests/test_brief.py:868 | 64 | 3 | 3 | 2 | 24 |
| unused class 'Gate' (60% sure) | tests/test_check.py:359 | 64 | 3 | 3 | 2 | 24 |
| unused class 'Every' (60% sure) | tests/test_pages.py:445 | 62 | 3 | 3 | 2 | 24 |
| unused class 'PilotBrowser' (60% sure) | tests/test_coverage.py:1472 | 61 | 3 | 3 | 2 | 24 |
| unused class 'ContentIsData' (60% sure) | tests/test_build.py:202 | 59 | 3 | 3 | 2 | 24 |
| unused class 'Chain' (60% sure) | tests/test_viz.py:511 | 58 | 3 | 3 | 2 | 24 |
| unused class 'Uses' (60% sure) | tests/test_theme.py:474 | 57 | 3 | 3 | 2 | 24 |
| unused class 'Ringed' (60% sure) | tests/test_theme.py:755 | 50 | 3 | 3 | 2 | 24 |
| unused class 'Confirmed' (60% sure) | tests/test_pages.py:159 | 46 | 3 | 3 | 2 | 24 |
| unused class 'Words' (60% sure) | tests/test_sheet.py:44 | 45 | 3 | 3 | 2 | 24 |
| unused class 'Gate' (60% sure) | tests/test_gate.py:33 | 43 | 3 | 3 | 2 | 24 |
| unused class 'Weight' (60% sure) | tests/test_theme.py:401 | 42 | 3 | 3 | 2 | 24 |
| unused class 'Built' (60% sure) | tests/test_ledger.py:188 | 39 | 3 | 3 | 2 | 24 |
| unused class 'EdgeCases' (60% sure) | tests/test_viz.py:314 | 39 | 3 | 3 | 2 | 24 |
| unused class 'Provenance' (60% sure) | tests/test_coverage.py:419 | 38 | 3 | 3 | 2 | 24 |
| unused class 'StanceClear' (60% sure) | tests/test_theme.py:674 | 36 | 3 | 3 | 2 | 24 |
| unused class 'EveryFile' (60% sure) | tests/test_viz.py:958 | 35 | 3 | 3 | 2 | 24 |
| unused class 'Unconfirmed' (60% sure) | tests/test_pages.py:118 | 34 | 3 | 3 | 2 | 24 |
| unused class 'Geometry' (60% sure) | tests/test_viz.py:362 | 34 | 3 | 3 | 2 | 24 |
| unused class 'UnknownKeys' (60% sure) | tests/test_viz.py:920 | 34 | 3 | 3 | 2 | 24 |
| unused class 'Robust' (60% sure) | tests/test_check.py:321 | 33 | 3 | 3 | 2 | 24 |
| unused class 'Passes' (60% sure) | tests/test_check.py:66 | 33 | 3 | 3 | 2 | 24 |
| unused class 'CVPage' (60% sure) | tests/test_pages.py:406 | 33 | 3 | 3 | 2 | 24 |
| unused class 'NamesMode' (60% sure) | tests/test_viz.py:473 | 33 | 3 | 3 | 2 | 24 |
| unused class 'Shape' (60% sure) | tests/test_check.py:427 | 30 | 3 | 3 | 2 | 24 |
| unused class 'NoRequestLeaves' (60% sure) | tests/test_theme.py:831 | 30 | 3 | 3 | 2 | 24 |
| unused class 'TextSize' (60% sure) | tests/test_viz.py:860 | 29 | 3 | 3 | 2 | 24 |
| unused class 'LabelsInView' (60% sure) | tests/test_theme.py:644 | 28 | 3 | 3 | 2 | 24 |
| unused class 'Labels' (60% sure) | tests/test_viz.py:206 | 28 | 3 | 3 | 2 | 24 |
| unused class 'Fetched' (60% sure) | tests/test_systems.py:86 | 27 | 3 | 3 | 2 | 24 |
| unused class 'Workflow' (60% sure) | tests/test_gate.py:93 | 26 | 3 | 3 | 2 | 24 |
| unused class 'LabelSize' (60% sure) | tests/test_theme.py:715 | 26 | 3 | 3 | 2 | 24 |
| unused class 'NoTermIsPrinted' (60% sure) | tests/test_check.py:293 | 24 | 3 | 3 | 2 | 24 |
| unused class 'Determinism' (60% sure) | tests/test_theme.py:37 | 24 | 3 | 3 | 2 | 24 |
| unused class 'Stamp' (60% sure) | tests/test_theme.py:539 | 24 | 3 | 3 | 2 | 24 |
| unused class 'ShareTags' (60% sure) | tests/test_build.py:270 | 22 | 3 | 3 | 2 | 24 |
| unused class 'TerrainAccess' (60% sure) | tests/test_theme.py:602 | 20 | 3 | 3 | 2 | 24 |
| duplicate block (copy of .agents/skills/text-pipeline/scripts/check_text.py:1-48) | .claude/skills/text-pipeline/scripts/check_text.py:1-48 | 40 | 3 | 4 | 3 | 21 |
| unused class 'Fails' (60% sure) | tests/test_check.py:44 | 19 | 2 | 3 | 2 | 20 |
| unused class 'LeadFigure' (60% sure) | tests/test_pages.py:96 | 19 | 2 | 3 | 2 | 20 |
| unused class 'AllowNote' (60% sure) | tests/test_ledger.py:168 | 18 | 2 | 3 | 2 | 20 |
| unused class 'StampSize' (60% sure) | tests/test_theme.py:566 | 18 | 2 | 3 | 2 | 20 |
| unused class 'PrivateProject' (60% sure) | tests/test_check.py:553 | 17 | 2 | 3 | 2 | 20 |
| unused class 'PlateClear' (60% sure) | tests/test_theme.py:625 | 17 | 2 | 3 | 2 | 20 |
| unused class 'Kinds' (60% sure) | tests/test_viz.py:186 | 16 | 2 | 3 | 2 | 20 |
| unused class 'FrameFocus' (60% sure) | tests/test_viz.py:1000 | 15 | 2 | 3 | 2 | 20 |
| unused class 'Fetch' (60% sure) | tests/test_ledger.py:152 | 14 | 2 | 3 | 2 | 20 |
| unused class 'NoNetwork' (60% sure) | tests/test_build.py:297 | 13 | 2 | 3 | 2 | 20 |
| unused class 'SuiteBand' (60% sure) | tests/test_build.py:438 | 11 | 2 | 3 | 2 | 20 |
| unused class 'Pins' (60% sure) | tests/test_ledger.py:138 | 11 | 2 | 3 | 2 | 20 |
| unused class 'Words' (60% sure) | tests/test_check.py:107 | 9 | 2 | 3 | 2 | 20 |
| unused class 'Pinned' (60% sure) | tests/test_systems.py:119 | 5 | 2 | 3 | 2 | 20 |
| unused function 'accessible_text' (60% sure) | tests/test_brief.py:54 | 4 | 2 | 3 | 2 | 20 |
| unused function 'shows_order' (60% sure) | tools/build.py:1077 | 3 | 2 | 3 | 2 | 20 |
| unused function 'runin' (60% sure) | tools/build.py:1314 | 3 | 2 | 3 | 2 | 20 |
| unused function 'case_page' (60% sure) | tools/build.py:1512 | 3 | 2 | 3 | 2 | 20 |
| unused function 'deep_sections' (60% sure) | tools/coverage.py:337 | 3 | 2 | 3 | 2 | 20 |
| duplicate block (copy of tools/check.py:478-491) | tools/check.py:501-514 | 14 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_coverage.py:697-712) | tests/test_coverage.py:1483-1498 | 13 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_brief.py:744-757) | tests/test_brief.py:874-887 | 12 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_brief.py:104-115) | tests/test_brief.py:553-564 | 10 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_brief.py:888-898) | tests/test_coverage.py:702-712 | 9 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tools/sheet.py:262-270) | tools/sheet.py:362-370 | 9 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_coverage.py:1021-1028) | tests/test_coverage.py:1288-1295 | 8 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_coverage.py:718-723) | tests/test_coverage.py:1293-1298 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_coverage.py:724-729) | tests/test_coverage.py:1299-1304 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_brief.py:17-22) | tests/test_coverage.py:23-28 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_brief.py:885-890) | tests/test_pages.py:535-540 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_coverage.py:697-703) | tests/test_viz.py:1079-1085 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tests/test_build.py:16-23) | tests/test_viz.py:24-29 | 6 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tools/build.py:1188-1193) | tools/build.py:1275-1280 | 5 | 2 | 4 | 3 | 18 |
| duplicate block (copy of tools/viz.py:632-638) | tools/viz.py:735-741 | 5 | 2 | 4 | 3 | 18 |
| unused variable 'OLD_SITE' (60% sure) | tests/_old.py:41 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'client_address' (100% sure) | tests/test_brief.py:759 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'request' (100% sure) | tests/test_brief.py:759 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `nl` is assigned to but never used | tests/test_coverage.py:1315 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `nt` is assigned to but never used | tests/test_coverage.py:1315 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `sb` is assigned to but never used | tests/test_coverage.py:1315 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `sl` is assigned to but never used | tests/test_coverage.py:1315 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `sr` is assigned to but never used | tests/test_coverage.py:1315 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `wr` is assigned to but never used | tests/test_coverage.py:1315 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'WHY_CASES' (60% sure) | tests/test_coverage.py:33 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `fh` is assigned to but never used | tests/test_theme.py:699 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'handle_startendtag' (60% sure) | tests/test_theme.py:828 | 1 | 1 | 2 | 1 | 15 |
| unused variable: Local variable `parts` is assigned to but never used | tools/build.py:1173 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'SITE_TEXT' (60% sure) | tools/check.py:1702 | 1 | 1 | 2 | 1 | 15 |
| unused variable 'tf' (60% sure) | tools/check.py:1871 | 1 | 1 | 2 | 1 | 15 |
| unused attribute 'uncached' (60% sure) | tools/topo.py:732 | 1 | 1 | 2 | 1 | 15 |
| unused import: `_old.OLD_SITE` imported but unused | tests/test_brief.py:21 | 1 | 1 | 1 | 1 | 10 |
| unused import: `_old.OLD_CASES` imported but unused | tests/test_build.py:18 | 1 | 1 | 1 | 1 | 10 |
| unused import: `_old.OLD_SITE` imported but unused | tests/test_build.py:18 | 1 | 1 | 1 | 1 | 10 |
| unused import: `gate` imported but unused | tests/test_check.py:363 | 1 | 1 | 1 | 1 | 10 |
| unused import: `gate` imported but unused | tests/test_check.py:394 | 1 | 1 | 1 | 1 | 10 |
| unused import: `os` imported but unused | tests/test_coverage.py:11 | 1 | 1 | 1 | 1 | 10 |
| unused import: `_old.OLD_SITE` imported but unused | tests/test_coverage.py:27 | 1 | 1 | 1 | 1 | 10 |
| unused import: `os` imported but unused | tests/test_pages.py:12 | 1 | 1 | 1 | 1 | 10 |
| unused import: `_old.OLD_CASES` imported but unused | tests/test_viz.py:26 | 1 | 1 | 1 | 1 | 10 |
| unused import: `_old.OLD_SITE` imported but unused | tests/test_viz.py:26 | 1 | 1 | 1 | 1 | 10 |

## Totals

- Lines of code (non-blank, TypeScript/JavaScript, Python): 13937
- Lines flagged: 4414
- Duplicate blocks: 16
- Unused dependencies: 0
- Full test run: not available (no .gate/ledger.json)

## Likely false positives

Not counted above. Check each one before any deletion.

- unused method 'log_message' (60% sure) at `tests/test_brief.py:756`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_error' (60% sure) at `tests/test_brief.py:759`: its class has a base class, so the method may override one the base calls.
- unused method 'log_message' (60% sure) at `tests/test_brief.py:886`: its class has a base class, so the method may override one the base calls.
- unused method 'log_message' (60% sure) at `tests/test_coverage.py:700`: its class has a base class, so the method may override one the base calls.
- unused method 'log_message' (60% sure) at `tests/test_coverage.py:1268`: its class has a base class, so the method may override one the base calls.
- unused method 'log_message' (60% sure) at `tests/test_coverage.py:1486`: its class has a base class, so the method may override one the base calls.
- unused method 'log_message' (60% sure) at `tests/test_pages.py:536`: its class has a base class, so the method may override one the base calls.
- unused method 'log_message' (60% sure) at `tests/test_viz.py:1082`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_startendtag' (60% sure) at `tools/check.py:1781`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_data' (60% sure) at `tools/check.py:1790`: its class has a base class, so the method may override one the base calls.
- unused method 'log_message' (60% sure) at `tools/sheet.py:344`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tests/test_brief.py:45`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_data' (60% sure) at `tests/test_brief.py:49`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tests/test_build.py:48`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_data' (60% sure) at `tests/test_coverage.py:354`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_startendtag' (60% sure) at `tests/test_theme.py:463`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_data' (60% sure) at `tools/coverage.py:661`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tests/test_brief.py:82`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_data' (60% sure) at `tests/test_brief.py:88`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tests/test_theme.py:467`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tools/check.py:1784`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tests/test_coverage.py:347`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tools/coverage.py:653`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_startendtag' (60% sure) at `tools/coverage.py:157`: its class has a base class, so the method may override one the base calls.
- unused method 'handle_endtag' (60% sure) at `tools/coverage.py:166`: its class has a base class, so the method may override one the base calls.
- unused class 'Gallery' (60% sure) at `tests/test_theme.py:588`: `tests/test_build.py` names `Gallery` as a string.
- unused method 'handle_data' (60% sure) at `tools/coverage.py:178`: its class has a base class, so the method may override one the base calls.
- unused class 'Width' (60% sure) at `tests/test_viz.py:894`: `tests/test_coverage.py` names `Width` as a string.
- unused class 'About' (60% sure) at `tests/test_pages.py:216`: `tools/build.py` names `About` as a string.
- unused class 'Theme' (60% sure) at `tests/test_theme.py:139`: `tools/build.py` names `Theme` as a string.
- unused class 'Site' (60% sure) at `tests/test_sheet.py:186`: `tools/build.py` names `Site` as a string.
- unused class 'Pages' (60% sure) at `tests/test_systems.py:22`: `tests/test_pages.py` names `Pages` as a string.
- unused class 'Site' (60% sure) at `tests/test_check.py:200`: `tools/build.py` names `Site` as a string.
- unused class 'Method' (60% sure) at `tests/test_pages.py:267`: `tools/build.py` names `Method` as a string.
- unused class 'Pages' (60% sure) at `tests/test_coverage.py:467`: `tests/test_pages.py` names `Pages` as a string.

## Proposed budgets

Today's value plus 5 %, for `.agent/profile.toml`. A budget stops growth; cutting comes later.

```toml
[budget]
code_lines = 14634
# full_minutes: not proposed, no full-run time
```

## Notes

- Not counted: `docs/`, build output, vendored and minified files; lines in HTML, CSS and other languages.
- size-limit: not applicable, the repository builds no bundle (no bundler and no size-limit config).
- deptry: not applicable, no pyproject.toml or requirements.txt at the root.

## Checked by hand (2026-12-22)

Every finding of priority 20 or more: searched in `tools/`, `tests/`, `templates/`, `design/` and `.github/`.

- **False, 73 rows: every `unused class` under `tests/`.** `unittest` discovers them. Proof: `unittest.defaultTestLoader.discover("tests")` loads all 73, or a subclass of them. They are most of the "lines flagged" above.
- **False, priority 21: the duplicate `check_text.py`** in `.claude/skills/` and `.agents/skills/`. Both are generated from the vault, one for each kind of agent (`.agent/skills.lock`).
- **True, 5 functions with no caller:** `accessible_text` (`tests/test_brief.py`, the only user of the class `_Accessible`); `shows_order`, `runin` and `case_page` (`tools/build.py`); `deep_sections` (`tools/coverage.py`). No template, test or workflow names them. Backlog row LR2.
- **Not checked further:** the findings under priority 20.

## What a tool cannot see

Method: `tools/build.py` run under `coverage.py` 7.13.0 on today's `content/`, then on the old-shape copy that `tests/_old.py` makes, and each name searched for its callers.

- **The old folder shape (rows T2a, T2b).** All nine folders of `content/` are in the new shape (`build.new_shape` is true for each), so no page of today's site is built by the old branches. Whole functions that run only for the old shape: `stamp`, `case_stamp`, `diagram_names`, `section_figures`, `deep_figures`, `old_sections`, `old_band`, `brief_caption`, `phone_width`, `brief_diagram_name`, `brief_figure` (`tools/build.py`, about 120 lines); `brief` and `compact_draw` (`tools/viz.py`, about 37 lines). More sits in old branches of `build.py`, `check.py`, `coverage.py` and `design/theme.css` (not measured). Held up by `tests/_old.py` (41 lines) and `tests/fixtures/old/` (141 files). `docs/CONTRACT.md` still offers the shape, so dropping it is a decision. Row LR1.
- **`check.py --site`, rule `site.insight`.** It reads elements of class `insight`. No template and no code of `tools/build.py` writes that class. Only its fixtures do. Row LR3.
- **`first_sentence`** (`tools/build.py`): only its own test calls it. In row LR2.
- **The `.runin` rules of `design/theme.css`:** only `runin` would write that class. In row LR2; the file ships, so that part changes the site's bytes.
- **Not dead:** the diagram kinds no folder draws today (`decision`, `flow`, `states`, `sitemap`, `compare` in `tools/viz.py`). `docs/CONTRACT.md` offers them to any project, and adding a project edits no code.
- **Since step C3 (the shared rule pack): nothing more in `tools/` is needless.** `tools/verify.py` is already gone. `tools/contrast.py` overlaps on HTML text only: the pack leaves SVG text as not measured when axe cannot decide, and does not measure marks or lines. `tools/sheet.py` measures the fold, cell order, cell height and blank areas, which the pack does not; its text floor is 14 px for reading text, the pack's is 11 px for any text.

## Done: rows LR1 to LR3 (2026-12-22)

Every claim above was searched again before the deletion. Two things no tool had seen:

- **`parts = sections(...)` in `deep_body` looked unused and was not.** It named the right line of `case.md` for an unclosed fence, because the shots are split off before the text is rendered. `check_fences` does that now.
- **`tools/coverage.py` reported a missing field on today's content** (`brain`, `private`). No test saw it: they ran on the old folders. `private` and `lead_figure` are now listed as inputs.

Kept on purpose: the keys a folder may still carry from before (`verdict`, `not_measured`, `[[timeline]]` ...), which `docs/CONTRACT.md` allows; the rule `diagram.chain`, which still holds each loop to 260 units, although no page draws the chain at that width any more.

### Deleted tests

| Test | What covers the rule now, or why none is needed |
|---|---|
| `test_build`: a decision naming no heading still builds | None: nothing reads `section`. `check.py` accepts any text there (`pass/kept-fields`). |
| `test_build`: sections split at `##` outside fences | None: `sections()` is gone. The unclosed fence: `test_an_unclosed_fence_stops_with_file_and_line` (`render` and `check_fences`) and `..._in_a_case_stops_the_build`. |
| `test_brief.R3`: one process diagram after the shots; diagram rule; caption rule | None: a brief draws no loop. That it draws one figure only with `lead_figure`: `test_brief_carries_the_gist`. |
| `test_brief.R3`: report covers every label of the brief's diagram | The same test on the lead figure, `..._of_the_lead_figure`. |
| `test_brief.R8`: the rule gives the row's lists; each section shows one figure open | `test_one_figure_open_the_rest_folded`, every case and the pilot with two more diagrams. |
| `test_check.Shape`: old fields never fail an old folder; the builder reads the shape as the check does | `test_an_old_folder_fails_on_one_line_that_says_what_to_do`, `test_the_gate_leaves_an_old_folder_out`, `test_what_makes_a_folder_old`. |
| `test_coverage.Passage`: the passages are read as written; the other pages do not change; the word ceiling | They tested a copy with the passages patched in; the passages are in the folders now. No `why` on another page: `test_no_why_shows_twice`. The words: `test_sheet.Words`, `Pilot.test_the_brief_within_its_words`. |
| `test_coverage.Coverage`: the chain is counted; only when the brief draws the loop | None: no page draws that chain. The loop's names on the deep page: `Pilot.test_the_deep_page_is_five_parts`, `test_viz.NamesMode`. |
| `test_coverage.Pages`: case order | `Pilot.test_the_deep_page_is_five_parts`, `R3.test_deep_contents_list_its_parts`. |
| `test_coverage.Pages`: the stamp (2); `test_theme.Stamp`, `StampSize` (3) | None: no page has a stamp. |
| `test_coverage.Browser`: the brief's diagram fits its frame | None for the chain. A lead figure's frame may scroll; no page scrolls sideways: `test_no_sideways_scroll`, the rule pack. |
| `test_coverage.PassageBrowser`: the ceilings hold with the passages | `Browser.test_brief_within_budget_*` on the pilot, whose `why` is a passage, three faces, three widths. |
| `test_coverage.PilotBrowser`: within the budgets | Split: the brief in `Browser`, the deep page in `test_the_deep_page_within_its_screens`. |
| `test_viz.BriefMode` (5) | The mode is gone: `NamesMode.test_an_unknown_mode_stops`. Names only and in order: `NamesMode`. Height: `Chain.test_every_real_chain_is_short`. |
| `test_viz.Kinds`: fifteen real diagrams | `test_the_real_diagrams_hold_the_kinds`. |

Three tests were renamed only. Every other test that ran on the old folders runs on today's `content/`, on the groovebox pilot, or on `tests/fixtures/check/`. The 29 old diagrams other than loops (sitemaps, decisions, systems, a flow, states, two compares) are kept as drawings to test, in `tests/fixtures/diagrams/`. One limit changed what it measures: "the home at 1440 is at most 2400 px" (on a `site.toml` of 11 December, before the later bands) is now "the Work band is at most 300 px a row of squares".

### Deleted fixtures of `check.py`

21 failing and 5 passing fixtures under `tests/fixtures/check/` (heading order, extras, `needs work` count, `what` and `tradeoff` words, `not_measured`, the decision diagram, the diagrams' places, sections, 6 to 12 decisions). Their rules are gone: `md.headings`, `md.extras`, `decisions.needs-work`, `decisions.section`, `outcome.not-measured`, `diagram.decision`. Every other fixture was moved to the shape of today with the same single fault. New: `fail/shape-old`, `fail/diagram-place` (a `lead_figure` with no file, which no fixture covered).
