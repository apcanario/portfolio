# How a chat runs

**Exception to router rule 7 (`AGENTS.md`).** When a bundle changes `tools/`, `design/` or `templates/`, the chat runs the browser tests and the rule pack itself ("Checks before a push"), although they are the profile's `commands.full`.

Lean since 6 Dec 2026 (Pedro: "change the process to be lean. If it piled up, depile it now"). The version before is `docs/archive/2026-12-06-RUN-before-lean.md`.

- A thin Sonnet 5.5 main chat works one bundle of `backlog/`: what `python3 .agent/board.py next --agent` names. Its last act is to close its rows (`board.py done`, then `view`). It reads this file, the bundle's rows and the parts of `docs/PLAN.md` they name.
- **Two agents per bundle, not per row.** One fresh Opus 5.5 builder builds every row of the bundle. One fresh Opus 5.5 reviewer, which did not see the build, checks each row's done-when and the hard rules; the builder, resumed, fixes what it finds. No separate fixer, no end-of-bundle visual agent: when the bundle changes how a page looks, the reviewer also looks at it at 412 and 1280 px in dark.
- **Checks before a push:** `python3 tools/check.py`, `python3 tools/build.py`, `python3 tools/check.py --site site` and the fast suite (`python3 -m unittest discover -s tests`, about a minute with the terrain cache warm). Only when the bundle changes `tools/`, `design/` or `templates/`: also the browser tests (`BROWSER_TESTS=1`) and the rule pack (`npm ci`, then `npm run verify` on the built site: five widths, both themes; `VERIFY_CHROMIUM=<path>` uses an installed Chromium). The pack is `apcanario/toolkit` `verify/`, pinned to a commit in `package.json`; this site's config is `verify.spec.ts`. The workflow follows the same rule.
- **Tests stay lean.** A new test goes to the fast suite unless only a browser can see the fault. No test pins a figure that moves with content (a project count, a commit count, a page height at a fixed number of projects): it scales with the data, or it is not written.
- **Screenshots** go to Pedro only for pages whose look changed, at 412 px, in the theme the change is about (dark when both). Whether a page looks right is his call; a visual row is not closed against his word.
- Close of a row: write `docs/NEXT.md`.
- Work on a branch and open a pull request; never push to `main`. Merge `origin/main` into the branch before a push: the workflow commits to `main` too.
- **Record everything** (Pedro, 6 Dec 2026, standing for every project in the Learning Project): Record everything: every session and every change to this repo gets a docs/CHANGELOG.md entry (what was done, decided, rejected and why, models that ran), and every artifact a chat produces (spec pages, mockups, plans, reviews, prompts) is saved dated under docs/archive/. Nothing lives only in a chat. Design and review chats included; the entry goes in the same commit as the work; archive files are named `YYYY-MM-DD-<what>.<ext>` and never edited or deleted. Every prompt or starter written for this repo carries this rule as a RULE line right after its clone line.
- `docs/CHANGELOG.md` gets one entry per chat: date, rows, the models that ran, what was built, what the reviewer found and what was fixed, what was not checked.
- **Proposed rows** are for faults a reader would notice and decisions only Pedro can make. Nits are fixed in passing or dropped, not logged.
- A chat never pushes to a project repo while one of Pedro's sessions is running there; one project repo per chat, on Pedro's word.
- The one reply ends with what only Pedro can do, then the starter in a code block:

      Clone apcanario/portfolio (shallow, push access).
      RULE: Record everything: every session and every change to this repo gets a docs/CHANGELOG.md entry (what was done, decided, rejected and why, models that ran), and every artifact a chat produces (spec pages, mockups, plans, reviews, prompts) is saved dated under docs/archive/. Nothing lives only in a chat.
      Portfolio, next bundle. Thin main chat on Sonnet 5.5; every agent a fresh Opus 5.5 agent. Read docs/RUN.md and work the next open bundle of backlog/ (python3 .agent/board.py next --agent) in full, unattended.
      Notes:
