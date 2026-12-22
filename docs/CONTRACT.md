# The `portfolio/` folder

What a project repo provides. `tools/check.py` enforces it. The tone and the length it serves are `docs/TONE.md` (10 Dec 2026); the opening passage is `docs/NARRATIVE.md`. The worked example of the new shape is `docs/archive/2026-12-10-groovebox-pilot.md`, put into a folder as `tests/fixtures/pilot/content/groovebox/`. `docs/CASE-PROMPT.md` is the one prompt that creates or refreshes a folder.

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
- **`last_read`** (`case.toml`, top level): the commit up to which the record was read; `ledger.py mark` writes it.
- **The fact gate**: for a folder with a ledger, `tools/check.py` checks `case.toml`, `case.md` and `diagrams/` against it; an item found in neither the ledger nor `facts-allow.txt` fails the folder (`ledger.fact`), so a fetched folder keeps its last snapshot. The gate reads Pedro's `why` and `use` too: the cure for a miss there is a line of `facts-allow.txt`, never a new wording. `facts-allow.txt` is Pedro's file, like `why`: an agent puts a line it wants in `proposed/facts-allow.txt` and never writes the file itself; `tools/fetch.py` says in the run how many new lines a fetched one holds. Not checked: `reviewed` and `updated` (the folder's own dates), ids, `last_read`, a stat's `source` (a diagram's `source` is printed on pages, and is checked). A folder with no ledger passes with a warning (`ledger.missing`).
- **The gate does not see:** a name in lower case; a name in inline code that is all capitals or part of a command or path; speech with no marks, one word in single quotes, italics of one to three words; `one` to `ten` in words with no unit, and `one` with a unit; a size with no number (`thousands`, `twice`, `half`) and an ordinal in words; a number joined to letters (`v47`, `P3`) or after `:`, `.` or `-`; a weekday; a date with slashes; `3 May` with any year, when no checked file names one, and always in `diagrams/`; a true fact in the wrong place. Check these by eye.
- **The gate's copy**: `tools/vendor/narrative/`, byte for byte from `apcanario/toolkit` at the commit of its `PIN.toml`. A copy that differs from its sha256 fails every folder with a ledger (`ledger.gate`).
- **`proposed/`**: story text that waits for Pedro. `tools/fetch.py` does not copy it into `content/`, and no page reads it (the top level only: a folder or file named so deeper down is copied). It stays in the project's repo, where this repo's denylist does not read it. What he approves moves into the folder itself.
- **`reviewed`** (`case.toml`, top level, a date): the day Pedro approved the text. Shown on the deep page, in the record under How it was built; absent, nothing is shown.

## Two shapes (row T2a, 10 Dec 2026)

A folder is in the **new shape** once its `case.toml` has `[[changes]]` or `[outcome].learned`. Until then it is read in the **old shape**, the contract as it stood before Bundle 14 (the end of this file), and it keeps publishing: nothing the new shape adds fails an old folder, and the pages show an old folder in the same five parts with none of the removed labels. Each project's T3 row (Bundles 15 to 21) moves its folder to the new shape.

## The pages it makes

Two pages per project (row R3): the brief at `/work/<id>/`, the deep dive at `/work/<id>/deep/`, joined by a tab bar. Row T2b. No page shows a verdict, a verdict bar, a ledger of held and needs-work decisions, "Not measured", a "Where it went wrong" heading, an evidence trail or a timeline.

**The brief** (readable alone in a minute; at most about 300 words read from the folder in the new shape (`tools/coverage.py`, `SHEET_NEW_MAX_WORDS`, 300), 360 in the old; height within the budgets of `tests/test_coverage.py`, never past 2600 px at 412, 1900 at 1024, 1600 at 1280), its cells in this order: kind, `status`, the live link and the name; `why`, the opening passage, then `[outcome].result`; the four `[[stats]]`; the first three shots of `case.md`; The calls that shaped it, the three calls with `key = true`, each its title, a link to it on the deep page, and its `text`; What I took from it, `[outcome].learned`; the way into the deep dive. Row T2e (Pedro's pick of 10 Dec 2026, P-brief-calls: titles plus short text): the pilot's brief is 296 words. At every field's limit a brief would come to about 320, so the key calls' texts are kept short (`docs/CASE-PROMPT.md`). Every field it shows must read without the deep page: no "see below", no backlog codes or house words a stranger cannot place; `tools/coverage.py` lists any it finds.

**The deep dive**, at most nine phone screens at 412 px in the new shape (`tests/test_coverage.py`, `NEW_DEEP_SCREENS`): the head (kind, status, name, `why`, the four stats, the links), the contents, the project's terrain, then five parts:

1. **What I got**: What it is (`line`), `[outcome].result`, `[outcome].use` (Pedro's own line on use; absent, nothing is shown), and every shot of `case.md`, as one strip.
2. **The calls that shaped it**: at most four `[[decisions]]`, the three key ones and the first other one, in the folder's order, each its title and its `text`.
3. **How it was built**: `[role].me` (row T2e: the one field of `[role]` a new-shape page shows), the `loop` from `diagrams/loop.json` drawn with its roles' names only (row T2e: each `job` stays in the file), the text of `case.md` (any other diagram it names folds under the loop), then the dates and the repo's record (status, started, updated, reviewed when there is one, repository, commits, first and last commit). No diagram's `source` line and no commit hash on a new-shape page (`docs/TONE.md` rule 7); they stay in the folder.
4. **What changed along the way**: the two or three `[[changes]]`, each its title and its `text`.
5. **What I took from it**: `[outcome].learned`, then `[outcome].next` under its own label, Next.

A part the case has nothing for is left off the page and its contents. The tab bar is repeated at the foot, above the pager. Build-process lessons (a loosened test, a late merge, a branch rule) are not on a case page: they go to `/method/`, What the process learned (`[[lessons]]` in `site.toml`, row T2d), or nowhere.

Fields above a limit make `tools/check.py` warn and never fail: a fetched folder over a limit still publishes. A word is counted as `tools/check.py` counts it (a run of letters, digits, apostrophes and hyphens, so "1,500" and "3.5" are two).

## The token file (row G3)

`design/tokens.json` of a fetched source, in the format of `apcanario/toolkit` `tokens/`, gets the source a page at `/systems/<id>/` and a row on `/systems/`, once the file names a font or a size. It is optional: a missing file is no error. `tools/fetch.py` keeps it as `content/<id>/design-tokens.json` (a plain file of at most 1 MB; `check.py` holds it to the denylist like any other file). A file that `extract.py --check` refuses gets no page, with a warning in the build. A `local = true` source never has one. The pages are made by the toolkit's showcase, pinned in `tools/vendor/tokens/PIN.toml`. Where the file does not say which colour is the ground, `[systems.<id>]` in `site.toml` may name `ground` and `text`; the page says they were chosen for it.

## A private project (row P1, 12 Dec 2026)

A project whose repos are private cannot be fetched (the workflow has no token). Its folder is kept in this repo as `content/<id>/`: its `[[source]]` in `sources.toml` has `local = true` and no `repo`, and `tools/fetch.py` leaves it alone. Its `case.toml` has `private = true`, which frees it from `links.live`; a link it does give is still https. Its `facts.json` is kept by hand, with an empty `repo` so that no page links a repo a reader cannot open. Its shots show no real data. First one: `content/brain/` (the second brain; first named rcl).

## The lead figure (row P2, 12 Dec 2026)

`lead_figure = "<name>"` in `case.toml` names a file of `diagrams/`. On the deep page that diagram shows open in How it was built, in the loop's place, and the loop folds under it. For a case where the structure is the work: a system's architecture. Without the key the loop leads, as before. `tools/check.py` fails a name with no file. Row P3: the brief of such a case shows the same diagram in its own cell after the shots, with 130 words more than the 300 for its labels and caption, and a height limit of 900 px at 412.

## case.toml (the new shape)

    id = "groovebox"            # equals the id in sources.toml
    name = "Groovebox"
    kind = "Instrument"         # one word
    accent = "coral"            # coral orange teal blue violet yellow pink; on no page (PLAN §6)
    line = "What it is, one sentence."   # on the home's row; on the deep page as What it is
    why = "The opening passage, first person."   # at most 60 words and three sentences; copied from docs/NARRATIVE.md
                                                  # a new folder with no passage yet starts it "Not written yet": no
                                                  # page shows it, check.py warns why.pending (row A5)
    summary = "..."             # optional in the new shape: the pages open on the result; if present, the page's
                                # description tag (at most 25 words; above 40 fails)
    status = "building"         # live, building, closed
    started = 2026-11-22
    updated = 2026-12-10        # the day this file last changed
    reviewed = 2026-12-22       # optional: the day Pedro approved the text (The record)
    last_read = "<commit>"      # optional: the record is read up to here (The record)

    [links]
    live = "https://..."

    [role]
    me = "..."                  # what I owned; at most 25 words; the one [role] field a new-shape page shows
    ai = "..."                  # optional in the new shape (row T2e: the loop's names say what the models did)
    stack = "..."               # optional in the new shape (row T2e), shown on no new-shape page
    state = "..."               # optional in the new shape (status says it)

    [outcome]
    result = "What it does for me now."       # at most 30 words; opens the brief and What I got
    use = "..."                 # Pedro's own line on use, never written by a chat; absent, nothing is shown
    learned = "..."             # required; at most 40 words; about the subject or about building with AI, not about
                                # himself (docs/TONE.md rule 2)
    next = "..."                # optional; a thing not yet done, said once, as a plan (docs/TONE.md rule 5)
    # evidence and not_measured: read when an old folder keeps them, shown on no page

    [[stats]]                   # exactly four; the first shows on the home (row R9)
    value = "16"
    label = "features built and deployed in under two days"
    source = "where the number is recorded"   # required; not shown

    [[decisions]]               # the calls: at most four (above four check.py warns); exactly three with key = true
    title = "I steer, it plays."
    key = true
    text = "Two or three sentences: the call and why."   # at most 45 words
    # verdict, evidence, what, tradeoff, insight and section: read when a folder keeps them, shown on no page

    [[changes]]                 # two or three changes of course, chosen because they changed the product
    title = "Export records live."
    text = "One or two sentences that end in what changed."   # at most 50 words

    [shows]                     # optional in the new shape; the home's method tiles read it
    strategy = "..."

    [method]                    # this project's column of the method page's table (row M1)
    started_as = "..."
    first_working = "..."
    biggest_cut = "..."
    memory = "..."
    review = "..."
    judge = "..."
    my_test = "..."

    [cleared]                   # every person named or quoted other than Pedro
    people = []

`[[timeline]]`, `[[orchestration]]`, `[[checks]]` and `[[evidence]]` are optional in the new shape and shown on no page; what leaves the page stays in the project's repo (`portfolio/notes.md` and its own docs), and the page does not link it as proof.

## case.md (the new shape)

Markdown, no HTML, at most 250 words and at most six shots (each file counted once); above either `tools/check.py` warns, and above 1,500 words it fails. No fixed headings: it is the text of How it was built, and its shots.

- Every image line is a shot. The deep page shows them all, in order, as one strip under What I got; the brief shows the first three (the product's before any mockup). The title is `label | caption`. A mockup only where the before and after is the point (`docs/TONE.md`).
- The rest is the text of How it was built: paragraphs, lists, `> quotes` (a quote's last line may be `-- who, when`). A `## ` heading is set as a sub-heading there.
- A ```` ```diagram ```` block names a file of `diagrams/`; the page draws `loop` after `[role]` whatever the text says, and any other diagram the text names folds under it.

    ![Play tab, Simple](shots/play.jpg "Play | Each instrument shows the bar it is playing.")

## The words

`tools/check.py` warns (`tone.words`) on any word of `docs/TONE.md`'s list in a field a page shows or in `case.md`: held, verdict, verified, unverified, not verified, not measured, needs work, the record, row, bundle, evidence trail, failure. It is a pointer ("held the phone" is fine); the folder decides.

## diagrams/<name>.json

Every diagram has `kind`, `caption` and `source` (what it was read from, and when). The new shape requires one `loop` named `loop` (How it was built, and an old brief's chain); every other diagram is optional (row T2e, Pedro's pick of 10 Dec 2026, P-diagrams: the loop only), and `ia`, if there is one, is a `sitemap`. On a new-shape page the loop is drawn with its roles' `who` only, as a chain; each `job` stays in the file. Write each `who` so it reads alone.

    sitemap    {"root": {"label", "note"?, "state"?: live|planned|cut, "children"?: [...]}}
    decision   {"tree": {"ask", "yes": node, "no": node}}   a node is another question or {"end", "note"?}
    loop       {"roles": [{"who", "job"}]}
    flow       {"steps": [{"label", "note"?, "branches"?: [{"label", "when"?, "note"?}]}]}   a branch leaves its step to the side
    system     {"lanes": [{"name", "nodes": [{"id", "label"}]}], "edges": [{"from", "to", "label"?}]}
    states     {"states": [{"id", "label"}], "moves": [{"from", "to", "on"}]}
    timeline   {"events": [{"at", "text"}]}
    compare    {"rows": [{"label", "value", "note"?}]}   all values numbers: bars to scale; any text value: a ruled table

## shots/

PNG or JPG, at most 1440 px wide and 300 KB. Phone screens at 720 px wide. A mockup is named `m-*` and captioned as a mockup. A screen of a version no longer live is named with it (`v1-*`).

## notes.md

Dated lines a build chat adds when a session produced a decision worth telling. Not published. The design chat turns them into `case.md`, the calls and the changes of course.

## The old shape (until the folder's T3 row lands)

What an old folder holds and how the pages read it since row T2b. `tools/check.py` keeps the old rules for it: every key below required, 6 to 12 `[[decisions]]` with at least two `verdict = "needs work"` and exactly three `key = true`, each with `title`, `key`, `verdict` (held, needs work), `section` (a `## ` heading of `case.md`), `what`, `tradeoff`, `evidence` and `insight`; a key decision's `what` at most 25 words and `tradeoff` 20; `summary` at most 25 words (above 40 fails); `[role]` me, ai, stack, state; `[outcome]` result, evidence, `not_measured` (required, and "nothing" is not an answer; at most 30 words) and next; at least one `[[timeline]]` entry, two `[[orchestration]]` (role, model, why), one `[[checks]]` (name, what), the `[[evidence]]` trail (label, url) and `[shows]` (strategy, product, design, ai, planning, delivery). `case.md` has the fixed headings Problem, Strategy, Product, Leadership, Orchestration, Where it went wrong, in that order, up to two extra `##` sections after Strategy; a decision diagram in Strategy, the sitemap `ia` in Product, the `loop` in Orchestration; at most 1,500 words.

The pages show an old folder in the same five parts (row T2b): the head keeps `summary` under `why`; What I got is What it is, `result` and its Product section; The calls that shaped it are four of its decisions (the three key ones and the first other), each its title and `what`; How it was built is `[role]`, the dates and the record, then its Problem, Strategy, Leadership, Orchestration (with the `[[orchestration]]` table and the `[[checks]]`) and extra sections, each under its own title; its "Where it went wrong" is shown under What changed along the way; it has no What I took from it (it has no `learned`, and its `next` alone is a plan, shown on no page). The brief keeps the stamp (the first key call's title round the ring, Key in the middle), `summary`, Who did what (`[role].me` and the loop's chain under FIG. 01) and ends on What I got (`result`); each key call shows its title and `what`. Shown on no page: every `verdict`, `tradeoff`, `evidence`, `insight` and `section`, the decisions past the four, `[outcome]` evidence, `not_measured` and `next`, `[[timeline]]`, `[[evidence]]`, and `[shows]` (the home's tiles only).
