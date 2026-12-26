---
id: 007-r6-three-drawings-in-tools-viz-py
type: code
size:
state: done
blocked_by: [051-the-case-pages-brief-and-deep-rlx-rstr-and-groov]
touches:
needs_pedro:
place:
model:
done_when:
claim:
closed: 2026-12-26
---

# R6 Three drawings in tools/viz.py

**R6 Three drawings in `tools/viz.py`.** BUILT 28 Nov, awaiting Pedro's look; every checkable line passes. The bar and the timeline are drawn but not yet placed on a page (R7, R8). (1) The brief mode of `loop` becomes a chain: the roles' `who` in order, left to right, wrapping to as many rows as needed, an arrow between each pair and the return arrow from the last to the first, the first role as the orange block (in all five folders it is "Me"); it replaces the column of boxes (a cell of 365 px on rlx, 477 on rstr and groovebox, at 412). (2) `verdicts`: one bar of one segment per `[[decisions]]` entry, the held ones first in ink, the needs-work ones in orange, the two counts as its labels; drawn from `case.toml`, no file in `diagrams/` (a copy of the decisions would drift). (3) The existing `timeline` kind is fed `[[timeline]]` from `case.toml` by the builder, same reason. No label, number or name in any of the three that the folder does not hold. Done when: the same data gives byte-identical SVG twice; each of the five loops' chain is at most 260 units tall at 288 units wide, with every label at least 11 px at 320 px (`verify.py`, rule `diagram`); the bar has as many segments as the folder has decisions and its two numbers equal `build.tally`; each drawing has a failing and a passing fixture; `coverage.py` counts their labels.

Section: Queue › Bundle 3 · the case study, second cut (one chat; before the project repos)

Closed 26 December 2026: Pedro, 25 December 2026, on the project pages: "They are fine" (item 051). The chain of the loop is on them. The verdict bar and the timeline are on no page since row T2b (10 December 2026).
