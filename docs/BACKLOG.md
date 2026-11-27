# Portfolio: backlog

Rows are defined here and in `docs/PLAN.md`. Nothing is built that is not a row. A done row leaves the Queue.

## Queue

### Bundle 1 · the frame (one chat)

- **F1 Builder and deploy.** `tools/build.py` turns `content/` (start with `examples/portfolio/` copied to `content/rlx/`), `templates/` and `design/theme.css` into `site/`; `.github/workflows/site.yml` builds and deploys to Pages. Done when: the example project's page is live on the Pages URL; a second copy of the folder under another id adds a second page and a home row with no code change; the build makes no network request.
- **F2 Theme and terrain.** `design/theme.css` from PLAN §6 after reading Academy's and the handbook's tokens; fonts as files; `tools/topo.py`. Done when: the same seed gives byte-identical SVG twice; the home terrain has one peak per project in its accent; lines move by the core-fixed rule and are still under reduced motion; text contrast is at least 4.5:1 on every ground; no request leaves the site.
- **F3 Contract and checks.** `tools/check.py` for `docs/CONTRACT.md`; `tools/verify.py` for PLAN §4; unit tests. Done when: each rule of PLAN §4 has a failing fixture that names the file and line and a passing one; `verify.py` passes at the five widths.

### Bundle 2 · the content (one chat)

- **C1 Templates.** Home, case, method, about, per PLAN §7, with titles, descriptions and share images. Done when: every element of `reference/current-site/` has a place or is listed as dropped with the reason; the home totals and the method table are computed from the projects' data.
- **C2 Diagram kinds.** `tools/viz.py` with the seven kinds of PLAN §5, starting from Academy's code where a kind exists there. Done when: each kind draws its example at 360 px inside its frame and at 1280 px; every label is read from the data; a diagram with no caption or source fails the check.
- **C3 The five case studies.** Turn `reference/current-site/` into `content/groovebox`, `rstr`, `academy`, `wado-ryu`, `rlx`: `case.toml`, `case.md`, shots, and for each the diagrams PLAN §5 asks for, read from that project's repo as it is today. rlx is rewritten for v2 (two games; v1 archived). Done when: a fresh agent comparing each page with the reference finds no sentence or figure lost without a recorded reason; every stat has a source; every diagram's source line names what it was read from; `reference/` is deleted.

### Bundle 3 · the feed (one chat here, then one short chat per project repo)

- **A2 Fetch, the rest.** A2a (Done) connected the five repos. Left: run `check.py` on each fetched folder and restore the last snapshot when it fails, the denylist gate, and a fresh review of `tools/fetch.py` and `fetch.yml`, which were built without one. Done when: with a test source, a change to its `case.toml` reaches the live site with no manual step; a source that fails the check keeps its last snapshot while the others update, and the run says which failed; a denylisted term never reaches `site/`.
- **A1 Move each folder home.** For groovebox, rstr, 4rk4d3 and wado-ryu: commit `content/<id>/` to that repo as `portfolio/`. The fetcher picks it up by itself. One repo per chat, on Pedro's word. Done when: the fetched snapshot is byte-identical to the folder that was local.
- **A4 The run-rule line.** In each project's run rules or plan: "A row that changes anything stated in `portfolio/` updates it in the same commit; a decision worth telling goes into `portfolio/notes.md`." Done when: the line is in each repo's process file and its next build chat's changelog entry shows it was followed.
- **A3 Academy's folder.** `learning` is public since 27 Nov 2026, so Academy is fetched like the others: commit `content/academy/` to `apcanario/learning` as `portfolio/`. ⚠ Must be a row of `learning/docs/BACKLOG.md`, landed with `kit/land.py`; it touches no Academy page.

## Only Pedro

- **H2** `denylist.txt`: the private terms that must never be published (employer and product names, people, anything else).
- **H3** `site.toml`: bio, contact, and whether the repos are linked from the case pages.
- **H4** The people named or quoted in the handbook's case study: cleared or removed.

## Parked

P1 to P6: PLAN §11.

## Proposed

## Done

- A2a Connect the five repos (2026-11-27): `tools/fetch.py`, `.github/workflows/fetch.yml`, `sources.toml` without kinds. Git facts for all five on every run; a repo's `portfolio/` folder is fetched as soon as it exists.
- H1 Pages source set to GitHub Actions by Pedro (2026-11-27).
