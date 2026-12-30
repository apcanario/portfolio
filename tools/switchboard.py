"""/systems/ as the switchboard (rows PF5 and PF10): the live parts in the groups of the library (row PF-28), and one switch per look that dresses them.

On with [switchboard] on = true in site.toml; off, tools/systems.py writes the pages it always wrote.

What comes from where. The parts, the looks, the board and the foundations are the toolkit's, pinned in
tools/vendor/ui/PIN.toml (tools/fetch.py --ui); this file calls the functions of its board_build.py. The app behind a look
(name, line, links, screens) comes from the app's own folder, content/<id>/, which the nightly fetch refreshes. A look of
ui/concepts/ has no app, so it has no link and no band of its own. The frame is this site's.

    /systems/                the switchboard, the first look in the page
    /systems/<look>/         the same parts in that look, still; complete with no script
    /systems/board.css       design/switchboard.css and the dots of the looks, linked by both beside theme.css
    /systems/grid.css        the library's rules and the tracks of the tiles, inside the shadow root
    /systems/board.js        templates/switchboard.js, then the toolkit's board; parts.js: the library alone
    /systems/played.js       the parts that the board's script puts in (`instruments` in board.json of the pin) and the view of one part in all
                             looks: more than the rest of the board together, so it comes when a person does something, or when they are near (halves())
    /systems/<look>/look.css, look.json, page.css, instruments.js, front.js, fonts/   what one switch loads (front.js: a look with a script)

The groups, their names and their order are the library's: groups() of the pin. In a group come the tiles, complete with no script, and then the parts that the board's
script puts in. With no script, and on the page of one look, those are not there, nor is a group that has nothing else.

The hard rule "theme.css is the only stylesheet" has one named exception, these pages: held() is its whole extent.
"""
import functools
import html
import importlib.util
import json
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
VENDOR = HERE / "vendor" / "ui"
LOOK = "{}, one of the looks of armory: one list of components, live."   # the description of the page of a look, in its head alone (row WP-2); Pedro approved it on 30 December 2026
KEYS = {"on": False, "line": "", "library": []}
esc = functools.partial(html.escape, quote=True)


def conf(site):
    table = site.get("switchboard", {})
    if set(table) - set(KEYS):
        raise SystemExit(f"site.toml [switchboard]: unknown key {', '.join(sorted(set(table) - set(KEYS)))}")
    return {**KEYS, **table}


# ---------------------------------------------------------------- the toolkit's board

def check_copy(vendor=VENDOR):
    """Every file of the copy is the pinned one, and no other file is there."""
    import fetch
    for name in fetch.ui_differs(vendor):
        raise RuntimeError(f"tools/vendor/ui/{name} is not the pinned file (PIN.toml): run python3 tools/fetch.py")


def kit(vendor=VENDOR):
    """The toolkit's board_build.py, from the copy. It leaves no name behind: another copy can be loaded after it."""
    check_copy(vendor)
    folder, path, keep = str(vendor / "gallery"), list(sys.path), sys.dont_write_bytecode
    names = ("board_build", *sorted(p.stem for p in (pathlib.Path(vendor) / "gallery").glob("board_*.py") if p.stem != "board_build"))   # it, and what it imports by name
    for n in names:   # a script of the pin can leave one of its own copy behind
        sys.modules.pop(n, None)
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(names[0], vendor / "gallery" / "board_build.py")
        module = sys.modules[names[0]] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode, sys.path[:] = keep, [p for p in path if p != folder]
        for n in names:
            sys.modules.pop(n, None)
    drawn_by_all(module.board_each)
    return module


def drawn_by_all(lists):
    """The list of the board's parts (order() of board_each.py: board.json, and the parts with a file of their own in each/) gives only those that every look draws (row AM-5).
    The pin gives a part that waits for its drawing (undrawn()) an empty tile in the other looks, and its script to each page. It comes by itself with the pin in which the last look draws it."""
    whole = lists.order

    def order(ui):
        said = whole(ui)
        waits = {n for names in lists.undrawn(ui).values() for n in names}
        return {**said, "desk": {n: word for n, word in said.get("desk", {}).items() if n not in waits}}
    lists.order = order


