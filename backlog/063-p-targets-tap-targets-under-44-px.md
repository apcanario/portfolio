---
id: 063-p-targets-tap-targets-under-44-px
type: code
size:
state: inbox
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when:
claim:
---

# P-targets Tap targets under 44 px

**P-targets Tap targets under 44 px** (restructure step C2, 21 Dec 2026; Pedro, the same day: leave the rule out, he reviews the buttons later). The rule pack's `targets` rule gave 6,072 findings on 77 elements: the header links 35 px tall, the theme switch 28 px, the Brief / Deep dive tabs. `verify.spec.ts` leaves the rule out. Open: raise the targets, exempt them (`@target <selector>` in `theme.css`) or lower the threshold, then put the rule back. No button was changed.

Section: Proposed

1 January 2027: the menu is larger on every page (row PF-36), and the brief and deep pages are gone (row PF-37). The rule is still left out in `verify.spec.ts`; the buttons of today are not measured.
