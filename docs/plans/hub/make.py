#!/usr/bin/env python3
"""Writes docs/plans/hub/page.html, the proposal for Pedro's phone: both proposals as pages that work inside a frame, then
the new sentences. One file, nothing from outside.

    python3 tools/build.py && python3 docs/plans/hub/make.py [--site FOLDER]     (needs pillow)

It changes copies of the built pages and nothing in the site. --site also writes the pages of both proposals to an own,
new folder, to look at them in a browser."""
import argparse
import base64
import html
import io
import json
import pathlib
import re
import shutil
import sys
import tomllib

from PIL import Image

import hub

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SITE = ROOT / "site"
import ridge  # noqa: E402  (hub.py puts tools/ on the path)
import switchboard  # noqa: E402

STAGES = tomllib.loads((ROOT / "content" / "stack" / "page.toml").read_text(encoding="utf-8"))["part"][0]["stages"]
STAGES = [{"id": s["id"], "title": s["title"], "tools": [t["name"] for t in s["tools"]]} for s in STAGES]
assert tuple(s["id"] for s in STAGES) == hub.STAGES
COUNTS = [len(s["tools"]) for s in STAGES]
PAINT = {"esc": ("#c6ffee", "#0b3558"), "wado": ("#c41230", "#f7f5f0"), "grv": ("#e67d45", "#2b2a27")}   # ground and sign of a button, from each look's tokens
for _look, _colours in switchboard.strips():
    assert set(PAINT.get(_look, ())) <= set(_colours), f"{_look}: a colour of its button is not in its tokens"
LOOKS = list(PAINT.values())


def once(text, old, new):
    assert text.count(old) == 1, f"{text.count(old)} times: {old[:60]}"
    return text.replace(old, new)


def swap(text, pattern, new):
    text, k = re.subn(pattern, lambda m: new, text, flags=re.S)
    assert k == 1, f"{k} times: {pattern[:60]}"
    return text


def bar(text, up, target, here):
    """Process in the place of Method and Systems. `here`: "page", "true" (one of its pages) or ""."""
    cur = f' aria-current="{here}"' if here else ""
    text = swap(text, r'(?<=aria-label="Pages">)<a href="[^"]*method/".*?</a><a href="[^"]*systems/".*?</a>', f'<a href="{up}{target}"{cur}>Process</a>')
    return text


def pages(which):
    """{address: html} of one proposal: "a", a page of its own; "b", the top of /method/."""
    read = lambda p: (SITE / p / "index.html").read_text(encoding="utf-8")
    target = "process/" if which == "a" else "method/"
    top = lambda t, i, here: bar(t, "../", target, here).replace("<main>", "<main>" + hub.switch(i), 1)
    home = swap(bar(read(""), "./", target, ""), r'<section class="band systems-band".*?</section>',
                hub.rows(COUNTS, LOOKS, {i: f"{i}/" for i, _ in hub.PAGES}, says=False))
    method = top(read("method"), "method", "true" if which == "a" else "page")
    opening = re.search(r'<p class="argument">.*?</p>', method, re.S)[0]
    stack = swap(top(read("stack"), "stack", "true"), r'(?<=<section class="band terrain-band ridge-band"><div class="terrain">).*?(?=</div></section>)',
                 ridge.ridge([(s["id"], w, k) for s, w, k in zip(STAGES, hub.WORDS, COUNTS)]))
    for s, w in zip(STAGES, hub.WORDS):
        stack = once(stack, f'<li id="stage-{s["id"]}"><h3>{s["title"]}</h3>', f'<li id="stage-{s["id"]}"><h3>{w}</h3>')
    out = {"": home, "method/": method, "stack/": stack, "systems/": top(read("systems"), "systems", "true")}
    if which == "a":     # the opening of /method/ moves to the new page, word for word
        out["method/"] = once(method, opening, "")
        body = (f'<section class="band hero page-head method-head"><h1 class="display">Process</h1>{opening}</section>'
                + hub.rows(COUNTS, LOOKS, {i: f"../{i}/" for i, _ in hub.PAGES}).replace("<h2>Process</h2>", "").replace("h3>", "h2>"))
        out["process/"] = swap(bar(read("about"), "../", target, "page").replace('about/" aria-current="page"', 'about/"'),
                               r"(?<=<main>).*?(?=</main>)", "\n" + body + "\n")
        out["process/"] = swap(out["process/"], r"(?<=<title>)[^<]*", "Process · Pedro Canário")
    else:
        first = '<section class="band terrain-band route-band first-sheet">'
        out["method/"] = once(method, first, hub.rows(COUNTS, LOOKS, {"method": "#with-ai", "stack": "../stack/", "systems": "../systems/"}) + first)
    return out


