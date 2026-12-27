# PF-31: one height for the shots of a strip, and the repos without numbers

Built on 27 December 2026. Pedro has not looked at it yet.

## Finding 15: the strips

| | Before | Now |
|---|---|---|
| Deep page | Portrait shots had one width, a landscape one the whole column, so a strip had two or three heights | One height: that of the narrowest shot at its old width, or less where the widest would pass the column |
| Brief, phone | Three equal columns | The same row; three of different shapes share it by shape (only rstr has them) |
| Brief, from 560 px | One height, cut to 3:4 or 4:5 | Not changed |

Changed: the deep pages of armory, brain, groovebox, rdr, rlx, rstr and suite, and the brief of rstr on a phone. The strips of academy, esc, ram, rcl and wado-ryu had one height already and look the same.

On a phone the five shots beside a landscape one are smaller now (103 px wide at 390 in groovebox, 260 before), because the landscape one is whole on the screen. So each shot of a deep page opens its file with a tap, as on a brief since PF-13.

![The tap](390-tap-light.jpg)

![rdr, 390](390-rdr-light.jpg)

![rdr, 390, dark](390-rdr-dark.jpg)

![rlx, 390](390-rlx-light.jpg)

![groovebox, 390](390-groovebox-light.jpg)

![groovebox, 390, the last shots](390-groovebox-end-light.jpg)

![The brief of rstr, 390](390-brief-rstr-light.jpg)

![brain, 1280](1280-brain-light.jpg)

![brain, 1280, the end of the strip](1280-brain-end-light.jpg)

![brain, 1280, dark](1280-brain-dark.jpg)

![groovebox, 1280](1280-groovebox-light.jpg)

![suite, 1280](1280-suite-light.jpg)

## Finding 18: the repos

![390](390-repos-light.jpg)

![390, dark](390-repos-dark.jpg)

![1280](1280-repos-light.jpg)

## Finding 19: a new text, not built, waits for Pedro

The sizes on `/systems/portfolio/`:

| Name | Now | Proposed |
|---|---|---|
| t-body | `clamp(17px, 15.6px + .22vw, 20px)` | 17 to 20 px |
| t-small | `clamp(15px, 14px + .2vw, 18px)` | 15 to 18 px |
| t-lead | `clamp(19px, 16.6px + .5vw, 27px)` | 19 to 27 px |
| t-label | `clamp(11px, 10.2px + .11vw, 13px)` | 11 to 13 px |
| t-h3 | `clamp(28px, 22px + 1.1vw, 48px)` | 28 to 48 px |

## Again

`BROWSER_TESTS=1 python3 -m unittest tests.test_page_design`. Not checked: a real phone, and Safari.
