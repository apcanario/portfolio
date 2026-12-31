# The `portfolio/` folder

What a project repo provides, and the page that the site makes of a project ("The page of a project"). `tools/check.py` enforces both. The tone and the length it serves are `docs/TONE.md` (10 Dec 2026); the opening passage is `docs/NARRATIVE.md`. The worked example is `docs/archive/2026-12-10-groovebox-pilot.md`, put into a folder as `tests/fixtures/pilot/content/groovebox/`. `docs/CASE-PROMPT.md` is the one prompt that creates or refreshes a folder.

    portfolio/
      case.toml         facts, calls, changes of course, outcome
      case.md           how it was built, and the shots
      notes.md          dated notes from build chats; not published
      diagrams/*.json
      shots/*.png|jpg
      ledger.jsonl      the evidence ledger (The record, below)
      facts-allow.txt   optional: what the fact gate may also accept, one entry a line
      proposed/         story text that waits for Pedro; never on the site

    docs/decisions/*.md   optional, in the project: decisions, read into the ledger

## The record (restructure step E4, 22 Dec 2026)

A project maintains its story from a record: every number, date, name and quote comes from it, and what it does not hold is left out. `why` and `[outcome].use` are Pedro's words: no agent writes or rewords them.

- **`ledger.jsonl`**: one JSON object a line with a `text` field, the record's own words. Built by the toolkit's `narrative/ledger.py build` from `docs/CHANGELOG.md`, `docs/BACKLOG.md`, `portfolio/notes.md`, `docs/decisions/*.md` and the commit log; other files go in with `--files`. It is published in this public repo with the folder, and `check.py` holds it to the denylist like any other file.
- **The story bank** (row PF4): `python3 tools/story_bank.py` writes `content/story-bank.toml`, one unit for each key call of a folder with a ledger: the situation (`why`), the decision (the call's `text`), the result (`[outcome].result`), each word for word, and the ids of the ledger rows to read beside it. On no page.
- **`last_read`** (`case.toml`, top level): the commit up to which the record was read; `ledger.py mark` writes it.
- **The fact gate**: for a folder with a ledger, `tools/check.py` checks `case.toml`, `case.md` and `diagrams/` against it; an item found in neither the ledger nor `facts-allow.txt` fails the folder (`ledger.fact`), so a fetched folder keeps its last snapshot. The gate reads Pedro's `why` and `use` too: the cure for a miss there is a line of `facts-allow.txt`, never a new wording. `facts-allow.txt` is Pedro's file, like `why`: an agent puts a line it wants in `proposed/facts-allow.txt` and never writes the file itself; `tools/fetch.py` says in the run how many new lines a fetched one holds. Not checked: `reviewed` and `updated` (the folder's own dates), ids, `last_read`, a stat's `source` (a diagram's `source` is printed on pages, and is checked). A folder with no ledger passes with a warning (`ledger.missing`).
- **The gate does not see:** a name in lower case; a name in inline code that is all capitals or part of a command or path; speech with no marks, one word in single quotes, italics of one to three words; `one` to `ten` in words with no unit, and `one` with a unit; a size with no number (`thousands`, `twice`, `half`) and an ordinal in words; a number joined to letters (`v47`, `P3`) or after `:`, `.` or `-`; a weekday; a date with slashes; `3 May` with any year, when no checked file names one, and always in `diagrams/`; a true fact in the wrong place. Check these by eye.
- **The gate's copy**: `tools/vendor/narrative/`, byte for byte from `apcanario/toolkit` at the commit of its `PIN.toml`. A copy that differs from its sha256 fails every folder with a ledger (`ledger.gate`).
- **`proposed/`**: story text that waits for Pedro. `tools/fetch.py` does not copy it into `content/`, and no page reads it (the top level only: a folder or file named so deeper down is copied). It stays in the project's repo, where this repo's denylist does not read it. What he approves moves into the folder itself.
- **`reviewed`** (`case.toml`, top level, a date): the day Pedro approved the text. Shown on the deep page, in the record under How it was built; absent, nothing is shown.

## One shape (row LR1, 22 Dec 2026)

A folder has the shape below and no other. A `case.toml` with neither `[[changes]]` nor `[outcome].learned` is in the shape that stood before 10 Dec 2026: `tools/check.py` fails it on one line (`shape.old`) that says what to write, and a fetched folder keeps its last snapshot.

## The page of a project (row PF-37, 31 Dec 2026)

One page for each project, `/work/<id>/`, and its texts stand in this repo alone: `content/pages/<id>.toml`. A project's own folder, below, makes no page any more, so no fetch writes a text of a page. `tools/project.py` draws the page and `tools/check.py` holds the file to its shape (`SHAPE` there names each key).

- **Its parts, in this order:** the picture with the name, `line` and `go`, the button to the app; `[why]`; `[strategy]`, a text and its steps; `[screens]`, on the ground of the project; `[works]`; `[built]`, with a `[[built.detail]]` for each technical detail (closed on a phone, open on a computer); `[two]`, one app with two UIs, for an app that is in hikiteOS too; `[[shaped]]`, what shaped it; `[here]`, how we got here; `[ethos]`; `big`, the last word; `[[link]]`; `next`, the id of the next project. A part that a page has no key for is not there: only `go`, `[works]`, `[two]` and `[[link]]` may be left out.
- **Colours:** `colours`, the first one the ground of the screens and of the last word; `ground = "picture"` takes the ground of its picture in its place. `ink` is `dark` or `light`, the letters on that ground.
- **Its drawing** (row PF-38): one for each project, a function of `tools/drawings.py` with its words, in `[works]`, or in `[built]` where a page has no `[works]`; a page with no drawing yet is whole without it. It has two sizes, for a phone and from 1024 px, and what moves stands still with reduced motion. Three hold facts of another repo, copied by hand, so they change with it: the shelf of Academy (`catalog.toml`, and which courses have a unit to read), the belt of Wado-Ryū (`kata.json`), the pairs of the converter (`converter/*/tool.json`).
- **Steps:** a step has a `glyph` of `tools/pictures.py` and its `word`, or the `page` whose picture it shows.
- **Screens:** `content/pages/shots/<name>.jpg`, 640 px wide, and a small size of each, which `python3 tools/project.py --shots` writes.
- **Links:** `to`, an https address or a page beside this one (`../create/`); or `code`, the name of a public repo. `[work].code = false` in `site.toml` takes every link to a repo off the pages at once, for the day when one becomes private.
- **Its picture** is in `BRANDS` of `tools/pictures.py`; without one it is the name on the first colour.
- **A new project:** its file, its screens, a `[[work.tile]]` with `id` and `line` in `site.toml`, and its place in the round of `next`. No code changes.
- **Addresses of before:** `/work/<id>/deep/` leads to the one page. A project whose page went into another stands in `[work.moved]`: the suite leads to hikiteOS. The pages of before are on the branch `keep/project-pages-before`.
- **Its checks** (`tools/check.py`): `project.shape`, the keys; `project.shots`, each screen in its two sizes, and no other; `project.contrast`, the letters on a ground, 4.5 or more on its flat colours; the word on a step's picture is a picture, 3 or more, and its title stands beside it in ink; `tests/test_contrast.py` measures both in Chromium at their weakest point, map lines included: 3 for a word of a picture and for large text, 4.5 for any other, with the weakest 2 % of a word left out, which are its soft edges; `project.source`, no source writes there. A page has at most 900 words, those of its own drawing not counted. A page that fails is left out of a deploy alone (`tools/gate.py`): its tile and each link to it go with it. `tests/test_project.py` holds the built page: each text once and in its place, the parts in order, the links, the round of `next`, and the addresses of before.
- The words are Pedro's or approved by him: an agent changes none of them. `docs/TONE.md` binds them.

## What a project's folder still gives

The folder keeps its shape, and each fetch checks it. The site takes from it: `kind` and `summary` for the head of the page (a page with no folder says its `line`), the project lists of `/stack/`, the notes of `/method/`, the look of `/systems/`, the shots of the board there, `facts.json`, and the ledger. Where a rule below says "brief" or "deep page", it tells what the field was written for; no such page is there since row PF-37.

Fields above a limit make `tools/check.py` warn and never fail: a fetched folder over a limit still publishes. The limits were raised once, on 23 Dec 2026 (row PF9): the shorter ones cut Pedro's sentences until they sounded like a machine. A word is counted as `tools/check.py` counts it (a run of letters, digits, apostrophes and hyphens, so "1,500" and "3.5" are two).

## The token file (row G3)

`design/tokens.json` of a fetched source, in the format of `apcanario/toolkit` `tokens/`, gets the source a page at `/systems/<id>/` and a row on `/systems/`, once the file names a font or a size. It is optional: a missing file is no error. `tools/fetch.py` keeps it as `content/<id>/design-tokens.json` (a plain file of at most 1 MB; `check.py` holds it to the denylist like any other file). A file that `extract.py --check` refuses gets no page, with a warning in the build; when a good one was there before, that one stays, its page links the commit it is from (`colours_from` in `facts.json`), the rest of the folder comes in and the run is marked failed. A `local = true` source never has one. The pages are made by the toolkit's showcase, pinned in `tools/vendor/tokens/PIN.toml`. Where the file does not say which colour is the ground, `[systems.<id>]` in `site.toml` may name `ground` and `text`; the page says they were chosen for it.

**The switchboard (rows PF5 and PF10; `[switchboard]` in `site.toml`).** `/systems/` has the live parts in the groups of the library, with a switch per look, and each look has a page `/systems/<look>/`. The parts, the looks and their foundations are not in a project's folder: they are the toolkit's, pinned in `tools/vendor/ui/PIN.toml`. A new part or look comes by a change of that pin and in no other way: change `commit` to a merge commit of the toolkit's `main` (or to the commit that a release of armory was built from, with that release in `release`), run `python3 tools/fetch.py --ui`, commit what it wrote, open a pull request. The groups, their names and their order come with it (row PF-28): `ui/lib/groups.json`, the field `group` of each contract, and `groups()` of `board_build.py`; nothing here names a group. In a group stand the tiles, and then the parts that the board's script puts in (`instruments` in the pin's `ui/gallery/board.json`); the page of one look has the tiles alone, and no group that has nothing else. `places()` in `tools/switchboard.py` holds the place of what the script puts in, also for a new part. `mended()` there and `adorn()` in `templates/switchboard.js` put right what the board of armory 0.7.0 breaks, until a pin has the repair (item 135). `later()` puts the CSS of the instruments in `played.js`, and `used()` leaves out the drawings of parts that the site does not show, for the limit of the first view. The script is two files, `board.js` for the first view and `played.js` for the rest (`halves()` in `tools/switchboard.py`). From the project's folder come its name, `kind`, `line`, live link and shots. A look names its case id with `case` in its `app.toml`; an id that is not in `sources.toml` stops the build. A look with no `case` is the site's own, and its app is the home. A look of `ui/concepts/` is a playground system: no app, no link.

**armory on the site (row PF-ARMORY).** The library has one name, `site.toml` `[library].name`. It stands at the top of `/systems/` and of each look, before the parts: the name, `line`, Make your kit, Documentation and GitHub, and the version beside the name. Its page is the case `content/armory/`, and `/work/`, the home, `/stack/`, `/method/`, the suite's case and the first post lead there. `[library].apps` lists the cases whose project takes parts from it (a lock file of the parts is in its repo): each says "Built with armory" on its deep page. The version stands in `[library].version` and in no text. With `public = false` all of it goes but the case, which then has no way to the documentation.

**hikiteOS on the site (row PF-34).** The name is always written hikiteOS: no page sets it in capitals or breaks it (`AS_WRITTEN` in `tools/build.py`, `.as-is` in `design/theme.css`, a test at 14 widths). `[inside]` of `site.toml` says what is in it: `case`, its case, whose name is the word of each link; `chapters`, the cases that lead to that case (the suite); `homes`, the address in hikiteOS of each app that has a case. An app names both its homes, its own and that one, on both pages of its case, after Live. When an app gets a page of its own on hikite.org, change its address there. The daily fetch does not touch it: nothing of this is in an app's folder. While the case is not on the site, no page leads to it. `content/hikite/` is a copy of `portfolio/` of a private repo, made by hand; its `notes.md` and `proposed/` stay there, for they hold words that Pedro did not release.

**The documentation of armory (rows DOCS-HOST, PF-10 and AM-12).** It stands at https://armory-kit.com/ since 30 December 2026, and this repo makes no page of it. Every link goes there: `site.toml` `[library].site`, and `[links]` of `content/armory/case.toml`. The addresses that it had here, under `systems/library/`, still work (`tools/library.py`): each of the 495 pages leads to the same page there, with the part after `#`, and each of the 4165 other files stays as it was at 0.6.0; `llms.txt` and the `.md` files also say their new address in their first lines. Both lists are in `tools/vendor/armory/`, which never changes: a new version of armory adds nothing to it. The pin in `tools/vendor/ui/` has only what `/systems/` draws. `[library].public = false`: the folder is not there and no page leads to the documentation. What checks it: `tools/check.py --site` stops when an old address is gone, leads elsewhere or gives other bytes, when no page leads to the new site, or when `[library]` has another repo or version than the pin (`site.library`), and it warns of a file of the site that names an old address (`site.hidden`; an error with `public = false`). The rule pack and the folds of row R8 leave the folder out.

