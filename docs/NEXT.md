NEXT: the folders of groovebox, rstr, wado-ryu and the others are in their repos; `python3 .agent/board.py next` shows what waits for Pedro. `/stack/` (`backlog/114-stack-...`) and the map on `/method/` are online. When a repo changes what `/stack/` says, read `docs/plans/stack/README.md`, "When a number is old".
Where: phone (the look); C-cloud (the folders) | Model: Sonnet 5.5 main chat, one fresh Opus 5.5 reviewer (docs/RUN.md)
Paste:
  Read AGENTS.md. Run `python3 .agent/board.py next --agent` and work that row.
Notes:
- Row PF-BLOG (item 122): `/blog/` with its first post, the case of the suite and vdo on `/work/`, in the pull request of branch `restructure/PF-BLOG`; its merge deploys. The texts are from Pedro's dictations and he reads them live. Its folder is `content/suite/` here (`sources.toml` says why).
- Row PF-10: the mail address, and the documentation of Armory ready to go public, in the pull request of branch `restructure/PF-10`; its merge deploys the address and leaves the documentation hidden (`[library].public = false`). The new commit of the toolkit opens it: `docs/plans/pf-10/README.md` has the steps. Placeholders until Pedro writes them: `line`, `home` and `name` of `[library]`.
- Row HOME-HUB: the home as chapters and `/work/`, in the pull request of branch `restructure/HOME-HUB`; its merge deploys. Pedro said yes to the page on 25 December 2026. The order of the chapters and the groups of `/work/` are tables in `site.toml`. Placeholders until he writes them: "Work" in the bar, "All projects", "System", "More work".
- Row SITE-REPAIR (118): wado-ryu has the change in `docs/plans/site-repair/README.md` (three names, one tier) since 25 December, and the snapshot of that day holds it, so `/systems/wado-ryu/` comes back. From then on `tools/fetch.py` keeps the last good token file when a new one is refused.
- Row DOCS-PIN-2: the library at `82ddcaf`, in the pull request of branch `restructure/DOCS-PIN-2`; its merge deploys. One new sentence on `/systems/` (band "Library") is a placeholder until Pedro writes his own (row 117, closed). The size of the library on `/stack/` is old: row 120. For the toolkit: `docs/plans/docs-pin-2/toolkit.md`.
- Row DOCS-PIN: the library at `18bdd58` (new parts, tube, rings, three strips), in the pull request of branch `restructure/DOCS-PIN`; its merge deploys. Pedro's answer to the look: the groups of the parts are wrong (row 117, closed); the new groups come with a new pin. What belongs to the library: `docs/plans/docs-pin/toolkit.md`.
- Row DOCS-HOST: the library's documentation is at `systems/library/`. `site.toml` `[library].public` says whether the site leads to it (row PF-10). A fault of its pages is repaired in the toolkit, not here: `docs/plans/docs-pin/README.md` has the state of each point.
- Row HUB: `/process/` is built, in the pull request of branch `restructure/HUB`; its merge deploys. Pedro approved its words on 24 December 2026: they are in `site.toml` `[process]` (what Systems says: `[switchboard].line`). A stage of `/stack/` and its word there have one name; a test holds that.
- The queue is `backlog/`. `python3 .agent/board.py next` shows what waits for Pedro.
- A change of the guard files needs the label `guard-change` from a person.
- Do not run `guard/ruleset.sh` for this repo: it stops the daily snapshot push of `site.yml` (row 104).
- A value is changed in `design/tokens.json`, then `npm run tokens`; never in `design/tokens.css` or `theme.css` (step G4).
- Row PF9b: Pedro answers `docs/plans/pf9b/changes.html` (phone). Then the folders of `docs/plans/pf9b/` go into the projects' repos, in the order of its `README.md`: groovebox, rlx and wado-ryu only after the pull request of row 113 is merged (a test now proves that they stop no build).
- Row PF9, part a: the texts of the home and of `content/pipeline/` are Pedro's word for word: change none. The texts in `docs/plans/pf9b/texts.txt` are his too.
- The map of `/method/` is `tools/route.py` (row 114). A new part of `[method]` needs one more sheet there; the build says so. Another page can take it with a drawing of its own in `SPECS`.
- `/method/` (row 113) is those texts in the order of `site.toml` `[method]`; that table holds no text. The three notes are his sentences too. `/work/pipeline/` and `/beliefs/` lead to `/method/`.
- `/stack/` (row 114) is `content/stack/`. Its opening and its `lead` are Pedro's; its numbers are true at the commits in `docs/plans/stack/ledger.py` (how to read again: the `README.md` there).
- One text in `site.toml` `[switchboard]` (`library`) is a draft until Pedro says yes. A new look or instrument: a change of the pin (`docs/CONTRACT.md`, "The token file").
- For the toolkit, found on the way: `docs/plans/cl/review.md`, points 3, 4, 7, 9, 10 and 11.
