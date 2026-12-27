# PF-14: the text of the drawings, measured on the screen

The smallest text of each drawing in px, after the scaling, in Chromium. One number: the same before and after. There are 24 drawings with text on this site. The library's documentation (`/systems/library/`) and `/systems/` have none.

| Page | Drawing | 360 | 390 | 1280 |
|---|---|---|---|---|
| `/method/` | map 1 | 11.25 | 11.25 | 11.04 |
| `/method/` | I plan the scope | 12.00 | 12.00 | 12.00 |
| `/method/` | map 2 | 11.25 | 11.25 | 11.04 |
| `/method/` | second brain and pipeline | 11.00 | 11.00 | 11.00 |
| `/method/` | map 3 | 11.25 | 11.25 | 11.04 |
| `/method/` | one change in rstr | 11.00 | 11.00 | 11.00 |
| `/method/` | map 4 | 11.25 | 11.25 | 11.04 |
| `/stack/` | map of the stages | 12.00 | 12.00 | 12.80 |
| `/stack/` | layers of an app | 11.00 | 11.00 | 11.00 |
| `/work/` | terrain | 11.25 | 11.25 | 11.04 |
| `/work/academy/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/armory/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/brain/` | architecture | 11.00 | 11.00 | 11.00, 7 labels cut before, none now |
| `/work/brain/deep/` | architecture | 11.00 | 11.00 | 11.00 |
| `/work/brain/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/esc/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/groovebox/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/ram/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/rcl/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/rdr/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/rlx/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/rstr/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/suite/deep/` | build loop | 12.00 | 12.00 | 12.00 |
| `/work/wado-ryu/deep/` | build loop | 12.00 | 12.00 | 12.00 |

Read again: `DRAWINGS_LIST=1 BROWSER_TESTS=1 python3 -m unittest tests.test_drawings`.

- `1280-light.jpg`, `1280-dark.jpg`: the drawing on `/work/brain/`, before and after.
- `390-light.jpg`, `390-dark.jpg`: the same drawing on a phone. It did not change.
- `page-1280-light.jpg`: the whole page after.
- `page-1024-light.jpg`: the page after at 1024 px, where the drawing stands under the shots.