def looks_of(board, root, projects):
    """{look: the project behind it, or None}. A look of an app names its case in app.toml; the site's own look has none.
    A folder with no sources.toml (a test's site) has the projects it has: there a look can be without its app."""
    path = pathlib.Path(root) / "sources.toml"
    sources = {s["id"] for s in tomllib.loads(path.read_text(encoding="utf-8"))["source"]} if path.exists() else None
    by_id, out = {p["id"]: p for p in projects}, {}
    for name, k in board.looks.items():
        pid = k.app.get("case")
        if pid and sources is not None and (pid not in sources or pid not in by_id):
            raise SystemExit(f"the look {name}: its case id is {pid}, which is not in sources.toml. `case` in its app.toml names the id")
        out[name] = by_id.get(pid)
    return out


def strips(vendor=VENDOR, most=6):
    """[(the word of an app's look, its first colours)] for the home's Systems band; the playground systems have no app."""
    build = kit(vendor)
    out = []
    for k in build.read(vendor, check=False).looks.values():
        if not k.invented:
            found = [c.get(k.mode) or c.get("light") or c.get("dark") for c in build.foundations(k)["colour"]]
            out.append((k.word, list(dict.fromkeys(c for c in found if re.fullmatch(r"#[0-9a-fA-F]{6}", c or "")))[:most]))
    return out


# ---------------------------------------------------------------- what is under the grid

def unstyled(text, name):
    """(html, css): each style="" of the toolkit's foundations as a class of the look's page.css. A page has no CSS of its own."""
    css = {}

    def one(m):
        attrs, said = m[1], re.sub(r"^font-size:(.*)$", r"font-size:max(11px, \1)", html.unescape(m[2]))   # a sample that is read; its value is beside it
        cls = css.setdefault(said, f"x{len(css)}")
        found = re.search(r'class="([^"]*)"', attrs)
        return f'<{attrs.replace(found[0], f"""class="{found[1]} {cls}\"""") if found else f"""{attrs} class="{cls}\""""}'
    text = re.sub(r'<([^<>]*?) style="([^"]*)"', one, text)
    return text, "".join(f".f-{name} .{c}{{{said}}}\n" for said, c in css.items())


def foundations(kit_, look):
    inner, css = unstyled(kit_.board_foundations.drawn(kit_.foundations(look)), look.name)
    return (f'<section class="band foundations f-{look.name}" id="foundations"><h2>Foundations <span class="r">{esc(look.word)}</span></h2>'
            f'<div class="founds">{inner}</div></section>'), css


def screens(p, root, build, wait):
    """The app's own screens: the shots of case.md that are not mockups. With `wait` the script puts them in when the strip
    comes into view, so the first view does not carry them; the height is held by design/switchboard.css."""
    figures = ""
    for line in p["md"].split("\n"):
        m = build.IMAGE.match(line.strip())
        if not m or not m.group(2).startswith("shots/") or build.is_mockup(m.group(2)):
            continue
        size = build.image_size(p["dir"] / m.group(2))
        if not size:
            continue
        label = (m.group(3) or m.group(1)).partition("|")[0].strip()
        figures += (f'<figure><img src="{root}work/{esc(p["id"])}/{esc(m.group(2))}" alt="{esc(m.group(1))}" width="{size[0]}" '
                    f'height="{size[1]}" loading="lazy"><figcaption class="label">{build.inline(label)}</figcaption></figure>')
    if not figures:
        return ""
    inner = f"<noscript>{figures}</noscript>" if wait else figures
    return f'<div class="screens" tabindex="0" role="group" aria-label="Screens of {esc(build.name_of(p))}">{inner}</div>'


def ways(p, root):
    live = p["case"].get("links", {}).get("live", "")
    return (f'<li class="live"><a href="{esc(live)}">Live</a></li>' if live.startswith("https://") else "") + (
        f'<li><a href="{root}work/{esc(p["id"])}/">Case</a></li>' if p["page"] else "")


def app_band(p, root, build, wait):
    if not p:
        return ""
    return (f'<section class="band app" id="app"><h2>App</h2><div class="app-row"><div class="app-text">'
            f'<p class="kind">{build.esc(p["case"].get("kind", ""))}</p><h3>{build.inline(build.name_of(p))}</h3>'
            f'<p class="line">{build.inline(p["case"].get("line", ""))}</p><ul class="links">{ways(p, root)}</ul></div>'
            f'{screens(p, root, build, wait)}</div></section>')


# ---------------------------------------------------------------- the pages

def uncommented(js):
    """The script without the comments that have lines of their own: a quarter of what board.js weighs on its way (row DOCS-HOST).
    The text of a template literal over more than one line stays as it is."""
    out, at = [], 0
    for m in re.finditer(r"`(?:\\.|[^`\\])*`|^[ \t]*//[^\n]*\n|^[ \t]*/\*.*?\*/[ \t]*\n", js, flags=re.M | re.S):
        if not m[0].startswith("`"):
            out.append(js[at:m.start()])
            at = m.end()
    return "".join(out) + js[at:]


