---
id: 021-r10-home-squares-on-a-wide-screen-the-hero-insid
type: code
size:
state: done
blocked_by: [103-look-at-the-pages-built-since-29-november]
touches:
needs_pedro:
place:
model:
done_when:
claim:
closed: 2026-12-26
---

# R10 Home: squares on a wide screen, the hero inside the fold

**R10 Home: squares on a wide screen, the hero inside the fold.** BUILT 29 Nov, awaiting Pedro's look at screenshots at 1440 and 412 in both themes; every checkable line passes except "`line` whole on the brief" (no brief shows it; X57); the 16 px rhythm inside a square has a declared exemption under 248 px (CHANGELOG). From 1024 px the five projects are one row of five squares, each a link to the brief: code, the arrow, the first stat's value as a large orange number over its label, `line` cut to two lines, kind, name. No Work heading. From 768 to 1023 px, three across, the orange block as the sixth square. Below 768 px the list of R9 stays as it is, and its first stat's value becomes the same large orange number beside its label; the stance band stays full width there. From 1024 px the stance band is gone and its content (the count, the stance) is an orange square one grid column wide in the top left corner of the terrain, on the first project square's column; `tools/topo.py` picks the first seeded layout that leaves that square clear of every peak, label and count plate. The hero: at 1280 by 800, 1440 by 900 and 1920 by 1080 the headline is one line and the terrain takes the rest of the first screen, so the terrain ends at the fold and the squares begin under it, with no script. Supersedes R9's row for 768 px and up and its ceiling there. Done when: at those three sizes the terrain's bottom edge is within 8 px of the fold and no peak is clipped or covered; at 412 by 915 the headline and terrain end above the fold; the squares are square within 1 px and no text in one is clipped or overlaps at 1024, 1280, 1440, 1920 and 2560; a `line` longer than two lines ends in an ellipsis and is whole on the brief; the page is at most 2400 px tall at 1440 (3153 on 29 Nov; 2332 in the mock); the phone list is at most 1250 px at 412 (1193 in the mock); orange text and blocks pass the contrast rule in both themes (light uses X28's treatment); `verify.py` at twelve widths in both themes and the suite pass. Whether it is the composition he meant is Pedro's call, from screenshots at 1440 and 412 in both themes.

Section: Queue › Bundle 8 · the home, second cut (one chat; this repo only)

Closed 26 December 2026: overtaken. The squares and the hero of this row are gone: rows PF9 (23 December 2026) and HOME-HUB (25 December 2026) built the home again, and he said yes to the built home on 25 December 2026 (row HOME-HUB, `docs/CHANGELOG.md`).
