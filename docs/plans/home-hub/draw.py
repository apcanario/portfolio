#!/usr/bin/env python3
"""The six drawings of row HOME-HUB: three homes, and for each the home of all projects.

  python3 docs/plans/home-hub/draw.py     (a few seconds once the terrain is in .cache/)

Every text comes from site.toml and content/ through tools/build.py. A word that is not on the site in that place goes
through new() and is marked on the page. Each file is whole: styles, fonts and pictures are inside it."""
import base64, io, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build as b, contrast, process, switchboard, systems, topo, viz  # noqa: E402
from PIL import Image  # noqa: E402

site = b.load_toml(ROOT / "site.toml")
LIVE = site["url"]
projects = b.load_projects(ROOT / "content", site)
by_id = {p["id"]: p for p in projects}
b.HAS_SYSTEMS, b.HAS_STACK = True, True
b.PROCESS = P = b.process_of(site, True, b.stack_record(ROOT / "content"))
b.NAV = b.nav_of(site, True)
conf = b.home_conf(site)
e, inline = b.esc, b.inline
# The stand-in rule: the first three of today's order that have a page of their own (Product pipeline has none: its
# address leads to /method/, so it is drawn as the Process part).
HEROES = [p for p in projects if p["href"].startswith("work/")][:3]
NAMES = {1: "Rooms", 2: "Numbers", 3: "Cover"}


def new(word):
    return f'<span class="new">{e(word)}<small>proposal</small></span>'


def ids(*names):
    """Anchors of today's home whose part has moved: the old address still lands on the door to it."""
    return "".join(f'<span class="old" id="{n}"></span>' for n in names)


def door(href, word, anchors=""):
    return f'<p class="door">{anchors}<a href="{href}">{word}</a></p>'


def picture(p, w=None):
    return b.tile_shot(p, conf, viz)


def first(p):
    return b.sentences(p["case"]["line"])[0]


def tile(p, shot=True, extra="", follow=False):
    return b.project_row(p, site, follow=follow, shot=picture(p) if shot else " ", extra=extra)


who = b.who_line(site, conf)
hero = (f'<section class="band hero lead-hero">{who}<h1 class="display {b.fit_class(conf["main"])}">'
        f'{b.thesis_html(conf["main"])}</h1></section>')
opening = f'<section class="band opening" id="opening"><p class="opening-text">{inline(conf["opening"])}</p></section>'
NUM = b.home_numbers(conf, projects)
numbers = ('<section class="band nums"><ul class="numbers">' + "".join(
    f'<li><span class="value">{inline(v)}</span> <span class="stat-label">{inline(w)}</span></li>' for v, w in NUM) + "</ul></section>")
terrain = ('<div class="products"><section class="band terrain-band"><div class="terrain">' + topo.home_terrain(b.terrain_input(projects)) +
           '</div><p class="fig"><span class="fig-n">Fig. 01</span> Terrain. One peak per project. Height from commits, log scale.</p></section></div>')
thesis_h1 = f'<section class="band hero lead-hero thesis-head"><h1 class="display fit-12">{b.thesis_html(site["thesis"])}</h1></section>'
thesis_h2 = f'<section class="band thesis-band"><h2 class="display">{b.thesis_html(site["thesis"])}</h2></section>'
work_h1 = '<section class="band hero page-head"><h1 class="display">Work</h1></section>'
suite = b.suite_band(site)
quote = b.home_quote(site)
six = '<ol class="six" aria-hidden="true">' + "".join(f"<li>{e(w)}</li>" for w in P["words"]) + "</ol>"
trio = "".join(f'<a href="{w["id"]}/">{e(w["name"])}</a>' for w in P["ways"])
pipe = by_id["pipeline"]
OLD_WORK = ("products", "more", "suite")


def small(ps, line=True):
    return ('<ul class="projects small lined">' + "".join(
        b.project_row(p, site, follow=True, shot=" ", extra=c) for p, c in zip(ps, b.tile_classes(len(ps)))) + "</ul>")


