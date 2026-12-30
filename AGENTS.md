## How work runs here (router, from the vault system/pipeline/router.md)
1. Read `.agent/profile.toml`, then `docs/NEXT.md`. Pedro's `Notes:` line and carried items come first.
2. Before you start, say in one line where the task should run (`system/pipeline/places.md` in the vault). If it can run cheaper with the same quality, say so and give the line to paste there.
3. Class the request: type `code`, `text` or `data` (default: the profile's `type`); size `trivial`, `row`, `bundle` or `product`.
4. Say in one line which stages will run. The list is in the vault's `system/pipeline/manifest.toml`: the type's stages, less the ones its size drops.
5. Open a stage file (`system/pipeline/stages/<stage>.md` in the vault) only when that stage starts. Do not read them all.
6. Ask one question only when the type is unclear. Otherwise decide and write one `Ruling:` line.
7. No "done" without fresh output of the profile's commands. Agents never run `commands.full`.
8. End each session: write `docs/NEXT.md` in the hand-off shape of `stages/record.md`. Every hand-off names the next step, its place and its model.
9. All text for Pedro follows the Minto Pyramid Principle: the main point first, then at most three points that do not overlap, then the proof under each.

The process is defined in `apcanario/personal-assistant-vault`, `system/pipeline/`. This repo holds only what is special to it.

# portfolio

Pedro Canário's portfolio site: the builder, the theme and the snapshots of each project's `portfolio/` folder.

## This repo's own rules
They stay where they were. Read them there:
- `README.md`: the hard rules and the file map.
- `docs/RUN.md`: how a chat runs, the checks before a push, the record rule.
- `docs/CONTRACT.md`: what a project's folder must provide. `docs/PLAN.md`: the spec.
- `docs/TONE.md` and `docs/NARRATIVE.md`: every first-person text.
- `.claude/skills/` and `.agents/skills/`: `text-pipeline`, `case-refresh`. Generated from the vault; do not edit them here.

## Branch, board and gate
- **Never push to `main`.** Work on a branch and open a pull request: the checks `gate` and `guard` run there. Pedro or the conductor merges; a merge that changes more than records deploys the site. The one direct push to `main` is the daily snapshot commit of `.github/workflows/site.yml`.
- **The queue is `backlog/`**, one file per row. `docs/BACKLOG.md` is made from it: never edit it.
  - `python3 .agent/board.py next --agent`: what to work. `python3 .agent/board.py next`: what Pedro does.
  - `python3 .agent/board.py add "<title>" --size S --done-when "<line>"`, `claim <id>`, `done <id>`.
  - After each change: `python3 .agent/board.py view`, then `check`.
- **The gate:** `python3 .agent/gate.py run --base origin/main` (`.agent/gate.toml`). `sh scripts/guard/verify.sh` is what the check `gate` runs on a pull request. A docs-only change runs no test.
- `tools/gate.py` is not the shared gate: the build uses it to leave a failing project folder out of the site.
- Guard files (`scripts/guard/`, `.agent/gate.py`, `.agent/board.py`, `gate.yml`, `guard.yml`) come from `apcanario/toolkit`. Do not edit them here.

## Test packages in a new session
The fast check needs Python 3.11 or later and no package; the tests that need one are skipped. For the browser tests and the rule pack (`docs/RUN.md`, "Checks before a push"):
```
python3 -m pip install playwright==1.63.0 pypdf pypdfium2 pillow
python3 -m playwright install chromium
npm ci
```
In a Claude cloud session Chromium is there already: leave out the `playwright install` line, and set `VERIFY_CHROMIUM` if the rule pack does not find it.
