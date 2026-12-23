"""Row PF10: the pictures and the preview of this folder, from a built site.

    python3 tools/build.py && python3 docs/plans/pf10/pictures.py site     (Playwright and Pillow)

systems.html: the finished page /systems/ as one file, with every look, font and screen inside: it works with no network. Its links to
other pages of the site go nowhere; those to the live apps are the real ones. The screens in it are smaller than on the site.
The pictures: each a JPEG under 500 kB. Nothing here is read by the build."""
import base64
import concurrent.futures
import functools
import html
import http.server
import io
import json
import pathlib
import re
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

OUT, SITE = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1]).resolve()
TOP, MOST = SITE / "systems", 500_000
# name: (address, width, height, the whole page)
PICTURES = {
    "1440-esc": ("systems/", 1440, 900, True), "1440-ram": ("systems/?theme=ram", 1440, 900, False),
    "1440-fantasy": ("systems/?theme=fantasy", 1440, 900, False), "1440-slider-in-all-looks": ("systems/?theme=rlx&mode=dark&part=slider", 1440, 900, True),
    "1920-grv": ("systems/?theme=grv", 1920, 1080, False), "1024-portfolio": ("systems/?theme=portfolio", 1024, 768, False),
    "390-esc": ("systems/", 390, 844, False), "390-wado": ("systems/?theme=wado", 390, 844, False),
    "390-button-in-all-looks": ("systems/?theme=scifi&mode=dark&part=button", 390, 844, False), "1440-home": ("", 1440, 900, False),
}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def data_uri(data, kind):
    return f"data:{kind};base64,{base64.b64encode(data).decode()}"


def css(path):
    """The text of a stylesheet with its fonts in it."""
    return re.sub(r'url\(\s*["\']?(?!data:)([^"\')]+)["\']?\s*\)', lambda m: f'url("{data_uri((path.parent / m[1]).read_bytes(), "font/woff2")}")', path.read_text(encoding="utf-8"))


@functools.cache
def screen(src):
    im = Image.open((TOP / src).resolve()).convert("RGB")
    im.thumbnail((900, 760))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=62)
    return data_uri(buf.getvalue(), "image/webp")


def alone(text):
    """HTML with its pictures in it, and its links to the site's own pages without a place to go."""
    text = re.sub(r'(<img src=")([^"]+)"', lambda m: f'{m[1]}{screen(html.unescape(m[2]))}"', text)
    return re.sub(r'(<a\b[^>]*?\shref=")(?!https:)[^"]*"', r'\1#"', text)


def preview():
    text = (TOP / "index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script type="application/json" id="fronts">(.*?)</script>', text, re.S)[1])
    first = next(iter(data["fronts"]))
    for name, front in data["fronts"].items():
        look = json.loads((TOP / name / "look.json").read_text(encoding="utf-8"))
        front |= {"markup": look["markup"], "under": alone(look["under"]), "ways": [w if w.startswith("https:") else w and "#" for w in front["ways"]]}
        if name != first:
            front["css"] = (TOP / name / "look.css").read_text(encoding="utf-8")
    styles = "\n".join([css(SITE / "theme.css"), css(TOP / "board.css"), *(css(TOP / n / "page.css") for n in data["fronts"])])
    own = {"grid.css": "<style>", f"{first}/look.css": f'<style data-look="{first}">'}
    parts = re.split(r'(<script type="application/json" id="fronts">.*?</script>)', text, flags=re.S)
    head, tail = alone(parts[0]), alone(parts[2])
    head = re.sub(r'<link rel="(?:preload|canonical)"[^>]*>\n?|<meta property="og:[^>]*>\n?', "", head)
    head = head.replace('<link rel="stylesheet" href="../theme.css">', f'<meta name="robots" content="noindex">\n<style>{styles}</style>')
    for href, tag in own.items():
        head = re.sub(rf'<link rel="stylesheet" href="{re.escape(href)}"[^>]*>', lambda m: tag + (TOP / href).read_text(encoding="utf-8") + "</style>", head)
    head = re.sub(r'<link rel="stylesheet"[^>]*>\n?', "", head)
    said = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    tail = tail.replace('<script src="board.js" defer></script>', "<script>\n" + (TOP / "board.js").read_text(encoding="utf-8")
                        + "document.addEventListener('click', e => { if (e.target.closest?.('a[href=\"#\"]')) e.preventDefault(); });\n</script>")
    (OUT / "systems.html").write_text(f'{head}<script type="application/json" id="fronts">{said}</script>{tail}', encoding="utf-8")


def jpeg(png):
    im = Image.open(io.BytesIO(png)).convert("RGB")
    for quality in range(88, 20, -6):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        if buf.tell() < MOST:
            return buf.getvalue()
    raise SystemExit("a picture stays over the limit")


def pictures(names, port):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name in names:
            address, width, height, whole = PICTURES[name]
            phone = width < 700
            page = browser.new_page(viewport={"width": width, "height": height}, color_scheme="light", device_scale_factor=2 if phone else 1,
                                    has_touch=phone, is_mobile=phone, reduced_motion="reduce")
            page.goto(f"http://127.0.0.1:{port}/{address}")
            page.wait_for_timeout(1200)
            if not address:
                page.evaluate("document.getElementById('systems').scrollIntoView({ block: 'center' })")
            if "part=" in address:
                page.evaluate("scrollTo(0, 0)")
            if whole:
                page.evaluate("scrollTo(0, 900)")
                page.wait_for_timeout(500)
                page.evaluate("scrollTo(0, 0)")
            page.wait_for_timeout(300)
            (OUT / f"{name}.jpg").write_bytes(jpeg(page.screenshot(full_page=whole)))
            page.close()
        browser.close()


preview()
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
threading.Thread(target=server.serve_forever, daemon=True).start()
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(lambda i: pictures(list(PICTURES)[i::3], server.server_port), range(3)))
