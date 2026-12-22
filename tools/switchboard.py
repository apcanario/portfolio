"""/systems/ as the switchboard (row PF5): one grid of live parts, and one switch per app that dresses it.

On with [switchboard] on = true in site.toml; off, tools/systems.py writes the pages it always wrote.

What comes from where. The parts, the looks and the board are the toolkit's, pinned in tools/vendor/ui/PIN.toml
(tools/fetch.py --ui). This file runs the toolkit's own board build from that copy and splits its one page into files, so
that a look loads when its switch is touched. The app behind a look (name, line, links, screens) and its foundations come
from the app's own folder, content/<id>/, which the nightly fetch refreshes. The frame is this site's.

    /systems/                the switchboard, the first look in the page
    /systems/<look>/         the same grid in that look, still; complete with no script
    /systems/board.css       design/switchboard.css, linked by both beside theme.css
    /systems/grid.css        the library's rules and the tracks of the grid, inside the shadow root
    /systems/board.js        templates/switchboard.js round the toolkit's board; parts.js: the library alone
    /systems/<look>/look.css, look.json, page.css, fonts/   what one switch loads

The hard rule "theme.css is the only stylesheet" has one named exception, these pages: held() is its whole extent.
"""
import base64
import functools
import hashlib
import html
import html.parser
import importlib.util
import json
import pathlib
import re
import shutil
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
VENDOR = HERE / "vendor" / "ui"
KEYS = {"on": False, "library": []}
OPEN = 12          # colours in the open list; the rest is folded
ROWS = 8           # lengths in an open list
SECOND = 1000      # ms: the full width of a time
NEEDS = "needs JavaScript"
VOID = {"input", "br", "img", "hr", "path", "circle", "rect", "line", "polyline", "polygon", "ellipse", "use"}
LENGTHS = re.compile(r"\d+(?:\.\d+)?(?:px|rem|em|%)?(?: \d+(?:\.\d+)?(?:px|rem|em|%)?){0,3}")
PAINT = re.compile(r"(?!.*url)[\w\s.,()#%-]+")
BEZIER = re.compile(r"cubic-bezier\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)")
esc = functools.partial(html.escape, quote=True)


def conf(site):
    table = site.get("switchboard", {})
    if set(table) - set(KEYS):
        raise SystemExit(f"site.toml [switchboard]: unknown key {', '.join(sorted(set(table) - set(KEYS)))}")
    return {**KEYS, **table}


# ---------------------------------------------------------------- the toolkit's board

