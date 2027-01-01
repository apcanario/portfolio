**Portfolio: backlog**

Rows are defined here and in `docs/PLAN.md`. Nothing is built that is not a row. A done row leaves the Queue.

**Queue**

Ready to build since 27 Nov 2026: the format (`docs/CONTRACT.md`), the look (`docs/style-reference.jpg`, approved by Pedro: "that's the style") and three real project folders (`content/rlx/`, `content/academy/`, `content/wado-ryu/`) are in place. One chat per bundle, from the starter in `docs/RUN.md`. Each bundle ends with something Pedro can open on his phone.

**State, 1 January 2027: no bundle is open.** Bundle 23 (R-T3) is dropped, overtaken by row PF-37: no page shows the seven folders' texts. What is open is an item of its own, under Waiting, Ready and Inbox. Bundles 15 to 21 (T3a to T3g) and Bundle 22 (T4) are built (11 Dec 2026); Pedro asked for the rewrites first and the review after ("Let's do the rest of the projects before going back and reviewing"). Bundles run in number order, one per chat, and this line names the next one; the chat that closes a bundle moves it on. Bundle 14 and its follow-up T2e are built (10 Dec 2026; closed 26 Dec 2026 on Pedro's answers). Bundles 12 and 13 are folded into Bundles 15 and 16 (10 Dec 2026), so there is one sequence. Bundles 1 to 11 are built: a chat does not rework them. Pedro's answers of 25 Dec 2026 closed their rows but three, 005, 015 and 024, closed on 1 January 2027.

**Bundle 1 · a live site with three case studies**

**Bundle 2 · five case studies, checked**

**Responsive pass**

**Bundle 3 · the case study, second cut (one chat; before the project repos)**

Specified 28 Nov 2026 in a Fable design chat, after Pedro's verdict on R3 and R4: content right, layout fixed by the 16 px rhythm, still a wall of text, four phone screens (3676 px at 412) is not a brief. The pages as specified are PLAN §7; the drawings PLAN §5. Rows in build order.

**Seen.** The first cut of these rows was written without a page in view. On Pedro's word the same chat then rendered the site locally (nothing committed) and looked at rlx, rstr and groovebox, brief and deep, at 412 and 1280 px in dark, and measured every cell. The rows below carry the measured figures. Not looked at: light theme, academy and wado-ryu, widths other than those two.

**What the pages show.** The brief's first phone screen is right and stays: name, summary, the stamp, four numbers, ending at 588 to 630 px. Below it, Role and Key decisions are 810 to 940 px of paragraphs before the first picture; that is the wall of text. The figure is a column of six to eight boxes that are mostly empty, in a cell of 365 to 477 px, beside a Role text that says the same. The shots are the only colour on the page and sit halfway down. At 1280 the figure's column leaves about 400 px blank under it. The deep page is 19,269 to 24,364 px at 412, 21 to 27 phone screens: Decisions in review alone is 3,425 to 5,214 px of four-paragraph entries, and every insight in it is also shown at the end of its section. The rule of this bundle: a visual takes the place of the text it draws, and nothing is said twice on one page. Counted from the fields the brief shows, a brief today is 456 to 673 words (rlx 476, rstr 650, groovebox 673); after these rows, 220 to 299.

**Bundle 4 · rstr feeds itself (worked 29 Nov 2026; pushed to `apcanario/rstr` as 7975941)**

After Bundle 3, so the folder goes to rstr with R5's fields and the contract's limits already in it. Pushes to `apcanario/rstr` only; groovebox is Bundle 5.

