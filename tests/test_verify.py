"""tools/verify.py: each rule fails on a small static site that breaks exactly that rule, and passes on one that
keeps it. Fixtures: tests/fixtures/verify/fail/<rule>-<case>/ and pass/<case>/. pass/all keeps every rule, with a
theme switch, an image, a scrolling diagram frame and a terrain that is still under reduced motion.

Skips, saying why, when Playwright or its Chromium is not installed.
"""
import pathlib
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

    def test_cli(self):
        import subprocess
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "verify.py"), str(FIX / "fail" / "hosts-stylesheet"),
                            "--widths", "360"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("hosts: stylesheet request to https://example.com/x.css (blocked)", r.stdout)


if __name__ == "__main__":
    unittest.main()