## A private project (row P1, 12 Dec 2026)

A project whose repos are private cannot be fetched (the workflow has no token). Its folder is kept in this repo as `content/<id>/`: its `[[source]]` in `sources.toml` has `local = true` and no `repo`, and `tools/fetch.py` leaves it alone. Its `case.toml` has `private = true`, which frees it from `links.live`; a link it does give is still https. Its `facts.json` is kept by hand, with an empty `repo` so that no page links a repo a reader cannot open. Its shots show no real data. First one: `content/brain/` (the second brain; first named rcl). Row PF4: `sources.toml` has the entry for `content/pipeline/` too; until that folder is there, the site shows nothing of it.

## The lead figure (row P2, 12 Dec 2026)

`lead_figure = "<name>"` in `case.toml` names a file of `diagrams/`. On the deep page that diagram shows open in How it was built, in the loop's place, and the loop folds under it. For a case where the structure is the work: a system's architecture. Without the key the loop leads, as before. `tools/check.py` fails a name with no file. A case with no shot shows this figure on its large tile of the home (row PF9). `show_started = false` leaves the line "Started" out of the record on the deep page (row PF9); without the key it is there. Row P3: the brief of such a case shows the same diagram in its own cell after the shots, with 130 words more than the 300 for its labels and caption, and a height limit of 900 px at 412.