FIRST_HALF = ("board.js", "board_form.js")   # what the first view needs of the board; the library's parts come with it


def modules(js):
    """{name: text} of a script of the kit: each file is one `const $name = (() => {`."""
    found = re.split(r"(?m)^(?=const \$\w+ = \(\(\) => \{$)", js.rstrip().removesuffix("}"))[1:]
    return {re.match(r"const (\$\w+)", m)[1]: m for m in found}


def halves(kit_, board):
    """(board.js, played.js): the script of the kit in two files, module by module. The second one finds the first one's at
    globalThis.switchboardKit, and says when it comes and when it is there (templates/switchboard.js)."""
    every, first = modules(kit_.script(board)), modules(kit_.script(board, FIRST_HALF))
    if any(every.get(n) != m for n, m in first.items()):
        raise RuntimeError("the first half of the board is not a part of the whole: look at script() of board_build.py")
    names, late = ", ".join(first), "".join(m for n, m in every.items() if n not in first)
    return (f"'use strict';\n{{\n{''.join(first.values())}globalThis.switchboardKit = {{ {names} }};\n}}\n",
            f"'use strict';\nglobalThis.switchboard.comes();\n{{\nconst {{ {names} }} = globalThis.switchboardKit;\n{late}}}\nglobalThis.switchboard.came();\n")


THREE, LOW = {"dial", "fader", "number-drag"}, {"strip": 130}   # as board_instruments.js of the pin puts them: these three share one place, and this one is low and as wide as the page


