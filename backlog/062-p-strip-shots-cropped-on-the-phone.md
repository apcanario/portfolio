---
id: 062-p-strip-shots-cropped-on-the-phone
type: code
size: S
state: done
blocked_by: []
touches: design/, tools/build.py, tests/, verify.spec.ts
needs_pedro:
place:
model:
done_when: no picture of a brief is cut at 360 and 390 px, nothing scrolls sideways, and a test holds it for all briefs
claim:
closed: 2026-12-27
---

# P-strip Shots cropped on the phone

**P-strip Shots cropped on the phone** (X36, X42, X47, X55): the brief's shot strip trims phone screens and 3:4 posters to a 4:3 box from the top at 412, and the passages pushed the first shot lower on the first screen. One `theme.css` fix for every project. A fault a reader sees.

Built 27 December 2026 (row PF-13, branch `sprint/PF-13`); its merge deploys, after Pedro has looked. Under 560 px the three shots stand side by side, whole, from margin to margin, and a tap opens the file as wide as the screen. Pictures: `docs/plans/pf-13/`.

Section: Proposed
