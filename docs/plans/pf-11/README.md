# PF-11: the page design of the whole site, read again

Read on 27 December 2026 at commit 2112000, on the built site: 51 pages, at 390 and 1280 px, in light and in dark, and measured at 360, 768, 1024 and 1440 px too. The most important is on top. "Repaired" means repaired in the pull request of this row; Pedro has not looked at it yet.

## Repaired

Light, on a phone, before and after:

![The record of a case, and the role with its drawing](390-light-1.jpg)

![The first row of a part, and a case with no link](390-light-2.jpg)

![The numbers, and Live beside its arrow](390-light-3.jpg)

Wide:

![The right margin of the shots and of the last arrow](1280-light-1.jpg)

![The words over the drawings, and the text on a rule](1280-light-2.jpg)

![The name under the plate, the rules, the record](1280-light-3.jpg)

![The words that broke](768-light.jpg)

In dark: [390-dark-1](390-dark-1.jpg), [390-dark-2](390-dark-2.jpg), [390-dark-3](390-dark-3.jpg), [1280-dark-1](1280-dark-1.jpg).

Each is held by `tests/test_page_design.py`, which was red on each of them before.

| | Picture | Page, width, theme | What was wrong | What happened |
|---|---|---|---|---|
| 1 | [390-light-1](390-light-1.jpg), [390-dark-1](390-dark-1.jpg), [1280-light-3](1280-light-3.jpg) | the deep page of the 12 cases, all widths, both themes | In the record (Status to Last commit) and at "Next" each rule was in two halves, 7 to 8 px apart, and on a phone the words stood nearer to the rule under them than to the one over them. | Repaired: one rule over both, the same room on both sides, one baseline. |
| 2 | [390-light-3](390-light-3.jpg), [390-dark-3](390-dark-3.jpg) | the brief and the deep page of the 12 cases, 360 and 390 px (left), 768 px and wider (right), both themes | The four numbers and their labels did not stand on the page's margin: 4 to 6 px outside it on the left of a phone, up to 17 px on the right of a wide screen. | Repaired: the first and the last cell keep the margin. The label of a cell takes one line more in a few cases. |
| 3 | [1280-light-1](1280-light-1.jpg) | the brief of 11 cases, from 1024 px, both themes | The third shot and its count went over the right margin, 16 px at 1280. | Repaired: the three shots end where the text over them ends. |
| 4 | [1280-light-1](1280-light-1.jpg), [1280-dark-1](1280-dark-1.jpg) | `/work/` and `/blog/`, from 768 px, both themes | The arrow of the last tile in a row stood 24 px outside the right margin at 1280, and its text up to 19 px. | Repaired: the last tile has the page's margin, as the first one has. |
| 5 | [390-light-1](390-light-1.jpg), [390-light-2](390-light-2.jpg), dark too | the deep page of the 12 cases, all widths, both themes | Two rules with nothing between them: under "Me" and over its drawing, and under the head of "The calls that shaped it" and of "What changed along the way". | Repaired: one rule in each place, as `/method/` has it. |
| 6 | [390-light-2](390-light-2.jpg), [390-dark-2](390-dark-2.jpg) | `/work/brain/deep/`, `/work/rcl/deep/`, all widths, both themes | A case with no link of its own had an empty strip between two thick rules, 43 px high. | Repaired: no link, no strip. |
| 7 | [1280-light-2](1280-light-2.jpg) | `/about/`, from 1024 px, both themes | The last line of the text stood on the rule over "Location". | Repaired: 16 px between them. |
| 8 | [1280-light-3](1280-light-3.jpg) | the page of the look "minimal", 1280 to 1439 px, light (its one theme) | The plate of the look covered the last letter of "Playground". On the pages of the other looks 3 px were left between the two words. | Repaired: the name is set a little narrower there, as it already is from 1000 to 1279 px. |
| 9 | [768-light](768-light.jpg), [1280-light-2](1280-light-2.jpg), [1280-dark-1](1280-dark-1.jpg) | `/process/` from 768 px and the home from 1024 px, both themes | The words Idea to Upkeep stand over three drawings side by side. On `/process/` from 768 to 1024 px some broke in the middle, "RELEA SE"; on both pages they stood on three heights, up to 36 px apart. | Repaired: from 1024 px the words are whole and on one line. From 768 to 1023 px there is no room for them in a third of the page, so they do not show, as the home already has it. The drawings keep one foot line; at 1024 px the home is 22 px higher. |
| 10 | [1280-light-3](1280-light-3.jpg), [390-light-2](390-light-2.jpg) | the contents of each deep page, all widths, both themes | Rules of one weight were drawn 1 px or 2 px thick, by where they fell. | Repaired: one weight. |
| 11 | [390-light-3](390-light-3.jpg), [390-dark-3](390-dark-3.jpg) | `/work/`, 360 and 390 px, both themes | "Live" stood 4 px higher than the arrow beside it, at the suite 12 px, and 4 px under the rule. | Repaired: both on one line. The name under it stands 4 px lower, so that nothing touches. |

