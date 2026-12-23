"""Row R7: the brief's sheet, measured in Chromium by tools/sheet.py. Each rule fails on a fixture that breaks it
(tests/fixtures/sheet/fail-<rule>/) and passes on one that keeps it (pass/); on the built site, every brief keeps
every rule at the five widths (tests/_browser.py, WIDTHS): the cells in their order, the stats and the first shot above the
fold at 412 x 915, no cell over 640 px at 412 and a lead figure's at most 900, no blank area over 160 px at 1280 (the
tallest uncovered stretch of a cell's content box, at its top, in its middle or at its foot, and of each column set
beside another), no reading text under 14 px. The words read from the folder (at most 300) are counted
by tools/coverage.py.
Row X31: the rule band, on its fixtures (fail-band, fail-band-grid, pass-band) and on the built /method/ at 1024 to
2560 px in both themes: no content band holds a blank area over 160 px tall and a quarter of its width wide.

Skips, saying why, when Playwright or its Chromium is not installed.
"""
import pathlib
import os
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "sheet"
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import coverage  # noqa: E402
import sheet  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))
from _browser import WIDTHS  # noqa: E402
SITE_LESSONS = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8")).get("lessons", [])

CASES = sorted(d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists())
try:
    from playwright.sync_api import sync_playwright
    WHY = None
except ImportError:
    sync_playwright, WHY = None, "Playwright is not installed"
if not WHY and os.environ.get("BROWSER_TESTS") != "1":   # lean: browser tests on request only (tests/_browser.py)
    WHY = "browser tests run with BROWSER_TESTS=1"


def rules(measured, width):
    return {r for r, _ in sheet.findings(measured, width, sheet.viewport(width))}


