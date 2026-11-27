# Portfolio: changelog

Newest first. One entry per row: date, row, the models that ran, what was built, review findings and fixes, what was not checked.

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
