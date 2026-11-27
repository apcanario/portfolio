# Portfolio: plan

Designed 27 Nov 2026 on Fable 5.2. State of the inputs on that day: `apcanario/portfolio` exists, public and empty. Sources: `groovebox`, `rstr`, `4rk4d3`, `wado-ryu` and `learning` (Academy's source, public since the evening of 27 Nov 2026) are all public.

## 1. What it is

One static site with a home, one page per project, a method page and an about page. The reader is someone hiring or partnering at product leadership level: they read on a phone first, skim the home, open one or two case studies, and want evidence of strategy, product judgment, design, AI direction and delivery.

The reader is hiring or partnering for a product strategist who orchestrates AI. `docs/RESEARCH.md` holds what such readers look for and what each finding decided. In short: they scan before they read, they reject a case with no outcome, no clear role or no trade-offs, and for AI work they look for the author's own decisions and for how the output was judged.

So a case study has a fixed order and two depths. First a brief that stands alone in a minute: the result in one sentence, who did what, four numbers, three key decisions with their trade-offs, the live link. Then the story: Problem, Strategy, Product, Leadership, Orchestration, Where it went wrong, followed by Decisions in review (held, and needs work), Outcome, What this shows and the evidence trail. A project may add up to two sections of its own (rlx: Evidence. Academy: Quality, Planning ahead). `docs/CONTRACT.md` is the exact shape and `docs/CASE-PROMPT.md` the one prompt that produces it in every repo.

## 2. Hard rules

The seven in `README.md`. They bind every row.

## 3. How content gets in

### 3.1 Each project owns its case study

A project repo holds a `portfolio/` folder at its root (`docs/CONTRACT.md` is the contract):

- `case.toml`: facts. Name, one line, the why, accent, status, links, stats, timeline, the "what this shows" lines.
- `case.md`: the narrative, under the fixed headings.
- `diagrams/*.json`: information architecture, flows, system and run-model diagrams, as data.
- `shots/`: screenshots and mockups.

The project's own chats keep it current. Its run rules get one line (row A4): a row that changes anything stated in `portfolio/` updates `portfolio/` in the same commit, and a session that produces a decision worth telling adds it to `portfolio/notes.md`. `case.md` is rewritten from the notes only in that project's design chat, never by a build agent.

### 3.2 This repo fetches

`sources.toml` lists the sources. `tools/fetch.py`, for each source:

1. Blobless clone of the repo at its ref, nothing checked out.
2. Write `content/<id>/facts.json` from git: commit count, first and last commit date, the head commit. Nothing else is derived. This runs for every source from day one.
3. If the repo has a `portfolio/` folder whose `case.toml` parses and carries the source's id: check out only that folder and replace `content/<id>/` with it (the snapshot). If it has none, `content/<id>/` stays as it is: local content, edited here.
4. Run `tools/check.py content/<id>` (from row F3 on). On failure, restore the previous snapshot of that project and record the failure. The others carry on.

Built and connected on 27 Nov 2026 (row A2a): steps 1 to 3 and the workflow `.github/workflows/fetch.yml`. A repo is switched from local to fetched by adding the folder to it; nothing changes here.

Then, if any snapshot changed: one commit per project (`content: rlx @<hash>`), build, verify, deploy.

### 3.3 When it runs

- On a schedule, once a day.
- By hand: the workflow's Run button.
- On a push to this repo that changes `sources.toml` or the fetcher.

No token and no secret is needed: every fetched repo is public. A push trigger from the project repos (so a change shows in minutes) needs one personal access token and is parked (P1).

### 3.4 Why a snapshot is committed

- The site builds from this repo alone, so a source repo that is renamed, private or broken cannot take a page down.
- Every content change is a commit with a diff. Pedro vetoes by reverting it.
- The private-terms check runs on exactly what will be published.

## 4. Checks before anything is published

`tools/check.py` (content) fails with the file and line:

- `case.toml` has every required key with the right type; `id` equals the source id; `accent` is one of the theme's accents.
- `case.md` has the fixed headings in order, at most one extra section, and no HTML.
- Every image referenced exists, is at most 1440 px wide and 300 KB, and has alt text.
- Every diagram parses, is one of the kinds, and has a caption and a source line.
- Every link is https.
- No line contains a term from `denylist.txt` (private terms: Pedro's list, case-insensitive, whole word).
- `[cleared]` in `case.toml` names every person quoted or named other than Pedro, or is empty when there is none.

`tools/verify.py` (the built site, headless Chromium) at 360, 412, 768, 1280 and 1440 px: no sideways overflow, no clipped text, every image loads, contrast of text on its ground at least 4.5:1, every diagram inside its frame, reduced motion gives a still page, no request to any other host.

## 5. Diagrams

Declared as JSON, drawn to inline SVG by `tools/viz.py`, styled only by theme tokens. On a phone a diagram wider than the screen scrolls inside its own frame.

| Kind | Use | Data |
|---|---|---|
| `sitemap` | information architecture of an app or a site | a tree of screens, each with an optional note and state (live, planned, cut) |
| `decision` | a rule the project applies, as a tree | yes and no questions ending in outcomes |
| `flow` | a user flow or a pipeline | steps in order, optional branches |
| `system` | architecture: parts and what passes between them | nodes in named lanes, labelled edges |
| `states` | modes and what moves between them | states, transitions with their trigger |
| `timeline` | the build, dated | events with a time and a line |
| `loop` | the AI run model: who does what | roles in order, each with its job |
| `compare` | before and after, or numbers side by side | rows of label and value |

Each kind starts from the same kind in Academy's `kit/viz.py` where one exists (sitemap, decision, flow, states, timeline, compare, and `system` from swimlanes): row C2 copies that code in, with its phone rules, and adds `loop`. Every label and number in a diagram comes from the project's own folder; the caption says what it shows and the source line says what it was read from and when.

Every project carries at least: one `sitemap` named `ia` (its screens), one `decision` tree (a rule it really applies), one `loop` (how its build chats run). Academy and the handbook add a `system` (content in, site out).

## 6. Look

Pedro's scheme, as in Academy and the handbook. One dark theme.

- Ground `#0a0a0c`, cards `#131316`, lines `#26262d`, text `#f2f2f4`, quiet text `#a8a8b3`.
- Accents: coral `#ff6b6b` (primary), orange `#f4a261`, teal `#2a9d8f` (as text `#4fc4b5`), blue `#457b9d` (as text `#6aa3c9`), violet `#9b5de5` (as text `#b98cf0`), yellow `#e9c46a`, pink `#ff9eb5`. A project takes one accent; grey is never an accent.
- Type: DM Sans for everything read, Space Mono for labels, codes and numbers. Both shipped as files in `design/fonts/`, no web font request.
- Row F2 reads Academy's `design/theme.css` and the handbook's tokens first and takes their values where they differ from this list, recording each difference.

### Topographic lines

The signature. Drawn at build time by `tools/topo.py` as SVG paths, animated by CSS only.

- A terrain is a seeded height field: a few peaks, contour lines at even heights. The same seed always gives the same lines, so a build is repeatable.
- Home: one terrain with one peak per project, in the project's accent, its height from the project's commit count (`facts.json`), so the map is true. A peak links to its case study.
- Case study: the project's own peak, full width behind the hero, seeded by its id.
- Motion, Pedro's rule from Academy (21 Nov 2026): the core stays fixed and each line moves away from the core in proportion to its distance from it, slowly, there and back. The whole drawing never pulses or zooms.
- Academy's `kit/viz.py` already draws seeded contours (`contours` in `HOME_KINDS`); `tools/topo.py` starts from that code.
- Lines sit behind text at low contrast and never under body text. With reduced motion the terrain is still. No canvas, no script, no WebGL.

## 7. Pages

- `/`: the thesis line, the terrain, then the three projects `site.toml` features, each one click from its case study (kind, name, the why, three facts, two shots); the other projects in a shorter list below; the method in six tiles, the totals, about.
- `/work/<id>/`: the case study, in the ten parts of `docs/CONTRACT.md`: the brief, the six story sections with their diagrams and each decision's insight at the end of the section it names, Decisions in review, Outcome and timeline, What this shows and the evidence trail, previous and next.
- `/method/`: the loop diagram, the habits, the projects side by side in one table built from each `case.toml` (`[method]`), the limits.
- `/about/`: headline, bio, a short career line, education, contact and up to three references from people he worked for, all from `site.toml` (drafted from `docs/reference/profile.md`). One reference also shows on the home, under the featured projects.
- Real pages with real addresses, each with a title, a description and a share image (the project's first shot). A sticky bar links the projects. Left and right swipe at the screen edge is the browser's own back and forward.

The totals on the home and the side-by-side table on the method page are computed from the projects' data. No page of the site holds a project fact of its own.

## 8. Repo layout

    sources.toml            which repos feed the site
    site.toml               site title, thesis, bio, contact, the order of projects
    denylist.txt            private terms; a match fails the check
    content/<id>/           snapshots (fetched) and local projects
    design/theme.css        the one stylesheet
    design/fonts/           DM Sans, Space Mono
    templates/              home, case, method, about (plain HTML with slots)
    tools/build.py          content + templates + theme -> site/
    tools/fetch.py          sources -> content/
    tools/check.py          content checks
    tools/verify.py         built-site checks
    tools/viz.py            diagram kinds
    tools/topo.py           terrain generator
    tests/                  unit tests for build, check, viz, topo
    .github/workflows/site.yml   fetch, check, build, verify, deploy
    docs/                   PLAN, CONTRACT, BACKLOG, CHANGELOG, RUN
    examples/portfolio/     the worked example folder
    reference/current-site/ the hand-built first version (removed by row C3)

`site/` is build output and is not committed.

## 9. Rows

Defined in `docs/BACKLOG.md` with their done-when lines. Three bundles, then one short chat per project repo.

## 10. Decisions

Each is one pick. Pedro vetoes.

**Feed.** Pick: project repos own their case study; this repo fetches daily and on demand.
- Facts change where the work happens.
- No token: four sources are public.
- A snapshot commit is the veto point.
Override if: you want changes live in minutes; then P1 adds a push trigger and one token.

**Stack.** Pick: a Python build, as in Academy.
- Academy's figure code and layout checks carry over.
- No dependency to update.
- A project is a folder.
Override if: you want client-side interactivity beyond links and scrolling.

**Repo.** Pick: this public repo is both source and Pages site.
- Everything in it is meant to be read.
- One repo, one deploy.
- The snapshots hold only `portfolio/` folders.
Override if: you want drafts hidden; then source goes private and a second public repo takes the output, as Academy does.

**Academy's folder.** Pick: fetched from `apcanario/learning` like the others (it went public on 27 Nov 2026).
- No token, no change to Academy's deploy.
- Adding `portfolio/` there is still a row of the Learning backlog.
- Until then Academy's content is local here.
Override if: `learning` goes private again; then Academy's deploy copies the folder to the public `academy` repo.

**Narrative.** Pick: facts update automatically; the story is rewritten only in a project's design chat.
- A build agent should not write Pedro's voice.
- Notes pile up in `portfolio/notes.md` until then.
- The page never states a stale number.
Override if: a project is finished; then its folder is frozen and marked `status = "closed"`.

## 11. Parked

- P1 Push trigger from the project repos (`repository_dispatch`), one fine-grained token.
- P2 A custom domain.
- P3 Screenshots made by each project's own script on every release (rlx has `tools/play-screenshots.py`).
- P4 Share images made with RSTR.
- P5 A visit counter with no cookies. The handbook's own lesson was that it had no usage measurement.
- P6 A sitemap generated from an app's routes by a script in its repo.
- P7 A home filter by discipline (strategy, product, design, AI, planning, delivery), from each project's `[shows]`.