def rest(shown):
    return tuple(f'p-{p["id"]}' for p in projects if p["id"] not in shown)


def home1():
    """Rooms: three parts under the intro, each with one door."""
    return (hero + opening
        + '<section class="band" id="leading"><h2>Work</h2><ul class="projects leading">' + "".join(map(tile, HEROES)) + "</ul>"
        + door("1-work.html", new("All projects"), ids(*OLD_WORK, *rest([p["id"] for p in HEROES]))) + "</section>"
        + f'<section class="band flow" id="process">{ids("method", "stack", "systems")}{door("process/", "Process")}'
        f'<a class="flow-a" href="method/"><p class="say">{inline(first(pipe))}</p><div class="flow-d">{six}{process.method_sign()}</div></a>'
        f'<nav class="trio" aria-label="Process">{trio}</nav></section>'
        + '<div class="last">' + re.sub(r'<p class="more-link">.*?</p>', "", quote) + "</div>"
        + f'<section class="band close">{door("about/", "About", ids("about"))}</section>')


def home2():
    """Numbers: his three numbers are the chapters; each one opens on what it counts."""
    def chap(i, body, cid, to):
        v, w = NUM[i]
        return (f'<section class="band chap" id="{cid}"><h2 class="num"><a href="{to}"><span class="value">{inline(v)}</span> '
                f'<span class="stat-label">{inline(w)}</span></a></h2><div class="chap-b hub bare">{body}</div></section>')
    one = lambda pid: f'<ul class="projects leading solo">{tile(by_id[pid])}</ul>'
    return (hero + opening
        + chap(0, ids("leading") + one("brain"), "memory", by_id["brain"]["href"])
        + chap(1, process.rows(P["ways"], P["words"], P["counts"], "caption", "", 3) + door("process/", "Process"), "process", "process/")
        + chap(2, one("groovebox") + door("2-work.html", new("All projects"), ids(*OLD_WORK, *rest(["brain", "groovebox"]))), "apps", "2-work.html")
        + f'<section class="band close">{door("about/", "About", ids("about", "reference"))}</section>')


def home3():
    """Cover: one screen, the intro and three doors."""
    thumbs = "".join(f'<li id="p-{p["id"]}"><a href="{p["href"]}">{picture(p)}<h3>{e(b.name_of(p))}</h3></a></li>' for p in HEROES)
    return (f'<div class="cover">{hero}<div class="doors">'
        f'<section class="band c-work"><ul class="thumbs">{thumbs}</ul>{door("3-work.html", new("All projects"), ids("leading", *OLD_WORK, *rest([p["id"] for p in HEROES])))}</section>'
        f'<section class="band c-process" id="process">{ids("method", "stack", "systems")}{door("process/", "Process")}'
        f'<a class="flow-d" href="process/" aria-label="Process">{six}{process.method_sign()}</a></section>'
        f'<section class="band c-about">{door("about/", "About", ids("about", "opening", "reference"))}</section></div></div>')


def work1():
    """The list: all ten in today's order, then the terrain."""
    return thesis_h1 + f'<section class="band" id="more">{small(projects)}</section>' + terrain + numbers + suite


def work2():
    """Groups: the two systems, the suite with its text and its five apps, then the rest."""
    of = lambda *a: [by_id[i] for i in a]
    s = site["suite"]
    text = "".join(f"<p>{inline(t)}</p>" for t in s["text"])
    five = [p for p in projects if p["id"] in ("groovebox", "rstr", "rlx", "rdr", "esc")]
    sys2 = of("brain", "pipeline")
    left = [p for p in projects if p not in five + sys2]
    return (work_h1
        + f'<section class="band group" id="system"><h2>{new("System")}</h2>{small(sys2)}</section>'
        + f'<section class="band group suite-g" id="suite-g"><h2>{e(s["title"])}</h2>{small(five)}<div class="suite-t">{text}</div></section>'
        + f'<section class="band group" id="others"><h2>{new("More work")}</h2>{small(left)}</section>'
        + terrain.replace('<section', thesis_h2 + '<section', 1))


def work3():
    """Pictures: every project is its picture."""
    def cell(p):
        c, url = p["case"], (p["case"].get("links") or {}).get("live", "")
        live = f'<a class="live" href="{e(url)}">Live</a>' if url else ""
        return (f'<li id="p-{p["id"]}"><a href="{p["href"]}">{picture(p)}<span class="kind">{e(c["kind"])}</span>'
                f'<h3>{e(b.name_of(p))}</h3><p>{inline(first(p))}</p></a>{live}</li>')
    return (thesis_h1 + f'<section class="band wall"><ul class="pics">{"".join(map(cell, projects))}</ul></section>'
            + numbers + suite + terrain)


# ------------------------------------------------------------------ whole files

def data(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def shrink(src):
    im = Image.open(ROOT / "content" / src.split("/")[1] / "shots" / src.split("/")[3]).convert("RGB")
    im = im.crop((0, 0, im.width, min(im.height, int(im.width * 1.4))))
    w = min(im.width, 720)
    out = io.BytesIO()
    im.resize((w, round(im.height * w / im.width))).save(out, "JPEG", quality=72, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()


css = contrast.theme_css(ROOT, lead=True)
# the drawings hold no letter of the extended fonts but one (the u with a macron), so those files stay in
css = re.sub(r"url\((fonts/[\w-]+\.woff2)\)", lambda m: f'url({data(ROOT / "design" / m[1], "font/woff2")})', css)
css = re.sub(r', ?url\(data:[^)]*\) format\("woff2"\);', ";", css)
css += "\n" + (HERE / "draw.css").read_text()


def write(n, kind, body):
    me = f"{n}-{kind}.html"
    cur = lambda k: ' aria-current="page"' if k == kind else ""
    nav = (f'<a href="{n}-work.html"{cur("work")}><span class="new">Work</span></a>' + b.nav_html("", ""))
    strip = (f'<nav class="drawbar" aria-label="Drawing"><b>{n} {NAMES[n]}</b><a href="{n}-home.html"{cur("home")}>home</a>'
             f'<a href="{n}-work.html"{cur("work")}>all projects</a><a href="index.html">overview</a><span>dashed = new word, a proposal</span></nav>')
    page = b.fill(b.template("base.html"), {
        "title": f"Drawing {n}, {kind}", "description": "A drawing, not the site.", "root": "", "body": body,
        "share": '<meta name="robots" content="noindex">', "initials": e(b.initials(site["title"])), "nav": nav})
    page = re.sub(r'<link rel="preload"[^>]*>\n', "", page).replace('<link rel="stylesheet" href="theme.css">', "<style>@@CSS@@</style>")
    page = page.replace("<body>", f'<body class="d{n} {kind}">{strip}').replace('class="bar-home" href=""', f'class="bar-home" href="{n}-home.html"')
    page = re.sub(r'src="(work/[^"]+)"', lambda m: f'src="{shrink(m[1])}"', page)
    page = re.sub(r'href="((?:work|method|stack|systems|process|about|cv)/[^"]*)"', lambda m: f'href="{LIVE}{m[1]}"', page)
    have = set(re.findall(r'id="([\w-]+)"', page))
    if kind == "home":
        today = set(re.findall(r'<(?:section|div|li)[^>]* id="([\w-]+)"', b.home(site, projects, topo, ())))
        assert today <= have, f"{me}: anchors of today that lead nowhere: {today - have}"
    dup = [i for i in have if len(re.findall(f'id="{i}"', page)) > 1]
    assert not dup, f"{me}: {dup}"
    (HERE / me).write_text(page.replace("@@CSS@@", css), encoding="utf-8")
    print(me, len(page) // 1024, "KB and the style")


if __name__ == "__main__":
    for n, (h, w) in {1: (home1, work1), 2: (home2, work2), 3: (home3, work3)}.items():
        write(n, "home", h())
        write(n, "work", w())
