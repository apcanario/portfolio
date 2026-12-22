"""The pictures of row PF5: /systems/ with the switchboard on, whole page, both looks, at 390 and 1440 px.

    python3 tests/_switchboard.py <site> && python3 docs/archive/2026-12-22-PF5/pictures.py <site> <folder>
"""
import functools
import http.server
import io
import pathlib
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


site, out = sys.argv[1], pathlib.Path(sys.argv[2])
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height, scale in ((390, 844, 1.5), (1440, 900, 1)):
        for look in ("esc", "ram"):
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/systems/?theme={look}")
            page.wait_for_selector("#themes[data-part]")
            page.evaluate("document.querySelector('.screens').scrollIntoView()")
            page.wait_for_timeout(700)
            page.evaluate("scrollTo(0, 0)")
            page.wait_for_timeout(300)
            shot = Image.open(io.BytesIO(page.screenshot(full_page=True))).convert("RGB")
            for quality in range(88, 20, -4):
                shot.save(out / f"systems-{look}-{width}.jpg", quality=quality, optimize=True, progressive=True)
                if (out / f"systems-{look}-{width}.jpg").stat().st_size < 295_000:
                    break
            print(look, width, shot.size, quality)
            page.close()
    browser.close()
