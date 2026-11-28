# Portfolio: backlog

Rows are defined here and in `docs/PLAN.md`. Nothing is built that is not a row. A done row leaves the Queue.

## Queue

Ready to build since 27 Nov 2026: the format (`docs/CONTRACT.md`), the look (`docs/style-reference.jpg`, approved by Pedro: "that's the style") and three real project folders (`content/rlx/`, `content/academy/`, `content/wado-ryu/`) are in place. Three bundles, one chat each, from the starter in `docs/RUN.md`. Each bundle ends with something Pedro can open on his phone.

### Bundle 1 · a live site with three case studies

- **F2 Theme and terrain.** BUILT 27 Nov, awaiting Pedro's look at the screenshots; every checkable line passes. `design/theme.css` from PLAN §6 and `docs/style-reference.jpg`: three colours, light and dark by the device with a switch in the bar (the choice kept in the browser, the page working without it), Archivo variable and Space Mono as files in `design/fonts/`, bands and rules, verdict tags, the stamp. `tools/topo.py`: a seeded height field and contour lines, as `docs/reference/style/make-example.py` draws them, with the motion rule of PLAN §6. Done when: the same seed gives byte-identical SVG twice; the home terrain has one peak per project with its code and commit count; text contrast is at least 4.5:1 on every ground in both themes, measured; lines are still under reduced motion; no request leaves the site; a fresh agent comparing the built home and brief with the style reference, in both themes at 412 px, has no open finding. Whether it has the look is Pedro's call, from the screenshots the bundle sends.
- **C1 Home and case templates.** BUILT 27 Nov, awaiting Pedro's look at the screenshots; every checkable line passes. The home per PLAN §7 (thesis, stance, terrain, the featured projects, totals computed from the projects' data) and the case page in the ten parts of `docs/CONTRACT.md`: the brief first, each decision's insight at the end of the section it names, Decisions in review, Outcome and timeline, What this shows, the evidence trail. Each page has a title, a description and a share image. Done when: every field of the three folders appears on its page or is listed as not shown, with the reason; nothing appears that is not in the folder or `site.toml`; the brief fits one phone screen and a half at 412 px.

### Bundle 2 · five case studies, checked

- **M1 Method, about and CV.** BUILT 27 Nov, awaiting Pedro's look; every checkable line passes except "shown in full": the recommendations page was refused (403) to the shell and only a summary could be read, so every `[[references]]` text is empty and unconfirmed (see H4). Four people listed on that page, not three. `/method/` (the loop, the habits lettered A to I, the projects side by side from each `[method]`, the limits). `/about/` from `site.toml`, with the three recommendations read from https://www.pedrocanario.info/recommendations into `[[references]]` and shown in full; one quoted on the home. `/cv/` from `cv.toml`, with a print stylesheet. Done when: nothing on the three pages is absent from the data; the CV prints on one A4 page from Chrome with no clipped line; no reference is published before H4.

### Responsive pass

- **R2 Fully responsive.** BUILT 28 Nov, awaiting Pedro's look; every checkable line passes (verify at twelve widths, 236 tests). Looked at by eye by a fresh agent only in part: not every page at every width in both themes. Pedro, 27 Nov 2026: the site is fully responsive, not phone-first with wider bands. Real layouts at phone, tablet and desktop: a type and spacing scale that grows, a content width and a column grid per band, multi-column briefs, decisions, shots and tables where the width allows, the terrain scaled to the width, the bar adapting, and nothing stretched, tiny or lost between 320 and 2560 px. `tools/verify.py` runs 320, 360, 412, 560, 600, 768, 820, 1024, 1280, 1440, 1920 and 2560 px in both themes. Done when: verify.py passes at all twelve widths; every page of the site screenshotted at each in both themes has been looked at by a fresh agent against `docs/style-reference.jpg` and PLAN §6 with no open finding; no horizontal scroll except inside a diagram or screen strip; line length of reading text at most about 75 characters at every width. Whether it looks right is Pedro's call, from the screenshots.

