# DOCS-HOST: the library's documentation at a quiet address (24 December 2026)

The list below, point by point, after the pin of 25 December 2026: `docs/plans/docs-pin/README.md`.

The toolkit's documentation site (`ui/docs/` of the pin) stands in `systems/library/` of the built site. No page of the site names it and each page of it says `noindex, nofollow`. How it is taken: `docs/CONTRACT.md`, "The token file". Its address is in this public repo; "nothing links to it" is true of the site, and is no lock.

## What is checked by what
| What | By |
|---|---|
| the copy is the pinned one | `tools/switchboard.py` `check_copy()`, at each build |
| links, anchors, Markdown twins, each line of each contract and guide, `noindex` | `docs/check.py` of the pin, run by `tools/check.py --site` (`site.library`); a fault stops the deploy |
| no private term | `tools/check.py --site`, as for each file of the site |
| no other file names the address: link, script, search text, feed, sitemap, `robots.txt` | `tools/check.py --site` (`site.hidden`); a line stops the deploy |
| looks, touch, contrast, widths | the browser tests of the toolkit, before the pin. Not here: the rule pack and the folds of row R8 leave the folder out |

## The new words on `/systems/`
They come from the library; none is in Pedro's voice.
- Names under the tiles: Step grid, Queued switch, Radar, Bloom, Strip, Sphere, Thread.
- Step grid: Kick, Snare, Hats, 1 to 4. Queued switch: Drums, Bass, Keys, Voice, On, Off, Next bar.
- Sphere: Garden, Tap a plant, Trees, Flowers, Herbs, Fruit, Roots, and the names of plants with their beds ("Oak, bed 1", "planted here", "next bed", "grows well beside").
- Thread: Diary, Oldest first, the years 1987 to 2026, and lines such as "Raspberry planted" and "and 4 more". The garden does not exist.
- For a screen reader: "Radar: five rings and eight marks", "Mark 1" to "Mark 8", "Six chords, one line for each voice", "Stage", "Voice", "The notes that sound", "Voice 1 C3" to "Bass A1", "Garden diary", "Beat", "Instruments".

## For the toolkit
Found on `/systems/` with a finger, at 390 px:
1. The radar, the bloom and the thread take the finger on the whole tile. On the ten others the edge of the tile scrolls the page. A finger that lands on one of the three stops the page; only the margin of the page and the row of the name are left. The thread scrolls its own list and gives nothing back at its end.
2. `board.js` goes out with its comments. This site takes them out (66 kB to 49 kB, gzip); `script()` of `board_build.py` could do it for each copy, and for `js/play.js` of the documentation too.

A fresh agent read the hidden folder at 390 px as a designer who wants a control for a tempo. Verdict: "I would choose from it, but not use it without a developer." The worst first; it saw each in the browser:
3. Dial: the look that is chosen does not come with "Copy a whole page". The copy is a bare box, and the button does not say so.
4. "Take it" does not say how to get a look. Only Install names `--look`, far down.
5. The search fails on a sentence: "change tempo" gives six parts and no Dial, "tempo control" has Bloom first, "metronome" nothing. "Which part?" says "No line has all these words" and shows the right part under it.
6. The list of parts has names alone. "Dial" does not say that it takes a tempo.
7. Install: the first command needs a version that does not exist yet. The way that works, a clone, is near the end of the page.
8. "Make a look" is empty, and the first page promises it.
9. Dark is lost when the look changes: each look comes in its own mode.
10. The live part stops the scroll of the page on Radar, Bloom, Thread and Handpan (point 1).
11. Install asks for Python 3.9 and the page of the dial for 3.11. Install lists 6 instruments, the first page 11.
12. The first screen does not say who the library is for. The strip is low beside a high card and leaves a hole. "Begin" is 2,000 px down.
13. "Changes" is a log for the people who build it: "Step GUARD-2", "gap 12".
14. Small: links in a text are 18 to 22 px high; the small octave numbers on the live handpan are 7.9 px on the first page and 9.5 px on its own.
15. The good example of the sphere is almost blank.
16. Words that a designer does not know: "The way back", "a lock", "Your app gives", "Seen in groovebox src/ui/App.tsx: #bpm".

It found no fault in: sideways scroll, contrast of the text, console, links and anchors, on all 29 pages in light and dark. It liked the live dial, "Use it when" and "Not when", the one order of all part pages, and the example of the tempo.
