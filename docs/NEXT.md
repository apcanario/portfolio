NEXT: Pedro looks at the new home and the case Product pipeline (`docs/plans/pf9/`, the pull request of branch `restructure/PF9`) and merges, which publishes them. Then the pages built since 29 November, then row R-T3 (the fresh review of the seven rewritten folders).
Where: phone (the look), then C-cloud | Model: Sonnet 5.5 main chat, one fresh Opus 5.5 reviewer (docs/RUN.md)
Paste:
  Read AGENTS.md. Run `python3 .agent/board.py next --agent` and work that row.
Notes:
- The queue is `backlog/` now. `python3 .agent/board.py next` shows what waits for Pedro.
- The pull request of branch `restructure/P12` needs the label `guard-change` only from the second change of the rules on: `guard.yml` is not on `main` yet. Its merge deploys (the workflow changed); the built site is unchanged.
- Do not run `guard/ruleset.sh` for this repo: it stops the daily snapshot push of `site.yml` (row 104).
- Step G4 (branch `restructure/G4`): a value is changed in `design/tokens.json`, then `npm run tokens`; never in `design/tokens.css` or `theme.css`.
- Row PF9, part a (branch `restructure/PF9`): the new home and `content/pipeline/` are on. Its texts are Pedro's word for word: change none. Later parts: the other cases, `/systems/` (then `systems` in `nav` and in `[home]`), `method_figure = "pipeline"` and the texts of `/method/`.
- Row PF5 (branch `restructure/PF5`): `/systems/` as the switchboard is built and off. Next for it: Pedro's yes on the pictures in `docs/archive/2026-12-22-PF5/`, his text for `[switchboard].library`, then `on = true` in `site.toml`. A new look: a change of the pin (`docs/CONTRACT.md`, "The token file").