**Bundle 5 · groovebox feeds itself (worked 29 Nov 2026 on Pedro's word; pushed to `apcanario/groovebox` as 96e890d)**

Same two rows as Bundle 4, for `apcanario/groovebox`.

**Bundle 6 · look and layout fixes from Bundle 3's visual pass (29 Nov 2026)**

Rows X28 to X31 are visual: BUILT, every checkable line passes. X29 to X31 closed 26 Dec 2026; X28 (item 015) was dropped on 1 January 2027, overtaken.

**Bundle 7 · the opening passage (built 29 Nov 2026; one chat; this repo only)**

Specified 29 Nov 2026 in a Fable design chat. The rule and the five passages are `docs/NARRATIVE.md`; the pages as specified are PLAN §7. **Not seen:** written as text, without a page in view, at Pedro's request. N2 measures and sends the screenshots.

**Bundle 8 · the home, second cut (one chat; this repo only)**

Pedro, 29 Nov 2026, on a 1440 px screenshot of the home: the list of projects adds scroll for nothing on a wide screen; a brutalist grid of squares instead; the hero must not run below the fold; the orange "05 projects" block belongs inside the terrain as part of one composition, not as a full-width band. On the phone the vertical sequence stays, with the orange numbers. **Seen:** a local mock (CSS over the built home, nothing committed) at 1440 by 900 and at 412, in dark; Pedro saw both and the phone list. Not seen: light, tablet widths, 1920 and up.

**Bundles 9 to 13 · the passages land in the project repos (after Bundle 7; one repo per bundle, one bundle per chat)**

Each runs in the project's own repo, in a Fable design chat with no agents, and changes two fields. A build agent does not write Pedro's voice (PLAN §10). Order: the repos with no session running first. A chat does not start one while Pedro has a session open in that repo (`docs/RUN.md`); if the next one is busy, it stops and says so, and does not skip ahead.

**What every one of them does (rows N3a to N3e).** In `portfolio/case.toml`: `why` is the project's passage from `docs/NARRATIVE.md`, byte for byte; `summary` is cut to the result within 25 words, by deletion where it can be. `portfolio/notes.md` gets a dated line with the old `why`, the words removed from `summary`, and "Pedro, 29 Nov 2026" as the source of a year count. Each clause of the passage is read against the record; one the record contradicts is not reworded but reported to Pedro. Nothing else in the folder changes. Academy lands through `kit/land.py`. Then the fetch here. Done when, per repo: the fetched `why` equals the passage in `docs/NARRATIVE.md`; `check.py` gives no `why` or `summary` warning on that folder; its brief is inside N2's ceilings; the reply lists every word removed.

**Bundle 14 · the format follows the tone (specified 10 Dec 2026; one build chat; this repo only)**

Specified in a Fable design chat on Pedro's word: the case studies read as an audit ("held", "needs work", "not measured") and are too long. The rule is `docs/TONE.md`; the plan and sources `docs/archive/2026-12-10-tone-plan.md`; the target, worked on one case, `docs/archive/2026-12-10-groovebox-pilot.md`. **Not seen:** specified as text, no page rendered. Old folders keep publishing until their T3 row lands: every change below reads both shapes, and nothing fails on a folder still in the old one.

**Bundles 15 to 21 · each project is rewritten in its own repo (after Bundle 14; one repo per chat)**

Fable design chat, no agents, by the new `docs/CASE-PROMPT.md`, to `docs/TONE.md` and its length table. Each also sets `why` from `docs/NARRATIVE.md` where a passage exists (this closes N3a and N3b). A chat does not start while Pedro has a session open in that repo. Each needs one thing from Pedro first: his line on use for that project (`[outcome].use`); without it the row runs and leaves `use` out.

**Bundle 22 · T4, the site follows the rewrites (11 Dec 2026, on Pedro's word: "do what must be done")**

**Bundle 23 · R-T3, the review of the seven rewritten folders (after Pedro's look; one chat, this repo, read only in the project repos unless he says)**

**Row A5 · ram joins the site (6 Dec 2026, on Pedro's word, out of sequence; Bundle 12 stays next)**

**Row P1 · rcl joins the site, as a private project (12 Dec 2026, on Pedro's word, out of sequence; Bundle 23 stays next)**

**Row P2 · the lead figure, and brain first (12 Dec 2026, on Pedro's word: "Of course it should be ... front and center of the portfolio")**

**Row P3 · the lead figure on the brief (12 Dec 2026, on Pedro's word: "Just do it")**

**Row S1 · the site says who he is at executive level, and shows the pace (12 Dec 2026, on Pedro's word, out of sequence; Bundle 23 stays next)**

**Row S2 · first screen, three lead, live links, /beliefs/, references (13 Dec 2026, on Pedro's word)**

**Row W1 · the suite, in Pedro's words: the home and the case studies (20 Dec 2026, on Pedro's word, out of sequence; Bundle 23 stays next) · DONE 21 Dec 2026: the home's Suite band, agreed word for word and live; no case changed (docs/CHANGELOG.md)**

Pedro, 20 Dec 2026, in the chat that built esc's case: "you can take any of this that you want for the actual portfolio, like main pages, and for the other apps, and you can spread around these pieces of things that I said about the purpose of most of these apps"; "I will want to run that homepage text and the whole of the other pages texts through again, because they still sound robotic, and maybe we can use this to help out." And, the same evening, the limit: "I don't have to hide my anxiety. Shit happens. I just don't want to make that my whole personality."

**Only Pedro**

**Next steps, in order (28 Nov 2026, after the design chat):**

**Parked**

P1 to P7: PLAN §11.

**Restructure run**

**Lean rows (restructure step H2, 22 Dec 2026)**

LR1 to LR3 are BUILT (22 Dec 2026, merged): `docs/CHANGELOG.md`; the deleted tests, each with what covers its rule now, are in `docs/lean-report.md`.

**Proposed**

Folded on 6 Dec 2026 (Pedro: "depile it now") from 46 rows into the groups below; every original row, verbatim, is in `docs/archive/2026-12-06-proposed-before-lean.md`. Pure nits (stray rules, orphan words, a pager cell, ellipsis placement: X38, X44, X56, X58 to X61, X66) are dropped under RUN.md's lean rule.

**Done**
