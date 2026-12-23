# Second brain · notes for the case study

- 2026-12-12, later: Pedro: "The app is just one way to surface the system. The system IS the project." The folder was `content/rcl/`; it is `content/brain/` now, and the story is the system: the start page, the indexes, the router, the day pages, the rules, the test set. rcl, the map and the command are ways in. Shots `v1-ask.jpg` and `m-play.jpg` were taken out; `start.jpg` and `router.jpg` are lines of the repo itself, set as pictures (the router shot shows six of its rows). `facts.json`: 157 commits, the hub alone, because the hub is the project (the data repo, with the chats, the index files and the app, has 12 more). Also found: with 167 or 169 commits here the home's wide terrain had a core that swelled .025, under the .03 floor of `tests/test_theme.py`; with 155 or 157 it is .03. The floor depends on every project's commit count, so a fetched project can trip it on any day.

Not published. The case covers two private repos: the hub `apcanario/personal-assistant-vault` (the second brain) and
the data repo `apcanario/vault-whatsapp` (the chats, the search index, the app in `app/`). Neither can be a fetched
source, so this folder is local content (`sources.toml`, `local = true`) and `facts.json` is kept by hand.

- 2026-12-12: `facts.json`: 167 commits = 155 in the hub (first 2026-09-28) + 12 in the data repo (first 2026-12-12),
  counted that evening. No `repo` value: a link to a private repo is a dead link for a reader.
- 2026-12-12: `why` and `[outcome].use` wait for Pedro's own words. An earlier draft of this folder is in `app/portfolio/`
  of the data repo (three stats, no calls); this folder replaces it.
- 2026-12-12: the shots are the demo (`app/tools/demo.py`, invented people, chats and notes), resized to 720 px.
  `v1-ask.jpg` shows Ask before it became a chat. A shot of the chat as it is now is not captured yet. `m-play.jpg` is
  the Play feature graphic (`app/kit/play/`).
- 2026-12-12, the day in order (log of the hub): six handoff steps (rules and tests; day index and recall command;
  links from prose by script; the rest by model; project cards and people; weekly refresh) · contacts export, 949
  contacts · chats imported as text, 716 chats, 622,535 messages, 2017-07-09 to 2026-12-12 · hub and data repos split
  · people registry (16 answers from Pedro) · connections per person and year · search index (one 103 MB file was over
  GitHub's 100 MB limit, so it is split by year) · private people site · repo map and the second sphere · rcl.
- Before the vault: pcblueprint (API on the NAS, six repos, April to May 2026) and the AIssistant Telegram agent.
  Discontinued December 2026.
- The life map: asked for on 11 Dec 2026. Pedro chose the sphere of flat dots from several pictures; "this is an art
  piece". Its copy is first person.
- App details kept off the page: the index is 104 MB; Capacitor's local server does not serve byte ranges, so each
  index file is loaded whole into SQLite's WebAssembly build; sql.js has no FTS5; `allowBackup` is off; the APK is a
  private release and holds the index.
- Process lessons for /method/, not on the page: a hand-edited published page drifted from its template (the template
  was made equal to the live page before the next change); a message count was wrong in three files until it was
  counted from the chat files (622,535, not 627,752).
- 2026-12-12, last: the 147 questions left `case.md` for length: to match 716 chats to people, the first pass wanted Pedro to identify 147 unnamed numbers ("you expect me to answer 147 questions?"); the rule became chats of 50 messages or more; he answered 16. `shots/ask.jpg` is Ask as it is now, on the demo, with the model stubbed. The Play art and the icon are in `app/kit/play/` of the data repo and are not on the page.
- 2026-12-23: the new home is merged (pull request 20, merge commit `35d88ba`). The case is the first large tile (`featured` in `site.toml`), with `map.jpg` as its picture, and the first of the three numbers under the opening is "1, second brain coordinates my memory, all my projects and their processes". Before that, on 2026-12-22, this repo took the process that the hub defines (`AGENTS.md`; pull request 12, merge commit `a12ef90`).
