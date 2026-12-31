# Portfolio: plan

Designed 27 Nov 2026 on Fable 5.2. State of the inputs on that day: `apcanario/portfolio` exists, public and empty. Sources: `groovebox`, `rstr`, `4rk4d3`, `wado-ryu` and `learning` (Academy's source, public since the evening of 27 Nov 2026) are all public.

## 1. What it is

One static site with a home, one page per project, a method page and an about page. The reader has two minutes and reads on a phone first: they skim the home, open one or two case studies, and want evidence of strategy, product judgment, design, AI direction and delivery.

In short: readers scan before they read, they reject a case with no outcome, no clear role or no trade-offs, and for AI work they look for the author's own decisions and for how the output was judged.

The voice is set in `docs/NARRATIVE.md` (Pedro, 29 Nov 2026): the work leads, and his experience appears once per project, in the opening passage, as what he has been doing and for how long.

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

The shared rule pack (`apcanario/toolkit` `verify/`, config `verify.spec.ts`; the built site, headless Chromium) at 320, 412, 820, 1024 and 1440 px (lean, 6 Dec 2026; one width per layout): no sideways overflow, no clipped text, every image loads, contrast of text on its ground at least 4.5:1 (3:1 for large text, WCAG AA), every diagram inside its frame, no two text blocks of a case page touching (row R4: 16 px between them or on either side of a rule), reduced motion gives a still page, no request to any other host.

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
| `layers` | a thing taken apart: what is its own, over what is shared (row STACK) | groups of layers, top to bottom, each a label and a note |

Each kind starts from the same kind in Academy's `kit/viz.py` where one exists (sitemap, decision, flow, states, timeline, compare, and `system` from swimlanes): row C2 copies that code in, with its phone rules, and adds `loop`. Every label and number in a diagram comes from the project's own folder; the caption says what it shows and the source line says what it was read from and when.

Two drawings are made from `case.toml` instead of a file in `diagrams/`, because a second copy of the same facts would drift (row R6): the verdict bar, from `[[decisions]]` (one segment per decision, held in ink, needs work in orange, the two counts), and the timeline of the deep page, from `[[timeline]]`. The `loop` has a second drawing for the brief, a chain of the roles' names that wraps, the first role the orange block. Where each figure sits is PLAN §7: one per cell on the brief, one open per section on the deep page.

**Row T2b (10 Dec 2026):** the verdict bar and the deep page's timeline are on no page now (`docs/TONE.md`: no verdict; the deep page is five parts); `tools/viz.py` no longer draws the bar. Row LR1 (22 Dec 2026): the brief's chain of the loop is gone with the old shape; the deep page draws the chain.

Every project carries one `loop` (how its build chats run). Every other diagram is optional. Row T2e (Pedro's pick of 10 Dec 2026, P-diagrams: "Loop only"); `docs/CONTRACT.md`, `docs/CASE-PROMPT.md` and `docs/TONE.md` say the same. On the deep page the loop is drawn with its roles' names only, as a chain at the phone and the wide width (`viz.render` mode "names"); each job stays in `diagrams/loop.json`. An optional diagram that `case.md` names folds under the loop.

## 6. Look

Pedro's direction of 27 Nov 2026, which replaces the dark-only scheme this plan started with: **brutalist Swiss, in the manner of 1990s outdoor technical gear graphics (his reference: Nike ACG). Orange, off-black and off-white. Topographic elements. Light and dark.** `docs/style-reference.jpg` is the example Pedro approved ("that's the style") (home and a case brief on a phone, both themes); `docs/reference/style/make-example.py` drew it.

What is taken from the reference is a manner, not a mark: no logo, wordmark, triangle device or slogan of that brand appears anywhere.

- **Three colours.** Orange `#FF5A1F`, off-black `#161614` (dark ground `#131311`), off-white `#EFECE3` (dark text `#ECE8DE`). One quiet tone per theme for secondary text. Orange is the only accent: it marks numbers, the one word that matters in a headline, arrows, peaks and "needs work". Projects are told apart by their code and number, not by a colour of their own; `accent` in `case.toml` is kept for the project's own page furniture only if a later row wants it.
- **Light and dark** follow the device, with a switch in the bar. Both are designed: the same rules, grounds swapped. Orange blocks keep off-black text in both.
- **Type.** One heavy grotesque with a width axis (Archivo, variable) set condensed, black and uppercase for headlines, project codes and big numerals; the same family at normal width for reading text. Space Mono for labels, coordinates, captions and figures. Both shipped as files.
- **Structure shows.** Hard edges, no radius, no shadow, no gradient. 3 px rules between bands, 1.5 px between rows. Content sits in bands that run edge to edge. Tables are real tables.
- **Technical voice in the labels.** Figure numbers, coordinates, codes, counts ("FIG. 01", "04 / 05", "CASE 04 / RLX"). Dry, a little tongue in cheek, always true. The site's stance line is "BUILT FOR ME. SHARED WITH THE WORLD FOR FREE." (`site.toml`), shown with the count of projects on the home. The round stamp left with the old folder shape (row LR1, 22 Dec 2026).
- **Verdicts as tags.** HELD in ink, NEEDS WORK in orange. Withdrawn by row T2b (10 Dec 2026): no page shows a verdict (`docs/TONE.md`).
- Contrast: body text at least 4.5:1 on its ground in both themes; orange text only at sizes and weights where it passes on that ground, otherwise orange is a block behind off-black text.
- Row F2 still reads Academy's `design/theme.css` first, for what carries over (spacing scale, figure rules, the contour code).

### Topographic lines

The signature. Drawn at build time by `tools/topo.py` as SVG paths, animated by CSS only.

- A terrain is a seeded height field: a few peaks, contour lines at even heights. The same seed always gives the same lines, so a build is repeatable.
- Home: one terrain with one peak per project, marked with an orange cross, its code and its commit count; height from the commit count on a log scale (`facts.json`), so the map is true. Every fourth contour is drawn heavier, as on a printed map. A peak links to its case study. Row S2 (13 Dec 2026): the hero names him over the thesis; the first `lead` rows lead and the others follow; a row links its live app; `/beliefs/` is a fourth page in the bar; a reference may be an excerpt with a link to its whole. Row S1 (12 Dec 2026): under the stance, the Pace band: the days of `site.toml` `[pace]`, one sentence, and one bar per project from its first commit to its last on that window's axis, drawn at build time from each `facts.json`.
- Case study: the project's own peak, seeded by its id, as a full-width band of the deep page, set between the contents and the story (as built since R3; rows X11 and X32 changed this line on 29 Nov 2026). It is not behind the hero: the hero carries the name, the summary and the stats, and lines never sit under text. The brief has no terrain: it is a measured sheet with a height budget (§7), and a band would take a cell's height from the result and the role. The home terrain is the one that carries the peaks and their labels.
- Motion, Pedro's rule from Academy (21 Nov 2026): the core stays fixed and each line moves away from the core in proportion to its distance from it, slowly, there and back. The whole drawing never pulses or zooms.
- Academy's `kit/viz.py` already draws seeded contours (`contours` in `HOME_KINDS`); `tools/topo.py` starts from that code.
- `/method/` (row METHOD-2, 24 Dec 2026): one terrain in four sheets between the parts (`tools/route.py`; `site.toml` `[method]` `route` turns it on). A contour and the route leave a sheet where they enter the next. Heights are true to the drawn ground, idea 0 to release 100. The route goes with the scroll (CSS view timelines) and nothing runs while the page is still.
- Lines sit behind text at low contrast and never under body text. With reduced motion the terrain is still. No canvas, no script, no WebGL.

## 7. Pages

- `/`: the thesis line, the terrain, then the projects `site.toml` features (all six today; row G1: the grid wraps to any number), each one click from its brief (row R9: a row shows code, name, kind, its `line` and its first stat, nothing else from the folder; one link per project, to the brief, never a second to the deep page; the five rows at most 1150 px tall at 412, 1250 since R10, `tests/test_coverage.py`); a project left out of `featured` would sit in a shorter list below; the method in six tiles, the totals, about.
  - **The home, second cut (row R10, specified and built 29 Nov 2026).** From 1024 px: the headline on one line, the terrain filling the rest of the first screen (CSS only: the hero and the terrain are at least the screen less the bar, the terrain held between 100vw / 2.6 and 100vw / 1.8 tall so its drawing is never cut past what `tools/topo.py` allows for) with the orange count-and-stance square in its top left corner, one project column wide (no peak, label or count plate under it: `topo.py` keeps it clear), then the five projects as one row of squares, no Work heading. A square, one link to the brief: code and arrow, the first stat's value as a large orange number over its label (the label cut at three lines by a declared clamp, so a long one never pushes the kind and the name out; its whole text is on the brief), `line` cut to two lines with an ellipsis (its whole text stays in the page, on the phone's list and on the deep page as What it is; as built this differs from BACKLOG R10's clause "whole on the brief": no brief shows `line`, and none is added, for the brief's word ceiling), kind, name. In a square the code to the number, the stat's label to the line and the line to the kind are at least 16 px apart (the rhythm), with a declared exemption measured from rstr's three-line label: under 248 px inside a square (1024 to about 1250 px screens) all three are 8 px (half the rhythm), from 248 to 275 px the code to the number is 8; the number over its label and the kind over the name are one unit each, set tight (`design/theme.css`, --sq-top and --sq-gap). 768 to 1023: three across, the orange square as the sixth, the stance band gone. Phone: the list of R9, each first stat a large orange number beside its label, the stance band full width; the five rows at most 1250 px tall at 412 (R9's 1150 is superseded). The home at most 2400 px tall at 1440 by 900. In light a number is ink with X28's orange bar under it. Measured by `tests/test_coverage.py`.
  - **The home in its new order (row PF4, 22 Dec 2026).** Built and off: `site.toml` `[home].layout = "today"` is the home above, `"lead"` the new one. In this order: the small line, the main line (at most 10 words, in the fewest rows that keep it large: `build.fit_class`), the opening (80 words) beside two or three numbers, the `featured` projects as large tiles with a picture, Systems (Process since row HUB), one reference, the thesis over the terrain, the other projects as small tiles, Suite, About. No small tile is alone in a row at any count (`build.tile_rows`). The other keys, each with its new value: the comments of `[home]`, `nav` and `method_figure`. The styles are `design/lead.css`. To see it: `python3 tests/_home.py <folder>` builds it with placeholders; the pictures are in `docs/archive/2026-12-22-PF4/`.
  - **The switchboard (rows PF5 and PF10, 23 Dec 2026).** On: `site.toml` `[switchboard].on`. `/systems/` from the top: the title with the links to the app of the look, and the switches in two groups (the apps, Playground systems); a link to each group, and the live parts in the eight groups of the library (row PF-28, `groups()` of the pin), or one part in all looks; the library's text (`[switchboard].library`); the app behind the look (name, `line`, live, case, screens); its foundations. The ways to it (row HUB): `/process/`, the switch on `/method/` and `/stack/`, and the home's Process band; `[switchboard].line` is what `/process/` says of it. The rules of the pin: `docs/CONTRACT.md`, "The token file". To see it: `python3 tests/_switchboard.py <folder>`; pictures and a preview: `docs/plans/pf10/`.
- **`/work/<id>/` is one page (row PF-37, 31 Dec 2026, Pedro's "Go" to the drawing of 18 pages): `docs/CONTRACT.md`, "The page of a project".** It replaces what follows on the brief and the deep page, down to the tab bar; `/work/<id>/deep/` leads to it.
- `/work/<id>/`: the brief (until row PF-37). Specified 28 Nov 2026 (rows R5 to R9; until they are built the page is R4's, described in CHANGELOG). **What a reader gets in 60 seconds, in this order:** what it is and that it is real (kind, status, live link, name); the result in one sentence (`summary`); four numbers; the product (three shots); who did what (`[role].me`, then the project's `loop` as one small figure); the judgement (three key decisions, each a call and its cost, with its verdict); the honest end (`[outcome]` result and what is not measured, then every decision's verdict as one bar). Then the way into the deep dive. The first phone screen alone answers "what, and did it work": name, summary and the four numbers end above 915 px at 412.
  - **Row T2b (10 Dec 2026) replaces what follows on the brief and the deep page:** `docs/CONTRACT.md`, The pages it makes. The brief is the opening passage, the result, the four stats, three shots, the three key calls (title and text since row T2e, Pedro's pick of 10 Dec 2026), what he learned and the way in, at most about 300 words (200 before row T2e); the deep page is five parts (What I got, The calls that shaped it, How it was built, What changed along the way, What I took from it), at most nine phone screens at 412; its How it was built shows `[role].me` alone and the loop with role names only (row T2e). No verdict, bar, ledger, "Not measured" or evidence trail on either. The text below is kept as the history of rows R7 to R8 and N2.
  - **A visual takes the place of the text it draws; one per cell at most.** Process: the loop's chain replaces `[role].ai`, `stack` and `state`. Decision: no tree on the brief (the smallest has three questions and would take a cell of its own); the three key decisions are set as a ledger, tag, title, Call, Cost. Result: the four stats, and the verdict bar in place of the list of ten to twelve decision titles.
  - **Cut from the brief, kept on the deep page:** `[role].ai`, `stack`, `state`; `[outcome].evidence` and `next`; the verdict list; `[shows]`; the evidence trail.
  - **Budget.** 412 px: at most 2600 px, under three screens of 915, bar and pager included (3676 on 28 Nov). 1024: 1900. 1280: 1600, two screens of 800. At most 360 words (320 before row N2) from the folder, a stat's value counted (262 to 335 on today's five as built by N2, `why` still the old sentence: academy 299, groovebox 335, rlx 262, rstr 329, wado-ryu 268; 249 to 317 as built by R7; 456 to 673 before). To keep them, the loop's caption under FIG. 01 is cut to whole sentences of at most 120 characters (`build.BRIEF_CAPTION_CHARS`, 220 before R7): the first always, a short second one (rlx's caveat) too; a longer second sentence is on the deep page. Why three screens and not two: a minute on a phone is about three flicks and 300 words; two screens would drop the shots or the costs of the decisions, and `docs/RESEARCH.md` names a case without screens, or decisions without trade-offs, as a reason to reject. Why not four: R3 held three; R4 broke it by adding a figure without removing the text it drew. `tests/test_coverage.py` holds the ceilings and, per face, the tallest measured plus 40.
  - Every cell links to its part of the deep page, so the brief is also the deep page's index. No sentence of the brief needs the deep page. The 16 px rhythm of R4 stays (`--rh-*`, the pack's rule `rhythm`).
  - **The opening passage (rows N1 to N3, specified 29 Nov 2026; until N2 is built the page is R7's).** `why` is the first text under the name, above `summary`: what he wanted, the experience he drew on, the AI's part, in his words (`docs/NARRATIVE.md`). `summary` narrows to the result, at most 25 words. The word ceiling goes from 320 to 360; the height ceilings do not move. The deep page's head opens the same way and its lead list drops Why.
- `/work/<id>/deep/`: the deep dive, everything, read in order. It differs from the brief in kind, not only in length: the brief is a sheet of cells sorted by what a reviewer checks (result, role, judgement), with no paragraph; the deep dive is the story in the order it happened, in paragraphs, with a contents list. Row R8: a head that stands without the brief (kind, name, summary, the four stats, the links) and the list of its parts, the terrain, the story sections of `docs/CONTRACT.md` with each decision's insight at the end of the section it names, `[role]` at the head of Orchestration, Decisions in review under the verdict bar, Outcome with all four fields and the timeline drawn, What this shows and the evidence trail. Nothing is said twice: Decisions in review is a closed ledger (tag, title, the call; trade-off and evidence on opening), and an insight shows once, in its section. One figure open per section (in Orchestration the `loop`, elsewhere the first its `case.md` names); a section's other figures fold under it (native `<details>`, no script). No height budget: it is the record, and a ceiling there would cut evidence; `case.md` keeps its 1,500 words.
- Both case pages open with a tab bar (Brief | Deep dive, two real links, the current one marked, one line from 320 px; row R8 repeats it at the foot of the deep page, where a long read ends) and end with previous and next, which link the neighbours' briefs. The home, the terrain's peaks, the method page and the share tags point to the brief, unless a link targets a part of the deep page.
- **The home that tells one story, and `/work/` (row PF-36, 30 Dec 2026, Pedro's yes to the drawing).** `[home].layout = "story"` is the home of today: his title alone over the main line, the opening, Process (its line, the three squares of `/process/`, the way to the second brain), the thesis over why he builds, the large projects of `[[work.large]]` and the way to all of them. No name and no employer stands on it: the name is in the menu. `/work/` opens on the banner of hikiteOS since row PF-38 (`[work.family]`: its parts under it, and its apps under the last part), then the large projects that are not in it, then a square for each other one in the order of `[[work.tile]]`: a project (`id`) or a thing that is live and has no case (`name`, `live`), each with its `colour` and its `line`. On a phone two squares across, pictures alone. A project that no table names comes last. The pictures are drawn at the build (`tools/pictures.py`, lines in `design/pictures.json`). The ids of the homes and of the groups of `/work/` before are still there. The home as chapters (row HOME-HUB) and the groups of `/work/` (row PF-WORK) are in the git history.
- **The menu (row PF-36).** On each page: the name, then the links at 18 px and the switch of light and dark as a sign; under 768 px one button opens it as large as the screen, with LinkedIn and Email. It closes with Escape, a link or a wider window; the focus stays in it; without script the links stand under the name. The pages of `/systems/` keep the switch of the board.
- `/blog/` and `/blog/<id>/` (row PF-BLOG, 26 Dec 2026; Pedro: "a new blog section"): the posts of `content/blog/`, the newest first, each with its date; the page of a post is its text in parts, in the shape of `/stack/`. `docs/CONTRACT.md`, "The blog".
- `/process/` (row HUB, 24 Dec 2026; Pedro: "Process hub a new page"): the one word in the bar for how he works, `Process, Work, About, CV` since row HOME-HUB. From the top: the name, his opening (word for word, moved from `/method/`), then three squares (`tools/process.py`, new drawings since row PF-36), each the way to its page: Method, a hill from many ideas to one release; Stack, one app taken apart in five layers; Systems, a component on its way from one app through armory to the next ones. `/method/`, `/stack/` and `/systems/` carry one switch at the top that leads to the other two, and the bar marks Process on them and on the page of each look. The home shows the same squares with the same words. Each text stands once, in `site.toml` `[process]`, the words of the drawings too (`labels`). No address changed. Why a page and not the top of `/method/`: `docs/plans/hub/README.md`.
- `/method/` (row 113, 24 Dec 2026; Pedro: "It should just be the pipeline method ... It's all one thing"): one story, how he works with AI and how that feeds the pipeline that all projects share. Its body is the texts of one case, word for word: `site.toml` `[method]` names the case (`content/pipeline/`) and gives the order, and holds no text of the story. From the top: the name (the opening is on `/process/` since row HUB); then the parts, each a head (a sentence of the case) over texts, a drawing and the calls, which are closed until a tap; then Early results; then the links. At most five notes stand beside the story (`[[method.note]]`): remarks in the first person, with no title and no number. The wires of the two drawings run toward their arrowheads; with less motion asked for, nothing moves. The case has no page of its own: `/work/pipeline/`, its deep page and `/beliefs/` send the browser to `/method/`, and the home's tile and previous and next link `/method/`. No list of lessons, habits or beliefs, no table of the projects side by side, and no sentence of a project's folder that the build holds a page to. Before row 113 the page was: a loop, nine habits, the table, twelve lessons (rows M1, T2d, T4), and `/beliefs/` was a page (row S2).
- `/about/`: his title as the headline, photo (`design/about/`, row PF-35), bio, contact, what he does outside work, and the references from people he worked for, each a quote (`quote`, word for word) with name, role and link that opens to the whole text (row PF-36), from `site.toml`. References are a band of this page, not a page of their own: three texts do not carry one. One reference is also quoted on the home in the layouts "today" and "lead"; the home of today has none.
- `/cv/`: the CV as its own page, from `cv.toml`: summary, roles newest first, education, certificates, skills, languages, the referees by name with a link to `/about/`. It is the one page with a print stylesheet, so it saves as a clean one-page PDF from the browser. The bar links to it (Process, Work, About, CV since row HOME-HUB). A CV names employers, so `cv.toml` is exempt from the employer entries of `denylist.txt`; the case studies are not. Nor is `/about/`: `name_employer = true` in `site.toml` while `denylist.txt` holds an employer entry fails `check.py --site` as `site.employer`, which names the conflict, and stops every deploy until one of the two changes.
- `/privacy.html` (row PV-8, 27 Dec 2026; Pedro: "add the privacy promise to the sites too"): his promise on data and AI, the host, changes and copyright, set as a post is. The foot of each page is one word, Privacy, that leads there. Each page has the mark `<meta name="tdm-reservation" content="1">` in its head (TDMRep: a signal for machines that the rights to mine it are reserved).
- Real pages with real addresses, each with a title, a description, a canonical address and a link picture (`design/root/link-<id>.jpg`; without the file, the project's first shot); the brief and the deep dive each have their own. A sticky bar links the projects. Left and right swipe at the screen edge is the browser's own back and forward.

The totals on the home are computed from the projects' data. No page of the site holds a project fact of its own.

## 8. Repo layout

    sources.toml            which repos feed the site
    site.toml               site title, thesis, stance, bio, contact, references, the order of projects
    cv.toml                 the CV page's data
    denylist.txt            private terms; a match fails the check
    content/<id>/           snapshots (fetched) and local projects
    design/theme.css        the one stylesheet
    design/lead.css         the rules of the new home and the case figure, joined to the stylesheet when a key asks (row PF4)
    design/switchboard.css  the frame of /systems/ with the switchboard on (row PF5), written to systems/board.css
    content/stack/          the texts, the drawing and the ledger of /stack/ (row STACK; docs/CONTRACT.md, "The record of a page")
    tools/process.py        the switch and the drawing of /process/ and of the home's Process band (row HUB)
    tools/ridge.py          the map of the stages on /stack/, on the primitives of tools/topo.py
    templates/stack.js      what takes the drawing of /stack/ apart
    templates/switchboard.js  what loads a look and runs the toolkit's board there
    tools/switchboard.py    /systems/ as the switchboard, from the pin in tools/vendor/ui/
    tools/library.py        /systems/library/, the old addresses of the documentation of armory: each page leads to https://armory-kit.com/, each file stays (row AM-12)
    tools/vendor/armory/    the list of those pages and the files, closed
    content/story-bank.toml the stories the ledgers can carry; on no page (tools/story_bank.py)
    design/fonts/           Archivo (variable), Space Mono
    design/root/            the files of the site's root, copied as they are: the icons, the manifest, robots.txt and the link pictures (row WP-2)
    design/about/           the photo of /about/, large and for a phone, both written by tools/photo.py (row PF-35)
    templates/*.ld.json     the structured data of the home and of /about/; that of a case and a post is made from its page
    templates/              home, case, process, method, about (plain HTML with slots)
    tools/build.py          content + templates + theme -> site/
    tools/fetch.py          sources -> content/
    tools/check.py          content checks
    verify.spec.ts          built-site checks: this site's config of the toolkit's rule pack (package.json, verify.config.ts)
    tools/project.py        the page of a project, from content/pages/<id>.toml (row PF-37)
    tools/pictures.py       the picture of each project
    tools/drawings.py       the one drawing of each project (row PF-38)
    tools/sheet.py          the page of a project measured in a browser
    tools/viz.py            diagram kinds
    tools/topo.py           terrain generator
    tools/route.py          one terrain cut into sheets with a route on it: the map of /method/ (row METHOD-2)
    tests/                  unit tests for build, check, viz, topo
    .github/workflows/site.yml   fetch, check, build, verify, deploy, in one run
    docs/                   PLAN, CONTRACT, BACKLOG, CHANGELOG, RUN
    docs/style-reference.jpg   the approved look
    docs/reference/         profile, the script that drew the style reference

`site/` is build output and is not committed.

## 9. Rows

Defined in `docs/BACKLOG.md` with their done-when lines. Bundle 1 ended with a live site and two case studies; bundle 2 with all five, checked. Bundle 3 (rows R5 to R9, 28 Nov 2026) recuts the two case pages; bundle 4 moves the last two folders into their own repos, after it, so they leave with the contract's field limits.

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

**Voice.** Pick: the work leads; Pedro's experience is one passage per project, in his words (`docs/NARRATIVE.md`, 29 Nov 2026).
- A reader judges the build, and meets the experience where it explains a request.
- Years of doing a thing read as practice; a list of fields does not.
- Five passages with five shapes: nothing a reader can spot as a template.
Override if: the breadth has to be seen without opening a case; then the home's rows show the passages (X51).

## 11. Parked

- P1 Push trigger from the project repos (`repository_dispatch`), one fine-grained token.
- P2 A custom domain (done 30 December 2026, row DM-1: https://pedrocanario.info/).
- P3 Screenshots made by each project's own script on every release (rlx has `tools/play-screenshots.py`).
- P4 Share images made with RSTR.
- P5 A visit counter with no cookies. The handbook's own lesson was that it had no usage measurement.
- P6 A sitemap generated from an app's routes by a script in its repo.
- P7 A home filter by discipline (strategy, product, design, AI, planning, delivery), from each project's `[shows]`.
