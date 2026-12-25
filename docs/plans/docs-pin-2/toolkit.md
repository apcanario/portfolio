# For the toolkit, found at `82ddcaf` (25 December 2026)

Seen in Chromium by a fresh reviewer, at 390 px with a finger and at 1440 px. Nothing here is repaired in this repo, but where it says so.

## New
1. **The example "A button that remembers" (theme) writes `localStorage.theme`.** That is the key of many sites, this one too. The site gives the examples names of their own (`APART` in `tools/library.py`); the toolkit could do it in `ui/docs/try.js`. The same for `last` (continue) and `text` (reader).
2. **The ten new parts are in no look anywhere on the site**: their pages have the bare example, no live part and no switch of looks, though each look draws them.
3. **Install does not name the ten**, under "Which parts there are".
4. **"Take it" speaks of "Copy a whole page" under the live part** on nine of the ten pages, and there is no live part. The page of select says it too.
5. **An example moves the page round it**: contents ("Draw it", 218 px at 390), reader ("Next: the river", 274 px), continue ("2 The river").
6. **minimal, by the sizes of FIX-E**: sheet and toast are a white box, half empty, with a bar at the foot. Before, sheet was a black tile with a large word.
7. The example of the drawer says "Make the window narrow" when it is narrow already: its frame is never 700 px wide.
8. The search finds nothing for "toc", "lightbox" and "burger"; "accordion" gives the drawer alone.
9. Two parts of the board could say `data-swipe="page"` by themselves (radar, bloom): this site writes it in (`SCROLLS` in `tools/switchboard.py`).
10. The still page of a look fades its open panel in at the load (rcl: 1.2 s). Older than this pin. This site stops it in its own copy (`SHOWN` in `tools/switchboard.py`).

## The list of `docs/plans/docs-pin/toolkit.md`
| | Point | Now |
|---|---|---|
| 1 | filter rail in the documentation | solved |
| 2 | a finger on the picked card and the trail reader | solved |
| 3 | scifi, the number of the slider | solved |
| 4 | the calendar sign on a dark device | solved |
| 5 | the focus frame of a search field | half: in find all it still touches the word in minimal, and nearly in rcl |
| 6 | tiles that hold the finger | half: 11 of 29, it was 13 with radar and bloom |
| 7 | pages with no live part | open, and ten more |
| 8 | Install is behind | half: the older gaps are filled, the ten new parts are missing |
| 9 | esc by day fades from dark | solved at the load; a change of the mode by hand was not tried |
| 10 | the open list of the filter rail | half: it goes with its button, and stays open over the next tile |
| 11 | Search counts | solved |
| 12 | the cross of find all | solved in the three looks seen |
| 13 | "1 things" | solved |
| 14 | danger and the picked card answer nothing | open |
| 15 | comments in the scripts | open; this site takes them out |
| 16 | the board in one script | open; this site cuts it in two |