def places(kit_, board):
    """The rows of the parts that the board's script puts in, for one, two and three tiles in a row (--in-1 to --in-3, design/switchboard.css): their place is
    held until they are there. A tile from under a low one fills the row over it (dense)."""
    out = ""
    for group, _, _, played in kit_.standing(board):
        if not played:
            continue
        shared = THREE <= set(played)
        order = list(dict.fromkeys("three" if shared and n in THREE else n for n in played))
        low = next((i for i, n in enumerate(order) if n in LOW), len(order))
        large, css = len(order) - (low < len(order)), ""
        for across in (1, 2, 3):
            over = -(-low // across)
            rows = ["var(--place)"] * over + [f"{LOW[n]}px" for n in order if n in LOW] + ["var(--place)"] * -(-max(0, large - over * across) // across)
            if across == 1 and "three" in order:   # on a phone the shared place is higher than a tile
                rows[order.index("three")] = "470px"
            css += f"--in-{across}:{' '.join(rows)};"
        out += f'.played[slot="played-{group}"]{{{css}}}\n'
    return out


# The name of a group stays under the switches while its parts go by, and with it the switch of the sound. A look's own values are on the host, so the height is the page's (--names).
# It is in grid.css and in the data of the board, which takes the linked sheet away at the first change of look
STAYS = "[data-board-name]{position:sticky;z-index:8;top:calc(var(--names) - 32px)}[data-board-group]:first-child>[data-board-name]{top:var(--names)}"
SHOWN = "addEventListener('load', () => requestAnimationFrame(() => requestAnimationFrame(() => { for (const group of document.querySelectorAll('[data-first]')) { const tiles = group.shadowRoot.querySelectorAll('[data-item]'); for (const tile of tiles) tile.style.contentVisibility = 'visible'; group.getBoundingClientRect(); group.removeAttribute('data-first'); for (const tile of tiles) tile.style.contentVisibility = ''; } })), { once: true });\n"   # the browser leaves out what is in a tile far down: its styles are worked out one time before, or it would fade in when it comes near
SIGN = re.compile(r"<i (?![^>]*\bdata-el=)")   # a sign in the markup of an instrument: the lamp of a switch, the lens of a search, the thumb of a fader
SCROLLS = ("radar", "bloom")   # they only need a tap, and this page scrolls: a finger that moves on one scrolls it (data-swipe in their contracts; ui/docs/live.js does the same)


def mended(played):
    """What the board of armory 0.7.0 loses in a look that the library draws (esc, grv, portfolio, rcl), in the instruments of its look.json: dress() takes a sign that stands in the bare
    markup for the drawing of the look before, and removes it; and `facets` comes without the drawing of its rows, which are task cards. So the signs are the page's (data-own, which the
    kit leaves alone: SIGN), a look drawn by hand has signs of its own and hides them, and the rows get their drawing. The hand of the dial is a square that turns: its corners took the finger
    beside the dial, and the page did not scroll there. The faults are the toolkit's: take this out with the pin that has the repair."""
    for name, one in played.items():
        if 'data-place="' not in one["html"]:
            one["css"] += '\n[data-own="sign"]{display:none!important}'
        elif name == "facets":
            one["css"] += "\n" + played["task-cards"]["css"]
        elif name == "dial":
            one["css"] += '\n[data-part="dial"]>[data-el="surface"]::after{pointer-events:none}'


def used(css, parts):
    """The style sheet of a look without the drawings of parts that this site does not show: board_build.py marks each piece with the parts and the tiles that it is for."""
    pieces = re.split(r"(?=/\*part:[\w -]*\*/)", css)
    names = [re.match(r"/\*part:([\w -]+)\*/", p) for p in pieces]
    return "".join(p for p, m in zip(pieces, names) if not m or "/*form*/" in p or parts & {*m[1].split()})


def later(soon, late, css):
    """(board.js, played.js) with the library's CSS of the instruments in played.js, which alone needs it, and not in the page: half of what the page weighed. The board's sheet for it is empty till then."""
    says = "return { asked, needed,"
    if soon.count(says) != 1:
        raise RuntimeError("what board.js of the pin gives away has changed: look at later() of tools/switchboard.py")
    fill = ("{ const css = %s, { PLAYED, pieces, piecedSheet } = $board; PLAYED.replaceSync(css); pieces.set(PLAYED, pieces.get(piecedSheet(css))); }\n" % json.dumps(css, ensure_ascii=False))
    head, line, rest = late.partition("} = globalThis.switchboardKit;\n")
    return soon.replace(says, "return { PLAYED, pieces, piecedSheet, asked, needed,"), head + line + fill + rest


def held(text, path, sheets, scripts, inline=0):
    """The one exception of hard rule 3, in full: these stylesheets, these scripts, and no CSS written into the page."""
    links = re.findall(r'<link\b[^>]*rel="stylesheet"[^>]*href="([^"]*)"', text)
    files = [s for s in re.findall(r"<script\b([^>]*)>", text) if "application/json" not in s and s.strip()]
    # a look places parts of its drawings with style="left:42%": inside the shadow root that is the pinned file, as it is
    frame = re.sub(r'<template shadowrootmode="open">.*?</template>', lambda m: "<style" if "<style" in m[0] else "", text, flags=re.S)
    if text.count("<script>") != inline or links != sheets or files != [f' src="{s}" defer' for s in scripts] or re.search(r"<style\b|\sstyle=", frame, re.I):
        raise ValueError(f"{path}: a page of the switchboard links {sheets} and runs {scripts}, and carries no CSS of its own")
    return text


def framed(page_html, path, root, sheets, inside, scripts, mode, head=""):
    """This site's frame with its menu, without the two inline scripts of the theme and its button: the board has the one switch of the mode.
    `mode`: that of the tiles, so that the frame agrees with them. On the page of one look the tiles are still, so it always has one; on /systems/ with none the device decides."""
    text = re.sub(r"<script\b.*?</script>\n?", "", page_html, count=1, flags=re.S)
    cut = text.rindex("<script>")
    text = text[:cut] + re.sub(r"<script>.*?</script>\n?", "", text[cut:], flags=re.S)
    text = re.sub(r'<button class="theme-switch".*?</button>', "", text)
    if mode:
        text = text.replace('<html lang="en">', f'<html lang="en" data-theme="{mode}">', 1)
    more = "".join(f'<link rel="stylesheet" href="{s}">\n' for s in sheets)
    text = text.replace(f'href="{root}theme.css">\n', f'href="{root}theme.css">\n{more}<meta name="theme-color" content="">\n{head}', 1)
    text = text.replace("</body>", "".join(f'<script src="{s}" defer></script>\n' for s in scripts) + "</body>", 1)
    return held(text, path, [f"{root}theme.css", *sheets, *inside], scripts, 2 if head else 1)   # the menu (row PF-36), and what the head of the board reads


HEAD = ("<script>(function(d,m){var q=new URLSearchParams(location.search),n=q.get('theme'),k=q.get('mode');if(!(n in m))n=Object.keys(m)[0];"
        "else if(n!==Object.keys(m)[0])d.setAttribute('data-wait',n);"
        "if(k!=='light'&&k!=='dark')k=m[n]||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');"
        "d.setAttribute('data-theme',k)})(document.documentElement,%s)</script>\n")
COMPARE = lambda sound: ('<section id="compare" aria-labelledby="compare-name" hidden><header><h2 id="compare-name" tabindex="-1"></h2>'
           '<button id="compare-close" type="button">All parts</button>' + sound + '</header><ul id="compare-list"></ul></section>')


def write(out, root, site, projects, entries, build, systems, vendor=VENDOR):
    """Write the switchboard, a page for each look, and the token page of each app whose address is not that of a look."""
    kit_ = kit(vendor)
    board = kit_.read(vendor, check=False)
    apps, looks = looks_of(board, root, projects), board.looks
    first, c, root = next(iter(looks.values())), conf(site), pathlib.Path(root)
    top = pathlib.Path(out) / "systems"
    share = build.site_share(site, projects)
    title = lambda *names: " · ".join(x for x in (*names, "Design systems", site.get("title", "")) if x)

    def links(name, up):
        """The site's own look has no case: its app is the home of the site."""
        return ways(apps[name], up) if apps[name] else "" if looks[name].invented else f'<li class="live"><a href="{up}">Live</a></li>'

    data = json.loads(kit_.data(board))
    parts = {*re.findall(r'data-(?:part|cell|place)="([\w-]+)"', "".join([*data["played"]["bare"].values(), *(kit_.groups(board, k, "", "div", True) for k in looks.values())]))}
    # the files that every page shares, and those of one look
    found = {n: foundations(kit_, k) for n, k in looks.items()}
    under = lambda n, up, wait: app_band(apps[n], up, build, wait) + found[n][0]
    kit_.write_files(board, top, {n: under(n, "../", True) for n in looks})
    for n in looks:
        with (top / n / "page.css").open("a", encoding="utf-8") as f:
            f.write(found[n][1])
        (top / n / "foundations.json").unlink()   # nothing here reads it
        said = json.loads((top / n / "look.json").read_text(encoding="utf-8"))
        mended(said["instruments"])
        (top / n / "look.json").write_text(json.dumps(said, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        sheet = top / n / "look.css"
        sheet.write_text(used(sheet.read_text(encoding="utf-8"), parts), encoding="utf-8")
    with (top / "grid.css").open("a", encoding="utf-8") as f:   # Chromium draws a corner of esc's text field again, 2 of 255 off, after the first frame: on a layer of its own it is still
        f.write('[data-el="input"][type="text"]{will-change:transform}\n')
        # a look fades a panel in when it comes (@starting-style), and the browser runs that at the first style of the page too: until the load nothing fades. templates/switchboard.js takes data-first away, and on the page of one look parts.js does (SHOWN)
        f.write('@media (scripting:enabled){:host([data-first]) *,:host([data-first]) ::before,:host([data-first]) ::after{transition:none!important}}\n')
        f.write(STAYS + '\n')
    ours = (root / "templates" / "switchboard.js").read_text(encoding="utf-8")
    soon, late = later(*halves(kit_, board), data["played"]["css"])
    data["played"]["css"] = ""
    (top / "board.js").write_text(uncommented("".join(x.rstrip() + "\n" for x in ((top / "files.js").read_text(encoding="utf-8"), ours, soon))), encoding="utf-8")
    (top / "played.js").write_text(uncommented(late), encoding="utf-8")
    for path in (top / "parts.js", *top.glob("*/front.js"), *top.glob("*/instruments.js")):
        path.write_text(uncommented(path.read_text(encoding="utf-8")), encoding="utf-8")
    with (top / "parts.js").open("a", encoding="utf-8") as f:
        f.write(SHOWN)
    (top / "files.js").unlink()   # it is in board.js: one request
    (top / "board.css").write_text(f"{kit_.small((root / 'design' / 'switchboard.css').read_text(encoding='utf-8'))}\n"
                                   f"{kit_.dots(board, ':root[data-theme=\"dark\"]')}\n{places(kit_, board)}", encoding="utf-8")

    texts = [c["library"]] if isinstance(c["library"], str) and c["library"] else c["library"] or []
    import library as documentation   # it imports this file
    lib = documentation.conf(site)

    own_page = any(p["id"] == lib["name"] and p["page"] for p in projects)

    def armory(up):
        """The library at the top, before the parts (row PF-ARMORY): its name, which leads to its own page when the site has it, one sentence, and the
        three ways to it; beside the name its version. Nothing while its documentation is not public. No heading: the h1 of the page comes after it."""
        if not lib["public"]:
            return ""
        docs, name = lib["site"], esc(lib["name"])
        to = ((f"{docs}make-your-kit.html", "Make your kit"), (docs, "Documentation"), (lib["repo"], "GitHub"))
        name = f'<a href="{up}work/{name}/">{name}</a>' if own_page else name
        return (f'<section class="band" id="library" aria-label="{esc(lib["name"])}"><p class="lib-name">{name} <a class="version" href="{esc(lib["releases"])}">Version {esc(lib["version"])}</a></p><p class="line">{build.inline(lib["line"])}</p><ul class="links">'
                + "".join(f'<li><a href="{esc(a)}">{esc(w)}</a></li>' for a, w in to) + "</ul></section>")

    def told():
        """The texts of site.toml [switchboard].library, after the parts."""
        return f'<section class="band" id="told"><h2>Library</h2>{"".join(f"<p>{build.inline(t)}</p>" for t in texts)}</section>' if texts else ""

    def first_paint(text):
        """The parts say data-first until the load: nothing of a look fades in with the page (grid.css). And those that are not here yet have no box (data-bare)."""
        return text.replace('<div id="grid"', '<div id="grid" data-first', 1).replace('<div class="played"', '<div class="played" data-bare')

    def body(k, h1, up, still):
        """`up`: the way to /systems/ from the page."""
        name = build.name_of(apps[k.name]) if apps[k.name] else k.word
        own = "" if still else f"{k.name}/"
        styles = f'<link rel="stylesheet" href="{up}grid.css"><link rel="stylesheet" href="{own}look.css" data-look="{k.name}">'
        return (f'{armory(up + "../")}<header class="board-head"><h1>{build.inline(h1)}</h1>{"" if still else f'<p id="of" aria-hidden="true">{esc(k.word)}</p>'}<ul class="links" id="ways" aria-label="{esc(name)}">{links(k.name, up + "../")}</ul>{"" if still else kit_.seed(board)}</header>'
                f'<div id="bar">{kit_.switches(board, k.name, lambda n: f"{up}{n}/")}</div>{kit_.jumps(board, not still)}{first_paint(kit_.groups(board, k, styles, "div", not still))}'
                f'{"" if still else COMPARE(kit_.sound())}{told()}<div id="under">{under(k.name, up + "../", not still)}</div>')

    # /systems/
    data["frame"] += STAYS
    for n in looks:
        data["fronts"][n] |= {"ways": [next(iter(re.findall(rf'<a href="([^"]*)">{word}</a>', links(n, "../"))), "") for word in ("Live", "Case")], "app": build.name_of(apps[n]) if apps[n] else looks[n].word}
    data["played"]["bare"] = {n: SIGN.sub('<i data-own="sign" ', html) for n, html in data["played"]["bare"].items()}   # mended()
    for n in SCROLLS:
        data["played"]["bare"][n] = data["played"]["bare"][n].replace("data-part=", 'data-swipe="page" data-part=', 1)
    index = top / "index.html"
    page = build.page(site, title(), c["line"], "../", body(first, "Systems", "", False) + '<script type="application/json" id="fronts">'
                      + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c") + "</script>", path="systems/", share=share)
    preload = f'<link rel="preload" href="grid.css" as="style">\n<link rel="preload" href="{first.name}/look.css" as="style">\n'
    index.write_text(framed(page, index, "../", ["board.css", f"{first.name}/page.css"], ["grid.css", f"{first.name}/look.css"], ["board.js"], first.own,
                            HEAD % json.dumps({n: k.own for n, k in looks.items()}) + preload), encoding="utf-8")
    written = [index]

    # /systems/<look>/
    for name, k in looks.items():
        path, word = top / name / "index.html", k.word
        page = build.page(site, title(word), LOOK.format(name), "../../", body(k, word, "../", True)
                          + f'<section class="band"><p class="more-link"><a href="../?theme={name}">All looks</a></p></section>', path=f"systems/{name}/", share=share)
        path.write_text(framed(page, path, "../../", ["../board.css", "page.css"], ["../grid.css", "look.css"], ["front.js"] * bool(k.front) + ["../parts.js"], k.mode), encoding="utf-8")
        written.append(path)
    # an address of before the switchboard that is not the name of a look stays: /systems/wado-ryu/
    return written + systems.token_pages(top, site, [e for e in entries if e["p"]["id"] not in looks], build, share)
