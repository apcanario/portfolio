---
id: 005-r2-fully-responsive
type: code
size:
state: dropped
blocked_by: [051-the-case-pages-brief-and-deep-rlx-rstr-and-groov]
touches:
needs_pedro:
place:
model:
done_when:
claim:
closed: 2027-01-01
---

# R2 Fully responsive

**R2 Fully responsive.** BUILT 28 Nov, awaiting Pedro's look; every checkable line passes (verify at twelve widths, 236 tests). Looked at by eye by a fresh agent only in part: not every page at every width in both themes. Pedro, 27 Nov 2026: the site is fully responsive, not phone-first with wider bands. Real layouts at phone, tablet and desktop: a type and spacing scale that grows, a content width and a column grid per band, multi-column briefs, decisions, shots and tables where the width allows, the terrain scaled to the width, the bar adapting, and nothing stretched, tiny or lost between 320 and 2560 px. `tools/verify.py` runs 320, 360, 412, 560, 600, 768, 820, 1024, 1280, 1440, 1920 and 2560 px in both themes. Done when: verify.py passes at all twelve widths; every page of the site screenshotted at each in both themes has been looked at by a fresh agent against `docs/style-reference.jpg` and PLAN §6 with no open finding; no horizontal scroll except inside a diagram or screen strip; line length of reading text at most about 75 characters at every width. Whether it looks right is Pedro's call, from the screenshots.

Section: Queue › Responsive pass

Still open, 26 December 2026: Pedro said on 25 December 2026 that the project pages, About, CV and Method are right. Left: the look of a fresh agent at every page, at each width and in both themes, was done only in part (28 November 2026), and no later change replaced it. The rule pack measures five widths, not twelve; it does not look.

Dropped 1 January 2027, overtaken: the brief and the deep page that it names are gone (row PF-37, `docs/CHANGELOG.md`). The pages in their place were compared with the approved drawings at 390, 768 and 1440 px (row PF-38), and the home, `/work/`, `/about/` and the menu at five widths, light and dark (row PF-36).
