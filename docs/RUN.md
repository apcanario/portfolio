# How a chat runs

- A thin Sonnet 5.5 main chat works one bundle of `docs/BACKLOG.md`. Which one: the **Next** line at the top of the Queue. Its last act is to move that line to the following bundle. It reads this file, the bundle's rows and `docs/PLAN.md`, launches agents and lets scripts judge.
- Per row: a fresh Opus 5.5 builder, then a fresh Opus 5.5 reviewer that did not see the build and checks the row's done-when line and the hard rules, then a fixer. Every finding is fixed before the row closes.
- At the end of a bundle a fourth fresh agent looks at screenshots of every page at 412 and 1280 px, in light and in dark, against `docs/style-reference.jpg` and PLAN §6.
- The bundle's reply sends Pedro phone screenshots of every new page in both themes. A checker verifies the spec; whether a page looks right is his call, and a visual row is not closed against his word.
- Whatever of `python3 tools/check.py`, `python3 tools/build.py` and `python3 tools/verify.py` exists passes before any push. Fetch and rebase before every push: the workflow commits to `main` too.
- **Record everything** (Pedro, 6 Dec 2026, standing for every project in the Learning Project): Record everything: every session and every change to this repo gets a docs/CHANGELOG.md entry (what was done, decided, rejected and why, models that ran), and every artifact a chat produces (spec pages, mockups, plans, reviews, prompts) is saved dated under docs/archive/. Nothing lives only in a chat. Design and review chats included; the entry goes in the same commit as the work; archive files are named `YYYY-MM-DD-<what>.<ext>` and never edited or deleted. Every prompt or starter written for this repo carries this rule as a RULE line right after its clone line.
- `docs/CHANGELOG.md` gets one entry per row: date, row, the models that ran, what was built, the findings and fixes, what was not checked.
- Anything deferred or new is a Proposed row. Proposals are listed in the reply and worked in the next chat unless Pedro removes one.
- A chat never pushes to a project repo while one of Pedro's sessions is running there. Rows A1 to A4 touch project repos: one repo per chat, on Pedro's word.
- The one reply ends with what only Pedro can do, then the starter in a code block:

      Clone apcanario/portfolio (shallow, push access).
      RULE: Record everything: every session and every change to this repo gets a docs/CHANGELOG.md entry (what was done, decided, rejected and why, models that ran), and every artifact a chat produces (spec pages, mockups, plans, reviews, prompts) is saved dated under docs/archive/. Nothing lives only in a chat.
      Portfolio, next bundle. Thin main chat on Sonnet 5.5; every agent a fresh Opus 5.5 agent. Read docs/RUN.md and work the next open bundle of docs/BACKLOG.md in full, unattended.
      Notes:
