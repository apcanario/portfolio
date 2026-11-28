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

Built and connected on 27 Nov 2026 (row A2a): steps 1 to 3. Row F1 folded the fetch into `.github/workflows/site.yml`. A repo is switched from local to fetched by adding the folder to it; nothing changes here.

Then, in the same run: one commit per project whose snapshot changed (`content: rlx @<hash>`), then build, verify and deploy, whether or not anything changed. A source that fails keeps its last snapshot; the site is still deployed and the run is marked failed after the deploy.

### 3.3 When it runs

- On a schedule, once a day.
- By hand: the workflow's Run button.
- On every push to `main`. A commit the workflow pushes itself starts no second run, which is why fetch and deploy are one run.

No token and no secret is needed: every fetched repo is public. A push trigger from the project repos (so a change shows in minutes) needs one personal access token and is parked (P1).

### 3.4 Why a snapshot is committed

- The site builds from this repo alone, so a source repo that is renamed, private or broken cannot take a page down.
- Every content change is a commit with a diff. Pedro vetoes by reverting it.
- The private-terms check runs on exactly what will be published.

## 4. Checks before anything is published

`tools/check.py` (content) fails with the file and line:

- `case.toml` has every required key with the right type; `id` equals the source id; `accent` is one of the theme's accents.
- `case.md` has the fixed headings in order, at most two extra sections (after Strategy), and no HTML.
- Every image referenced exists, is at most 1440 px wide and 300 KB, and has alt text.
- Every diagram parses, is one of the kinds, and has a caption and a source line.
- Every link is https.
- No line contains a term from `denylist.txt` (private terms: Pedro's list, case-insensitive, whole word).
- `[cleared]` in `case.toml` names every person quoted or named other than Pedro, or is empty when there is none.

`tools/verify.py` (the built site, headless Chromium) at 360, 412, 768, 1280 and 1440 px: no sideways overflow, no clipped text, every image loads, contrast of text on its ground at least 4.5:1, every diagram inside its frame, no two text blocks of a case page touching (row R4: 16 px between them or on either side of a rule), reduced motion gives a still page, no request to any other host.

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

Pedro's direction of 27 Nov 2026, which replaces the dark-only scheme this plan started with: **brutalist Swiss, in the manner of 1990s outdoor technical gear graphics (his reference: Nike ACG). Orange, off-black and off-white. Topographic elements. Light and dark.** `docs/style-reference.jpg` is the example Pedro approved ("that's the style") (home and a case brief on a phone, both themes); `docs/reference/style/make-example.py` drew it.

What is taken from the reference is a manner, not a mark: no logo, wordmark, triangle device or slogan of that brand appears anywhere.

- **Three colours.** Orange `#FF5A1F`, off-black `#161614` (dark ground `#131311`), off-white `#EFECE3` (dark text `#ECE8DE`). One quiet tone per theme for secondary text. Orange is the only accent: it marks numbers, the one word that matters in a headline, arrows, peaks and "needs work". Projects are told apart by their code and number, not by a colour of their own; `accent` in `case.toml` is kept for the project's own page furniture only if a later row wants it.
- **Light and dark** follow the device, with a switch in the bar. Both are designed: the same rules, grounds swapped. Orange blocks keep off-black text in both.
- **Type.** One heavy grotesque with a width axis (Archivo, variable) set condensed, black and uppercase for headlines, project codes and big numerals; the same family at normal width for reading text. Space Mono for labels, coordinates, captions and figures. Both shipped as files.
- **Structure shows.** Hard edges, no radius, no shadow, no gradient. 3 px rules between bands, 1.5 px between rows. Content sits in bands that run edge to edge. Tables are real tables.
- **Technical voice in the labels.** Figure numbers, coordinates, codes, counts ("FIG. 01", "04 / 05", "CASE 04 / RLX"). Dry, a little tongue in cheek, always true. The site's stance line is "BUILT FOR ME. SHARED WITH THE WORLD FOR FREE." (`site.toml`), shown with the count of projects on the home. A round stamp may carry a project's rule; it never claims a check that did not run.
- **Verdicts as tags.** HELD in ink, NEEDS WORK in orange.
- Contrast: body text at least 4.5:1 on its ground in both themes; orange text only at sizes and weights where it passes on that ground, otherwise orange is a block behind off-black text.
- Row F2 still reads Academy's `design/theme.css` first, for what carries over (spacing scale, figure rules, the contour code).

### Topographic lines

The signature. Drawn at build time by `tools/topo.py` as SVG paths, animated by CSS only.

- A terrain is a seeded height field: a few peaks, contour lines at even heights. The same seed always gives the same lines, so a build is repeatable.
- Home: one terrain with one peak per project, marked with an orange cross, its code and its commit count; height from the commit count on a log scale (`facts.json`), so the map is true. Every fourth contour is drawn heavier, as on a printed map. A peak links to its case study.
- Case study: the project's own peak, full width behind the hero, seeded by its id.
- Motion, Pedro's rule from Academy (21 Nov 2026): the core stays fixed and each line moves away from the core in proportion to its distance from it, slowly, there and back. The whole drawing never pulses or zooms.
- Academy's `kit/viz.py` already draws seeded contours (`contours` in `HOME_KINDS`); `tools/topo.py` starts from that code.
- Lines sit behind text at low contrast and never under body text. With reduced motion the terrain is still. No canvas, no script, no WebGL.

## 7. Pages

- `/`: the thesis line, the terrain, then the projects `site.toml` features (all five today), each one click from its case study (code, kind, name, one fact); a project left out of `featured` would sit in a shorter list below; the method in six tiles, the totals, about.
- `/work/<id>/`: the brief (row R3, Pedro, 28 Nov 2026: the full case study is too long for a first read; like his apps, a simple and an advanced version). One page that stands alone in a minute, for a hiring manager: kind, name, summary, the four stats, the role, the three key decisions with their trade-offs, the first three shots, one process diagram (row R4: the project's `loop`, after the shots, in its compact drawing, `viz.render(..., "brief")`: the step names and the arrows, 288 units so it fits from a 320 px phone, the full drawing with each step's description staying on the deep page; under FIG. 01 and its caption to at most two sentences and 220 characters, `build.brief_caption`; `build.BRIEF_KINDS` says what stands in when a project has no loop a phone can show), the outcome with what is not measured, every decision's verdict (title and tag, each linking to it on the deep page, with the counts), what this shows, the links, and a prominent way into the deep dive; the evidence trail is the deep page's (R4 fix). Within the budgets of `tests/test_coverage.py` (`BUDGETS`, the tallest brief measured in each face at 412, 1024 and 1280 px plus 40) and never past its ceilings, 3800 px at 412, 2300 at 1024, 2050 at 1280 (R4 fix, Pedro: the R4 brief at 4.8 phone screens was too long); no sentence of the page's own needs the deep page. Both case pages keep one vertical rhythm (row R4, `--rh-*` in `design/theme.css`): no two text blocks closer than 16 px, or than 16 px to a rule between them (`verify.py`, rule `rhythm`).
- `/work/<id>/deep/`: the deep dive, the case study in the ten parts of `docs/CONTRACT.md`: a short head (kind, name, summary) and a visible list of its parts, the terrain, the six story sections with their diagrams and each decision's insight at the end of the section it names, Decisions in review, Outcome and timeline, What this shows and the evidence trail.
- Both case pages open with a tab bar (Brief | Deep dive, two real links, the current one marked) and end with previous and next, which link the neighbours' briefs. The home, the terrain's peaks, the method page and the share tags point to the brief, unless a link targets a part of the deep page.
- `/method/`: the loop diagram, the habits, the projects side by side in one table built from each `case.toml` (`[method]`), the limits.
- `/about/`: headline, bio, contact, and the references from people he worked for, each in full with name, role and link, from `site.toml`. References are a band of this page, not a page of their own: three texts do not carry one. One reference is also quoted on the home, under the projects.
- `/cv/`: the CV as its own page, from `cv.toml`: summary, roles newest first, education, certificates, skills, languages, the referees by name with a link to `/about/`. It is the one page with a print stylesheet, so it saves as a clean one-page PDF from the browser. The bar links to it. A CV names employers, so `cv.toml` is exempt from the employer entries of `denylist.txt`; the case studies are not. Nor is `/about/`: `name_employer = true` in `site.toml` while `denylist.txt` holds an employer entry fails `check.py --site` as `site.employer`, which names the conflict, and stops every deploy until one of the two changes.
- Real pages with real addresses, each with a title, a description, a canonical address and a share image (the project's first shot); the brief and the deep dive each have their own. A sticky bar links the projects. Left and right swipe at the screen edge is the browser's own back and forward.

The totals on the home and the side-by-side table on the method page are computed from the projects' data. No page of the site holds a project fact of its own.

## 8. Repo layout

    sources.toml            which repos feed the site
    site.toml               site title, thesis, stance, bio, contact, references, the order of projects
    cv.toml                 the CV page's data
    denylist.txt            private terms; a match fails the check
    content/<id>/           snapshots (fetched) and local projects
    design/theme.css        the one stylesheet
    design/fonts/           Archivo (variable), Space Mono
    templates/              home, case, method, about (plain HTML with slots)
    tools/build.py          content + templates + theme -> site/
    tools/fetch.py          sources -> content/
    tools/check.py          content checks
    tools/verify.py         built-site checks
    tools/viz.py            diagram kinds
    tools/topo.py           terrain generator
    tests/                  unit tests for build, check, viz, topo
    .github/workflows/site.yml   fetch, check, build, verify, deploy, in one run
    docs/                   PLAN, CONTRACT, BACKLOG, CHANGELOG, RUN
    docs/style-reference.jpg   the approved look
    docs/reference/         profile, the script that drew the style reference

`site/` is build output and is not committed.

## 9. Rows

Defined in `docs/BACKLOG.md` with their done-when lines. Bundle 1 ends with a live site and two case studies; bundle 2 with all five, checked; bundle 3 moves the last three folders into their own repos.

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
