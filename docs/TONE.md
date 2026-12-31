# The tone

Decided by Pedro on 10 Dec 2026 in a design chat (Fable 5.2). It binds every text a case study publishes. `docs/NARRATIVE.md` still binds the opening passages; this file binds the rest. The rows that build it are T2 and T3 in `docs/BACKLOG.md`. The plan and its sources: `docs/archive/2026-12-10-tone-plan.md`. A worked example: `docs/archive/2026-12-10-groovebox-pilot.md`.

## Why

Pedro, 10 Dec 2026: the case studies "read too hard. Not verified. Decisions held. That's not true. I built apps for myself, and I'm using them." And: "'Needs work, not verified, etc' reads like negligence and poor planning." And on length: "Aren't they fucking huge and boring?"

The cause was the format, not the wording: a verdict on every decision, a mandatory "not measured" line, a section named "Where it went wrong", and a prompt that told the writer to go looking for failures. An audit format writes audit prose.

## What a case study is

A portfolio of experiments by someone who knew what he was looking for and made the tool to get it. Each one is three things at once: a tool he uses, something learned in a field he cares about, and one more run of the same way of building with AI.

## The rules

1. **Value first.** A page opens on what the thing does for him now. Then the calls that made it that way. Then what he took from it.
2. **Outcome and knowledge, both.** Every case says what he got and what he learned. "What he learned" is about the subject (sound, type, games, teaching) or about building with AI, not about himself. A case may have no learning (Pedro, 26 Dec 2026: "Not everything needs a learning, sometimes it's just to be used"); then it says only what he got.
3. **Talk, don't report.** First person, active verbs, contractions allowed. Sentences of different lengths. Slightly informal, steady: no hedging, no hype, no exclamation marks. One dry line a page at most.
4. **A change of course is welcome; a verdict is not.** Something that went wrong is told in one or two sentences that end in what he changed. No labels on decisions. Two or three changes of course a case, chosen because they changed the product.
5. **Say how it is known, not what is unmeasured.** "I use it" is evidence for a tool built for one person. A thing not yet done is said once, under what is next, as a plan.
6. **Nothing invented.** Every number, date and quote still comes from the project's record. Tone changes what is chosen and how it is said, never the facts. A line about use is Pedro's own or it is not written.
7. **The reader is not in the repo.** No row codes, no file names, no "the record", no process words. Build-process detail (a loosened test, a late merge, a branch rule) belongs nowhere on the site (until 24 Dec 2026 it went to `/method/`, as a lesson about the process; Pedro took that list out, row 113).
8. **No template.** No two cases open or close the same way (as NARRATIVE rule 5).

## Words that do not appear on a page

held, verdict, verified, unverified, not verified, not measured, needs work, the record, row, bundle, evidence trail, failure (as a label), negligence words in general. "Review" and "check" are fine as plain verbs.

## Length

**Row PF-37 (31 Dec 2026):** a project has one page, `docs/CONTRACT.md`, "The page of a project", and the brief and the deep dive are gone. The table stays for the folders. Its other rules bind the new texts too: value first, no verdict, the reader is not in the repo.

Measured on 10 Dec 2026: deep pages of 21 to 27 phone screens, 850 to 1,330 words of story plus 9 to 12 decisions of four paragraphs, up to 18 shots.

| | Now | Target |
|---|---|---|
| Brief | up to 360 words | about 300 at most (200 until row T2e, 10 Dec 2026: Pedro picked the three key calls with their text on the brief) |
| Deep dive, all text | 2,000 to 3,000 words | about 450, 600 at most for the story; about 700 for the whole page with its head, contents, loop and record (row T2e: the loop draws role names only, `[role]` shows `me` alone) |
| Calls shown | 9 to 12, each four fields | 4 at most, each two or three sentences |
| Changes of course | 3 to 7 "needs work" | 2 or 3 |
| Shots | up to 18 | 6 at most; mockups only where the before and after is the point |
| Sections | 8 | 5: What I got, The calls that shaped it, How it was built, What changed along the way, What I took from it |

Diagrams: every project carries one `loop`; every other diagram is optional (row T2e, Pedro's pick of 10 Dec 2026). On the deep page the loop shows role names only.

What leaves the page stays in the project's repo (`portfolio/notes.md` and its own docs). The page does not link to it as proof.

## One exception (Pedro, 12 Dec 2026)

For the second brain (`content/brain/`), What I took from it is about him: a UX designer architected the system, and he learns what he does not know until it works. His word in the Personal Assistant chat that day. Rule 2 stands for every other case.