### Brief and deep dive

- **R3 Brief and deep dive.** Pedro, 28 Nov 2026: the case study pages are far too long; nobody will read them. Like the apps, a simple and an advanced version, easy to read for an HR person or a hiring manager. Two real pages per project, no script: `/work/<id>/` is the brief (the gist: summary, the four stats, role, the three key decisions with trade-offs, the first three shots, the outcome with what is not measured, the verdicts of Decisions in review as titles with their tags, what this shows, links, a clear way into the deep dive) and `/work/<id>/deep/` is the full page of today with a tab bar (Brief | Deep dive) and a contents list of its parts. The home, previous and next, the method page and the share image point to the brief. Done when: the brief at 412 px is at most three phone screens and at 1280 px at most two screen heights; every field of each project appears on one of its two pages or is listed as not shown, with the reason; each page has its own title, description and canonical address; `verify.py` and `check.py --site` pass on all pages at all twelve widths; the brief reads standalone (no section of it needs the deep page to be understood). Whether it reads right is Pedro's call. **BUILT 28 Nov, awaiting Pedro's look** (review findings fixed; remaining upstream jargon in rlx, academy and wado-ryu brief fields reported by coverage.py).
- **R4 Room to breathe and a process diagram on the brief.** Pedro, 28 Nov 2026, after seeing the R3 brief on his phone (rlx, dark, 412 px): content size is right, but the layout is squashed (text, rules and rows packed together; needs more vertical room) and it still reads as a wall of text; add diagrams that show the process instead of describing it, to break up the reading. Two changes. (1) Spacing: a vertical rhythm in `design/theme.css` for the case pages (brief and deep): more space above and below section headings, between rule and text, between rows of the key decisions, verdict list, "what this shows" and role lists, and more line height in the small mono labels; one scale, no per-page values. (2) Diagrams: each brief shows one process diagram of its own project (the project's existing diagram that explains how the work ran or how the product works: rstr `loop`, rlx and groovebox their loop/process diagram, academy and wado-ryu likewise), declared as data in the project's `diagrams/` folder and drawn by `tools/viz.py` (no new number, name or claim; no new diagram invented here; if a project has none suitable, the row says so and lists it), placed between "Key decisions" and the shots or where the reviewer finds the text densest; at most one on the brief. The R3 length budget (2685 px at 412, 1560 px at 1280) is raised for this row to 3800 px at 412, 2300 at 1024 and 2050 at 1280 (built: tallest 3676 at 412, 2206 at 1024, 1916 at 1280 in web fonts; the diagram is a compact names-and-arrows variant on the brief, evidence trail moved to the deep page; text blocks and rules are 16 px apart; the diagram cell is 540-923 px of it), held by tests in web fonts and both fallbacks. Done when: no two text blocks on the brief touch without a rule and a gap of at least 16 px at 412; the brief at 412 and at 1280 stays under the new budgets; each brief has one diagram, readable at 320 px (text >= 11 px, verify `diagram` rule); `verify.py`, `check.py --site`, coverage and the suite pass; the deep page gets the same rhythm. Whether it breathes is Pedro's call. **BUILT 28 Nov, awaiting Pedro's look** (reviewed once, fixed; jargon left in fetched rlx, academy, wado-ryu diagram and case fields, and rstr case.toml:17 and groovebox case.toml:207, reported by coverage.py).

### Bundle 3 · every project feeds itself (one short chat per repo, on Pedro's word)

- **A1 The case prompt in each repo.** rlx, Academy and the handbook are done. For grv and RSTR when their sessions end: run `docs/CASE-PROMPT.md` in the repo, starting from the folder C3 wrote here. Done when: the fetched snapshot replaces the local folder and the page is unchanged apart from what the prompt's reply lists.
- **A4 The run-rule line** in each project's process file, by the same chat. Done when: the line is there and the repo's next build chat's changelog entry shows it was followed.

## Only Pedro

**Next steps, in order (28 Nov 2026):**
1. Fable design chat (Pedro, 28 Nov): first once R4 is live. Pedro opens it in Fable with the R3 spec prompt; Fable reviews the backlog and specs the brief and deep dive, and its result is compared with the built version before anything else is built.
2. Look at the live briefs (rlx, rstr, groovebox first; phone and desktop): one line per page, "ok" or what is wrong. Closes F2, C1, M1, R2, R3, R4.
3. H4: paste the four referee texts into `site.toml` with `confirmed = true`. H2 / X9: decide the denylist (public, empty). X17: decide the removed claims in the rstr and groovebox `notes.md`.
4. Bundle 3 (A1, A4: the case prompt and the run-rule line in each project repo) pushes to rstr and groovebox. Not started: their tasks run until about 29 Nov 04:00 Lisbon. Start only on Pedro's word.

- **H2** `denylist.txt`: the private terms that must never be published (employer and product names, people, anything else).
- **H3** `site.toml` and `cv.toml`: the drafted headline, bio and CV (from LinkedIn), the contact address, and whether the about page names your employer. The CV does.
- **H4** People: the referees from your earlier site (still willing, current titles). The page lists four: Gary Jarvis, Nathan Guideau, Frank D'Andrea, Filipe Lima. Paste each full text into `[[references]]` in `site.toml` (`text`), keep the ones you want, then set `confirmed = true`; until then nothing of them is published.  The handbook's case study names no one.
- **H5** `apcanario/wado-ryu` keeps three third-party PDFs in `sources/` in a public repo (the federation handbook, its translation, the competition rules). Decide whether they stay. Left out of the published decisions on purpose.

## Parked

P1 to P7: PLAN §11.

## Proposed

- X1 `learning`'s landing script counts `portfolio/` as build-relevant (13 paths), so adding the folder ran Academy's full verification, about 14 minutes with the landing lock held. Propose in the Learning backlog: leave `portfolio/` out of the build-relevant paths in `kit/land.py`.
- X2 `docs/method.md` in `learning` does not yet carry the standing line (a row that changes anything stated in `portfolio/` updates it). Propose in the Learning backlog.

## Done

- X3 rlx `summary` placement (2026-11-28): fixed upstream in `apcanario/4rk4d3` (commit e81b881) on Pedro's word; its `quote` that echoes a barred slogan is still for rlx's design chat.
- C3 grv and RSTR (2026-11-28): `content/groovebox/` and `content/rstr/` written to the contract, fresh-reviewed, fixed, passing `check.py`; `reference/` deleted. Claims the repos do not hold were removed and are listed in each folder's `notes.md` for Pedro (X17).
- F3 Checks (2026-11-27): `tools/check.py` (48 rules, failing and passing fixture each, file and line), `tools/gate.py`, `tools/verify.py` (7 rules, 5 widths, both themes), the workflow wired (X4), `tools/fetch.py` reviewed and hardened. A first run on GitHub is still to come (X19).
- F1 Builder and one workflow (2026-11-27): `tools/build.py`, `.github/workflows/site.yml` (replaces `fetch.yml`). Live line (pages on the Pages URL, an rlx change live after one run) is checked after the push; see CHANGELOG.
- C2 Diagram kinds (2026-11-27): `tools/viz.py`, eight kinds, all fifteen diagrams checked at 360 and 1280 px in both themes.

- A1c The handbook (2026-11-27): `portfolio/` pushed to `apcanario/wado-ryu` (commit `0a01cab`) with a fifth rule in its CLAUDE.md, fetched here. Nine decisions in review: five held, four that need work.
- A1b Academy (2026-11-27): `portfolio/` landed in `apcanario/learning` through `kit/land.py` (its row S-PF1, commit `fd1b53d`), fetched here.
- A1a rlx (2026-11-27): `portfolio/` pushed to `apcanario/4rk4d3` (its row PF1), the reference folder for the contract.
- S2 Look (2026-11-27): Pedro's direction (brutalist Swiss in the manner of ACG, orange, off-black, off-white, topographic, light and dark), RSTR featured, and his degree wording. PLAN §6 rewritten; `docs/style-reference.jpg`.
- S1 Format (2026-11-27): the case study format for a product strategist and orchestrator, from research (`docs/RESEARCH.md`): a brief that stands alone, six story sections, Decisions in review, Outcome, evidence trail. `docs/CONTRACT.md` rewritten; `docs/CASE-PROMPT.md` is the one prompt for every repo.

- A2a Connect the five repos (2026-11-27): `tools/fetch.py`, `.github/workflows/fetch.yml`, `sources.toml` without kinds. Git facts for all five on every run; a repo's `portfolio/` folder is fetched as soon as it exists.
- H1 Pages source set to GitHub Actions by Pedro (2026-11-27).
- X5 Look, for Pedro's call: in light, orange numbers and words become orange blocks (contrast 2.64:1 forbids orange text); the reference shows orange type. The bar has no coordinates and the hero no eyebrow line; the case headline is the project name, not the one-line claim; home peak labels are about 7 px at 1280 px.
- X6 Home shows one stat per project; CONTRACT says the first three show on the home: reconcile.
- X7 Site-wide mono-label rule uppercases some data text (gallery `.source`, `.label` captions): decide whether data text is ever transformed.
- X9 `denylist.txt` is public and empty. Filling it (H2) would publish the private terms. Options: an Actions secret written to the file at run time, or salted hashes. Pedro picks. Until then the denylist checks nothing real.
- X10 `denylist.txt` entries written `employer: Name` are exempt only under `site/cv/` (a convention built in F3; PLAN §7 says the CV may name employers). Pedro to approve with H2.
- X11 Case terrain is a band under the brief on all five case pages; PLAN §6 says full width behind the hero. The theme forbids text on terrain, so PLAN §6 should change (reviewer's view).
- X12 Decide whether Filipe Lima (fourth person on the recommendations page) stays.
- X13 `method_loop` is `rstr` (rlx's loop is v1, its caption says so). Confirm, or choose Academy's. Habit names A to I are drafts; habit H is marked a lesson (its source decision needs work).
- X14 `check.py` warnings on upstream folders: `image.phone` (academy 4, wado-ryu 9 at 721 px; rlx 2 mockups at 540 px), `shows.sentence` (11 across the four case folders), rlx names "Sweeny and colleagues" who is not in `[cleared].people`, rlx and academy `case.md` over 1,200 words, academy `kind` is two words. Fix upstream, in each repo's own chat.
- X16 The CV's three role notes and its summary are not traceable to `docs/reference/profile.md`; the LinkedIn PDF is not in the repo. Pedro to confirm (H3).
- X17 rstr and groovebox: `case.md` stated what the record does not hold, removed pending Pedro: the font download failing on his phone, the AI's wrong diagnosis, the promised fix never written down (listed in `content/rstr/notes.md` and `content/groovebox/notes.md`; groovebox: the Android latency sentence, the "AI music generator" first plan, the Suno and "broad strokes" quotes, the AI interview, the rounded-corners remark, "I noticed and asked", "on my phone"). Also: "Session N" as the public word for "bundle"; the "lessons from Groovebox" line; the Grunge poster shown as the rejected finish.
- X18 The case brief on phones (under 560 px) was tightened (role and key-decision text 14 to 13.5 px, summary 17 to 16 px) so rstr's brief fits 1.5 screens. Visible on all four briefs: Pedro's look.
- X19 First GitHub runs (28 Nov): deploy works; the gate kept rlx's fixed snapshot while upstream was bad; `verify.py` and the tests passed on the runner after four fixes (see CHANGELOG). The first Bundle 2 run failed once at Deploy with "no artifact found" half a second after a successful upload (a GitHub timing flake, not repeated). Open: whether a daily run stays green.
- X8 `*word*` in `site.toml`'s thesis marks the orange word; unmarked, the last word is orange. Mark it.
