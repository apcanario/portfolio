# For the toolkit, found at `18bdd58` (25 December 2026)

Seen in Chromium by a fresh reviewer, at 390 px with a finger and at 1440 px, in all 15 looks, light and dark. Nothing here is repaired in this repo. The worst first.

1. **The open list of the filter rail is broken in the documentation**, in each look tried: sign, word and number stand under each other and run together ("Trees8"). `[data-item]{display:block!important}` in the `stage.css` that `ui/docs/build.py` writes beats the `display:flex` of `filter-rail.css`. On the switchboard the list is right.
2. **A finger that moves up on the picked card does not scroll the page, and nothing scrolls in the card.** The trail reader scrolls its text to the end and then holds the page. Likely `overscroll-behavior: contain` in `picked-card.css` and `trail-reader.css`; not proved.
3. **scifi, slider, at 1280 and 1440 px: "BACKGROUND" and "70 %" stand on each other**, light and dark; right at 390, 1024 and 1920. `.gauge` in `components.css` takes the place of the number from the height of the tile.
4. **The calendar sign of the date field cannot be seen when the device is dark and the look is light**, in all looks: white on white. `frame.css` says `color-scheme: dark` for a dark look and nothing for a light one. ram and wado open like this by themselves on a dark phone.
5. **The focus frame of a search field goes through the sign, and through the typed word**: minimal and rcl (glossary, find all), portfolio (glossary), minimal and portfolio (picture dictionary); in rcl it touches the sign of Search in "Form".
6. **13 of the 29 instruments take the finger on the whole tile**, also at its edge: radar, bloom, thread, task cards, facets, ladder, glossary, picture dictionary, language, trail reader, find all, line in place, work steps. Many hand the scroll on at the end of their list, but the first stroke stays in the tile. It was three before (points 1 and 10 of `docs/plans/docs-host/README.md`).
7. **The pages of select, search, danger, checkbox, radio, link, alert and table have no live part and no switch of looks**, only the bare example, though each look draws them. The same for bands, breath ring, scenes, edit list, fit, grouped list, hidden controls, long press and tick row.
8. **Install is behind**: it names 12 standard parts, 6 instruments and the old drawings of fantasy ("carved stone, bronze and amber") and scifi ("instruments of glass").
9. esc by day (`?theme=esc&mode=light`): the tiles of "Form" come in dark and fade to light under the reader's eyes, about two seconds. A change of the mode alone is not cut in `board_form.js`, as a change of look is; not proved.
10. The open list of the filter rail stays open when a finger scrolls beside it, and then covers its own button and the tile under it.
11. Search in "Form" says "2 of 14 recordings" whatever is typed.
12. Find all: the cross that empties the field is the browser's own, small and blue, in 13 looks; the glossary and the picture dictionary have one in the look.
13. The picked card says "1 things near it" (tap Fig).
14. Danger ("Keep them", "Delete 3 recordings") and the picked card ("Keep", "Note", "Next") answer a tap with nothing. Perhaps on purpose.
15. `script()` of `board_build.py` and `js/` of the documentation go out with their comments. This site takes them out of its copy: 170 kB to 135 kB for `play.js`.
16. The whole board in one script is 115 kB with gzip. This site cuts it in two (`halves()` in `tools/switchboard.py`); the toolkit could do it for each copy.

The older points that stay open (3 to 7, 9, 11 to 16): `docs/plans/docs-pin/README.md`.