def data(path, kind):
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def picture(path):
    buf = io.BytesIO()
    im = Image.open(path).convert("RGB")
    im.thumbnail((760, 4000))
    im.save(buf, "JPEG", quality=60, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def css(path, faces=""):
    """A stylesheet with the fonts of `faces` in it and the others left out."""
    def face(m):
        src = re.search(r'url\(["\']?([^"\')]+)', m[0])[1]
        name = src.rsplit("/", 1)[-1]
        if not re.search(faces or "$^", name):
            return ""
        return re.sub(r"url\([^)]*\)", lambda _: f"url({data((path.parent / src).resolve(), 'font/woff2')})", m[0], count=1)
    return re.sub(r"@font-face\s*\{[^}]*\}", face, path.read_text(encoding="utf-8"))


def framed(address, text):
    """The body of a page for the frame: no script, no link to a file; its pictures inside."""
    base = SITE / address
    body = text[text.index("<body>") + 6:text.index("</body>")]
    body = re.sub(r"<script\b.*?</script>", "", body, flags=re.S)
    body = re.sub(r"<noscript>.*?</noscript>", "", body, flags=re.S)
    body = re.sub(r'<link rel="stylesheet" href="[^"]*grid.css"><link rel="stylesheet" href="[^"]*look.css"[^>]*>', "@@LOOK@@", body)
    body = re.sub(r'(<img[^>]* src=")([^"]+)"', lambda m: f'{m[1]}{picture((base / m[2]).resolve())}"', body)
    return body.replace('<button class="theme-switch" type="button" hidden>', '<button class="theme-switch" type="button">').replace(">Theme</button>", ">Light / dark</button>")


NEW = (
    ("Method, on Process", hub.SAYS["method"], "New. Made from your text on Method: you plan, agents build, and nothing goes out without your green light."),
    ("Stack, on Process", hub.SAYS["stack"], "The first half of the line that search engines show for Stack today."),
    ("Systems, on Process", hub.SAYS["systems"], "The draft on your start page today, with \u201cOne list\u201d in place of \u201cThe same list\u201d. It moves here."),
)
CAPTIONS = tuple((f"{w}, on the start page", hub.CAPTIONS[i], "New. It says what the drawing shows.") for i, w in hub.PAGES)
WORDS = (
    ("In the menu, over the band and on the page", "Process", "In the place of Method and Systems. Those stay the names of their pages."),
    ("The six stages, in the drawing", ", ".join(hub.WORDS), "One set of words for all of it."),
    ("The same six on Stack", "; ".join(f'{s["title"]} → {w}' for s, w in zip(STAGES, hub.WORDS) if s["title"] != w), "The map and the headings of Stack take the words of the drawing. No other word of Stack changes."),
)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--site")
    site = ask.parse_args().site
    both = {w: pages(w) for w in "ab"}
    extra = (HERE / "hub.css").read_text(encoding="utf-8")
    if site:
        for w, found in both.items():
            top = pathlib.Path(site) / w
            shutil.copytree(SITE, top)     # stops when the folder is there
            with (top / "theme.css").open("a", encoding="utf-8") as f:
                f.write(extra)
            for address, text in found.items():
                (top / address).mkdir(parents=True, exist_ok=True)
                (top / address / "index.html").write_text(text, encoding="utf-8")
    e = html.escape
    item = lambda k, t, s: f"<li><b>{e(k)}</b>{e(t)}<small>{e(s)}</small></li>"
    styles = {"theme": css(SITE / "theme.css", r"archivo-latin-wdth|space-mono-latin-\d") + extra,
              "board": css(SITE / "systems/board.css") + css(SITE / "systems/esc/page.css", r"latin"),
              "look": css(SITE / "systems/grid.css") + css(SITE / "systems/esc/look.css")}
    bodies = {w: {a or "home": framed(a, t) for a, t in found.items()} for w, found in both.items()}
    fonts = SITE / "systems/grv/fonts/dm-sans-latin-wght.woff2"
    mono = SITE / "fonts/space-mono-latin-700-normal.woff2"
    text = (HERE / "page.template").read_text(encoding="utf-8")
    fill = {"DMSANS": data(fonts, "font/woff2"), "MONO": data(mono, "font/woff2"),
            "SENTENCES": "".join(item(*x) for x in NEW), "WORDS": "".join(item(*x) for x in WORDS),
            "CAPTIONS": "".join(item(*x) for x in CAPTIONS),
            "DATA": json.dumps({"css": styles, "pages": bodies}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m[1]], text)
    out = HERE / "page.html"
    out.write_text(text, encoding="utf-8")
    print(out.relative_to(ROOT), len(text) // 1000, "kB")


if __name__ == "__main__":
    main()
