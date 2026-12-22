"""The pictures of this folder: home and /method/ of a built site, six widths, dark and light, each a JPEG under 300 kB
(a long page in parts: -1, -2 ... from the top).

    python3 tests/_home.py <site> && python3 docs/archive/2026-12-22-PF4/pictures.py <site>     (Playwright and Pillow)
"""
import functools
import http.server
import io
import pathlib
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

OUT, WIDTHS, MOST = pathlib.Path(__file__).resolve().parent, (390, 768, 1024, 1280, 1440, 1920), 300_000


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def parts(png):
    """The page as JPEGs under the limit: one, or as many equal parts, top to bottom, as its text needs to stay sharp."""
    im = Image.open(io.BytesIO(png)).convert("RGB")
    for count in range(1, 6):
        for quality in (75, 60, 45):
            out, high = [], -(-im.height // count)
            for n in range(count):
                buf = io.BytesIO()
                im.crop((0, n * high, im.width, min(im.height, (n + 1) * high))).save(buf, "JPEG", quality=quality, optimize=True,
                                                                                    progressive=True)
                out.append(buf.getvalue())
            if max(map(len, out)) < MOST:
                return out
    raise SystemExit("a picture stays over the limit")


for old in OUT.glob("*.jpg"):
    old.unlink()
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=sys.argv[1]))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch()
    for scheme in ("dark", "light"):
        for w in WIDTHS:
            page = browser.new_page(viewport={"width": w, "height": 844 if w < 700 else 900}, color_scheme=scheme,
                                    device_scale_factor=2 if w < 700 else 1, reduced_motion="reduce")
            for name, path in (("home", ""), ("method", "method/")):
                page.goto(f"http://127.0.0.1:{server.server_port}/{path}")
                page.evaluate("document.fonts.ready")
                page.evaluate("document.querySelectorAll('img').forEach(i => i.loading = 'eager')")
                page.wait_for_function("[...document.images].every(i => i.complete)")
                got = parts(page.screenshot(full_page=True))
                for n, data in enumerate(got, 1):
                    (OUT / f"{name}-{w}-{scheme}{f'-{n}' if len(got) > 1 else ''}.jpg").write_bytes(data)
            page.close()
    browser.close()
