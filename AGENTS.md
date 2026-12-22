## How work runs here (router, from apcanario/personal-assistant-vault system/pipeline/router.md)
1. Read `.agent/profile.toml`, then `docs/NEXT.md`. Pedro's `Notes:` line and carried items come first.
2. Before you start, say in one line where the task should run (`system/pipeline/places.md` in the vault). If it can run cheaper with the same quality, say so and give the line to paste there.
3. Class the request: type `code`, `text` or `data` (default: the profile's `type`); size `trivial`, `row`, `bundle` or `product`.
4. Say in one line which stages will run. The list is in the vault's `system/pipeline/manifest.toml`: the type's stages, less the ones its size drops.
5. Open a stage file (`system/pipeline/stages/<stage>.md` in the vault) only when that stage starts. Do not read them all.
6. Ask one question only when the type is unclear. Otherwise decide and write one `Ruling:` line.
7. No "done" without fresh output of the profile's commands. Agents never run `commands.full`.
8. End each session: write `docs/NEXT.md` in the hand-off shape of `stages/record.md`. Every hand-off names the next step, its place and its model.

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
