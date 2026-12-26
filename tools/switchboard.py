"""/systems/ as the switchboard (rows PF5 and PF10): one grid of live parts, and one switch per look that dresses it.

On with [switchboard] on = true in site.toml; off, tools/systems.py writes the pages it always wrote.

What comes from where. The parts, the looks, the board and the foundations are the toolkit's, pinned in
tools/vendor/ui/PIN.toml (tools/fetch.py --ui); this file calls the functions of its board_build.py. The app behind a look
(name, line, links, screens) comes from the app's own folder, content/<id>/, which the nightly fetch refreshes. A look of
ui/concepts/ has no app, so it has no link and no band of its own. The frame is this site's.

    /systems/                the switchboard, the first look in the page
    /systems/<look>/         the same grid in that look, still; complete with no script
    /systems/board.css       design/switchboard.css and the dots of the looks, linked by both beside theme.css
    /systems/grid.css        the library's rules and the tracks of the grid, inside the shadow root
    /systems/board.js        templates/switchboard.js, then the toolkit's board; parts.js: the library alone
    /systems/played.js       the instruments and the view of one part in all looks: more than the rest of the board together, so it
                             comes when a person does something, or when the instruments are near (halves())
    /systems/<look>/look.css, look.json, page.css, instruments.js, front.js, fonts/   what one switch loads (front.js: a look with a script)

The group "Form" stands after the grid on both, complete with no script. The instruments stand on /systems/ after it, put in by the board's script: with none, and on the page of one look, they are not there.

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
    names, keep = ("board_build", "board_still", "board_foundations"), sys.dont_write_bytecode
    folder, path = str(vendor / "gallery"), list(sys.path)
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(names[0], vendor / "gallery" / "board_build.py")
        module = sys.modules[names[0]] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode, sys.path[:] = keep, [p for p in path if p != folder]
        for n in names:
            sys.modules.pop(n, None)
    return module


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


SHOWN = "addEventListener('load', () => requestAnimationFrame(() => requestAnimationFrame(() => { for (const group of document.querySelectorAll('[data-first]')) group.removeAttribute('data-first'); })), { once: true });\n"
SCROLLS = ("radar", "bloom")   # they only need a tap, and this page scrolls: a finger that moves on one scrolls it (data-swipe in their contracts; ui/docs/live.js does the same)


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
    """This site's frame, without its two inline scripts and its theme button: the board has the one switch of the mode.
    `mode`: that of the tiles, so that the frame agrees with them. On the page of one look the tiles are still, so it always has one; on /systems/ with none the device decides."""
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
        "else if(n!==Object.keys(m)[0])d.setAttribute('data-wait',n);"
        "if(k!=='light'&&k!=='dark')k=m[n]||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');"
        "d.setAttribute('data-theme',k)})(document.documentElement,%s)</script>\n")
COMPARE = ('<section id="compare" aria-labelledby="compare-name" hidden><header><h2 id="compare-name" tabindex="-1"></h2>'
           '<button id="compare-close" type="button">All parts</button></header><ul id="compare-list"></ul></section>')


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

    # the files that every page shares, and those of one look
    found = {n: foundations(kit_, k) for n, k in looks.items()}
    under = lambda n, up, wait: app_band(apps[n], up, build, wait) + found[n][0]
    kit_.write_files(board, top, {n: under(n, "../", True) for n in looks})
    for n in looks:
        with (top / n / "page.css").open("a", encoding="utf-8") as f:
            f.write(found[n][1])
        (top / n / "foundations.json").unlink()   # nothing here reads it
    with (top / "grid.css").open("a", encoding="utf-8") as f:   # Chromium draws a corner of esc's text field again, 2 of 255 off, after the first frame: on a layer of its own it is still
        f.write('[data-el="input"][type="text"]{will-change:transform}\n')
        # a look fades a panel in when it comes (@starting-style), and the browser runs that at the first style of the page too: until the load nothing fades. templates/switchboard.js takes data-first away, and on the page of one look parts.js does (SHOWN)
        f.write('@media (scripting:enabled){:host([data-first]) *,:host([data-first]) ::before,:host([data-first]) ::after{transition:none!important}}\n')
    ours = (root / "templates" / "switchboard.js").read_text(encoding="utf-8")
    soon, late = halves(kit_, board)
    (top / "board.js").write_text(uncommented("".join(x.rstrip() + "\n" for x in ((top / "files.js").read_text(encoding="utf-8"), ours, soon))), encoding="utf-8")
    (top / "played.js").write_text(uncommented(late), encoding="utf-8")
    for path in (top / "parts.js", *top.glob("*/front.js"), *top.glob("*/instruments.js")):
        path.write_text(uncommented(path.read_text(encoding="utf-8")), encoding="utf-8")
    with (top / "parts.js").open("a", encoding="utf-8") as f:
        f.write(SHOWN)
    (top / "files.js").unlink()   # it is in board.js: one request
    (top / "board.css").write_text(f"{kit_.small((root / 'design' / 'switchboard.css').read_text(encoding='utf-8'))}\n"
                                   f"{kit_.dots(board, ':root[data-theme=\"dark\"]')}\n", encoding="utf-8")

    texts = [c["library"]] if isinstance(c["library"], str) and c["library"] else c["library"] or []
    import library as documentation   # it imports this file
    lib = documentation.conf(site)

    own_page = any(p["id"] == lib["name"] and p["page"] for p in projects)

    def armory(up):
        """The library at the top, before the parts (row PF-ARMORY): its name, which leads to its own page when the site has it, one sentence, and the
        three ways to it; beside the name its version. Nothing while its documentation is not public. No heading: the h1 of the page comes after it."""
        if not lib["public"]:
            return ""
        docs, name = f"{up}{documentation.FOLDER}/", esc(lib["name"])
        to = ((f"{docs}make-your-kit.html", "Make your kit"), (docs, "Documentation"), (lib["repo"], "GitHub"))
        name = f'<a href="{up}work/{name}/">{name}</a>' if own_page else name
        return (f'<section class="band" id="library" aria-label="{esc(lib["name"])}"><p class="lib-name">{name} <a class="version" href="{esc(lib["releases"])}">Version {esc(lib["version"])}</a></p><p class="line">{build.inline(lib["line"])}</p><ul class="links">'
                + "".join(f'<li><a href="{esc(a)}">{esc(w)}</a></li>' for a, w in to) + "</ul></section>")

    def told():
        """The texts of site.toml [switchboard].library, after the parts."""
        return f'<section class="band" id="told"><h2>Library</h2>{"".join(f"<p>{build.inline(t)}</p>" for t in texts)}</section>' if texts else ""

    def first_paint(text):
        """Both groups say data-first until the load: nothing of a look fades in with the page (grid.css)."""
        return re.sub(r'<div id="(grid|form)"', r'<div id="\1" data-first', text)

    def body(k, h1, up, still):
        """`up`: the way to /systems/ from the page."""
        name = build.name_of(apps[k.name]) if apps[k.name] else k.word
        own = "" if still else f"{k.name}/"
        styles = f'<link rel="stylesheet" href="{up}grid.css"><link rel="stylesheet" href="{own}look.css" data-look="{k.name}">'
        return (f'{armory(up + "../")}<header class="board-head"><h1>{build.inline(h1)}</h1>{"" if still else f'<p id="of" aria-hidden="true">{esc(k.word)}</p>'}<ul class="links" id="ways" aria-label="{esc(name)}">{links(k.name, up + "../")}</ul>{"" if still else kit_.seed(board)}</header>'
                f'<div id="bar">{kit_.switches(board, k.name, lambda n: f"{up}{n}/")}</div>{first_paint(kit_.grid(board, k, styles, "div") + kit_.form(board, k, styles))}'
                f'{"" if still else kit_.instruments(board).replace('<div id="played"', '<div id="played" data-bare', 1) + COMPARE}{told()}<div id="under">{under(k.name, up + "../", not still)}</div>')

    # /systems/
    data = json.loads(kit_.data(board))
    for n in looks:
        data["fronts"][n] |= {"ways": [next(iter(re.findall(rf'<a href="([^"]*)">{word}</a>', links(n, "../"))), "") for word in ("Live", "Case")], "app": build.name_of(apps[n]) if apps[n] else looks[n].word}
    for n in SCROLLS:
        data["played"]["bare"][n] = data["played"]["bare"][n].replace("data-part=", 'data-swipe="page" data-part=', 1)
    index = top / "index.html"
    page = build.page(site, title(), c["line"], "../", body(first, "Systems", "", False) + '<script type="application/json" id="fronts">'
                      + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c") + "</script>", path="systems/", share=share)
    preload = f'<link rel="preload" href="grid.css" as="style">\n<link rel="preload" href="{first.name}/look.css" as="style">\n'
    index.write_text(framed(page, index, "../", ["board.css", f"{first.name}/page.css"], ["grid.css", f"{first.name}/look.css"] * (2 if board.form else 1), ["board.js"], first.own,
                            HEAD % json.dumps({n: k.own for n, k in looks.items()}) + preload), encoding="utf-8")
    written = [index]

    # /systems/<look>/
    for name, k in looks.items():
        path, word = top / name / "index.html", k.word
        page = build.page(site, title(word), c["line"], "../../", body(k, word, "../", True)
                          + f'<section class="band"><p class="more-link"><a href="../?theme={name}">All looks</a></p></section>', path=f"systems/{name}/", share=share)
        path.write_text(framed(page, path, "../../", ["../board.css", "page.css"], ["../grid.css", "look.css"] * (2 if board.form else 1), ["front.js"] * bool(k.front) + ["../parts.js"], k.mode), encoding="utf-8")
        written.append(path)
    # an address of before the switchboard that is not the name of a look stays: /systems/wado-ryu/
    return written + systems.token_pages(top, site, [e for e in entries if e["p"]["id"] not in looks], build, share)
