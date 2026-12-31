"""Rows R7 and PF-37: the page of a project, measured in Chromium by tools/sheet.py. Each rule fails on a fixture that breaks it
(tests/fixtures/sheet/fail-<rule>/) and passes on one that keeps it (pass/); on the built site every page keeps every rule at each width: its
parts in the order of the drawing, the name, the line and the button above the fold at 412 x 915, no one thing taller than a phone's screen, no blank
area over 160 px at 1280, no reading text under 14 px, nothing that scrolls sideways but the row of the screens. The words of a page are
counted by tools/coverage.py.

Skips, saying why, when Playwright or its Chromium is not installed.
"""
import os
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "sheet"
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import project  # noqa: E402
import sheet  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))

try:
    from playwright.sync_api import sync_playwright
    WHY = None
except ImportError:
    sync_playwright, WHY = None, "Playwright is not installed"
if not WHY and os.environ.get("BROWSER_TESTS") != "1":   # lean: browser tests on request only (tests/_browser.py)
    WHY = "browser tests run with BROWSER_TESTS=1"
WIDTHS = (320, 360, 390, 412, 768, 820, 1023, 1024, 1190, 1280, 1319, 1320, 1440)   # the phones, both ends of each layout, and the fold's and the blank areas' own


@unittest.skipIf(WHY, WHY or "")
class Fixtures(unittest.TestCase):
    """Each rule of tools/sheet.py fails on its fixture and on nothing else; the passing fixture keeps every rule."""

    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.addClassCleanup(cls.pw.stop)
        cls.browser = cls.pw.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def found(self, case, widths=(412, 1280)):
        got = sheet.measure(FIX, [f"{case}/"], widths, browser=self.browser)
        return {w: sheet.findings(m, w, sheet.viewport(w)) for (_, w), m in got.items()}

    def test_pass(self):
        for w, f in self.found("pass", WIDTHS).items():
            self.assertEqual(f, [], w)

    def test_each_failing_fixture_breaks_its_rule(self):
        both = lambda rule: {412: {rule}, 1280: {rule}}
        want = {"fail-order": both("order"), "fail-order-missing": both("order"), "fail-fold": {412: {"fold"}}, "fail-tall": {412: {"tall"}},
                "fail-blank": {1280: {"blank"}}, "fail-blank-foot": {1280: {"blank"}}, "fail-beside": {1280: {"beside"}},
                "fail-small": both("small"), "fail-cut": both("cut"), "fail-sideways": both("sideways"), "fail-sideways-box": both("sideways")}
        self.assertEqual({*want, "pass"}, {d.name for d in FIX.iterdir()})
        for case, by_width in want.items():
            with self.subTest(case=case):
                got = self.found(case)
                for w in (412, 1280):
                    self.assertEqual({r for r, _ in got[w]}, by_width.get(w, set()), f"{case} at {w}: {got[w]}")


@unittest.skipIf(WHY, WHY or "")
class Site(unittest.TestCase):
    """The built pages keep every rule at every width."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = pathlib.Path(tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)
        cls.pages = project.load(ROOT / "content")
        cls.got = sheet.measure(cls.out, [f"work/{i}/" for i in cls.pages], WIDTHS)

    def test_every_page_keeps_every_rule(self):
        bad = [(path, w, f) for (path, w), m in self.got.items() for f in sheet.findings(m, w, sheet.viewport(w))]
        self.assertEqual(bad, [])

    def test_every_rule_measured_something(self):
        """No rule passes on nothing: the measure read each page there is, its steps, its screens, its calls and its details."""
        self.assertEqual(sheet.pages(self.out), sorted(f"work/{i}/" for i in self.pages))
        for (path, w), m in self.got.items():
            p = self.pages[path.split("/")[1]]
            details = len(p["built"]["detail"])   # closed on a phone, they have no height
            self.assertEqual(len(m["items"]), len(p["strategy"]["part"]) + len(p["screens"]["item"]) + len(p["shaped"]) + details, path)
            self.assertEqual(sum(x["height"] > 0 for x in m["items"]), len(m["items"]) - (details if w < 768 else 0), f"{path} {w}")
            self.assertEqual(set(m["first"]), {"h1", ".line"} | ({".go"} if "go" in p else set()), path)
            self.assertEqual(len(m["beside"]), 2, path)
        self.assertGreater(sum(len(m["cut"]) for m in self.got.values()), len(self.got) / 2)   # most pictures have a name in letters


if __name__ == "__main__":
    unittest.main()
