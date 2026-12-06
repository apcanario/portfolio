# The `portfolio/` folder

What a project repo provides. `tools/check.py` enforces it. The reasons for the shape are in `docs/RESEARCH.md`. The reference folder is rlx's: `content/rlx/` here, `portfolio/` in `apcanario/4rk4d3`. `docs/CASE-PROMPT.md` is the one prompt that creates or refreshes a folder.

    portfolio/
      case.toml         facts, decisions, outcome
      case.md           the story, fixed headings
      notes.md          dated notes from build chats; not published
      diagrams/*.json
      shots/*.png|jpg

## The pages it makes

Two pages per project (row R3): the brief at `/work/<id>/`, the deep dive at `/work/<id>/deep/`, joined by a tab bar.

**The brief** (readable alone in a minute; row R7: within the budgets of `tests/test_coverage.py`, never past 2600 px at 412 px, 1900 at 1024, 1600 at 1280, and at most 360 words read from the folder, 320 before row N2), its cells in this order: kind, `status`, the live link of `[links]` and name; `why`, the opening passage (row N2), then `summary`; the four `[[stats]]`; the first three shots of `case.md`; Who did what: `[role].me`, then one diagram of `diagrams/` (`loop.json`, as a chain of each role's `who`, its `job` only on the deep page; under FIG. 01 and its `caption` to at most two sentences and 120 characters, so the first sentence is the diagram's title and should read alone); the three `[[decisions]]` with `key = true` (verdict, title, Call: `what`, Cost: `tradeoff`); `[outcome]` (result, not_measured); every decision's verdict as one bar, with the counts; the way into the deep dive. Each cell links its part of the deep page (a key decision its entry, FIG. 01 the figure, the shots' count the Product section, Outcome and the bar their parts). `[role]`'s other fields, `[outcome]`'s evidence and next, the titles of the other decisions, `[shows]` and the `[[evidence]]` links are the deep page's. Every field it shows must read without the deep page: no "see below", no backlog codes (R3, G0) or house words a stranger cannot place; `tools/coverage.py` lists any it finds. Six fields the brief shows have a limit in words (row R5), counted as `tools/check.py` counts them (runs of letters, digits, apostrophes and hyphens, so a number with a comma or point counts as two): `summary` 25 (row N1; 40 before), `[role].me` 25, a key decision's `what` 25 and `tradeoff` 20, `[outcome].result` 30 and `not_measured` 30. `why`, the opening passage, has 60 (row N1). Above any limit `tools/check.py` warns, and a fetched folder over a limit still publishes (the brief's height budget is what stops a page); a `summary` above 40 words still fails; between 26 and 40 it only warns, so a folder whose N3 row has not landed keeps publishing.

**The deep dive**, in ten parts:

1. **Head**: kind, status, name, `why` (row N2; the lead list at the top of Problem keeps What it is and no longer shows it), `summary`, the four `[[stats]]` in one row and the `[links]`, so the page stands without the brief (row R8); then the list of the parts below.
2. **Problem** (`case.md`)
3. **Strategy**: the bet and its trade-offs. Holds at least one `decision` diagram.
4. **Product**: shots and the `sitemap`.
5. **Leadership**: what changed because of my calls.
6. **Orchestration**: who did what. `[role]` (Me, AI, Stack, State) opens it, above the text. The page adds the `[[orchestration]]` table and the `[[checks]]` after the text, and the `loop` diagram sits here.
7. **Where it went wrong**
8. **Decisions in review** (from `[[decisions]]`): the verdict bar, then a ledger, held and needs work. Each decision is a native `<details>`, closed (row R8): its summary is the verdict tag, KEY for the three `key = true`, the title and `what`; opened, the trade-off, the evidence, and a link to its insight where it is shown (a decision whose section the page does not have keeps its insight there). A link to a decision (the brief's key decisions) lands on its `<details>`, whose summary shows.
9. **Outcome** (from `[outcome]`, all four fields) and the timeline, drawn from `[[timeline]]` by `tools/viz.py`.
10. **What this shows** (from `[shows]`) and the evidence trail (`[[evidence]]`).

Inside sections 2 to 7, each decision's `insight` is shown as a note at the end of the section it names, so the insights run through the story; it is shown once on the page (row R8). Each section shows one diagram open: in Orchestration the `loop` (the brief's FIG. 01 links it), elsewhere the first its `case.md` names; the section's other diagrams fold under it, each a native `<details>` whose summary is its figure number and its caption's first sentence. No script. The tab bar is repeated at the foot, above the pager.

## case.toml

    id = "rlx"                  # equals the id in sources.toml
    name = "rlx"
    kind = "Arcade"             # one word
    accent = "pink"             # coral orange teal blue violet yellow pink
    line = "What it is, one sentence."   # on the home's row (row R9; in a square from 768 px cut to two lines, row R10); on the deep page as What it is
    why = "The opening passage, first person."   # at most 60 words and three sentences; written to docs/NARRATIVE.md
                                                  # a new folder with no passage yet starts it "Not written yet": no
                                                  # page shows it, check.py warns why.pending (row A5)
    summary = "The result, in one sentence."   # at most 25 words (warning; above 40 fails)
    status = "building"         # live, building, closed
    started = 2026-11-25
    updated = 2026-11-27        # the day this file last changed

    [links]
    live = "https://..."

    [role]
    me = "..."                  # what I owned; at most 25 words
    ai = "..."                  # what the models did
    stack = "..."
    state = "..."

    [outcome]
    result = "What changed for the user."     # at most 30 words
    evidence = "How that is known, and for how many users."
    not_measured = "What is not known."      # required; "nothing" is not an answer; at most 30 words
    next = "..."

    [[stats]]                   # exactly four; the first shows on the home (row R9), its value as a large number (row R10)
    value = "13 min"
    label = "from the idea to the first screen"
    source = "where the number is recorded"   # required; not shown

    [[timeline]]
    at = "Wed 25 Nov 18:27"
    text = "The idea."

    [[orchestration]]           # at least two
    role = "Design"
    model = "Fable"
    why = "..."

    [[checks]]                  # at least one: how the output is judged without me
    name = "..."
    what = "..."

    [[decisions]]               # 6 to 12; at least two "needs work"; exactly three with key = true
    title = "..."
    key = true
    verdict = "held"            # held, needs work
    section = "Strategy"        # a heading of case.md
    what = "The call that was made."            # at most 25 words when key = true
    tradeoff = "What was given up."             # at most 20 words when key = true
    evidence = "What the record shows, with where it is recorded."
    insight = "What to carry to the next project, one or two sentences."

    [[evidence]]                # the trail: plan, backlog, changelog, archive
    label = "..."
    url = "https://..."

    [shows]                     # one sentence each
    strategy = "..."
    product = "..."
    design = "..."
    ai = "..."
    planning = "..."
    delivery = "..."

    [method]                    # this project's column of the method page's table
    started_as = "..."
    first_working = "..."
    biggest_cut = "..."
    memory = "..."
    review = "..."
    judge = "..."
    my_test = "..."

    [cleared]                   # every person named or quoted other than Pedro
    people = []

## case.md

Markdown. No HTML. Headings, in this order:

    ## Problem
    ## Strategy
    ## Product
    ## Leadership
    ## Orchestration
    ## Where it went wrong

Up to two extra `##` sections are allowed, anywhere after Strategy (rlx: Evidence. Academy: Quality, Planning ahead). `### ` for a card title. Lists, tables, `> quotes` (a quote's last line may be `-- who, when`). At most 1,500 words; the check warns above 1,200.

A screenshot row: consecutive image lines become one sideways gallery. The title is `label | caption`.

    ![Hub](shots/hub.png "Hub | Two cards in thumb reach. No text.")

A diagram: a fenced block naming a file in `diagrams/`.

    ```diagram
    ia
    ```

## diagrams/<name>.json

Every diagram has `kind`, `caption` and `source` (what it was read from, and when). Required in every folder: one `sitemap` named `ia`, one `loop` named `loop`, at least one `decision`.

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

Dated lines a build chat adds when a session produced a decision worth telling. Not published. The design chat turns them into `case.md` and `[[decisions]]`.