def check_copy(vendor=VENDOR):
    """Every file of the copy is the pinned one, and no other file is there."""
    sums = tomllib.loads((vendor / "PIN.toml").read_text(encoding="utf-8"))["sha256"]
    there = {p.relative_to(vendor).as_posix(): p for p in vendor.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    there.pop("PIN.toml", None)
    for name in sorted(sums.keys() | there.keys()):
        if name not in there or hashlib.sha256(there[name].read_bytes()).hexdigest() != sums.get(name):
            raise RuntimeError(f"tools/vendor/ui/{name} is not the pinned file (PIN.toml): run python3 tools/fetch.py")


def kit(vendor=VENDOR):
    """The toolkit's board_build.py, from the copy. Its one call of Node was made when the pin changed: built/<look>.css."""
    check_copy(vendor)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec = importlib.util.spec_from_file_location("board_build", vendor / "gallery" / "board_build.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = keep
    module.tokens_css = lambda front: (vendor / "built" / f"{front.name}.css").read_text(encoding="utf-8")
    return module


def piece(text, pattern, what):
    """The one place of the board's page that `pattern` finds. A pin with another page stops the build here."""
    found = re.findall(pattern, text, flags=re.S)
    if len(found) != 1:
        raise RuntimeError(f"the toolkit's board has {len(found)} of: {what}. tools/switchboard.py must follow the pin")
    return found[0]


def pieces(vendor=VENDOR):
    """The toolkit's one page, apart: {bar, cells, captions, script, lib, frame, fronts, folders}."""
    build = kit(vendor)
    page = build.build()
    data = json.loads(piece(page, r'<script type="application/json" id="fronts">(.*?)</script>', "the data of the looks"))
    page = re.sub(r'\sstyle="[^"]*"', "", page.split("</style>", 1)[1])
    return {
        "bar": piece(page, r'<div id="bar">(.*?)\n</div>', "the bar").strip(),
        "cells": dict(re.findall(r'<div data-item="(\w+)"><div data-cell="\w+">(.*?)</div><slot name="\w+"></slot></div>',
                                 piece(page, r'<template shadowrootmode="open"><div data-grid>(.*?)</div></template>', "the grid"), re.S)),
        "captions": re.findall(r'<h2 class="cap" slot="(\w+)">(\w+)<span></span></h2>', page),
        "script": piece(page, r"</script>\n<script>\n(.*?)\n</script>", "the script"),
        "folders": {n: vendor / "fronts" / n for n in data["fronts"]}, "read": build.read_front, **data,
    }


# ---------------------------------------------------------------- the first dress, without a browser

class Tree(html.parser.HTMLParser):
    """A fragment as [tag, {attribute: value}, [children]]; text is a str."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.top = ["", {}, []]
        self.path = [self.top]
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = [tag, dict(attrs), []]
        self.path[-1][2].append(node)
        if tag not in VOID:
            self.path.append(node)

    def handle_startendtag(self, tag, attrs):
        self.path[-1][2].append([tag, dict(attrs), []])

    def handle_endtag(self, tag):
        if tag not in VOID:
            if self.path[-1][0] != tag:
                raise RuntimeError(f"a part closes <{tag}> inside <{self.path[-1][0]}>")
            self.path.pop()

    def handle_data(self, data):
        if data.strip():
            self.path[-1][2].append(data.strip("\n"))


def every(node):
    for child in node[2]:
        if not isinstance(child, str):
            yield child
            yield from every(child)


def text_of(node):
    if isinstance(node, str):
        return html.escape(node, quote=False)
    tag, attrs, children = node
    inner = "".join(map(text_of, children))
    if not tag:
        return inner
    head = tag + "".join(f" {k}" if v is None else f' {k}="{esc(v)}"' for k, v in attrs.items())
    return f"<{head}>" if tag in VOID and not inner and tag in ("input", "br", "img", "hr") else f"<{head}>{inner}</{tag}>"


def dress(bare, markup):
    """What dress() of the toolkit's board.js does, for a page with no script: each live element takes the classes of its
    place in the look's markup and stands there; a dialog, a popover and a toast stay where they are."""
    top, stamp = Tree(bare).top, Tree(markup).top
    live = {}
    for el in every(top):
        if name := el[1].get("data-el"):
            live.setdefault(name, []).append(el)
    parents = lambda root: {id(c): n for n in [root, *every(root)] for c in n[2] if not isinstance(c, str)}
    top[2].extend(stamp[2])
    used = {}
    for place in [n for n in every(stamp) if n[1].get("data-el")]:
        name = place[1]["data-el"]
        el = live[name][used.setdefault(name, 0)]
        used[name] += 1
        el[1].pop("class", None)
        if place[1].get("class"):
            el[1]["class"] = place[1]["class"]
        up = parents(top)
        home = up[id(place)]
        at = next(i for i, c in enumerate(home[2]) if c is place)
        if el[0] == "dialog" or "popover" in el[1] or el[1].get("data-part") == "toast":
            del home[2][at]
        else:
            old = up[id(el)]
            old[2][:] = [c for c in old[2] if c is not el]
            at = next(i for i, c in enumerate(home[2]) if c is place)
            home[2][at] = el
        el[2].extend(place[2])
    return text_of(top)


# ---------------------------------------------------------------- the foundations, from the app's own token file

def fold(summary, inner):
    return f"<details><summary>{esc(summary)}</summary>{inner}</details>"


def listed(items, cls, word):
    """The first ROWS of a list open, the rest folded."""
    of = lambda part: f'<ul class="{cls}">{"".join(part)}</ul>'
    return of(items) if len(items) <= ROWS + 2 else of(items[:ROWS]) + fold(f"{len(items) - ROWS} more {word}", of(items[ROWS:]))


def group(title, inner, none=""):
    inner = inner or f'<p class="none">{none}</p>'
    return f'<div class="group {title.lower()}"><h3>{title}</h3>{inner}</div>'


def foundations(tokens, doc, look, name, source, paint):
    """(html, css) of an app's token file in this site's frame. `paint`: the ground and text site.toml names for it."""
    themes = tokens.themes(doc, paint.get("ground"), paint.get("text"))
    base = next(t for t in themes if t.set == tokens.base_of(doc))
    own, css = [t for t in base.named.items() if not tokens.alias_target(t[1])], []
    rule = lambda cls, body: css.append(f".f-{look} .{cls}{{{body}}}")

    # colour; two names of one value are one chip
    names = [n for n, t in own if t["$type"] == "color"]
    real = lambda n: real(tokens._leaf(to)) if n in base.named and (to := tokens.alias_target(base.named[n])) else n
    ground, text = real(base.ground_name), real(base.text_name)
    head = [n for n in (ground, text) if n in names]
    order = list(dict.fromkeys(head + tokens.main_colours(doc, base, [n for n in names if n not in tokens.SURFACE and n not in head]) + names))
    same = {}
    for n in order:
        if any(t.colour(n) for t in themes):
            same.setdefault(str([t.colour(n) for t in themes]), []).append(n)

    def colour(key):
        n = same[key][0]
        halves, values = "", []
        shown = [t for t in themes if t.colour(n)]
        for i, t in enumerate(shown):
            rgb, alpha = t.colour(n)
            box = f'x="{i - .1 if not i else 1}" y="-.1" width="{1.1 if len(shown) > 1 else 2.2}" height="1.2"'
            if alpha < 1 and t.ground:
                halves += f'<rect {box} fill="{tokens._hex(t.ground)}"/>'
            halves += f'<rect {box} fill="{tokens._hex(rgb)}"' + (f' fill-opacity="{alpha:.3f}"' if alpha < 1 else "") + "/>"
            values.append(tokens._spelled(t.named[n]))
        words = n == text or n.startswith("accent") or tokens._WORDS.search(n)   # a contrast says something of what is read
        ratio = f'<span class="ratio">{int(r * 100) / 100:.2f}:1 on {esc(ground)}</span>' if words and n != ground and (r := base.on_ground(n)) else ""
        said = "".join(f"<code>{esc(v)}</code>" for v in dict.fromkeys(values))
        return (f'<li><svg viewBox="0 0 2 1" preserveAspectRatio="none" aria-hidden="true">{halves}</svg>'
                f'<span class="name">{esc(", ".join(same[key]))}</span>{said}{ratio}</li>')
    chips = [colour(key) for key in same]
    colours = f'<ul class="chips">{"".join(chips[:OPEN])}</ul>' if chips else ""
    if len(chips) > OPEN:
        colours += fold(tokens.plural(len(chips) - OPEN, "more colour"), f'<ul class="chips">{"".join(chips[OPEN:])}</ul>')

    # type
    fonts, sizes = tokens.fonts_of(base), tokens.type_sizes(base)
    kind = ""
    families = {}
    for n, stack in fonts:
        families.setdefault(stack[0], (n, stack))
    body = next((i for i, (n, _) in enumerate(families.values()) if n in ("body", "sans", "font", "text")), 0)
    for i, (n, stack) in enumerate(families.values()):
        rule(f"t{i}", f'font-family:"{look}/{stack[0]}",{tokens._stack(stack)}')
        kind += (f'<li><p class="glyphs t{i}" aria-hidden="true">Aa</p><p class="name">{esc(stack[0])} <code>{esc(n)}</code></p>'
                 f'<p class="alphabet t{i}">ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789</p></li>')
    kind = f'<ul class="faces">{kind}</ul>' if kind else ""
    if sizes:
        steps = ""
        for i, (n, _, px) in enumerate(sizes):
            rule(f"s{i}", f"font-size:{max(11, min(px, 96)):g}px")
            steps += f'<li><span class="t{body} s{i}" aria-hidden="true">Aa</span><span class="name">{esc(n)}</span><code>{px:g}px</code></li>'
        kind += f'<ul class="steps">{steps}</ul>'

    # space, shape, motion
    scale = {n for n, _, _ in sizes}
    lengths = [(n, px, tokens._spelled(t)) for n, t in own if n not in scale and (px := tokens._px(t, base.all)) is not None]
    round_ = [(n, said) for n, _, said in lengths if tokens._RADIUS.search(n)]
    round_ += [(n, str(t["$value"])) for n, t in own if t["$type"] == "string" and tokens._RADIUS.search(n) and LENGTHS.fullmatch(str(t["$value"]))]
    space = [row for row in lengths if row[0] not in dict(round_)]
    named = [row for row in space if tokens._SPACE.search(row[0])] or space
    bars = [f'<li><svg width="{max(1, min(px, 160)):g}" height="12" aria-hidden="true"><rect width="100%" height="12"/></svg>'
            f'<span class="name">{esc(n)}</span><code>{esc(said)}</code></li>' for n, px, said in sorted(named, key=lambda r: -r[1])]
    tiles = ""
    for i, (n, said) in enumerate(round_[:ROWS]):
        rule(f"r{i}", f"border-radius:{said}")
        tiles += f'<li><i class="tile r{i}" aria-hidden="true"></i><span class="name">{esc(n)}</span><code>{esc(said)}</code></li>'
    under = f"background:{tokens._hex(base.ground)}" if base.ground else ""
    surface = str(base.named.get("surface", {}).get("$value", ""))
    surface = f"background:{surface};" if surface and PAINT.fullmatch(surface) else ""
    shadows = [(n, str(t["$value"])) for n, t in own if t["$type"] in ("string", "shadow") and n.startswith("shadow") and PAINT.fullmatch(str(t["$value"]))]
    for i, (n, said) in enumerate(shadows[:3]):
        rule(f"d{i}", under)
        rule(f"d{i} i", f"{surface}box-shadow:{said};" + (f"border-radius:{round_[0][1]}" if round_ else ""))
        tiles += f'<li><span class="pit d{i}" aria-hidden="true"><i></i></span><span class="name">{esc(n)}</span></li>'
    times = [(n, t["$value"]["value"] * (1 if t["$value"]["unit"] == "ms" else 1000)) for n, t in own if t["$type"] == "duration"]
    # one scale for every look: the full width is SECOND; a longer time is drawn to the end, with a cut in it
    bar = lambda ms: (f'<rect width="{max(.6, 100 * ms / SECOND):.1f}" height="1"/>' if ms <= SECOND
                      else '<rect width="84" height="1"/><rect x="88" width="12" height="1"/>')
    motion = "".join(f'<li><svg viewBox="0 0 100 1" preserveAspectRatio="none" aria-hidden="true">{bar(ms)}</svg>'
                     f'<span class="name">{esc(n)}</span><code>{ms:g} ms</code></li>' for n, ms in sorted(times, key=lambda r: r[1]))
    motion = f'<ul class="times">{motion}</ul>' if motion else ""
    curves = {m.groups(): n for n, t in own if (m := BEZIER.search(str(tokens._spelled(t))))}
    if curves:
        motion += '<ul class="curves">' + "".join(
            f'<li><svg viewBox="-4 -34 108 138" aria-hidden="true"><path class="box" d="M0 0H100V100H0z"/>'
            f'<path d="M0 100C{float(a) * 100:g} {100 - float(b) * 100:g} {float(c) * 100:g} {100 - float(d) * 100:g} 100 0"/></svg>'
            f'<span class="name">{esc(n)}</span><code>{esc(", ".join((a, b, c, d)))}</code></li>' for (a, b, c, d), n in curves.items()) + "</ul>"
    link = f'<p class="more-link"><a href="{esc(source)}">Token file</a></p>' if source else ""
    band = (f'<section class="band foundations f-{look}" id="foundations"><h2>Foundations <span class="r">{esc(name)}</span></h2><div class="groups">'
            + group("Colour", colours, "The file names no colour.") + group("Type", kind, "The file names no font and no size.")
            + group("Space", listed(bars, "lengths", "sizes") if bars else "", "The file names no spacing value.")
            + group("Shape", f'<ul class="tiles-list">{tiles}</ul>' if tiles else "", "The file names no radius.")
            + group("Motion", motion, "The file names no time.") + f"</div>{link}</section>")
    return band, "".join(css)


# ---------------------------------------------------------------- the pages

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


def app_band(look, n, total, root, build, wait):
    p = look["p"]
    links = ways(p, root)
    return (f'<section class="band app" id="app"><h2>App <span class="r">{n:02d} / {total:02d}</span></h2><div class="app-row"><div class="app-text">'
            f'<p class="kind">{build.esc(p["case"].get("kind", ""))}</p><h3>{build.inline(build.name_of(p))}</h3>'
            f'<p class="line">{build.inline(p["case"].get("line", ""))}</p><ul class="links">{links}</ul></div>'
            f'{screens(p, root, build, wait)}</div></section>')


def grid(parts, look, still):
    """The grid in one look, as a declarative shadow root. `still`: the page of that look, which has no swap."""
    front, mode, up = look["front"], look["mode"], "../" if still else ""
    cells = "".join(f'<div data-item="{part}"><div data-cell="{part}">{dress(bare, front["markup"][part])}</div>'
                    f'<slot name="{part}"></slot></div>' for part, bare in parts["cells"].items())
    captions = ""
    for part, word in parts["captions"]:
        mark = "new for the gallery" if part in front["new"]["parts"] else f"{mode} is new" if mode in front["new"]["modes"] else ""
        note = f"<noscript><b>{NEEDS}</b></noscript>" if part in ("sheet", "toast") else ""
        captions += f'<h2 class="cap" slot="{part}">{word} <span>{mark}</span>{note}</h2>'
    return (f'<div id="grid" data-mode="{mode}"{" data-still" if still else ""}><template shadowrootmode="open">'
            f'<link rel="stylesheet" href="{up}grid.css"><link rel="stylesheet" href="{"" if still else look["name"] + "/"}look.css" data-look>'
            f"<div data-grid>{cells}</div></template>{captions}</div>")


def switches(parts, looks, current, up):
    """The bar with each switch as a link to the page of its look: what a page with no script has."""
    items = re.findall(r'<button class="switch"[^>]*value="([\w-]+)">(.*?)</button>', parts["bar"], re.S)
    here = lambda n: ' aria-current="true"' if n == current else ""
    links = "".join(f'<a class="switch" href="{up}{n}/"{here(n)}>{inner}</a>' for n, inner in items)
    return f'<nav id="bar" aria-label="Looks"><div id="themes">{links}</div>{piece(parts["bar"], r"(<button id=.mode.*?</button>)", "the mode switch")}</nav>'


def held(text, path, sheets, scripts, inline=0):
    """The one exception of hard rule 3, in full: these stylesheets, these scripts, and no CSS written into the page."""
    links = re.findall(r'<link\b[^>]*rel="stylesheet"[^>]*href="([^"]*)"', text)
    files = [s for s in re.findall(r"<script\b([^>]*)>", text) if "application/json" not in s and s.strip()]
    if text.count("<script>") != inline or links != sheets or files != [f' src="{s}" defer' for s in scripts] or re.search(r"<style\b|\sstyle=", text, re.I):
        raise ValueError(f"{path}: a page of the switchboard links {sheets} and runs {scripts}, and carries no CSS of its own")
    return text


def framed(page_html, path, root, sheets, inside, scripts, mode, head=""):
    """This site's frame, without its two inline scripts and its theme button: the board has the one switch of the mode.
    `mode`: the look's own, so that the frame and the tiles agree; with none, the device decides."""
    text = re.sub(r"<script\b.*?</script>\n?", "", page_html, count=1, flags=re.S)
    cut = text.rindex("<script>")
    text = text[:cut] + re.sub(r"<script>.*?</script>\n?", "", text[cut:], flags=re.S)
    text = re.sub(r'<button class="theme-switch"[^>]*>[^<]*</button>\n?', "", text)
    if mode:
        text = text.replace('<html lang="en">', f'<html lang="en" data-theme="{mode}">', 1)
    more = "".join(f'<link rel="stylesheet" href="{s}">\n' for s in sheets)
    text = text.replace(f'href="{root}theme.css">\n', f'href="{root}theme.css">\n{more}<meta name="theme-color" content="">\n{head}', 1)
    text = text.replace("</body>", "".join(f'<script src="{s}" defer></script>\n' for s in scripts) + "</body>", 1)
    return held(text, path, [f"{root}theme.css", *sheets, *inside], scripts, 1 if head else 0)


HEAD = ("<script>(function(d,m){var q=new URLSearchParams(location.search),n=q.get('theme'),k=q.get('mode');if(!(n in m))n=Object.keys(m)[0];"
        "else if(n!==Object.keys(m)[0])d.setAttribute('data-wait','');"
        "if(k!=='light'&&k!=='dark')k=m[n]||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');"
        "d.setAttribute('data-theme',k);d.setAttribute('data-script','')})(document.documentElement,%s)</script>\n")


def looks_of(parts, root, site, projects, systems):
    """[{name, id, p, front, own, mode, doc}] in the order of the switches."""
    sources = {s["id"] for s in tomllib.loads((pathlib.Path(root) / "sources.toml").read_text(encoding="utf-8"))["source"]}
    by_id, out = {p["id"]: p for p in projects}, []
    for name, folder in parts["folders"].items():
        app = tomllib.loads((folder / "app.toml").read_text(encoding="utf-8"))
        pid = app.get("case", name)
        if pid not in sources or pid not in by_id:
            raise SystemExit(f"the look {name}: its case id is {pid}, which is not in sources.toml. `case` in its app.toml names the id")
        has = [m for m in ("light", "dark") if m not in parts["fronts"][name]["new"]["modes"]]
        own = has[0] if len(has) == 1 else ""
        out.append({"name": name, "id": pid, "p": by_id[pid], "front": parts["fronts"][name], "own": own, "mode": own or "light"})
    return out


def write(out, root, site, projects, entries, build, systems, vendor=VENDOR):
    """Write the switchboard, a page for each look, and today's page for each token file whose app has no look yet."""
    parts = pieces(vendor)
    looks = looks_of(parts, root, site, projects, systems)
    tokens = systems.toolkit()
    out = pathlib.Path(out)
    top = out / "systems"
    top.mkdir()
    design, share, total = pathlib.Path(root) / "design", build.site_share(site, projects), len(looks)
    count = f"{total} look{'' if total == 1 else 's'}, {len(parts['cells'])} parts, 1 library"
    title = lambda *names: " · ".join(x for x in (*names, "Design systems", site.get("title", "")) if x)

    # the files that every page shares
    columns = total if total <= 4 else -(-total // 2)
    dots = "".join(f'{sel} [data-of="{k["name"]}"] i:nth-child({i}){{background:{c}}}' for k in looks for mode, sel in (("light", ":root"), ("dark", ':root[data-theme="dark"]'))
                   for i, c in enumerate(k["front"]["dots"][mode], 1))
    (top / "board.css").write_text(f"{(design / 'switchboard.css').read_text(encoding='utf-8')}\n/* the looks of the pin */\n"
                                   f"#themes{{--n:{total};--cols:{columns}}}\n{dots}\n", encoding="utf-8")
    names = "".join(f'[data-item="{p}"]{{--item:{p}}}' for p in parts["cells"])
    ranges = [re.search(r'min="(\d+)" max="(\d+)" value="(\d+)"', c) for c in parts["cells"].values()]
    at = "".join(f'[data-part="slider"]{{--at:{(int(m[3]) - int(m[1])) / (int(m[2]) - int(m[1])):g}}}' for m in ranges if m)
    # Chromium draws a corner of esc's text field again, 2 of 255 off, after the first frame: with a layer of its own it is still
    still = '[data-el="input"][type="text"]{will-change:transform}'
    (top / "grid.css").write_text(f'{parts["lib"]}\n{parts["frame"]}\n{names}{at}{still}\n:host([data-still]) [data-el="next"]{{display:none}}\n', encoding="utf-8")
    script = (pathlib.Path(root) / "templates" / "switchboard.js").read_text(encoding="utf-8")
    if script.count("/* BOARD */") != 1:
        raise RuntimeError("templates/switchboard.js has no one place for the toolkit's board")
    (top / "board.js").write_text(script.replace("/* BOARD */", parts["script"]), encoding="utf-8")
    library, cut, _ = parts["script"].partition("const $board = ")
    if not cut:
        raise RuntimeError("the toolkit's script has no $board: tools/switchboard.py must follow the pin")
    (top / "parts.js").write_text(library + "const root = document.getElementById('grid').shadowRoot;\n$core.mount(root);\n"
                                  "for (const s of root.querySelectorAll('dialog')) new MutationObserver(() => document.documentElement"
                                  ".toggleAttribute('data-sheet-open', s.open)).observe(s, { attributeFilter: ['open'] });\n}\n", encoding="utf-8")

    # the files of one look
    bands = {}
    for n, k in enumerate(looks, 1):
        folder, name, p = top / k["name"], k["name"], k["p"]
        folder.mkdir()
        source = parts["folders"][name]
        document, front = parts["read"](source)
        for font in sorted((source / "fonts").glob("*")) if (source / "fonts").is_dir() else ():
            (folder / "fonts").mkdir(exist_ok=True)
            shutil.copyfile(font, folder / "fonts" / font.name)
            document = document.replace("data:font/woff2;base64," + base64.b64encode(font.read_bytes()).decode(), f"fonts/{font.name}")
        if "url(data:" in document:
            raise RuntimeError(f"the look {name} has a font that is not in its fonts/")
        found, css = "", ""
        if (p["dir"] / systems.FILE).is_file():
            repo = p["facts"].get("repo", "")
            link = f"https://github.com/{repo}/blob/{p['facts'].get('ref', 'main')}/design/tokens.json" if re.fullmatch(r"[\w.-]+/[\w.-]+", repo) else ""
            try:
                doc = json.loads((p["dir"] / systems.FILE).read_text(encoding="utf-8"))
                if errors := tokens.validate(doc):
                    raise ValueError("; ".join(errors[:3]))
                found, css = foundations(tokens, doc, name, build.name_of(p), link, site.get("systems", {}).get(p["id"], {}))
            except Exception as e:  # a file from another repo must not stop the site
                print(f"warning: {p['dir'] / systems.FILE}: no foundations for the look {name}: {type(e).__name__}: {e}", file=sys.stderr)
        (folder / "page.css").write_text(f"/* {name}: its faces, and its foundations on the page */\n{document}\n{css}\n", encoding="utf-8")
        (folder / "look.css").write_text(front["css"] + "\n", encoding="utf-8")
        bands[name] = lambda up, wait, k=k, n=n, found=found: app_band(k, n, total, up, build, wait) + found
        (folder / "look.json").write_text(json.dumps({"markup": front["markup"], "page": bands[name]("../", True), "ways": ways(p, "../"), "app": build.name_of(p)}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # /systems/
    first = looks[0]
    data = {"fronts": {k["name"]: {"name": k["front"]["name"], "new": k["front"]["new"], "dots": k["front"]["dots"], "css": "", "markup": {}} for k in looks},
            "bar": parts["bar"], "bare": parts["cells"]}
    c = conf(site)
    texts = [c["library"]] if isinstance(c["library"], str) and c["library"] else c["library"] or []
    library = f'<section class="band" id="library"><h2>Library</h2>{"".join(f"<p>{build.inline(t)}</p>" for t in texts)}</section>' if texts else ""
    dressed = {k["id"] for k in looks}
    rest = [e for e in entries if e["p"]["id"] not in dressed]
    more = (f'<section class="band" id="systems"><h2>More systems <span class="r">{len(rest):02d}</span></h2>'
            f'<ol class="habits lessons">{"".join(systems.row(i, e, build.inline) for i, e in enumerate(rest, total + 1))}</ol></section>') if rest else ""
    head = lambda h1, p, up: (f'<header class="board-head"><h1>{build.inline(h1)}</h1><p class="label">{count}</p>'
                              f'<ul class="links" id="ways" aria-label="{esc(build.name_of(p))}">{ways(p, up)}</ul></header>')
    body = (f'{head("Systems", first["p"], "../")}{switches(parts, looks, first["name"], "")}<section class="band board">{grid(parts, first, False)}</section>'
            f'<div id="look">{bands[first["name"]]("../", True)}</div>{library}{more}'
            f'<script type="application/json" id="fronts">{json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script>')
    index = top / "index.html"
    page = build.page(site, title(), count, "../", body, path="systems/", share=share)
    preload = '<link rel="preload" href="grid.css" as="style">\n<link rel="preload" href="%s/look.css" as="style">\n' % first["name"]
    index.write_text(framed(page, index, "../", ["board.css", f"{first['name']}/page.css"], ["grid.css", f"{first['name']}/look.css"], ["board.js"], first["own"],
                            HEAD % json.dumps({k["name"]: k["own"] for k in looks}) + preload), encoding="utf-8")
    written = [index]

    # /systems/<look>/, and the pages of the token files with no look
    for k in looks:
        path, name = top / k["name"] / "index.html", build.name_of(k["p"])
        body = (f'{head(name, k["p"], "../../")}{switches(parts, looks, k["name"], "../")}<section class="band board">{grid(parts, k, True)}</section>'
                f'<div id="look">{bands[k["name"]]("../../", False)}</div>'
                f'<section class="band"><p class="more-link"><a href="../?theme={k["name"]}">Switchboard</a></p></section>')
        page = build.page(site, title(name), f"{name}: {len(parts['cells'])} parts in one look, and its foundations.", "../../", body, path=f"systems/{k['name']}/", share=share)
        path.write_text(framed(page, path, "../../", ["../board.css", "page.css"], ["../grid.css", "look.css"], ["../parts.js"], k["own"]), encoding="utf-8")
        written.append(path)
    return written + systems.token_pages(top, site, [e for e in entries if e["p"]["id"] not in {k["name"] for k in looks}], build, share)
