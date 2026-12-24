"""Row METHOD-2: the map between the parts of /method/ (tools/route.py). The heights are true to the ground, a line
leaves one sheet where it enters the next, each word on it stands on the page, and it asks for no style of its own.
In the browser (BROWSER_TESTS=1): the sizes from 360 to 1440 px in both modes, less motion, no script, keys, sleep.

Standard library only: python3 -m unittest discover -s tests
"""
import functools
import gzip
import http.server
import pathlib
import re
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build  # noqa: E402
import contrast  # noqa: E402
import route  # noqa: E402
from _browser import CHROME  # noqa: E402
from test_theme import _polylines  # noqa: E402

THEME = contrast.theme_css(ROOT)
SITE = build.load_toml(ROOT / "site.toml")
SPEC = route.SPECS[SITE["method"]["route"]]
SHEETS = route.sheets(SITE["method"]["route"])
KINDS = (("narrow", "topo-n"), ("wide", "topo-w"))


@functools.lru_cache(maxsize=None)
def method_html():
    """/method/ alone: the whole site takes most of a minute."""
    projects = build.load_projects(ROOT / "content", SITE)
    with mock.patch.object(build, "HAS_SYSTEMS", True):
        return build.method_page(SITE, projects, build.hook("viz"))


def drawing(sheet, cls):
    return re.search(rf'<svg class="topo topo-route {cls}".*?</svg>', sheet, re.S).group(0)


