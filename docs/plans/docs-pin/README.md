# DOCS-PIN: the library at `18bdd584` (25 December 2026)

The pin of `tools/vendor/ui/PIN.toml` went from `8a11e9a` to `18bdd58`, a merge commit on the toolkit's `main`. The two other pins (`package.json` with `tools/vendor/narrative/`, and `tools/vendor/tokens/`) stay: they are checks and the token pages, not the library.

- `toolkit.md`: what belongs to the library.
- `showcase-390.jpg`: `/systems/` on a phone, three screens: rstr by night, the group "Form" in scifi by day, the picture dictionary in tube by night.
- `docs-390.jpg`: the documentation on a phone, three screens: the first page in fantasy, the filter rail in scifi, the glossary in tube.

## What came
| | Before | After |
|---|---|---|
| Looks | 14 | 15: tube is new; scifi (rings), rstr (three strips) and fantasy (ink and bone) are drawn again |
| Tiles on `/systems/` | 12 parts, 13 instruments | 12 parts, 12 tiles of "Form", 29 instruments |
| Parts in the documentation | 23 | 56 |
| Pages of the documentation | 78 | 180 |

## What this repo had to do
- **The group "Form"** stands after the grid, on `/systems/` and on the page of each look, complete with no script.
- **The seed of rstr** (New seed, the way back) stands in the place of the title while that look is on, so no look moves the page. From 720 to 1439 px, and under 360 px, there is no room for the number: it is in the address.
- **The switches**: five playground systems beside their name, the apps in rows of six on a phone.
- **`board.js` is two files.** With the new parts it was 115 kB (gzip), and the first view 210 kB; the limit of the test is 150 kB. `played.js` has the instruments and the view of one part in all looks. It comes with the first thing that a person does, or when the instruments are near. The names of the parts are buttons from the start, and a press before the file is there is not lost.
- `front.js`, the script of a look (rstr), is linked on the page of that look: `held()` of `tools/switchboard.py` names it.
- What the pages of the documentation run goes out without comment lines (`tools/library.py`). `try/lib/`, which a person reads and copies, keeps them.

## Weight (gzip, no typefaces)
| | Before | After |
|---|---|---|
| First view of `/systems/` | 125 kB | 112 kB |
| `played.js`, after the first touch | in the first view | 102 kB |
| One look more | 13 to 38 kB, fantasy 206 kB | 21 to 44 kB, fantasy 71 kB, rstr 87 kB |
| `play.js` of the documentation, on a page with a live part | 75 kB, with comments | 135 kB, without them (170 kB with) |
| The site on disk | 18 MB, 858 files | 28 MB, 1,359 files |

## The list of `docs/plans/docs-host/README.md`, point by point
Seen again on the built pages, before and after.

| | Point | Now |
|---|---|---|
| 2 | comments in the scripts | solved here, for the site's copy of `board.js`, `played.js`, `parts.js`, `front.js`, `instruments.js` and for `js/` of the documentation. In the toolkit it is open |
| 3 | "Copy a whole page" comes without the look | open, in the toolkit: the copy from the dial in rdr has no look and does not say so |
| 4 | "Take it" does not say how to get a look | open, in the toolkit: no `--look` on the page of a part |
| 5 | the search fails on a sentence | half: "change tempo" and "tempo control" now have Dial first. "metronome" still finds nothing |
| 6 | the list of parts has names alone | open, in the toolkit: the first page has a line for each part, and that of Dial still does not say tempo; the list in the menu has names |
| 7 | the first command of Install needs a version that does not exist | open, in the toolkit: there is no tag `ui-v0.1.0` |
| 8 | "Make a look" is empty | solved: the recipe, a tint in five decisions and a look in twelve |
| 9 | dark is lost when the look changes | open: the board does it on purpose, each look comes in the mode of its app |
| 11 | Python 3.9 and 3.11, 6 instruments and 11 | open, and more: Install still names 6 instruments, the first page now says 30 |
| 12 | who it is for; the hole beside the strip; "Begin" far down | open, and more: "Begin" is 3,700 px down (it was 2,000) |
| 13 | "Changes" is a log for the people who build it | open, in the toolkit |
| 14 | small links and octave numbers | open: links of 18 to 22 px; the octave is 7.9 px in minimal on the first page, 9.5 px on its own; in the new fantasy 9.3 px |
| 15 | the good example of the sphere is almost blank | open, in the toolkit: a ring and some small dots |
| 16 | words that a designer does not know | open, in the toolkit |

Points 1 and 10, one finger on a tile that takes the whole tile: open, and it is 13 instruments now (`toolkit.md`).
