# Portfolio: changelog

Newest first. One entry per row: date, row, the models that ran, what was built, review findings and fixes, what was not checked.

## 2026-11-27: A2a connect the five repos

Pedro: `learning` is now public; connect all repos to fetch automatically. Built in the design chat (Fable 5.2), no agents, no independent review: A2 keeps that as open work.

Added: `tools/fetch.py` (blobless clone per source; `content/<id>/facts.json` from git; the repo's `portfolio/` folder replaces `content/<id>/` when its `case.toml` parses and carries the source's id; a failing source keeps what it had and the run exits 1 after the others), `.github/workflows/fetch.yml` (daily at 04:23 UTC, the Run button, and pushes that change the sources or the fetcher; one commit per changed project; no token). `sources.toml` lost its `kind` key and Academy's source is `apcanario/learning`. PLAN §3.2, §3.3 and the Academy decision updated.

Checked: a local run against the five public repos (256, 87, 1979, 28 and 44 commits; none has a `portfolio/` folder yet); a fixture repo with a folder (folder copied, a stale file in the old snapshot removed, files outside the folder not copied, a wrong id rejected). Not checked here: `check.py` and the denylist on fetched folders (they do not exist yet), and that no project repo was changed: none was.

## 2026-11-27: seed

Plan, contract, run rules, backlog, the worked example and the hand-built first version (`reference/current-site/`), designed in a Fable 5.2 chat. No code.
