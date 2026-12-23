"""Row PF9: the pictures and the previews of this folder, from a built site.

    python3 tools/build.py && python3 docs/plans/pf9/pictures.py site     (Playwright and Pillow)

Pictures: home, pipeline (the brief) and pipeline-deep, whole page, at 390 and 1440 px, light and dark, each a JPEG under
500 kB. Previews: home.html, pipeline.html and pipeline-deep.html, each one file with its styles, fonts and pictures inside; its
links go nowhere, the Theme button and the folds work. Nothing here is read by the build."""
import base64
import functools
import http.server
import io
import mimetypes
import pathlib
import re
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

OUT, SITE = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1]).resolve()
PAGES = {"home": "", "pipeline": "work/pipeline/", "pipeline-deep": "work/pipeline/deep/"}
MOST = 500_000


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def jpeg(png):
    im = Image.open(io.BytesIO(png)).convert("RGB")
    for quality in range(88, 20, -6):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        if buf.tell() < MOST:
            return buf.getvalue()
    raise SystemExit("a picture stays over the limit")


def data_uri(path):
    kind = {".woff2": "font/woff2"}.get(path.suffix) or mimetypes.guess_type(path.name)[0]
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def preview(rel):
    folder = SITE / rel
    text = (folder / "index.html").read_text(encoding="utf-8")
    css = re.sub(r'url\(\s*["\']?(?!data:)([^"\')]+)["\']?\s*\)', lambda m: f'url("{data_uri(SITE / m.group(1))}")',
                 (SITE / "theme.css").read_text(encoding="utf-8"))
    text = re.sub(r'<link rel="(?:preload|canonical)"[^>]*>\n?|<meta property="og:[^>]*>\n?', "", text)
    text = re.sub(r'<link rel="stylesheet"[^>]*>', lambda m: f'<meta name="robots" content="noindex">\n<style>{css}</style>', text)
    text = re.sub(r'(<img src=")([^"]+)"', lambda m: f'{m.group(1)}{data_uri((folder / m.group(2)).resolve())}"', text)
    text = re.sub(r'(<a\b[^>]*?\shref=")[^"]*"', r'\1#"', text)
    return text.replace("</body>", '<script>document.addEventListener("click",function(e){if(e.target.closest("a"))'
                        'e.preventDefault()})</script>\n</body>')


for name, rel in PAGES.items():
    (OUT / f"{name}.html").write_text(preview(rel), encoding="utf-8")
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch()
    for scheme in ("light", "dark"):
        for width in (390, 1440):
            page = browser.new_page(viewport={"width": width, "height": 844 if width < 700 else 900}, color_scheme=scheme,
                                    device_scale_factor=2 if width < 700 else 1, reduced_motion="reduce")
            for name, rel in PAGES.items():
                page.goto(f"http://127.0.0.1:{server.server_port}/{rel}")
                page.evaluate("document.fonts.ready")
                page.evaluate("document.querySelectorAll('img').forEach(i => i.loading = 'eager')")
                page.wait_for_function("[...document.images].every(i => i.complete)")
                (OUT / f"{name}-{width}-{scheme}.jpg").write_bytes(jpeg(page.screenshot(full_page=True)))
            page.close()
    browser.close()
