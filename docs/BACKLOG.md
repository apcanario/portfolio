# Portfolio: backlog

Rows are defined here and in `docs/PLAN.md`. Nothing is built that is not a row. A done row leaves the Queue.

## Queue

Ready to build since 27 Nov 2026: the format (`docs/CONTRACT.md`), the look (`docs/style-reference.jpg`, approved by Pedro: "that's the style") and three real project folders (`content/rlx/`, `content/academy/`, `content/wado-ryu/`) are in place. Three bundles, one chat each, from the starter in `docs/RUN.md`. Each bundle ends with something Pedro can open on his phone.

### Bundle 1 · a live site with three case studies

- **F2 Theme and terrain.** BUILT 27 Nov, awaiting Pedro's look at the screenshots; every checkable line passes. `design/theme.css` from PLAN §6 and `docs/style-reference.jpg`: three colours, light and dark by the device with a switch in the bar (the choice kept in the browser, the page working without it), Archivo variable and Space Mono as files in `design/fonts/`, bands and rules, verdict tags, the stamp. `tools/topo.py`: a seeded height field and contour lines, as `docs/reference/style/make-example.py` draws them, with the motion rule of PLAN §6. Done when: the same seed gives byte-identical SVG twice; the home terrain has one peak per project with its code and commit count; text contrast is at least 4.5:1 on every ground in both themes, measured; lines are still under reduced motion; no request leaves the site; a fresh agent comparing the built home and brief with the style reference, in both themes at 412 px, has no open finding. Whether it has the look is Pedro's call, from the screenshots the bundle sends.
- **C1 Home and case templates.** BUILT 27 Nov, awaiting Pedro's look at the screenshots; every checkable line passes. The home per PLAN §7 (thesis, stance, terrain, the featured projects, totals computed from the projects' data) and the case page in the ten parts of `docs/CONTRACT.md`: the brief first, each decision's insight at the end of the section it names, Decisions in review, Outcome and timeline, What this shows, the evidence trail. Each page has a title, a description and a share image. Done when: every field of the three folders appears on its page or is listed as not shown, with the reason; nothing appears that is not in the folder or `site.toml`; the brief fits one phone screen and a half at 412 px.

### Bundle 2 · five case studies, checked

- **F3 Checks.** `tools/check.py` for `docs/CONTRACT.md` and PLAN §4 (shape, word budget, images, links, the denylist, cleared names), run by the workflow on every fetched folder: a folder that fails keeps its last snapshot and the run says which. `tools/verify.py` for the built site at 360, 412, 768, 1280 and 1440 px in both themes. A fresh review of `tools/fetch.py`, built on 27 Nov without one. Done when: each rule has a failing fixture that names the file and line, and a passing one; a denylisted term never reaches `site/`; `verify.py` passes.
- **C3 grv and RSTR, for now from here.** `content/groovebox/` and `content/rstr/` written to the contract by the method of `docs/CASE-PROMPT.md`, reading each repo (read only: grv and RSTR have sessions running) and `reference/current-site/` for the approved story. Decisions in review from each repo's own record. Done when: a fresh agent finds no sentence or figure of the reference lost without a recorded reason; every stat has a source; each folder passes `check.py`; `reference/` is deleted.
- **M1 Method, about and CV.** `/method/` (the loop, the habits lettered A to I, the projects side by side from each `[method]`, the limits). `/about/` from `site.toml`, with the three recommendations read from https://www.pedrocanario.info/recommendations into `[[references]]` and shown in full; one quoted on the home. `/cv/` from `cv.toml`, with a print stylesheet. Done when: nothing on the three pages is absent from the data; the CV prints on one A4 page from Chrome with no clipped line; no reference is published before H4.

### Bundle 3 · every project feeds itself (one short chat per repo, on Pedro's word)

- **A1 The case prompt in each repo.** rlx, Academy and the handbook are done. For grv and RSTR when their sessions end: run `docs/CASE-PROMPT.md` in the repo, starting from the folder C3 wrote here. Done when: the fetched snapshot replaces the local folder and the page is unchanged apart from what the prompt's reply lists.
- **A4 The run-rule line** in each project's process file, by the same chat. Done when: the line is there and the repo's next build chat's changelog entry shows it was followed.

