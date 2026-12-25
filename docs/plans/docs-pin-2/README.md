# DOCS-PIN-2: the library at `82ddcaf` (25 December 2026)

The pin of `tools/vendor/ui/PIN.toml` went from `18bdd58` to `82ddcaf`, a merge commit on the toolkit's `main`. The two other pins (`package.json` with `tools/vendor/narrative/`, and `tools/vendor/tokens/`) stay.

- `new-parts-390.jpg`: the contact sheet, at 390 px. The ten new parts on their pages of the documentation, each with its first example; then `/systems/` in portfolio with the new sizes, and the new sentence.
- `toolkit.md`: what belongs to the library, with the state of the older list.

## What came
| | Before | After |
|---|---|---|
| Parts in the documentation | 56 | 66 |
| Pages of the documentation | 180 | 210 |
| Tiles on `/systems/` | 12 parts, 12 of "Form", 29 instruments | the same |
| Looks | 15 | 15; 47 tiles in 11 looks have controls of another size |

The ten: tiles and gallery (from a shop); drawer, reader, contents, continue, wide, copy, theme and questions (from a site with courses). Each has its page, its guide and its examples. Their pages have no switch of the looks: the library shows these parts with no look there.

## Why the ten are not on `/systems/`
The library does not put them on its board: the twelve tiles have a fixed layout, and it calls these "the parts beside the switchboard". Nine older ones are not there for the same reason (edit list, scenes and others). The page says so now, in the band "Library": the second text of `[switchboard].library` in `site.toml`.

**A placeholder in Pedro's voice, not approved:** "Not every part of it is on this page. Some need more room than a tile has, like the ones for reading a long text or looking through a shop, and a few small ones just don't have a tile here." It names no address, for nothing may name the documentation.

## What this repo had to do
- **Radar and Bloom** say `data-swipe="page"` on `/systems/` (`SCROLLS` in `tools/switchboard.py`), as the toolkit asks for a page that scrolls: a finger that moves on them scrolls the page, and a tap still plays. The picked card does it by itself now.
- **The examples store under names of their own** (`APART` in `tools/library.py`): the example of "theme" wrote the key of this site, and one tap turned every page dark.
- **The still page of a look** shows what is open at once, with no fade at the load (`SHOWN` in `tools/switchboard.py`): the rule pack measured the text of rcl in between, and was red by chance before this row too.
- Nothing else: the board, the sheets and the documentation fit as they are.

## Weight and time
Gzip, no typefaces; both sites built whole.

| | Before | After |
|---|---|---|
| First view of `/systems/`, the files | 112.6 kB | 114.4 kB (limit 150) |
| `played.js`, after the first touch | 102.1 kB | 105.0 kB |
| First picture, slow phone | 1,044 ms | 1,040 ms |
| The switches work, slow phone | 1,954 ms | 1,945 ms |
| `play.js` of the documentation | 134.0 kB | 137.8 kB |
| The site | 25.5 MB, 1,360 files | 26.4 MB, 1,423 files |

The 1.8 kB more in the first view: 1.3 kB are the script of the board (the group "Form" comes in its mode at once, the search finds something, a stroke of two fingers), 0.4 kB the page (the new sentence, the markup). Slow phone: 390 px, 1.6 Mbit/s, 150 ms, the processor four times slower, the middle of seven, before and after in turn.

## A sentence of the site that is no longer true
- `/stack/`, Library: "All of its basic parts are 8 kB, compressed into one file." It was measured on 24 December (11 files, 7,982 bytes). The same 11 files are 10,351 bytes now, about 10 kB; every script of `ui/lib/` without the instruments is 30 files and 26,682 bytes. Not changed here: item 120.
