"""tools/verify.py: each rule fails on a small static site that breaks exactly that rule, and passes on one that
keeps it. Fixtures: tests/fixtures/verify/fail/<rule>-<case>/ and pass/<case>/. pass/all keeps every rule, with a
theme switch, an image, a scrolling diagram frame and a terrain that is still under reduced motion.

Skips, saying why, when Playwright or its Chromium is not installed.
"""
import pathlib
import os
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "verify"
sys.path.insert(0, str(ROOT / "tools"))
import verify  # noqa: E402

WHY = None
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    WHY = "Playwright is not installed: pip install playwright; python3 -m playwright install --with-deps chromium"
if not WHY and os.environ.get("BROWSER_TESTS") != "1":   # lean: browser tests on request only (tests/_browser.py)
    WHY = "browser tests run with BROWSER_TESTS=1"


@unittest.skipIf(WHY, WHY or "")
class Verify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        try:
            cls.browser = cls.pw.chromium.launch()
        except Exception as e:
            cls.pw.stop()
            raise unittest.SkipTest(f"Chromium for Playwright is not installed: python3 -m playwright install "
                                    f"--with-deps chromium ({str(e).splitlines()[0]})")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def run_on(self, site, widths=(360, 1280)):
        # a fixture's allow-empty.txt names the rules that have nothing to examine on it, by design
        allow = (site / "allow-empty.txt").read_text().split() if (site / "allow-empty.txt").exists() else ()
        fails, _ = verify.run(site, widths=widths, browser=self.browser, allow_empty=allow)
        return fails

    def test_fail_fixtures_break_exactly_their_rule(self):
        cases = sorted((FIX / "fail").iterdir())
        self.assertEqual({c.name.split("-")[0] for c in cases}, set(verify.RULES))
        for case in cases:
            with self.subTest(case=case.name):
                rule = case.name.split("-")[0]
                fails = self.run_on(case)
                self.assertEqual({f["rule"] for f in fails}, {rule}, [f"{f['rule']}: {f['detail']}" for f in fails])

    def test_pass_fixtures(self):
        for case in sorted((FIX / "pass").iterdir()):
            with self.subTest(case=case.name):
                fails = self.run_on(case)
                self.assertEqual(fails, [], case.name)

    def test_all_widths_and_both_themes(self):
        fails, _ = verify.run(FIX / "pass" / "all", browser=self.browser)
        self.assertEqual(fails, [])
        fails, _ = verify.run(FIX / "fail" / "contrast-switch-only", browser=self.browser)
        self.assertEqual({(f["width"], f["theme"], f["via"]) for f in fails},
                         {(w, "dark", "switch") for w in verify.WIDTHS})

    def test_no_rule_passes_on_nothing(self):
        examined = {}
        fails, _ = verify.run(FIX / "pass" / "all", widths=(360,), themes=("light",), browser=self.browser,
                              examined=examined)
        self.assertEqual(fails, [])
        self.assertEqual({r for r, n in examined.items() if n > 0}, set(verify.RULES), examined)
        fails = self.run_on(FIX / "fail" / "images-none")
        self.assertEqual([(f["page"], f["via"]) for f in fails], [("*", "run")])
        self.assertIn("examined nothing", fails[0]["detail"])

    def test_motion_is_measured_from_a_fresh_reduced_context(self):
        """The page that reads the preference once at load is still for a reader who prefers reduced motion; the
        canvas loop that ignores it moves between the screenshots, which no style or animation list shows."""
        self.assertEqual(self.run_on(FIX / "pass" / "motion-reads-at-load", widths=(360,)), [])
        fails = self.run_on(FIX / "fail" / "motion-raf-canvas", widths=(360,))
        self.assertTrue(fails and all("screenshots" in f["detail"] for f in fails), fails)

    def test_static_hosts(self):
        for name, what in (("hosts-preconnect", "<link rel=preconnect> loads https://fonts.example.com"),
                           ("hosts-form-action", "<form action> loads https://other.example/send"),
                           ("hosts-css-unused", "url() loads https://example.com/x.png")):
            with self.subTest(name=name):
                fails = self.run_on(FIX / "fail" / name, widths=(360,))
                self.assertTrue(any(f["via"] == "static" and what in f["detail"] for f in fails),
                                [f["detail"] for f in fails])
        self.assertEqual(verify.static_hosts(FIX / "pass" / "hosts-plain-link")[0], [])

    def test_measure_and_small(self):
        """Row R2: a paragraph of reading text whose line passes 80 characters fails only where the screen lets it (not
        at 360 px); one held to a measure passes. Text under 11 px fails, an SVG label too when its drawing is scaled
        down; a minimum the site's theme.css names (`@min 9px .fine`) holds instead for what it names."""
        fails = self.run_on(FIX / "fail" / "measure-long")
        self.assertEqual({f["width"] for f in fails}, {1280})
        self.assertIn("characters", fails[0]["detail"])
        fails = self.run_on(FIX / "fail" / "small-svg-scaled", widths=(360,))
        self.assertTrue(fails and all("PEAK" in f["detail"] for f in fails), fails)
        self.assertEqual(verify.named_minimums(FIX / "pass" / "small-named"), [(9.0, ".fine")])
        self.assertEqual(verify.named_minimums(FIX / "pass" / "all"), [])

    def test_scroll_frames_and_collide(self):
        """Row R2 (fix): a table that scrolls sideways inside an undeclared box fails overflow, though the page itself is
        no wider than the screen; the same box named in theme.css (`@scroll .table`) passes. A wrapped headline whose
        accent (the Á of CANÁRIO) meets the R of the line above fails collide; the same name at a full line pitch
        passes."""
        fails = self.run_on(FIX / "fail" / "overflow-table-scroller")
        self.assertTrue(fails and all("not a declared scroll frame" in f["detail"] for f in fails), fails)
        self.assertEqual(verify.scroll_frames(FIX / "pass" / "overflow-table-declared"), [".table"])
        self.assertEqual(verify.scroll_frames(FIX / "pass" / "all"), [])
        self.assertEqual(self.run_on(FIX / "pass" / "overflow-table-declared"), [])
        fails = self.run_on(FIX / "fail" / "collide-accent")
        self.assertTrue(fails and all('"\u00c1"' in f["detail"] and '"R"' in f["detail"] for f in fails),
                        [f["detail"] for f in fails])
        self.assertEqual(self.run_on(FIX / "pass" / "collide-clear"), [])

    def test_declared_line_clamp(self):
        """Row R10, rule clipped: a paragraph cut to two lines by a line clamp fails, naming the clamp; the same paragraph
        named in theme.css (`@clamp .cut`) passes, and only a selector named there is read."""
        fails = self.run_on(FIX / "fail" / "clipped-clamp-undeclared")
        self.assertTrue(fails and all("is cut by a line clamp" in f["detail"] for f in fails), fails)
        self.assertEqual(verify.clamp_boxes(FIX / "pass" / "clipped-clamp-declared"), [".cut"])
        self.assertEqual(verify.clamp_boxes(FIX / "pass" / "all"), [])
        self.assertEqual(self.run_on(FIX / "pass" / "clipped-clamp-declared"), [])

    def test_chain_height_and_labels(self):
        """Row R6, rule diagram: a chain past viz.CHAIN_MAX_H units fails, naming its height; the eight-role chain of
        groovebox's length passes at 320 px; the same chain drawn smaller than its units (labels under 11 px) fails
        diagram, naming the label, and small with it."""
        fails = self.run_on(FIX / "fail" / "diagram-chain-tall", widths=(320, 1280))
        self.assertTrue(fails and all(f"over {verify.CHAIN_MAX_H}" in f["detail"] for f in fails), fails)
        self.assertEqual(self.run_on(FIX / "pass" / "diagram-chain", widths=(320, 412, 1280)), [])
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            site = pathlib.Path(tmp) / "s"
            shutil.copytree(FIX / "pass" / "diagram-chain", site)
            f = site / "index.html"
            f.write_text(f.read_text().replace("</style>", "figure.diagram svg { width: 200px; }</style>", 1))
            fails = self.run_on(site, widths=(320,))
            self.assertEqual({x["rule"] for x in fails}, {"diagram", "small"}, fails)
            self.assertTrue(any('the label "Me"' in x["detail"] for x in fails if x["rule"] == "diagram"), fails)

    def test_folded_content_is_measured_open(self):
        """Row R8: a drawing folded in a closed <details> is passed over as it loads (not drawn) and measured once every
        <details> is opened: too wide for a frame that does not scroll, it fails diagram, saying "(details open)"; the
        same fold with a frame that scrolls passes."""
        fails = self.run_on(FIX / "fail" / "diagram-folded", widths=(360,))
        self.assertTrue(fails and all(f["detail"].endswith("(details open)") for f in fails), fails)
        self.assertEqual({f["rule"] for f in fails}, {"diagram"})
        self.assertEqual(self.run_on(FIX / "pass" / "diagram-folded", widths=(360, 1280)), [])

    def test_a_closed_details_box_is_measured_closed(self):
        """R8 review: folded() began its search at the element itself, so a closed <details> passed over its own box
        in the first pass (overflow, rhythm). The box of a closed <details> is drawn: a closed one that scrolls
        sideways fails overflow as it loads, not only once opened."""
        fails = self.run_on(FIX / "fail" / "overflow-details-closed", widths=(360,))
        self.assertEqual({f["rule"] for f in fails}, {"overflow"}, fails)
        self.assertTrue(any(not f["detail"].endswith("(details open)") for f in fails), fails)

    def test_parallel_workers_agree(self):
        """Without a browser of the caller's, run() deals the pages and widths to workers of their own; the result is
        the one the single browser gives."""
        one, _ = verify.run(FIX / "fail" / "measure-long", widths=(360, 1280), browser=self.browser)
        import concurrent.futures   # run() starts Playwright of its own: off this thread, which already runs one
        with concurrent.futures.ThreadPoolExecutor(1) as ex:
            many, _ = ex.submit(verify.run, FIX / "fail" / "measure-long", widths=(360, 1280), workers=2).result()
        key = lambda f: (f["page"], f["width"], f["theme"], f["via"], f["rule"], f["detail"])
        self.assertEqual(sorted(map(key, one)), sorted(map(key, many)))

    def test_cli(self):
        import subprocess
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "verify.py"), str(FIX / "fail" / "hosts-stylesheet"),
                            "--widths", "360"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("hosts: stylesheet request to https://example.com/x.css (blocked)", r.stdout)


if __name__ == "__main__":
    unittest.main()
