---
id: 065-p-small-diagram-text-under-11-px
type: code
size: S
state: done
blocked_by: []
touches: design/theme.css, tests/
needs_pedro:
place:
model:
done_when: no text in a drawing is under 11 px on the screen, cut, or on another label at 360, 390 and 1280 px on any page, and a test measures it
claim:
closed: 2026-12-27
---

# P-small Diagram text under 11 px

**P-small Diagram text under 11 px** (X37): SVG labels scaled by viewBox reach 7 to 9 px at 1280 and the `small` floor misses them (seen with the old `verify.py`). A fault a reader sees.

Measured 27 December 2026 (row PF-14, branch `sprint/PF-14`): the 7 to 9 px do not hold. The smallest text of the 24 drawings is 11.00 px on the screen, and it was 11.00 px in a build of 9734969, the commit of this note (29 November). It was probably read by eye from a picture. The measuring found another fault: on `/work/brain/`, from 1024 px, the drawing was 700 px wide in a column of 284 to 479 px, so 7 labels were cut at 1280. Repaired; its merge deploys, after Pedro has looked. The list and the pictures: `docs/plans/pf-14/`.

Section: Proposed
