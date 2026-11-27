# Portfolio: changelog

Newest first. One entry per row: date, row, the models that ran, what was built, review findings and fixes, what was not checked.

## 2026-11-27: the CV page

Pedro: the CV should be included, and perhaps the references, on separate pages. Decided: `/cv/` is its own page, from the new `cv.toml` (drafted from his LinkedIn profile: nine roles, education, certificates), with the site's only print stylesheet. The references stay a band of `/about/`, quoted once on the home and named on the CV: three texts do not carry a page. Row M1 covers all three pages. A CV names employers, so `cv.toml` is exempt from the employer entries of the denylist.

## 2026-11-27: the handbook's folder, five featured, the stance line

Design chat, Fable 5.2, no agents.

- Pedro: the handbook is featured too, and its repo is idle, so its case study can be done now. `portfolio/` is in `apcanario/wado-ryu` (commit `0a01cab`), written by the method of `docs/CASE-PROMPT.md` from the hand-built page, his source pack and the repo as it stands: the story unchanged, nine decisions in review (five held, four that need work), five diagrams (pages from the app's routes, the scope gate, the edit rule, the phase loop, sources to file). New findings from the record: "offline after first load" was a constraint with no row in the plan (no service worker; an 11 MB first load); the plan stops at v57 and the README at v64 while the app is v73. Its CLAUDE.md lists the folder and gains a fifth rule to keep it true.
- All five projects are featured. `site.toml` gains the stance line, Pedro's wording: "Built for me. Shared with the world for free." It replaces "tested on one user: me" in the style reference, which is redrawn with five rows.
- Left out of the published decisions and given to Pedro as H5: third-party PDFs in the handbook's public repo.

## 2026-11-27: backlog readied for building

Pedro approved the style reference ("that's the style") and asked for the backlog to start building. The Queue is re-cut so each bundle ends with something he can open: bundle 1 a live site with the rlx and Academy case studies in the approved look (F1, F2, C1, C2); bundle 2 the other three cases written here for now, the checks, method and about (F3, C3, M1); bundle 3 the case prompt in grv, RSTR and the handbook (A1, A4). F1 now folds the fetch into one workflow with the build and deploy, because a commit made by a workflow starts no other workflow, so a separate fetch job would never publish what it fetched. RUN.md: the bundle's reply sends phone screenshots in both themes, and a visual row is not closed against Pedro's word.

## 2026-11-27: S2 the look, four featured, the degree

Design chat, Fable 5.2, no agents.

Pedro: RSTR is featured too; the site is brutalist Swiss in the style of Nike ACG, orange, off-black and off-white, with topographic elements, light and dark; an example JPG; and his studies are an MA in editorial and graphic design with a thesis in type design.

- PLAN §6 rewritten: three colours, both themes, one heavy grotesque with a width axis plus Space Mono, bands and rules, technical labels, verdict tags. This replaces the dark-only scheme and the one-accent-per-project rule. `docs/style-reference.jpg` is the example (home and a case brief on a phone, both themes, real numbers); `docs/reference/style/make-example.py` drew it, with the terrain as a height field and marching-squares contours.
- Research on the reference, text only: its history and voice (dry, tongue in cheek; a motto in the form of a spec line; lettered principles; a topographic print from 1991; orange as the identity's colour). I did not look at the posters themselves, so the layout is my reading of "brutalist Swiss" and of that voice, not a study of the originals. No mark of the brand is used.
- `site.toml`: four featured (Academy, grv, RSTR, rlx); education line. `docs/reference/profile.md` and the hand-built site's two mentions follow his wording.

Not checked: contrast of orange text at small sizes in both themes (F2 measures it); the example against the real posters.

## 2026-11-27: S1 the format, A1a rlx's folder, the profile

Design chat, Fable 5.2, no agents.

Pedro: define a page structure that shows the projects as case studies for a product strategist and orchestrator; research what works with interviewers; decide the format, how it is replicated and what each project must provide. Then his LinkedIn profile and earlier site as reference.

- Research (`docs/RESEARCH.md`): eight findings from hiring managers' accounts and two surveys, each with the decision it drove. The gap it exposed: outcome is the weakest part of all five projects.
- Format (`docs/CONTRACT.md`, PLAN §1, §5, §7): a brief that stands alone (result, role, four numbers, three key decisions with trade-offs, link), then Problem, Strategy, Product, Leadership, Orchestration, Where it went wrong, then Decisions in review, Outcome, What this shows and the evidence trail. New in `case.toml`: `summary`, `[outcome]` with a required `not_measured`, `[[orchestration]]`, `[[checks]]`, `[[decisions]]` (verdict, trade-off, evidence, insight, the section its insight shows in), `[[evidence]]`. New diagram kind `decision`. `site.toml` features three projects on the home.
- Replication (`docs/CASE-PROMPT.md`): one prompt, run in each project's repo, creates or refreshes the folder. A decision counts as held only if the record shows it surviving a later test.
- rlx's folder is in `apcanario/4rk4d3` (`portfolio/`, its row PF1) and is the reference; `examples/` is removed. Its test for shipped files needed `portfolio` added to what it leaves out.
- Profile (`docs/reference/profile.md`, `site.toml` draft, row R1): from the LinkedIn PDF and https://www.pedrocanario.info/. The degree is recorded as on LinkedIn, Graphic and Editorial Design; the hand-built site says type design.

Not checked: the format against a real reviewer; the LinkedIn posts' original authors.

## 2026-11-27: A2a connect the five repos

Pedro: `learning` is now public; connect all repos to fetch automatically. Built in the design chat (Fable 5.2), no agents, no independent review: A2 keeps that as open work.

Added: `tools/fetch.py` (blobless clone per source; `content/<id>/facts.json` from git; the repo's `portfolio/` folder replaces `content/<id>/` when its `case.toml` parses and carries the source's id; a failing source keeps what it had and the run exits 1 after the others), `.github/workflows/fetch.yml` (daily at 04:23 UTC, the Run button, and pushes that change the sources or the fetcher; one commit per changed project; no token). `sources.toml` lost its `kind` key and Academy's source is `apcanario/learning`. PLAN §3.2, §3.3 and the Academy decision updated.

Checked: a local run against the five public repos (256, 87, 1979, 28 and 44 commits; none has a `portfolio/` folder yet); a fixture repo with a folder (folder copied, a stale file in the old snapshot removed, files outside the folder not copied, a wrong id rejected). Not checked here: `check.py` and the denylist on fetched folders (they do not exist yet), and that no project repo was changed: none was.

## 2026-11-27: seed

Plan, contract, run rules, backlog, the worked example and the hand-built first version (`reference/current-site/`), designed in a Fable 5.2 chat. No code.