## Left, each with one recommendation

![Finding 12](left-library-button.jpg)

![Finding 13](left-rcl.jpg)

![Finding 14](left-margin.jpg)

![Finding 15](left-shots-phone.jpg)

![Finding 16](left-brain.jpg)

![Finding 17](left-name.jpg)

![Finding 18](left-repos.jpg)

![Finding 19](left-type.jpg)

| | Picture | Page, width, theme | What is wrong, or could be better | Why it is left, and what I would do |
|---|---|---|---|---|
| 12 | [left-library-button](left-library-button.jpg) | `/systems/eightbit/` and the look eightbit on `/systems/`, 1280 px, both themes | "Delete 3 recordings" takes two lines, and both lie on the inner frame of the button. | The library's: `ui/concepts/eightbit/plain.css`, line 58. Give the button room over and under its words (`padding-block`), so that it grows. |
| 13 | [left-rcl](left-rcl.jpg) | `/systems/rcl/`, all widths, light (its one theme) | The page of the look rcl shows the Second Brain as its app and leads to that case. rcl has a case of its own since 26 December. | The library's: `ui/fronts/rcl/app.toml`, line 2, `case = "brain"`. Make it `"rcl"`, then a new pin. |
| 14 | [left-margin](left-margin.jpg) | `/systems/groovebox/`, `/systems/wado-ryu/`, 768 and 1024 px, both themes | The text of the token sheet stands 7 px outside the page's margin. At 1280 px it is on it. | The library's: `ui/tokens/showcase.css`, line 6, `clamp(16px, 3.2vw, 40px)`. Let the page that holds the sheet give the margin, with a property. |
| 15 | [left-shots-phone](left-shots-phone.jpg) | the deep page of rdr and rlx at 390 px, of brain, groovebox and suite at 1280 px, both themes | Under the shots there are 110 to 220 px of nothing, because a later shot in the strip is higher. | A layout, so for Pedro. Give all shots of one strip one height. **Built by row PF-31**, scaled and not cropped: `docs/plans/pf-31/`. |
| 16 | [left-brain](left-brain.jpg) | `/work/brain/`, 1280 px, both themes | The third column is higher than the shots, so about 270 px under them are empty. | Left as it is (row PF-31). A layout, so for Pedro. Put the drawing under the shots at every width, as it is from 1024 to 1179 px. |
| 17 | [left-name](left-name.jpg) | `/about/` and `/cv/`, all widths, light | The accent of "Canário" stands out of the orange block. | Left as it is (row PF-31). It can be read, and a higher block is another look, so for Pedro. Leave it: a higher block meets the line above it on a phone. |
| 18 | [left-repos](left-repos.jpg) | `/about/`, all widths, both themes | The list of the repos begins at 03 and has no 05, because it has the numbers of the cases. | The numbers are content. Leave them out of this list. **Built by row PF-31.** |
| 19 | [left-type](left-type.jpg) | `/systems/portfolio/`, 1280 px, light (its one theme) | The sizes of the type break in the middle of a value, with a comma at the start of a line. | Nothing is cut. Show only the two ends of a size, "17 to 20 px"; that is a new text, so for Pedro. **Still waits for his text**: the words are in `docs/plans/pf-31/README.md`. |

Already with a row of their own and not worse than it says: 061, 063, 066, 123.

## Read, with nothing found

- `/method/`, `/stack/`, `/cv/` (but 17), `/blog/three-days-in-december/`.
- The pages of the looks academy, esc, fantasy, grv, ram, rdr, rlx, rstr, scifi, tube and wado, but for what 8 says of their bar.
- `/beliefs/`, `/work/pipeline/` and `/work/pipeline/deep/` only lead to `/method/`.
- `/systems/library/` is the toolkit's and was not read page by page.

## How it was read

Pictures of each page in full, and of the pages of the looks a screen at a time, because their parts are drawn when they come near. The page of a look has one theme, whatever the device says; its other theme was read on `/systems/`, for all 15 looks at 1280 px and for esc at 390 px too. Then a program looked for text that is cut, that lies on other text or on a rule, that leaves the screen or the margins, for rules with nothing between them, and for pictures out of shape. The colours were measured by the rule pack in both themes: nothing under its limits. Not checked: a real phone, and Safari.

Again: `BROWSER_TESTS=1 python3 -m unittest tests.test_page_design`.
