# Row T2e: measurements (10 Dec 2026)

Builder: a fresh Opus 5.5 agent. Pilot fixture `tests/fixtures/pilot/content/groovebox/` built in place of `content/groovebox/` (as `tests/test_coverage.py` `pilot_root` does), Playwright's Chromium, fonts and images loaded. Light and dark measured the same at every size.

## Words

| | Before T2e | After T2e |
|---|---|---|
| Pilot brief, words read from the folder (`coverage.brief_words`) | 198 (titles only) | 296 (ceiling 300) |
| Pilot deep page, the Deep dive cell's own count | 983 | 765 |
| Pilot deep page, `build.reader_words` of the whole file (scratch script; includes a few words the cell's count leaves out) | 989 | 771 |

Deep page by part after T2e (`build.reader_words` of each band): What I got 173, The calls that shaped it 141, How it was built 160 (378 before), What changed along the way 120, What I took from it 49; head and contents 120. Inside How it was built: the loop's figure 49 words (208 before: eight jobs gone, names and caption kept), `[role]` 21 (80 before: `me` alone), the repo's record 17, the pilot's `case.md` text the rest.

The other briefs (old shape, unchanged): academy 246, ram 218, rdr 187, rlx 224, rstr 262, wado-ryu 226, groovebox (live, old shape) 269.

## Heights (px), pilot

| Face | 412 brief | 1024 brief | 1280 brief | 412 deep | 1024 deep | 1280 deep |
|---|---|---|---|---|---|---|
| web fonts | 1729 | 1446 | 1530 | 4994 | 4819 | 5029 |
| system fallback | 1724 | 1424 | 1527 | 5044 | 4854 | 5063 |
| Liberation Sans | 1729 | 1429 | 1532 | 5045 | 4861 | 5070 |

Before T2e (web fonts): brief 1491 / 1306 / 1428, deep 5925 at 412 and 5738 at 1280.

New-shape budgets (`NEW_BUDGETS`, tallest plus 40): web 1769 / 1486 / 1570, system 1764 / 1464 / 1567, Liberation 1769 / 1469 / 1572 at 412 / 1024 / 1280. All under the ceilings (2600 / 1900 / 1600). Deep page at 412: 4994 px = 5.5 screens of 915 (ceiling 9); at 1280: 5029 = 6.3 screens of 800.

## Screenshots (not in the repo)

`/home/claude/shots/`: `pilot-brief-412-dark.png`, `pilot-brief-412-light.png`, `pilot-brief-1280-dark.png`, `pilot-brief-1280-light.png`, `pilot-deep-412-dark.png`, `pilot-deep-412-light.png`, `pilot-deep-1280-dark.png`, `pilot-deep-1280-light.png` (full page; they replace Bundle 14's dark files of the same names).
