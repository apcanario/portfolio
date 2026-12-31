"""Tests for row PF-14: the text of every drawing, as it stands on the screen.

A drawing is an <svg> with <text> in it. Its text has a size of its own, and then the drawing is scaled (viewBox, zoom,
the label groups' `scale`), so the size in the CSS is not the size a person reads. Chrome measures it here, after all of it,
on every page of the built site at seven widths: no text under 11 px, none cut, none on another, nothing sideways.
The old addresses of armory's documentation (systems/library/) lead away and are left out, as in verify.spec.ts.

DRAWINGS_SITE=<folder> measures a site that is already built; DRAWINGS_LIST=1 prints the list of the drawings.
python3 -m unittest discover -s tests   (BROWSER_TESTS=1)
"""
import functools
import http.server
import os
import pathlib
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
from _browser import CHROME, smaller  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

WIDTHS = (360, 390, 1024, 1180, 1280, 1440, 1920)   # the row's three, the narrowest desktop, the narrowest lead column, and the two that draw larger
NOT_OURS = "systems/library/"

# Each shown drawing with text: its smallest text on the screen, and what is wrong with it.
# A text's size on the screen is its font size times what its box grew by from the drawing's units (getBBox) to the
# screen (getBoundingClientRect), which counts viewBox, zoom and transforms alike. Its ink box is the line box less the
# room a line has over and under the letters.
PROBE = r"""named => {
  const out = [], W = document.documentElement.clientWidth;
  for (const s of document.querySelectorAll('svg')) {
    if (s.ownerSVGElement) continue;
    const R = s.getBoundingClientRect(), wrong = [], ink = [];
    let least = Infinity, said = '', floor = 11;
    if (!R.width) continue;
    // what a label may not leave: the drawing, the screen, and each box round it that cuts or scrolls (what is to be
    // scrolled to is not seen, and nothing says that there is more)
    // A drawing of tools/process.py cuts nothing: a long word may stand in the margin beside it, by 8 px at the most. The
    // row of the screens of a project is made to scroll, and its cards are seen to go on (row PF-37)
    const hang = getComputedStyle(s).overflow === 'visible' ? 8 : 0, row = s.closest('.flow > ol');
    let L = Math.max(R.left - hang, row ? -1e6 : 0), r = Math.min(R.right + hang, row ? 1e6 : W), T = R.top, B = R.bottom;
    for (let e = s.parentElement; e && e !== row; e = e.parentElement) {
      const cs = getComputedStyle(e), b = e.getBoundingClientRect();
      if (cs.overflowX !== 'visible') { L = Math.max(L, b.left); r = Math.min(r, b.right); }
      if (cs.overflowY !== 'visible') { T = Math.max(T, b.top); B = Math.min(B, b.bottom); }
    }
    for (const t of s.querySelectorAll('text')) {
      const b = t.getBoundingClientRect(), u = t.getBBox(), cs = getComputedStyle(t), said_ = t.textContent.trim();
      if (!said_ || !b.width || cs.visibility === 'hidden') continue;
      const m = t.getScreenCTM(), up = Math.abs(m.b) > Math.abs(m.a);   // a word that stands up: the back of a book (row PF-38)
      const px = parseFloat(cs.fontSize) * (up ? b.width : b.height) / u.height;
      const may = Math.min(11, ...(named || []).filter(([, q]) => t.matches(q)).map(([n]) => n));   // theme.css, @min
      if (px - may < least - floor) { least = px; said = said_; floor = may; }
      const mid = up ? (b.left + b.right) / 2 : (b.top + b.bottom) / 2, i = {said: said_, l: b.left, r: b.right, t: b.top, b: b.bottom, [up ? 'l' : 't']: mid - px * .36, [up ? 'r' : 'b']: mid + px * .36};
      if (i.l < L - .5 || i.r > r + .5 || i.t < T - .5 || i.b > B + .5) wrong.push(`"${said_}" is cut or leaves the drawing`);
      for (const o of ink) if (i.l < o.r - .5 && o.l < i.r - .5 && i.t < o.b - .5 && o.t < i.b - .5) wrong.push(`"${said_}" lies on "${o.said}"`);
      ink.push(i);
    }
    if (ink.length) out.push({drawing: s.getAttribute('class') || '', least, said, floor, n: ink.length, wrong});
  }
  return {out, sideways: document.documentElement.scrollWidth - W};
}"""