## The case of `/method/` (row 113, 24 Dec 2026)

`[method] case = "<id>"` in `site.toml` names one case whose texts are the page `/method/`. Since row PF-37 the project has its own page at `/work/<id>/` too. Each address of `moved` sends the browser to `/method/`. The table gives the order and holds no text: `opening` (none since row HUB: the paragraph opens `/process/`, named by `[process] opening` in the same way) and each entry of a part's `body` name a field of the folder, a sentence of a field, a paragraph of `case.md`, a call or a change (with `fold`: closed until a tap), an early result or a diagram (`tools/build.py`, `method_item`). What no entry names is on no page; `tools/coverage.py` lists it. `[[method.note]]`: at most five notes, each a `text`, the project it is `from` and the entry it stands `beside`. A project's folder is not quoted on `/method/` under a check: a sentence that changes in a folder stops no build. Without the table the site has no `/method/` and no `/process/`.

## The record of a page (row STACK, 24 Dec 2026)

A page that is no project keeps its texts in a folder of `content/` with `page.toml` in the place of `case.toml`. There are two: `content/stack/`, the page `/stack/`, and `content/privacy/`, the page `/privacy.html` (below). It is no project: no tile, no peak, no number, not in `sources.toml`. Without the folder the site has no `/stack/` and no page links it.