class Map(unittest.TestCase):
    def test_a_sheet_before_each_part_and_one_after_the_last(self):
        order = re.findall(r'<(?:section|nav) class="band (story part|terrain-band route-band|ways)', method_html())
        self.assertEqual(order, ["terrain-band route-band", "story part"] * len(SITE["method"]["part"]) + ["terrain-band route-band", "ways"])

    def test_a_wrong_count_of_sheets_stops_the_build(self):
        with mock.patch.object(route, "sheets", lambda name: SHEETS[:-1]), self.assertRaisesRegex(SystemExit, "one more than the parts"):
            method_html.__wrapped__()

    def test_0_at_the_start_100_at_the_end_and_nothing_higher(self):
        for kind, _ in KINDS:
            d = SPEC[kind]
            f, tops = route.ground(d)
            (x0, y0), (x1, y1) = d["thread"][0][0], d["thread"][-1][-1]
            self.assertAlmostEqual(f(x0, y0), 0, places=6)
            self.assertAlmostEqual(f(x1, tops[-2] + y1), 100, places=6)
            top = max(f(x, y) for x in range(0, d["w"] + 1, 8) for y in range(0, tops[-1] + 1, 8))
            self.assertLess(top, 102, kind)   # the summit of the drawing: no contour stands over it

    def test_a_cut_idea_stops_under_the_route_and_the_drift_goes_down(self):
        for kind, _ in KINDS:
            d = SPEC[kind]
            f, tops = route.ground(d)
            leaves = f(d["thread"][0][-1][0], tops[1])
            self.assertGreaterEqual(len(d["cut"]), 3)
            for way in d["cut"]:
                self.assertLess(f(*way[-1]), leaves, (kind, way))
            i, way = d["drift"]
            h = [f(x, tops[i] + y) for x, y in route.curve(way)[1]]
            self.assertLess(min(h), h[0] - 5, kind)
            self.assertGreater(h[-1], min(h) + 5, kind)
            for end in (way[0], way[-1]):   # it leaves the route and comes back to it
                self.assertLess(min((x - end[0]) ** 2 + (y - end[1]) ** 2 for x, y in route.curve(d["thread"][i])[1]), 20, kind)

    def test_a_number_stands_on_the_contour_of_its_height(self):
        for kind, cls in KINDS:
            f, tops = route.ground(SPEC[kind])
            k = route.topo.LABEL_K[cls]
            for i, sheet in enumerate(SHEETS):
                got = re.findall(r'<g transform="translate\(([-\d.]+) ([-\d.]+)\)"><g class="lab"><rect[^>]*/><text class="m" x="0" y="0">(\d+)</text>', drawing(sheet, cls))
                self.assertTrue(got or i == 0, (kind, i))   # the first sheet has the 0 of the route
                for x, y, said in got:
                    w = route.topo._text_w(said, route.topo.TRACK) * k
                    self.assertAlmostEqual(f(float(x) + w / 2, tops[i] + float(y) - route.topo.CAP * k / 2), int(said), delta=1.2, msg=(kind, i))

    def test_the_lines_and_the_route_go_on_from_sheet_to_sheet(self):
        for kind, cls in KINDS:
            d = SPEC[kind]
            for a, b in zip(d["thread"], d["thread"][1:]):
                self.assertEqual(a[-1][0], b[0][0])
            self.assertEqual([t[-1][1] for t in d["thread"][:-1]], list(d["hs"][:-1]))
            def ends(svg, y):
                return sorted(round(p[0], 1) for path in re.findall(r'<path class="c(?: idx)?" d="([^"]+)"', svg)
                              for line in _polylines(path) for p in (line[0], line[-1]) if abs(p[1] - y) < .06)
            for i in range(len(SHEETS) - 1):
                up, down = ends(drawing(SHEETS[i], cls), d["hs"][i]), ends(drawing(SHEETS[i + 1], cls), 0)
                self.assertGreater(len(up), 3)
                self.assertEqual(up, down, (kind, i))

    def test_no_two_labels_meet_and_none_is_cropped_on_a_narrow_phone(self):
        for kind, cls in KINDS:
            k, w = route.topo.LABEL_K[cls], SPEC[kind]["w"]
            for i, sheet in enumerate(SHEETS):
                boxes = []
                for x, y, rx, ry, rw, rh in re.findall(r'translate\(([-\d.]+) ([-\d.]+)\)"><g class="lab"><rect class="[kv]b" x="([-\d.]+)" y="([-\d.]+)" width="([\d.]+)" height="([\d.]+)"', drawing(sheet, cls)):
                    x, y, rx, ry, rw, rh = map(float, (x, y, rx, ry, rw, rh))
                    boxes.append((x + rx * k, y + ry * k, x + (rx + rw) * k, y + (ry + rh) * k))
                side = (412 - 320) / 2 if cls == "topo-n" else 0
                for n, a in enumerate(boxes):
                    self.assertTrue(a[0] >= side and a[2] <= w - side and a[1] >= 0 and a[3] <= SPEC[kind]["hs"][i], (kind, i, a))
                    for b in boxes[n + 1:]:
                        self.assertFalse(route.topo._hits(a, b), (kind, i, a, b))

    def test_each_word_on_the_map_stands_in_the_page(self):
        page = re.sub(r"<section class=\"band terrain-band route-band.*?</section>", " ", method_html(), flags=re.S)
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page)).lower()
        words = {w.lower() for s in SHEETS for w in re.findall(r"<text[^>]*>([^<]+)</text>", s) if not w.isdigit()}
        self.assertGreater(len(words), 5)
        self.assertIn(SPEC["plate"], build.UI)
        for w in words:
            self.assertIn(w, text)

    def test_the_same_map_each_time_no_style_of_its_own_and_light(self):
        route._sheets.cache_clear()
        self.assertEqual(route.sheets("method"), SHEETS)
        whole = "".join(SHEETS)
        self.assertNotRegex(whole, r"style=|<style|<script|<animate|https?://(?!www\.w3\.org)")
        self.assertLessEqual(len(gzip.compress(whole.encode())), 40_000)

    def test_it_moves_only_when_motion_is_welcome(self):
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        for m in re.finditer(r"animation: route-(?:draw|walk)", css):
            self.assertIn("(prefers-reduced-motion: no-preference)", css[css.rindex("@media", 0, m.start()):m.start()])
        for rule in re.findall(r"animation: route-[^;]+;", css):
            self.assertNotIn("infinite", rule)


