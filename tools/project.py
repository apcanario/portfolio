#!/usr/bin/env python3
"""The page of a project, /work/<id>/ (row PF-37). Standard library only.

content/pages/<id>.toml holds each text of the page and content/pages/shots/ its screens (docs/CONTRACT.md, "The page of a project").
They stand in this repo alone: no fetch writes there, and nothing of a page is read from content/<id>/, whose folder each project keeps.

  load(content)        {id: page}, in the order of the files' names. Stops on a file that is not of this shape
  faults(page, ...)    [what is wrong with it], for load() and for tools/check.py
  body(p, pages, ...)  the page: picture and button, why, the strategy, the screens on the ground of the project, how it works, how it is
                       built, One app, two UIs, what shaped it, how we got here, the ethos, the last word, the links, the next project
  resize()             python3 tools/project.py --shots writes the small size of each screen, shots/small/ (Pillow)"""
import functools
import html
import pathlib
import re
import struct
import sys
import tomllib

import pictures
import process

FOLDER = "pages"   # of content/
UI = ("The strategy", "How it works", "How it's built", "The technical details", "One app, two UIs", "What shaped it", "How we got here",
      "The ethos", "Next project", "See all my projects", "How I work: my process")   # each word of a page that is not of its file
SMALL = 360   # px: the width of the small size of a screen; the other is the file itself, 640 px
AR = '<span class="ar" aria-hidden="true">\u2197</span>'
HEX = re.compile(r"#[0-9a-f]{6}")
GITHUB = "https://github.com/apcanario/"
S, L, T = str, list, dict
SHAPE = {   # the keys of each table: their type; a ? marks one that a page may leave out
    "": {"name": S, "line": S, "colours": L, "ground": "?S", "ink": S, "go": "?S", "big": S, "next": S, "why": T, "strategy": T, "screens": T, "works": "?T",
         "built": T, "two": "?T", "shaped": L, "here": T, "ethos": T, "link": "?L"},
    "why": {"title": S, "text": S}, "strategy": {"text": S, "part": L}, "strategy.part": {"glyph": "?S", "word": "?S", "page": "?S", "title": S, "text": S},
    "screens": {"title": S, "text": S, "item": L}, "screens.item": {"shot": "?S", "drawing": "?S", "says": S},
    "works": {"title": "?S", "text": S, "drawing": "?S", "said": "?S", "hot": "?I", "plates": L},
    "built": {"text": S, "hot": int, "plates": L, "detail": L}, "built.detail": {"name": S, "text": S},
    "two": {"name": S, "shots": L, "text": L}, "shaped": {"title": S, "text": S, "shots": "?L", "colour": "?S"},
    "here": {"text": L}, "ethos": {"text": S}, "link": {"text": S, "to": "?S", "code": "?S"},
}
TYPES = {"?S": S, "?T": T, "?L": L, "?I": int}
e = functools.partial(html.escape, quote=True)


def shots_of(p):
    """The screens that a page shows, in its order."""
    return [x["shot"] for x in p["screens"]["item"] if "shot" in x] + (p["two"]["shots"] if "two" in p else []) + [s for x in p["shaped"] for s in x.get("shots", [])]


def texts(x):
    """Every text of a page, or of a table of it, in the order of the file."""
    return [x] if isinstance(x, str) else [t for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()) for t in texts(v)]


def faults(p, folder=None, ids=None):
    """What is wrong with a page. `folder`: where its shots/ is; `ids`: the pages there are. [] when nothing is."""
    out = []

    def table(x, at):
        want = SHAPE[re.sub(r"\[\d+\]", "", at)]
        for key in x:
            if key not in want:
                out.append(f"{at or 'the page'}: no key {key!r}")
        for key, kind in want.items():
            where = f"{at}.{key}".lstrip(".")
            if key not in x:
                if kind not in TYPES:
                    out.append(f"{where} is missing")
                continue
            v, kind = x[key], TYPES.get(kind, kind)
            if not isinstance(v, kind) or (kind is not int and not v) or (kind is S and not v.strip()):
                out.append(f"{where}: empty or of the wrong kind")
            elif kind is T:
                table(v, where)
            elif kind is L and where in SHAPE:
                for n, item in enumerate(v):
                    table(item, f"{where}[{n}]") if isinstance(item, dict) else out.append(f"{where}[{n}] is no table")
            elif kind is L and re.sub(r"\[\d+\]", "", where) in SHAPE:
                for n, item in enumerate(v):
                    table(item, f"{where}[{n}]")
    table(p, "")
    if out:
        return out
    for c in [*p["colours"], *[x["colour"] for x in p["shaped"] if "colour" in x]]:
        if not HEX.fullmatch(str(c)):
            out.append(f"{c!r} is no colour (#rrggbb)")
    if p["ink"] not in ("dark", "light"):
        out.append("ink is dark or light")
    if p.get("ground", "picture") != "picture":
        out.append('ground is "picture" or not there')
    if "go" in p and not str(p.get("link", [{}])[0].get("to", "")).startswith("https://"):
        out.append("go is the word of the button, which leads to the first link: that one has no address")
    for x in p["strategy"]["part"]:
        if ("page" in x) == ("glyph" in x and "word" in x):
            out.append(f"strategy.part {x['title']!r}: a glyph and its word, or a page")
        if x.get("glyph", "ask") not in pictures.GLYPHS:
            out.append(f"no glyph {x['glyph']!r} (tools/pictures.py)")
    for x in p["screens"]["item"]:
        if ("shot" in x) == ("drawing" in x) or x.get("drawing", "method") not in process.SIGNS:
            out.append(f"screens.item {x['says']!r}: a shot, or a drawing of {', '.join(process.SIGNS)}")
    for part in ("works", "built"):
        x = p.get(part, {"plates": [["a", "b"]], "hot": 0})
        if not all(isinstance(r, list) and len(r) == 2 and all(isinstance(w, str) and w.strip() for w in r) for r in x["plates"]):
            out.append(f"{part}.plates: a pair of words for each plate")
        elif "drawing" in x:
            if x["drawing"] != "local" or not x.get("said") or len(x["plates"]) != 3:
                out.append(f'{part}.drawing: "local", with said and three plates')
        elif not 0 <= x.get("hot", -1) < len(x["plates"]):
            out.append(f"{part}.hot: the place of the orange plate, from 0")
    if "two" in p and len(p["two"]["shots"]) != 2:
        out.append("two.shots: the app on its own, then in hikiteOS")
    for x in p.get("link", []):
        if ("to" in x) == ("code" in x):
            out.append(f"link {x['text']!r}: an address `to`, or `code`, the name of a public repo")
        elif "to" in x and not re.match(r"https://|\.\./[\w-]+/$", x["to"]):
            out.append(f"link {x['text']!r}: {x['to']!r} is not https and no page beside this one")
        elif "code" in x and not re.fullmatch(r"[\w.-]+", x["code"]):
            out.append(f"link {x['text']!r}: {x['code']!r} is no name of a repo")
    for text, to in re.findall(r"\[([^\]]+)\]\(([^)\s]*)\)", "\n".join(texts(p))):
        if not re.match(r"https://|\.\./[\w-]+/$", to):
            out.append(f"the link of {text!r}: {to!r} is not https and no page beside this one")
    if ids is not None:
        near = [x["page"] for x in p["strategy"]["part"] if "page" in x] + [x["to"][3:-1] for x in p.get("link", []) if x.get("to", "").startswith("../")]
        near += re.findall(r"\]\(\.\./([\w-]+)/\)", "\n".join(texts(p)))
        out += [f"no page {i!r}" for i in dict.fromkeys([p["next"], *near]) if i not in ids]
    if folder is not None:
        out += [f"shots/{at}{s}.jpg does not exist" for s in dict.fromkeys(shots_of(p)) for at in ("", "small/") if not (folder / "shots" / f"{at}{s}.jpg").is_file()]
    return out


def grounds(p):
    """Every colour that the captions of the screens and the last word of a page stand on."""
    return [p["colours"][0]] if not p.get("ground") else re.findall(r'(?:fill|stop-color)="(#[0-9a-f]{6})"', pictures.back(p["id"]))


def load(content):
    folder, pages = pathlib.Path(content) / FOLDER, {}
    for f in sorted(folder.glob("*.toml")) if folder.is_dir() else []:
        pages[f.stem] = tomllib.loads(f.read_text(encoding="utf-8")) | {"id": f.stem}
    for i, p in pages.items():
        bad = faults({k: v for k, v in p.items() if k != "id"}, folder)   # that each page it names is there: tools/check.py; here one may be left out (tools/gate.py)
        if bad:
            raise SystemExit(f"content/{FOLDER}/{i}.toml: " + "; ".join(bad))
    return pages


