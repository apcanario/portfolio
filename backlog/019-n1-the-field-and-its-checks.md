---
id: 019-n1-the-field-and-its-checks
type: code
size:
state: done
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when:
claim:
---

# N1 The field and its checks

**N1 The field and its checks.** BUILT 29 Nov; every checkable line passes except "no `why` warning": `why.opening` warns on rlx, whose `why` and groovebox's both begin "I wanted"; it clears when N3 lands either (CHANGELOG). `docs/CONTRACT.md`: `why` becomes the opening passage, first person, at most 60 words and three sentences, written to `docs/NARRATIVE.md`; `summary` narrows to the result, at most 25 words (40 today). `tools/check.py`: `why.words` warns above 60; `summary.words` warns above 25 and still fails above 40, so a fetched folder keeps publishing until its N3 row lands; a site-level rule `why.opening` warns when two projects' `why` begin with the same two words. `docs/CASE-PROMPT.md` names both limits and says the passage is copied from `docs/NARRATIVE.md`, never written or reworded by an agent. Done when: each rule has a failing and a passing fixture; on today's five folders `check.py` gives the `summary.words` warning and no `why` warning; CONTRACT and the case prompt read as above; no folder changed.

Section: Queue › Bundle 7 · the opening passage (built 29 Nov 2026; one chat; this repo only)