@unittest.skipUnless(CHROME, "browser tests: BROWSER_TESTS=1")
class Seen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright
        cls.tmp = tempfile.TemporaryDirectory()
        out = pathlib.Path(cls.tmp.name)
        (out / "method").mkdir()
        (out / "method/index.html").write_text(method_html(), encoding="utf-8")
        (out / "theme.css").write_text(contrast.theme_css(ROOT, lead=build.wants_lead_css(SITE)), encoding="utf-8")
        (out / "fonts").symlink_to(ROOT / "design/fonts")
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=str(out)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/method/"
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=CHROME)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def page(self, width=412, **kw):
        ctx = self.browser.new_context(viewport={"width": width, "height": 915 if width < 768 else 800}, **kw)
        self.addCleanup(ctx.close)
        page = ctx.new_page()
        page.goto(self.url)
        return page

    # how much of the route each sheet shows (1: all of it), and if its mark is seen
    DRAWN = """[...document.querySelectorAll('.route-band')].map(b => { const s = [...b.querySelectorAll('svg')].find(s => s.getBoundingClientRect().width);
      const t = getComputedStyle(s.querySelector('.thread')), w = getComputedStyle(s.querySelector('.walker'));
      return [t.strokeDasharray === 'none' ? 1 : 1 - parseFloat(t.strokeDashoffset), w.visibility === 'visible']; })"""

    def test_360_to_1440_both_modes(self):
        for width in (360, 412, 768, 1024, 1440):
            for mode in ("light", "dark"):
                page = self.page(width, color_scheme=mode, reduced_motion="reduce")
                with self.subTest(width=width, mode=mode):
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
                    small = page.evaluate("""[...document.querySelectorAll('.route-band svg')].filter(s => s.getBoundingClientRect().width).flatMap(s =>
                      [...s.querySelectorAll('text')].map(t => 9 * t.getCTM().a / s.getCTM().a * s.getBoundingClientRect().width / s.viewBox.baseVal.width))""")
                    self.assertGreater(len(small), 15)
                    self.assertGreaterEqual(min(small), 10.9)
                    self.assertEqual(page.evaluate("""[...document.querySelectorAll('.route-band')].filter(b => { const p = b.querySelector('.fig').getBoundingClientRect();
                      return [...b.querySelectorAll('svg text')].some(t => { const r = t.getBoundingClientRect(); return r.width && r.left < p.right && r.right > p.left && r.top < p.bottom && r.bottom > p.top; }); }).length"""), 0)

    def test_less_motion_and_no_scroll_timeline_show_the_whole_route(self):
        page = self.page(reduced_motion="reduce")
        self.assertEqual(page.evaluate(self.DRAWN), [[1, False]] * 4)
        self.assertEqual(page.evaluate("document.getAnimations().length"), 0)

    def test_no_script_is_the_same_page(self):
        page = self.page(java_script_enabled=False)
        self.assertEqual(page.locator(".route-band").count(), 4)
        self.assertTrue(page.locator(".route-band svg.topo-n .thread").first.is_visible())

    def test_the_route_goes_with_the_scroll_and_is_whole_at_the_end(self):
        for width in (412, 1440):
            page = self.page(width)
            page.wait_for_timeout(3200)
            got = page.evaluate(self.DRAWN)
            self.assertAlmostEqual(got[0][0], 1, places=2)
            self.assertLess(got[3][0], .05)
            page.evaluate("scrollTo(0, document.documentElement.scrollHeight)")
            page.wait_for_timeout(200)
            for drawn, _ in page.evaluate(self.DRAWN):
                self.assertGreater(drawn, .99, width)
            page.evaluate("scrollTo(0, 0)")
            page.wait_for_timeout(200)
            self.assertLess(page.evaluate(self.DRAWN)[3][0], .05)

    def test_it_sleeps_when_the_finger_is_still(self):
        page = self.page()
        page.wait_for_timeout(3200)
        busy = page.evaluate("""document.getAnimations().filter(a => a.effect.target.closest('.route-band') && a.timeline === document.timeline
          && a.playState === 'running').length""")
        self.assertEqual(busy, 0)
        page.evaluate("scrollTo(0, document.documentElement.scrollHeight)")   # row HUB: with the opening on /process/ a drawing is in sight at the top, and there its wires run
        self.assertEqual(page.evaluate("[...document.querySelectorAll('.part svg.viz')].filter(s => s.querySelector('.wire') && s.getBoundingClientRect().height && s.getBoundingClientRect().bottom > -innerHeight / 2).length"), 0)
        page.wait_for_timeout(500)
        cdp = page.context.new_cdp_session(page)
        cdp.send("Performance.enable")
        count = lambda: next(m["value"] for m in cdp.send("Performance.getMetrics")["metrics"] if m["name"] == "RecalcStyleCount")
        before = count()
        page.wait_for_timeout(1000)
        self.assertLess(count() - before, 10, "no wire of a drawing out of sight runs")

    def test_a_sleeping_drawing_keeps_its_height(self):
        for width in (360, 1440):
            page = self.page(width)
            asleep = page.evaluate("document.documentElement.scrollHeight")
            page.add_style_tag(content=".part svg.viz { content-visibility: visible !important; }")
            self.assertEqual(page.evaluate("document.documentElement.scrollHeight"), asleep, width)

    def test_the_map_is_no_stop_for_the_keys(self):
        page = self.page()
        self.assertEqual(page.evaluate("document.querySelectorAll('.route-band :is(a, button, [tabindex])').length"), 0)
        self.assertEqual(page.evaluate("[...document.querySelectorAll('.route-band svg')].filter(s => s.getAttribute('aria-hidden') !== 'true').length"), 2)


if __name__ == "__main__":
    unittest.main()