def pages(site):
    """Every page of the built site but the library's and those that only send the browser on."""
    for f in sorted(site.rglob("*.html")):
        path = f.relative_to(site).as_posix()
        if not path.startswith(NOT_OURS) and 'http-equiv="refresh"' not in f.read_text(encoding="utf-8"):
            yield path


@unittest.skipIf(sync_playwright is None or not CHROME, "needs Playwright and Chrome")
class Drawings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.environ.get("DRAWINGS_SITE"):
            cls.site = pathlib.Path(os.environ["DRAWINGS_SITE"]).resolve()
        else:
            tmp = tempfile.TemporaryDirectory()
            cls.addClassCleanup(tmp.cleanup)
            cls.site = pathlib.Path(tmp.name) / "site"
            build.build(root=ROOT, out=cls.site)
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=str(cls.site)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        cls.addClassCleanup(srv.server_close)
        cls.addClassCleanup(srv.shutdown)
        cls.url = f"http://127.0.0.1:{srv.server_address[1]}/"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=CHROME)
        cls.addClassCleanup(cls.browser.close)

    def tab(self, width):
        ctx = self.browser.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce")
        self.addCleanup(ctx.close)
        return ctx.new_page()

    def test_every_text_is_whole_apart_and_eleven_px_on_the_screen(self):
        drawn = {w: 0 for w in WIDTHS}
        for width in WIDTHS:
            page = self.tab(width)
            for path in pages(self.site):
                page.goto(self.url + path)
                page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
                page.evaluate("document.fonts.ready.then(() => true)")
                got = page.evaluate(PROBE, smaller(self.site))
                with self.subTest(page=path, width=width):
                    self.assertLessEqual(got["sideways"], 0, "the page scrolls sideways")
                for d in got["out"]:
                    drawn[width] += 1
                    if os.environ.get("DRAWINGS_LIST"):
                        print(f"{path}\t{d['drawing']}\t{width}\t{d['least']:.2f}\t{d['n']}")
                    with self.subTest(page=path, width=width, drawing=d["drawing"]):
                        self.assertGreaterEqual(d["least"], d["floor"] - .01, d["said"])
                        self.assertEqual(d["wrong"], [])
        self.assertGreater(min(drawn.values()), 0, drawn)
        self.assertEqual(len(set(drawn.values())), 1, f"each width shows the same drawings: {drawn}")

    def test_the_probe_sees_each_fault(self):
        """Its own proof: a drawing scaled down by its viewBox, one label on another, one cut, and one that is right."""
        svg = '<svg class="{}" viewBox="0 0 700 100" style="width:{}px;display:block"><g font-size="12" font-family="monospace">{}</g></svg>'
        one, two = '<text x="10" y="40">one</text>', '<text x="14" y="42">two</text>'
        page = self.tab(1280)
        page.set_content(svg.format("good", 700, one) + svg.format("small", 420, one) + svg.format("met", 700, one + two)
                         + svg.format("cut", 700, '<text x="690" y="40">one</text>'))
        got = {d["drawing"]: d for d in page.evaluate(PROBE)["out"]}
        self.assertAlmostEqual(got["good"]["least"], 12, places=1)
        self.assertEqual(got["good"]["wrong"], [])
        self.assertAlmostEqual(got["small"]["least"], 7.2, places=1)
        self.assertEqual(got["met"]["wrong"], ['"two" lies on "one"'])
        self.assertEqual(got["cut"]["wrong"], ['"one" is cut or leaves the drawing'])


if __name__ == "__main__":
    unittest.main()
