# Portfolio

Pedro Canário's portfolio site: case studies of products he specified, designed and shipped with AI doing the typing. Each project repo owns its record in a `portfolio/` folder. This repo fetches those folders, checks them, and builds one static site; the page of each project stands here, in `content/pages/`.

- The spec: `docs/PLAN.md`
- The page of a project, `content/pages/<id>.toml`, and what a project repo must provide: `docs/CONTRACT.md`
- Rows to build: `backlog/`, one file per row (`docs/BACKLOG.md` is made from it). What ran: `docs/CHANGELOG.md`. How a chat runs: `docs/RUN.md`
- The voice of every first-person text, and the five opening passages: `docs/NARRATIVE.md`
- Which repos feed the site: `sources.toml`
- The one prompt that makes a project's folder: `docs/CASE-PROMPT.md`
- The reference project folder: `content/rlx/`
- A private project (repos that cannot be fetched) is local content: `docs/CONTRACT.md`, "A private project". First one: `content/brain/`

## Hard rules

1. Content and frontend are separate. A project is data: its page in `content/pages/`, its folder in `content/<id>/`. Adding, removing or reordering a project edits no code.
2. The build is Python standard library. The checks add Playwright, and the built site is checked by the shared rule pack (`apcanario/toolkit` `verify/`, Node: `npm ci`, `npm run verify`; config `verify.spec.ts`). No framework, no bundler, no CDN at run time. Static files on GitHub Pages.
3. One theme file, `design/theme.css`; its values are in `design/tokens.json`, built into `design/tokens.css` (`npm run tokens`, committed). The site's `theme.css` is the two joined, and `design/lead.css` after them while `site.toml` asks for the new home (row PF4): with those keys off the stylesheet does not change. No page gets its own CSS. Three exceptions. Row G3: `/systems/<id>/` is painted with that system's own colours, so it also links `systems/systems.css`, generated from the token files. With `[switchboard] on = true` (row PF5) the pages of the route `/systems/` link the files that `tools/switchboard.py` `held()` lists, and run one script, which fetches what a look needs, beside the script of the menu, which every page has (row PF-36). The folder `systems/library/` (row AM-12) has the addresses that the documentation of armory had here: its pages lead to https://armory-kit.com/ and link `theme.css` alone, and its old files, stylesheets and scripts too, stay as they were: `tools/library.py` holds them, and `tools/check.py --site` runs that.
4. Every diagram is declared as data and drawn at build time. None is drawn by hand.
5. Nothing is published that fails `check.py`. A project that fails keeps its last good snapshot; the others still update.
6. No number, name or quote that is not in a project's `portfolio/` folder or in the approved texts of `content/pages/`. The builder invents nothing.
7. Nothing is built that is not a row of `backlog/`.