@functools.lru_cache(maxsize=None)
def size(path):
    """(width, height) of a JPEG."""
    b, i = path.read_bytes(), 2
    while b[i] == 0xFF:
        if b[i + 1] in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    raise SystemExit(f"{path}: no JPEG")


def follower(p, pages):
    """The next project where tools/gate.py left out the one that `next` names: a page that no other leads to, else any other."""
    named = {x["next"] for x in pages.values()}
    return next((q for i, q in pages.items() if i not in named and q is not p), None) or next((q for q in pages.values() if q is not p), p)


def links_of(p, code):
    """The links of a page: [(words, address)]. `code` False (site.toml [work]): the ones to a repo are left out."""
    return [(x["text"], x.get("to") or GITHUB + x["code"]) for x in p.get("link", []) if code or "to" in x]


def body(p, pages, shots, inline, code=True, signs=None, process_page=True):
    """`shots`: the folder of the screens on the disk. `inline`: build.inline. `signs`: {id: labels} of site.toml [[process.way]].
    `process_page`: whether the site has /process/, where the last link goes."""
    n, colours, words = 0, p["colours"], inline

    def inline(t):   # a page that tools/gate.py left out: its name stays, with no link
        return words(re.sub(r"\[([^\]]+)\]\(\.\./([\w-]+)/\)", lambda m: m[0] if m[2] in pages else m[1], t))

    def name(x):
        return f'<span class="as-is">{e(x["name"])}</span>'

    def ground(colour=""):
        nonlocal n
        n += 1
        return pictures.ground(colour, "" if colour else p["id"], f"g{n}")
    own = ground if p.get("ground") else lambda: ground(colours[0])

    def img(s, alt, sizes):
        w, h = size(shots / f"{s}.jpg")
        wide = " wide" if w > h else ""
        return (f'<img class="screen{wide}" src="../shots/{e(s)}.jpg" srcset="../shots/small/{e(s)}.jpg {SMALL}w, ../shots/{e(s)}.jpg {w}w" sizes="{sizes}"'
                f' width="{w}" height="{h}" loading="lazy" decoding="async" alt="{e(alt)}">')

    def out(words, to, cls=""):
        away = ' target="_blank" rel="noopener"' if to.startswith("https:") else ""
        return f'<a{cls} href="{e(to)}"{away}><span>{inline(words)}</span>{AR}</a>'

    def sec(anchor, title, inner, cls=""):
        return f'<section class="band sec{cls}" id="{anchor}">{inner.replace("@", f"<h2 class={chr(34)}hd{chr(34)}>{inline(title)}</h2>", 1)}</section>\n'

    def lede(t):
        return f'<p class="lede">{inline(t)}</p>'
    links = [x for x in links_of(p, code) if not x[1].startswith("../") or x[1][3:-1] in pages]
    go = out(p["go"], p["link"][0]["to"], ' class="go"') if "go" in p else ""
    o = (f'<section class="band p-hero">{pictures.brand(p["id"], p["name"], colours[0], "p")}<div class="p-say"><h1{" class=" + chr(34) + "long" + chr(34) if len(p["name"]) > 9 else ""}>{name(p)}</h1>'
         f'<p class="line">{inline(p["line"])}</p>{go}</div></section>\n')
    o += sec("why", p["why"]["title"], "@" + lede(p["why"]["text"]), " split")
    steps = ""
    for k, x in enumerate(p["strategy"]["part"]):
        q = pages.get(x.get("page"))
        picture = pictures.brand(x["page"], x["page"], colours[0], "s") if "page" in x else pictures.sign(x["glyph"], x["word"], colours[k % len(colours)], k)
        title = f'<a href="../{e(q["id"])}/">{inline(x["title"])}</a>' if q else inline(x["title"])
        steps += f'<li>{picture}<div><h3>{title}</h3><p>{inline(x["text"])}</p></div></li>'
    o += sec("strategy", UI[0], "@" + lede(p["strategy"]["text"]) + f'<ol class="steps">{steps}</ol>')
    items = "".join(f'<li class="drawn"><div class="card">{process.SIGNS[x["drawing"]]((signs or {})[x["drawing"]])}</div><p>{inline(x["says"])}</p></li>' if "drawing" in x else
                    f'<li>{img(x["shot"], x["says"], "(max-width: 767px) min(64vw, 290px), 270px")}<p>{inline(x["says"])}</p></li>' for x in p["screens"]["item"])
    o += sec("screens", p["screens"]["title"], "@" + lede(p["screens"]["text"]) + f'<div class="flow ground {p["ink"]}">{own()}<ol tabindex="0" aria-label="Screens">{items}</ol></div>', " p-flow")

    def drawn(x, title, anchor, more="", cls=""):
        art = process.local(x["plates"], x["said"]) if "drawing" in x else process.plates(x["plates"], x["hot"])
        inner = f'<div>@{lede(x["text"])}</div>{art}'
        return sec(anchor, title, f'<div class="split level">{inner}</div>{more}' if more else inner, cls or " split level")
    if "works" in p:
        o += drawn(p["works"], p["works"].get("title", UI[1]), "works")
    details = "".join(f'<div><dt>{inline(x["name"])}</dt><dd>{inline(x["text"])}</dd></div>' for x in p["built"]["detail"])
    o += drawn(p["built"], UI[2], "built", f'<details class="tech"><summary>{UI[3]}</summary><dl>{details}</dl></details>'
               '<script>if(innerWidth>767)document.currentScript.previousElementSibling.open=true</script>', " built")   # closed on a phone, open on a computer
    if "two" in p:
        x = p["two"]
        pair = "".join(img(s, alt, "(max-width: 767px) 40vw, 20vw") for s, alt in zip(x["shots"], (f'{p["name"]} on its own', f'{x["name"]} in hikiteOS')))
        o += sec("two", UI[4], f'<div>@{"".join(map(lede, x["text"]))}</div><div class="ground pair">{ground(colours[1])}{pair}</div>', " split level two")
    cards, pictured = "", any(x.get("shots") for x in p["shaped"])
    for k, x in enumerate(p["shaped"]):
        few, wide = x.get("shots", []), False
        if few:
            w, h = size(shots / f"{few[0]}.jpg")
            wide = len(few) == 1 and w > h
        cls = " pairs" if len(few) > 1 else " lone" if wide else ""
        art = (f'<div class="ground{cls}">{ground(x.get("colour") or colours[k % len(colours)])}'
               + "".join(img(s, x["title"], "(max-width: 767px) 80vw, 28vw" if wide else "(max-width: 767px) 52vw, 18vw") for s in few) + "</div>") if few else ""
        cards += f'<article>{art}<h3>{inline(x["title"])}</h3><p>{inline(x["text"])}</p></article>'
    o += sec("shaped", UI[5], f'@<div class="calls{" four" if len(p["shaped"]) == 4 else ""}{"" if pictured else " plain"}">{cards}</div>')
    o += sec("here", UI[6], f'@<div>{"".join(map(lede, p["here"]["text"]))}</div>', " split")
    o += sec("ethos", UI[7], f'@<div>{lede(p["ethos"]["text"])}</div>', " split")
    o += f'<section class="band pledge ground {p["ink"]}">{own()}<p>{inline(p["big"])}</p></section>\n'
    o += '<nav class="band ends" aria-label="Links">' + "".join(out(*x) for x in links) + (out(UI[10], "../../process/") if process_page else "") + "</nav>\n"
    q = pages.get(p["next"]) or follower(p, pages)
    o += (f'<section class="band sec" id="next"><div class="nextp"><a href="../{e(q["id"])}/" tabindex="-1" aria-hidden="true">{pictures.brand(q["id"], q["name"], q["colours"][0], "n")}</a>'
          f'<div><p class="small">{UI[8]}</p><h2><a href="../{e(q["id"])}/">{name(q)}{AR}</a></h2>{out(UI[9], "../", " class=" + chr(34) + "onto" + chr(34))}</div></div></section>')
    return pictures.shared(o)


def resize(folder):
    from PIL import Image
    (folder / "small").mkdir(exist_ok=True)
    for f in sorted(folder.glob("*.jpg")):
        with Image.open(f) as im:
            im.convert("RGB").resize((SMALL, round(im.height * SMALL / im.width)), Image.Resampling.LANCZOS).save(folder / "small" / f.name, quality=80, optimize=True, progressive=True)
    print(f"{len(list(folder.glob('*.jpg')))} screens at {SMALL} px")


if __name__ == "__main__":
    if sys.argv[1:] != ["--shots"]:
        sys.exit(__doc__)
    resize(pathlib.Path(__file__).resolve().parent.parent / "content" / FOLDER / "shots")
