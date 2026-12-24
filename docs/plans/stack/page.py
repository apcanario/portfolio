#!/usr/bin/env python3
"""Writes docs/plans/stack/page.html, the page for Pedro's phone: pictures of the built /stack/, then each new sentence
with its source, then the numbers with theirs. One file, nothing from outside.

    python3 tools/build.py && python3 docs/plans/stack/page.py        (needs playwright and pillow)"""
import base64
import functools
import html
import http.server
import io
import json
import pathlib
import threading
import tomllib

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[3]
PAGE = tomllib.loads((ROOT / "content" / "stack" / "page.toml").read_text(encoding="utf-8"))
FIGURE = json.loads((ROOT / "content" / "stack" / "diagrams" / "layers.json").read_text(encoding="utf-8"))
METHOD = (ROOT / "docs" / "plans" / "method" / "page.html").read_text(encoding="utf-8")
STYLE = METHOD[METHOD.index("<style>"):METHOD.index("</style>") + 8]
e = html.escape


def pictures():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT / "site")))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    out = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for title, width, scale, theme, how in (("Phone, 412 px, dark", 412, 2, "dark", ""), ("Phone, two tools open", 412, 2, "dark", "tools"), ("The drawing, together", 412, 2, "dark", "shut"),
                                                ("Phone, light", 412, 1, "light", ""), ("Wide, 1440 px, dark", 1440, 1, "dark", "")):
            page = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=scale, color_scheme=theme,
                                       reduced_motion="reduce").new_page()
            page.goto(f"http://127.0.0.1:{server.server_port}/stack/")
            if how == "shut":
                page.locator(".pull input").fill("0")
                shot = page.locator("#taken-apart").screenshot()
            elif how == "tools":
                page.evaluate("for (const n of [0, 1]) document.querySelectorAll('#stage-development .tool')[n].open = true")
                shot = page.locator("#stage-development").screenshot()
            else:
                shot = page.screenshot(full_page=True)
            image = Image.open(io.BytesIO(shot)).convert("RGB")
            for top in range(0, image.height, 4000):   # a browser may refuse one very tall picture
                buf = io.BytesIO()
                image.crop((0, top, image.width, min(image.height, top + 4000))).save(buf, "JPEG", quality=62, optimize=True)
                out.append((title if top == 0 else "", f"{title}{', further down' if top else ''}", base64.b64encode(buf.getvalue()).decode()))
        browser.close()
    server.shutdown()
    return out


def item(text, source, label=""):
    return f'<li class="c">{f"<p class=k>{e(label)}</p>" if label else ""}<p class="n">{e(text)}</p><p class="k">{e(source)}</p></li>'


def main():
    own = [item(PAGE["opening"], "Your dictation of 24 December 2026, made into text. It waits for your yes.", "The opening")]
    own += [item(x["lead"], "New. From your opening (\u201cwhat I really want to work on\u201d) and from the template. It says \u201cmy next app\u201d, because no app has started from the template yet.",
                 x["title"]) for x in PAGE["part"] if x.get("lead")]
    own += [item(s["does"], "Your sentence, approved on 23 December 2026 for the pipeline. Here word for word.", s["title"])
            for x in PAGE["part"] for s in x.get("stages", []) if " I've " in s["does"]]
    rest = [f'<h3>{e(FIGURE["groups"][0]["name"])} and shared: the drawing</h3><ul>{item(FIGURE["caption"], FIGURE["source"])}</ul>']
    for part in PAGE["part"]:
        for s in part.get("stages", []):
            rows = [item(f'{s["does"]} It hands over {s["hands"]}', s["source"], "The stage")]
            for x in s["tools"]:
                said = " ".join(f"{word}: {x[key]}" for word, key in (("Where", "where"), ("Why", "why"), ("Not chosen", "lost"), ("Before", "before"), ("To maintain", "keep")) if x.get(key))
                rows.append(item(f'{x["use"]} {said}', x["source"], x["name"]))
            rest.append(f'<h3>{e(s["title"])}</h3><ul>{"".join(rows)}</ul>')
        rows = [item(x.get("text") or "Links: " + ", ".join(x["projects"]), x["source"], x.get("label") or x.get("title"))
                for x in part.get("facts", []) + part.get("folds", [])]
        if rows:
            rest.append(f'<h3>{e(part["title"])}</h3><ul>{"".join(rows)}</ul>')
    numbers = "".join(item(x["text"], x["source"], x["value"]) for part in PAGE["part"] for x in part.get("numbers", []))
    figures = "".join(f'<figure>{f"<figcaption>{e(t)}</figcaption>" if t else ""}<img alt="{e(alt)}" src="data:image/jpeg;base64,{b}"></figure>' for t, alt, b in pictures())
    style = STYLE.replace("</style>", "h3{font-size:17px;margin:22px 0 8px;color:#f4a261}li.c .k:first-child{color:#e9c46a}</style>")
    text = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Stack page</title>'
            f'{style}</head><body><h1>The Stack page</h1><p>A new page, linked from the end of Method and from About. Answer \u201cyes\u201d, or say what is wrong. Nothing is online before the merge.</p>'
            f'<h2>1. The page</h2><p>On the site the drawing comes apart when it is reached, and your finger can put it together again.</p>{figures}'
            f'<h2>2. In your voice</h2><p>These sentences speak for you. No others do.</p><ul>{"".join(own)}</ul>'
            f'<h2>3. The numbers</h2><ul>{numbers}</ul><h2>4. What describes the stacks</h2><p>New too, and not in your voice.</p>{"".join(rest)}</body></html>\n')
    out = pathlib.Path(__file__).with_name("page.html")
    out.write_text(text, encoding="utf-8")
    print(out.relative_to(ROOT), len(text) // 1000, "kB")


if __name__ == "__main__":
    main()