class Words(unittest.TestCase):
    """At most 300 words (130 more with a lead figure) read from the folder on each brief (PLAN §7), counted by coverage.sheet_words: every word of
    the sheet but the fixed ones of the page (build.UI, viz.UI_WORDS) and the numbers round them, and a drawing's
    title and desc (not drawn)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_each_brief_within_its_words(self):
        counts = coverage.brief_words(ROOT, self.out)
        self.assertEqual(set(counts), set(CASES))
        for pid, n in counts.items():
            most = coverage.sheet_max_words(tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8")))
            self.assertLessEqual(n, most, f"{pid}: {n} words read from the folder")
            self.assertGreater(n, 150, pid)   # the count reads the folder's words, not nothing

    def test_the_count_on_fixtures(self):
        page = ('<div class="sheet" id="brief"><h2 class="sub">The calls that shaped it</h2><p>Four words of data.</p>'
                '<span class="value">6</span> <span class="word">parts</span><svg class="viz"><title>Title words '
                'hidden</title><desc>A long desc</desc><text>Me</text><text>Builder</text></svg>'
                '<span class="code"><span class="n">09</span> parts · <span class="n">6,256</span> words</span>'
                '<p>14 min</p></div><p>Outside the sheet entirely</p>')
        n, words = coverage.sheet_words(page)
        # a stat's value alone ("6") is read from the folder and counts (R7 fix); a number the page computes, in a
        # span.n ("09", "6,256"), does not
        self.assertEqual(words, ["Four", "words", "of", "data", "6", "Me", "Builder", "14", "min"])
        self.assertEqual(n, 9)
        over = '<div id="brief"><p>' + "word " * (coverage.SHEET_MAX_WORDS + 1) + "</p></div>"
        self.assertEqual(coverage.sheet_words(over)[0], coverage.SHEET_MAX_WORDS + 1)

    def test_coverage_fails_a_brief_over_its_words(self):
        import contextlib
        import io
        import shutil
        site = pathlib.Path(self.tmp.name) / "wordy"
        shutil.copytree(self.out, site)
        f = site / "work" / CASES[0] / "index.html"
        f.write_text(f.read_text(encoding="utf-8").replace('<div class="sheet" id="brief">', '<div class="sheet" id="brief"><p>'
                     + "padding " * 400 + "</p>", 1), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = coverage.main(["coverage.py", str(site)])
        self.assertEqual(code, 1)
        self.assertIn(f"OVER: {CASES[0]}'s brief", out.getvalue())


@unittest.skipIf(WHY, WHY or "")
class Fixtures(unittest.TestCase):
    """Each rule of tools/sheet.py fails on its fixture and on nothing else; the passing fixture keeps every rule."""

    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        try:
            cls.browser = cls.pw.chromium.launch()
        except Exception as e:
            cls.pw.stop()
            raise unittest.SkipTest(f"Chromium for Playwright is not installed ({str(e).splitlines()[0]})")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def found(self, case, widths=(412, 1280)):
        got = sheet.measure(FIX, [f"{case}/"], widths, browser=self.browser)
        return {w: sheet.findings(m, w, sheet.viewport(w)) for (_, w), m in got.items()}

    def test_pass(self):
        for w, f in self.found("pass", WIDTHS).items():
            self.assertEqual(f, [], w)

    def test_each_failing_fixture_breaks_its_rule(self):
        want = {"fail-blank": {1280: {"blank"}}, "fail-blank-mid": {1280: {"blank"}},
                "fail-blank-column": {1280: {"blank"}}, "fail-beside": {1280: {"beside"}},
                "fail-fold": {412: {"fold"}}, "fail-order": {412: {"order"},
                1280: {"order"}}, "fail-small": {412: {"small"}, 1280: {"small"}}, "fail-tall": {412: {"tall"}}}
        for case, by_width in want.items():
            with self.subTest(case=case):
                got = self.found(case)
                for w in (412, 1280):
                    self.assertEqual({r for r, _ in got[w]}, by_width.get(w, set()), f"{case} at {w}: {got[w]}")

    def test_each_tall_cell_is_named(self):
        """At 412 a lead figure's cell over LEAD_MAX and any other over CELL_MAX, each by its name."""
        said = [text.split()[0] for _, text in self.found("fail-tall", (412,))[412]]
        self.assertEqual(said, ["c-lead", "c-key"])

    def test_the_blank_is_the_room_under_the_last_line(self):
        """The room under the lowest text, image or drawing of a cell, to its padding, is blank: the shots' cell of
        fail-blank, beside a lead figure 400 px tall, holds about 400 - 150 (its image) - the heading; the lead
        figure's, full to its foot, holds only the gap under its heading (its 16 px margin and the line's half-leading)."""
        got = sheet.measure(FIX, ["fail-blank/"], (1280,), browser=self.browser)[("fail-blank/", 1280)]
        shots = next(c for c in got["cells"] if c["cls"] == "c-shots")
        lead = next(c for c in got["cells"] if c["cls"] == "c-lead")
        self.assertAlmostEqual(shots["height"], lead["height"], delta=1)
        self.assertGreater(shots["blank"], sheet.BLANK_MAX)
        self.assertLess(lead["blank"], 30)

    def test_a_gap_in_the_middle_of_a_cell_is_blank(self):
        """R7 fix: the blank is the tallest stretch of the content box that nothing covers, not only the room under the
        last line: fail-blank-mid's lead figure ends with its drawing, 200 px under its line."""
        got = sheet.measure(FIX, ["fail-blank-mid/"], (1280,), browser=self.browser)[("fail-blank-mid/", 1280)]
        lead = next(c for c in got["cells"] if c["cls"] == "c-lead")
        self.assertGreater(lead["blank"], sheet.BLANK_MAX)
        self.assertAlmostEqual(lead["blank"], 200, delta=8)
        self.assertEqual(lead["where"], "the cell")
        shots = next(c for c in got["cells"] if c["cls"] == "c-shots")
        self.assertLess(shots["blank"], sheet.BLANK_MAX)

    def test_band_fixtures(self):
        """Row X31: a drawing at its size in a wider band (fail-band) and a grid's empty last cell (fail-band-grid)
        each fail the rule band at every width of BAND_WIDTHS, only in the band that holds them; the drawing spanning
        its band over a full grid (pass-band) passes. The page's head (.hero), its title beside nothing, is not
        measured."""
        got = sheet.measure_bands(FIX, ["fail-band/", "fail-band-grid/", "pass-band/"], schemes=("light", "dark"),
                                  browser=self.browser)
        for (path, w, scheme), bands in got.items():
            with self.subTest(path=path, width=w, scheme=scheme):
                self.assertEqual([b["id"] for b in bands], ["loop", "limits"])
                found = sheet.band_findings(bands, w)
                want = {"fail-band/": ["#loop"], "fail-band-grid/": ["#limits"], "pass-band/": []}[path]
                self.assertEqual([d.split()[0] for _, d in found], want, found)
        self.assertEqual({w for _, w, _ in got}, set(sheet.BAND_WIDTHS))
        # the blank beside the drawing is the band's width less the drawing's 700 px, as tall as the drawing
        loop = got["fail-band/", 1280, "light"][0]
        self.assertAlmostEqual(loop["at"]["w"], 1200 - 700, delta=2 * sheet.BAND_STEP)
        self.assertGreater(loop["blank"], 500 - 2 * sheet.BAND_STEP)
        self.assertEqual(sheet.band_findings([], 1280), [("band", "no content band (main > .band:not(.hero)) on the page")])
        self.assertEqual(sheet.band_findings(got["fail-band/", 1280, "light"], 412), [])

    def test_a_shorter_column_beside_a_taller_one_is_blank(self):
        """R7 fix: a block beside another (a flex row, a grid's items) holds the room of the row they share: in
        fail-blank-column the line of What I took from it beside a drawing 250 px tall leaves its column blank under it, though the
        cell's lowest content is at its foot."""
        got = sheet.measure(FIX, ["fail-blank-column/"], (1280,), browser=self.browser)[("fail-blank-column/", 1280)]
        out = next(c for c in got["cells"] if c["cls"] == "c-learned")
        self.assertGreater(out["blank"], sheet.BLANK_MAX)
        self.assertEqual(out["where"], "the column p")


