# The `portfolio/` folder

What a project repo provides. `tools/check.py` enforces it. `examples/portfolio/` is a worked example.

    portfolio/
      case.toml
      case.md
      notes.md          optional; not published
      diagrams/*.json
      shots/*.png|jpg

## case.toml

    id = "rlx"                  # equals the id in sources.toml
    name = "rlx"
    kind = "Arcade"             # one word, shown as the label
    accent = "pink"             # coral orange teal blue violet yellow pink
    line = "One sentence: what it is."
    why = "One sentence: the problem I had."
    status = "live"             # live, building, closed
    started = 2026-11-25
    updated = 2026-11-27        # the day this file last changed

    [links]
    live = "https://apcanario.github.io/4rk4d3/"
    # repo = "..."              # only when the repo is fit to be linked

    [role]                      # the four rows of the hero table
    me = "..."
    ai = "..."
    stack = "..."
    state = "..."

    [[stats]]                   # exactly four on the case page; the first three show on the home
    value = "13 min"
    label = "from the idea to the first screen"
    source = "design chat, 25 Nov 2026"     # required; not shown, checked for presence

    [[timeline]]
    at = "Wed 18:27"
    text = "The idea."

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
    ## Running the AI
    ## Where it went wrong

One extra `##` section is allowed, anywhere after Strategy. `### ` for a card title. Lists, tables, `> quotes` (a quote's last line may be `-- who, when`).

A screenshot row: consecutive image lines become one sideways gallery.

    ![Hub](shots/hub.png "Hub | Two cards in thumb reach. No text.")

A diagram: a fenced block naming a file in `diagrams/`.

    ```diagram
    ia
    ```

"What this shows", the stats, the role table and the timeline are not written in `case.md`. They come from `case.toml`.

## diagrams/<name>.json

    {
      "kind": "sitemap",
      "caption": "Every screen of rlx.",
      "source": "index.html and games/, 27 Nov 2026",
      ...kind's own fields: see tools/viz.py and examples/portfolio/diagrams/
    }

## shots/

PNG or JPG, at most 1440 px wide and 300 KB. Phone screens at 720 px wide. A mockup is named `m-*.jpg` and is captioned as a mockup.

## notes.md

Dated lines a build chat adds when a session produced a decision worth telling (who said what, what was cut, what went wrong and who caught it). Not published. The design chat turns them into `case.md`.