- `page.toml`: `title`, `summary` (the description tag), `opening`, `[links]`, then `[[part]]`, each with `id`, `title` and any of `lead` (a line in Pedro's voice), `note` (a line that explains), `stages`, `drawing` (a file of `diagrams/`), `numbers` (`value`, `text`), `facts` (`label` beside a `text`, `projects` or both) and `folds` (`title`, `text`; closed until a tap). `projects` are ids of `sources.toml`, or `site` for this repo; one that the site does not have at the moment is left out.
- `stages`: the line of the work. A stage has `id`, `title`, `does`, `hands` (what it gives to the next) and `tools`; a tool has `name`, `use`, `where`, `why` and, where a source says it, `lost` (what was not chosen, and why), `before` (what stood there first) and `keep` (what it costs to look after). `tools/ridge.py` draws the map over them: a peak for each stage, as high as it has tools. `/process/` draws a layer for each tool, so the stages are six; their short names there are `[process] words` of `site.toml`. "Every project" in `where` is held by `HAS` in the ledger's script.
- Each stage, tool, fact, fold and number has a `source`: where it was read. It is on no page.
- `ledger.jsonl` is required, and the fact gate reads `page.toml` and `diagrams/` against it. For `/stack/` it is written by `docs/plans/stack/ledger.py`: each line word for word from a public repo at a commit that the script names, or measured on it.
- **`/privacy.html`** (row PV-8, 27 Dec 2026): `content/privacy/page.toml` has a title, the date in `opening` and four parts, each one `lead`. Every word is Pedro's, approved by him; `tests/test_privacy.py` holds them word for word. Without the folder there is no page and no foot leads to it. A new text needs his word, and a new date. The promise is held too: that test fails when a page asks another host for anything.
- Pedro's words are `opening`, each `lead`, and on `/stack/` what Release `does` (from `content/pipeline/`): no agent rewords them. The rest describes, in short lines.

## The blog (row PF-BLOG, 26 Dec 2026)

`content/blog/` is the page `/blog/` and a page `/blog/<id>/` for each post. It is no project. Without the folder the site has no `/blog/` and the bar no word for it.

- `blog.toml`: `title`, `summary` (the description tag), then a `[[post]]` for each: `id` (its address: small letters, digits, hyphens; never changed once it is live), `title`, `date`, `summary` (one line, in the list and in the description tag). The list shows the newest first.
- `<id>.md`: the text. What stands before the first `## ` is the opening; each `## ` is a part. Pictures are files of `content/blog/shots/`, under the rules of a case's shots.
- `ledger.jsonl` is required: the fact gate reads `blog.toml` and each text against it. `docs/plans/pf-blog/ledger.py` writes it: a new post adds its rows there.
- A post is Pedro's voice: `docs/TONE.md` binds it, 700 to 1,000 words, and he reads it. There is no feed: the site has no pattern for one.
- A new post: the `[[post]]`, the text, its rows of the ledger, then `python3 tools/check.py content/blog`. No code changes.

## The four texts, and Early results (row PF9, 23 Dec 2026)

Both are optional, and a case that has neither is as it was. `content/pipeline/` is the first with them.

- **`notes`** (top level): exactly four short texts, in the place of `[[stats]]`; a case has one or the other. They are on the brief only, after the lead figure, and the key calls of such a brief are their titles alone, each a link to its text on the deep page, so that each text is read once.
- **`[early]`**: a sixth part at the end of the deep page, Early results: `lead`, then `[[early.results]]`, then `close`. A result has a `title` and at least one of `figure` (a file of `diagrams/`), `text`, `steps` (`{label, text}`) and `points` (texts). Each one is closed until a tap, its title and its `number` (optional) in sight; `open = true` opens it with the page. The brief has a cell that leads there, with each result that has a `number`.
- A brief with no shots leaves the shots' cell out, and the lead figure runs across it.
- A case whose `facts.json` has no `commits` has no peak on the home's terrain: a peak's height is its commits.
- `counts = false` in `site.toml`: a project's number is its place alone (`02`, not `02 / 10`), on every page.

## case.toml

    id = "groovebox"            # equals the id in sources.toml
    name = "Groovebox"
    kind = "Instrument"         # one word
    accent = "coral"            # coral orange teal blue violet yellow pink; on no page (PLAN §6)
    line = "What it is, one sentence."   # on the home's row; on the deep page as What it is
    why = "The opening passage, first person."   # at most 65 words and three sentences; copied from docs/NARRATIVE.md
                                                  # a new folder with no passage yet starts it "Not written yet": no
                                                  # page shows it, check.py warns why.pending (row A5)
    summary = "..."             # optional: the pages open on the result; if present, the page's
                                # description tag (at most 25 words; above 40 fails)
    status = "building"         # live, building, closed
    started = 2026-11-22
    updated = 2026-12-10        # the day this file last changed
    reviewed = 2026-12-22       # optional: the day Pedro approved the text (The record)
    last_read = "<commit>"      # optional: the record is read up to here (The record)

    [links]
    live = "https://..."

    [role]
    me = "..."                  # what I owned; at most 45 words; the one [role] field a page shows
    ai = "..."                  # optional (row T2e: the loop's names say what the models did)
    stack = "..."               # optional (row T2e), shown on no page
    state = "..."               # optional (status says it)

    [outcome]
    result = "What it does for me now."       # at most 35 words; opens the brief and What I got
    use = "..."                 # Pedro's own line on use, never written by a chat; absent, nothing is shown
    learned = "..."             # optional since 26 Dec 2026, never empty; at most 50 words; about the subject or about
                                # building with AI, not about himself (docs/TONE.md rule 2)
    next = "..."                # optional; a thing not yet done, said once, as a plan (docs/TONE.md rule 5)
    # evidence and not_measured: a folder may keep them; shown on no page

    [[stats]]                   # exactly four; the first shows on the home (row R9)
    value = "16"
    label = "features built and deployed in under two days"
    source = "where the number is recorded"   # required; not shown

    notes = ["...", "...", "...", "..."]   # top level, in the place of [[stats]] (The four texts)

    [[decisions]]               # the calls: at most four (above four check.py warns); exactly three with key = true
    title = "I steer, it plays."
    key = true
    text = "Two or three sentences: the call and why."   # at most 60 words
    # verdict, evidence, what, tradeoff, insight and section: read when a folder keeps them, shown on no page

    [[changes]]                 # two or three changes of course, chosen because they changed the product
    title = "Export records live."
    text = "One or two sentences that end in what changed."   # at most 65 words

    [shows]                     # optional; the home's method tiles read it
    strategy = "..."

    [method]                    # optional since row 113 (24 Dec 2026): the table of /method/ is gone; shown on no page
    started_as = "..."
    first_working = "..."
    biggest_cut = "..."
    memory = "..."
    review = "..."
    judge = "..."
    my_test = "..."

    [cleared]                   # every person named or quoted other than Pedro
    people = []

`[[timeline]]`, `[[orchestration]]`, `[[checks]]` and `[[evidence]]` are optional and shown on no page; what leaves the page stays in the project's repo (`portfolio/notes.md` and its own docs), and the page does not link it as proof.

## case.md

Markdown, no HTML, at most 250 words and at most six shots (each file counted once); above either `tools/check.py` warns, and above 1,500 words it fails. No fixed headings: it is the text of How it was built, and its shots.

- Every image line is a shot. The deep page shows them all, in order, as one strip under What I got; the brief shows the first three (the product's before any mockup): on a phone side by side and whole, wider cut from the top, and each a link to its file. The title is `label | caption`. A mockup only where the before and after is the point (`docs/TONE.md`).
- The rest is the text of How it was built: paragraphs, lists, `> quotes` (a quote's last line may be `-- who, when`). A `## ` heading is set as a sub-heading there.
- A ```` ```diagram ```` block names a file of `diagrams/`; the page draws `loop` after `[role]` whatever the text says, and any other diagram the text names folds under it.

    ![Play tab, Simple](shots/play.jpg "Play | Each instrument shows the bar it is playing.")

## The words

`tools/check.py` warns (`tone.words`) on any word of `docs/TONE.md`'s list in a field a page shows or in `case.md`: held, verdict, verified, unverified, not verified, not measured, needs work, the record, row, bundle, evidence trail, failure. It is a pointer ("held the phone" is fine); the folder decides.

## diagrams/<name>.json

Every diagram has `kind`, `caption` and `source` (what it was read from, and when). One `loop` named `loop` is required (How it was built); every other diagram is optional (row T2e, Pedro's pick of 10 Dec 2026, P-diagrams: the loop only), and `ia`, if there is one, is a `sitemap`. On a page the loop is drawn with its roles' `who` only, as a chain; each `job` stays in the file. Write each `who` so it reads alone.

    sitemap    {"root": {"label", "note"?, "state"?: live|planned|cut, "children"?: [...]}}
    decision   {"tree": {"ask", "yes": node, "no": node}}   a node is another question or {"end", "note"?}
    loop       {"roles": [{"who", "job"}]}
    flow       {"steps": [{"label", "note"?, "branches"?: [{"label", "when"?, "note"?}]}]}   a branch leaves its step to the side
    system     {"lanes": [{"name", "nodes": [{"id", "label"}]}], "edges": [{"from", "to", "label"?}]}
    states     {"states": [{"id", "label"}], "moves": [{"from", "to", "on"}]}
    timeline   {"events": [{"at", "text"}]}
    layers     {"groups": [{"name", "layers": [{"label", "note"?}]}]}   top to bottom; the first group is what is its own
    compare    {"rows": [{"label", "value", "note"?}]}   all values numbers: bars to scale; any text value: a ruled table; `shown` in a row is its number as the bar says it ("5 min 59 s" for 359)

## shots/

PNG or JPG, at most 1440 px wide and 300 KB. Phone screens at 720 px wide. A mockup is named `m-*` and captioned as a mockup. A screen of a version no longer live is named with it (`v1-*`). The shots of one strip may differ in shape: the page scales them to one height and crops none on the deep page and on a phone (row PF-31). On a phone a landscape one stands under the others.

**The link picture** (row WP-2) is no shot and is not in the project's folder: `design/root/link-<id>.jpg` in this repo, 1200 x 630, with the name, the `summary` and the first shot. The page of the project and its structured data name it. Without the file they name its first screen. A post has `link-<its id>.jpg`.

## notes.md

Dated lines a build chat adds when a session produced a decision worth telling. Not published. The design chat turns them into `case.md`, the calls and the changes of course.
