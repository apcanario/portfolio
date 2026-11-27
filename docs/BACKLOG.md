# Portfolio: backlog

Rows are defined here and in `docs/PLAN.md`. Nothing is built that is not a row. A done row leaves the Queue.

## Queue

### Bundle 1 · the frame (one chat)

- **F1 Builder and deploy.** `tools/build.py` turns `content/` (start with `content/rlx/`, the reference folder), `templates/` and `design/theme.css` into `site/`; `.github/workflows/site.yml` builds and deploys to Pages. Done when: the example project's page is live on the Pages URL; a second copy of the folder under another id adds a second page and a home row with no code change; the build makes no network request.
- **F2 Theme and terrain.** `design/theme.css` from PLAN §6 and `docs/style-reference.jpg` (brutalist Swiss; orange, off-black, off-white; light and dark); fonts as files; `tools/topo.py` (a height field and contour lines, as in `docs/reference/style/make-example.py`). Done when: the same seed gives byte-identical SVG twice; the home terrain has one peak per project with its code and commit count; a fresh agent's comparison of the built home with the style reference has no open finding in either theme; lines move by the core-fixed rule and are still under reduced motion; text contrast is at least 4.5:1 on every ground; no request leaves the site.
- **F3 Contract and checks.** `tools/check.py` for `docs/CONTRACT.md`; `tools/verify.py` for PLAN §4; unit tests. Done when: each rule of PLAN §4 has a failing fixture that names the file and line and a passing one; `verify.py` passes at the five widths.

### Bundle 2 · the content (one chat)

- **C1 Templates.** Home, case, method, about, per PLAN §7 and the ten parts of `docs/CONTRACT.md` (the brief first; each decision's insight inside the section it names), with titles, descriptions and share images. Done when: every element of `reference/current-site/` has a place or is listed as dropped with the reason; the home totals and the method table are computed from the projects' data.
- **C2 Diagram kinds.** `tools/viz.py` with the eight kinds of PLAN §5, starting from Academy's code where a kind exists there. Done when: each kind draws its example at 360 px inside its frame and at 1280 px; every label is read from the data; a diagram with no caption or source fails the check.
- **C3 The five case studies.** Turn `reference/current-site/` into `content/groovebox`, `rstr`, `academy`, `wado-ryu`, `rlx`: `case.toml`, `case.md`, shots, and for each the diagrams PLAN §5 asks for, read from that project's repo as it is today. rlx is rewritten for v2 (two games; v1 archived). Done when: a fresh agent comparing each page with the reference finds no sentence or figure lost without a recorded reason; every stat has a source; every diagram's source line names what it was read from; `reference/` is deleted.

- **R1 About and references.** The about page from `site.toml`; read the three recommendations from https://www.pedrocanario.info/recommendations into `[[references]]` (name, role as Pedro confirms it, the text, the link). Done when: nothing on the page is absent from `site.toml` or `docs/reference/profile.md`; no reference is published without H4.

### Bundle 3 · the feed (one chat here, then one short chat per project repo)

- **A2 Fetch, the rest.** A2a (Done) connected the five repos. Left: run `check.py` on each fetched folder and restore the last snapshot when it fails, the denylist gate, and a fresh review of `tools/fetch.py` and `fetch.yml`, which were built without one. Done when: with a test source, a change to its `case.toml` reaches the live site with no manual step; a source that fails the check keeps its last snapshot while the others update, and the run says which failed; a denylisted term never reaches `site/`.
- **A1 The case prompt in each repo.** rlx and Academy are done (see Done). For groovebox (grv) and rstr, when their sessions end, and wado-ryu: run `docs/CASE-PROMPT.md` in the repo. The fetcher picks the folder up by itself. One repo per chat, on Pedro's word. Done when: the fetched snapshot is byte-identical to the folder that was local.
- **A4 The run-rule line.** In each project's run rules or plan: "A row that changes anything stated in `portfolio/` updates it in the same commit; a decision worth telling goes into `portfolio/notes.md`." Done when: the line is in each repo's process file and its next build chat's changelog entry shows it was followed.

## Only Pedro

- **H2** `denylist.txt`: the private terms that must never be published (employer and product names, people, anything else).
- **H3** `site.toml`: the drafted headline and bio, the contact address, and whether the about page names your employer.
- **H4** People: the three referees from your earlier site (still willing, current titles), and the people named in the handbook's case study.

## Parked

P1 to P6: PLAN §11.

## Proposed

- X1 `learning`'s landing script counts `portfolio/` as build-relevant (13 paths), so adding the folder ran Academy's full verification, about 14 minutes with the landing lock held. Propose in the Learning backlog: leave `portfolio/` out of the build-relevant paths in `kit/land.py`.
- X2 `docs/method.md` in `learning` does not yet carry the standing line (a row that changes anything stated in `portfolio/` updates it). Propose in the Learning backlog.

## Done

- A1b Academy (2026-11-27): `portfolio/` landed in `apcanario/learning` through `kit/land.py` (its row S-PF1, commit `fd1b53d`), fetched here.
- A1a rlx (2026-11-27): `portfolio/` pushed to `apcanario/4rk4d3` (its row PF1), the reference folder for the contract.
- S2 Look (2026-11-27): Pedro's direction (brutalist Swiss in the manner of ACG, orange, off-black, off-white, topographic, light and dark), RSTR featured, and his degree wording. PLAN §6 rewritten; `docs/style-reference.jpg`.
- S1 Format (2026-11-27): the case study format for a product strategist and orchestrator, from research (`docs/RESEARCH.md`): a brief that stands alone, six story sections, Decisions in review, Outcome, evidence trail. `docs/CONTRACT.md` rewritten; `docs/CASE-PROMPT.md` is the one prompt for every repo.

- A2a Connect the five repos (2026-11-27): `tools/fetch.py`, `.github/workflows/fetch.yml`, `sources.toml` without kinds. Git facts for all five on every run; a repo's `portfolio/` folder is fetched as soon as it exists.
- H1 Pages source set to GitHub Actions by Pedro (2026-11-27).