## Only Pedro

- **H2** `denylist.txt`: the private terms that must never be published (employer and product names, people, anything else).
- **H3** `site.toml` and `cv.toml`: the drafted headline, bio and CV (from LinkedIn), the contact address, and whether the about page names your employer. The CV does.
- **H4** People: the three referees from your earlier site (still willing, current titles). The handbook's case study names no one.
- **H5** `apcanario/wado-ryu` keeps three third-party PDFs in `sources/` in a public repo (the federation handbook, its translation, the competition rules). Decide whether they stay. Left out of the published decisions on purpose.

## Parked

P1 to P7: PLAN §11.

## Proposed

- X1 `learning`'s landing script counts `portfolio/` as build-relevant (13 paths), so adding the folder ran Academy's full verification, about 14 minutes with the landing lock held. Propose in the Learning backlog: leave `portfolio/` out of the build-relevant paths in `kit/land.py`.
- X2 `docs/method.md` in `learning` does not yet carry the standing line (a row that changes anything stated in `portfolio/` updates it). Propose in the Learning backlog.

## Done

- F1 Builder and one workflow (2026-11-27): `tools/build.py`, `.github/workflows/site.yml` (replaces `fetch.yml`). Live line (pages on the Pages URL, an rlx change live after one run) is checked after the push; see CHANGELOG.
- C2 Diagram kinds (2026-11-27): `tools/viz.py`, eight kinds, all fifteen diagrams checked at 360 and 1280 px in both themes.

- A1c The handbook (2026-11-27): `portfolio/` pushed to `apcanario/wado-ryu` (commit `0a01cab`) with a fifth rule in its CLAUDE.md, fetched here. Nine decisions in review: five held, four that need work.
- A1b Academy (2026-11-27): `portfolio/` landed in `apcanario/learning` through `kit/land.py` (its row S-PF1, commit `fd1b53d`), fetched here.
- A1a rlx (2026-11-27): `portfolio/` pushed to `apcanario/4rk4d3` (its row PF1), the reference folder for the contract.
- S2 Look (2026-11-27): Pedro's direction (brutalist Swiss in the manner of ACG, orange, off-black, off-white, topographic, light and dark), RSTR featured, and his degree wording. PLAN §6 rewritten; `docs/style-reference.jpg`.
- S1 Format (2026-11-27): the case study format for a product strategist and orchestrator, from research (`docs/RESEARCH.md`): a brief that stands alone, six story sections, Decisions in review, Outcome, evidence trail. `docs/CONTRACT.md` rewritten; `docs/CASE-PROMPT.md` is the one prompt for every repo.

- A2a Connect the five repos (2026-11-27): `tools/fetch.py`, `.github/workflows/fetch.yml`, `sources.toml` without kinds. Git facts for all five on every run; a repo's `portfolio/` folder is fetched as soon as it exists.
- H1 Pages source set to GitHub Actions by Pedro (2026-11-27).
- X3 Upstream `4rk4d3/portfolio/case.toml`: `summary` sits under `[method]`; the build falls back and warns. Fix there; F3's `check.py` rejects it. Also its quote "Just do it right." echoes the slogan of the brand PLAN §6 bars: reword in rlx's design chat.
- X4 F3: `check.py` enforces the contract's required diagrams (`ia`, `loop`, at least one `decision`); `build.py` deliberately does not. Wire `check.py` and `verify.py` into `site.yml` (Playwright install).
- X5 Look, for Pedro's call: in light, orange numbers and words become orange blocks (contrast 2.64:1 forbids orange text); the reference shows orange type. The bar has no coordinates and the hero no eyebrow line; the case headline is the project name, not the one-line claim; home peak labels are about 7 px at 1280 px.
- X6 Home shows one stat per project; CONTRACT says the first three show on the home: reconcile.
- X7 Site-wide mono-label rule uppercases some data text (gallery `.source`, `.label` captions): decide whether data text is ever transformed.
- X8 `*word*` in `site.toml`'s thesis marks the orange word; unmarked, the last word is orange. Mark it.