@unittest.skipIf(WHY, WHY or "")
class Site(unittest.TestCase):
    """The built briefs keep every rule at the five widths (tests/_browser.py, WIDTHS)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)
        cls.got = sheet.measure(cls.out, [f"work/{pid}/" for pid in CASES], WIDTHS)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_brief_keeps_every_rule(self):
        bad = [(path, w, f) for (path, w), m in self.got.items() for f in sheet.findings(m, w, sheet.viewport(w))]
        self.assertEqual(bad, [])

    def test_the_method_page_has_no_blank_band(self):
        """Row X31: /method/ at 1024, 1280, 1440, 1920 and 2560 px, light and dark: no content band holds a blank
        area over BLANK_MAX tall and BAND_SHARE of its width wide (the loop's ring spans its band, the limits fill
        their rows)."""
        got = sheet.measure_bands(self.out)
        self.assertEqual(len(got), len(sheet.BAND_WIDTHS) * 2)
        for (path, w, scheme), bands in got.items():
            # row T2d: Limits is gone; What the process learned is a band once site.toml has a lesson
            want = ["loop", "habits", "side-by-side"] + (["lessons"] if SITE_LESSONS else [])
            self.assertEqual([b["id"] for b in bands], want, (w, scheme))
            self.assertEqual(sheet.band_findings(bands, w), [], (w, scheme))

    def test_every_rule_measured_something(self):
        """No rule passes on nothing: every brief has its cells, a first shot, three key decisions."""
        for (path, w), m in self.got.items():
            names = {c["cls"].split()[0] for c in m["cells"]}
            texts = path == "work/pipeline/"   # row PF9: four texts, the drawing and the early results, no shots
            self.assertTrue(set(sheet.NEEDED) - ({"c-shots"} if texts else set()) <= names, f"{path} {w}")
            self.assertEqual(texts, "c-early" in names, f"{path} {w}")
            self.assertIn("c-learned", names, f"{path} {w}")
            self.assertEqual(m["firstShot"] is None, texts, f"{path} {w}")
            self.assertEqual(len(m["decisions"]), 3, f"{path} {w}")
        self.assertIn(412, {w for _, w in self.got})
        self.assertIn(1440, {w for _, w in self.got})   # lean: WIDTHS ends at 1440

    def test_the_cells_link_their_parts_of_the_deep_page(self):
        """Each key call its entry, the shots' count What I got, What I took from it its part, a lead figure its figure
        and How it was built: every href of the brief into deep/ lands on an id of the deep page."""
        import re
        for pid in CASES:
            brief = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            deep = (self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")
            ids = set(re.findall(r'\bid="([^"]+)"', deep))
            hrefs = re.findall(r'href="deep/#([^"]+)"', brief)
            case = tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            keys = [build.decision_id(case["decisions"], n) for n, d in enumerate(case["decisions"]) if d.get("key")]
            want = set(keys) | {"calls", "what-i-took"} | ({"early"} if case.get("early") else set())
            if (ROOT / "content" / pid / "shots").is_dir():
                want.add("what-i-got")
            lead = case.get("lead_figure")   # row P3: the lead figure's cell links its figure and its part
            if isinstance(lead, str) and lead != "loop":
                want |= {f"fig-{lead}", "how-it-was-built"}
            self.assertEqual(set(hrefs), want, pid)
            for h in hrefs:
                self.assertIn(h, ids, f"{pid}: deep/#{h} is dead")


if __name__ == "__main__":
    unittest.main()
