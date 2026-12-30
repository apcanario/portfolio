"""Row STACK: /stack/ is the texts of content/stack/page.toml, each held to its ledger; the page needs no script; it is reached
from /process/, /method/ and /about/ and not from the bar; without its folder nothing of it is left.

Standard library only, but the two browser tests: python3 -m unittest discover -s tests
"""
import functools
import http.server
import json
import pathlib
import re
import shutil
import sys
import tempfile
import threading
import tomllib
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build  # noqa: E402
import check  # noqa: E402
import coverage  # noqa: E402
import topo  # noqa: E402
import viz  # noqa: E402
from _browser import CHROME  # noqa: E402
from test_coverage import Texts, allowed, corpus_strings  # noqa: E402
from test_pages import build_in, read  # noqa: E402
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

FOLDER = ROOT / "content" / "stack"
PAGE = tomllib.loads((FOLDER / "page.toml").read_text(encoding="utf-8"))
SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))


def seen(html):
    return coverage.norm(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|title|desc)\b.*?</\1>", " ", html, flags=re.S)))


class Stack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)
        cls.html = read(cls.out, "stack/")
        cls.text = seen(cls.html)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_text_of_the_record_is_on_the_page_and_no_source_is(self):
        said = [PAGE["title"], PAGE["opening"]]
        for part in PAGE["part"]:
            said += [part["title"], part.get("lead", ""), part.get("note", "")]
            for stage in part.get("stages", []):
                said += [stage[k] for k in ("title", "does", "hands")]
                for x in stage["tools"]:
                    said += [x.get(k, "") for k in ("name", "use", "where", "why", "lost", "before", "keep")]
                    self.assertNotIn(coverage.norm(x["source"]), self.text)
            for x in part.get("facts", []) + part.get("folds", []) + part.get("numbers", []):
                said += [x.get(k, "") for k in ("label", "title", "value", "text")]
                self.assertNotIn(coverage.norm(x["source"]), self.text)
        for t in filter(None, said):
            self.assertIn(seen(build.inline(t)), self.text)
        self.assertEqual(re.findall(r'<section class="band story part" id="([\w-]+)"', self.html), [p["id"] for p in PAGE["part"]])

    def test_nothing_else_is_on_the_page(self):
        names = [str(v) for f in ROOT.glob("content/*/case.toml") for k, v in tomllib.loads(f.read_text(encoding="utf-8")).items() if k in ("name", "kind")]
        parts = [*corpus_strings(PAGE), *corpus_strings(json.loads((FOLDER / "diagrams" / "layers.json").read_text(encoding="utf-8"))), *names, SITE["title"]]
        ui = {coverage.norm(s) for s in build.UI} | {coverage.norm(w) for w in viz.UI_WORDS} | {coverage.norm(SITE["title"])}
        p = Texts()
        p.feed(self.html)
        self.assertEqual([n for _, n in p.out if not allowed(n, "\n".join(coverage.plain(x) for x in parts), ui)], [])

    def test_the_map_has_a_peak_for_each_stage_as_high_as_it_has_tools(self):
        """Its peaks stand in the order of the work and link the stages under the map; the number on a peak is that of
        the tools that open there. Both drawings, the phone's and the wide one."""
        stages = [s for part in PAGE["part"] for s in part.get("stages", [])]
        want = [(f"#stage-{s['id']}", str(len(s["tools"]))) for s in stages]
        for cls in ("topo-n", "topo-w"):
            svg = re.search(rf'<svg class="topo topo-ridge {cls}".*?</svg>', self.html, re.S).group(0)
            self.assertEqual(re.findall(r'<a class="pk" href="([^"]+)".*?<text class="v"[^>]*>(\d+)</text>', svg, re.S), want, cls)
        for s in stages:
            li = re.search(rf'<li id="stage-{s["id"]}">.*?</li>', self.html, re.S).group(0)
            self.assertEqual(re.findall(r'<details class="tool"><summary>(.*?)</summary>', li), [build.esc(x["name"]) for x in s["tools"]])
            self.assertNotIn("<details class=\"tool\" open", li)

    def test_a_higher_peak_has_more_tools(self):
        import ridge
        at = {}
        with mock.patch.object(topo, "_lines", lambda peaks, *a, **k: at.setdefault(len(at), [p[2] for p in peaks[:3]]) and ([], [], "")):
            for size, cls in ((ridge.NARROW, "topo-n"), (ridge.WIDE, "topo-w")):
                ridge.one([("a", "A", 2), ("b", "B", 7), ("c", "C", 4)], size, cls)
        for a, b, c in at.values():
            self.assertLess(a, c)
            self.assertLess(c, b)

    def test_the_labels_of_the_map_stay_on_a_phone_of_320_px(self):
        import ridge
        svg = re.search(r'<svg class="topo topo-ridge topo-n".*?</svg>', self.html, re.S).group(0)
        boxes = [tuple(map(float, m)) for m in re.findall(r'<rect class="[kv]b" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg)]
        self.assertTrue(boxes)
        for x, y, w, h in boxes:
            self.assertGreaterEqual(x, ridge.SEEN)
            self.assertLessEqual(x + w, ridge.NARROW[0] - ridge.SEEN)
            self.assertLessEqual(y + h, ridge.NARROW[1])

    def test_no_sentence_claims_what_the_page_shows(self):
        self.assertNotRegex(self.text, r"\b(?:dominion|master(?:y|ed)?|experts?|expertise|proficien\w+|passionate|skilled)\b")

    def test_the_projects_link_their_pages(self):
        by_id = {p["id"]: p for p in build.load_projects(ROOT / "content", SITE)}
        rows = re.findall(r'<ul class="among">(.*?)</ul>', self.html, re.S)
        want = [x["projects"] for part in PAGE["part"] for x in part.get("facts", []) if x.get("projects")]
        self.assertEqual(len(rows), len(want))
        for row, ids in zip(rows, want):
            self.assertEqual(re.findall(r'href="([^"]+)"', row), [build.SITE_REPO if i == "site" else "../" + by_id[i]["href"] for i in ids])

    def test_reached_from_method_process_and_the_home_and_not_from_the_bar(self):
        self.assertIn('<a href="../stack/">Stack</a>', re.search(r'<nav class="band ways".*?</nav>', read(self.out, "method/"), re.S).group(0))
        for path, way in (("process/", "../stack/"), ("", "stack/")):   # row PF-36: the list on /about/ is out
            self.assertRegex(read(self.out, path), rf'<li[^>]*><a href="{way}"><h\d>Stack</h\d>')
        for path in ("", "method/", "stack/"):
            self.assertNotIn("stack/", re.search(r'<nav class="bar-nav".*?</nav>', read(self.out, path)).group(0))
        for way in ("../method/", "../systems/"):
            self.assertIn(f'<li><a href="{way}">', self.html)

    def test_plain_without_a_script(self):
        self.assertIn('<div class="pull" hidden>', self.html)            # the slider waits for the script
        self.assertNotRegex(self.html, r'<g class="layer"[^>]*transform')   # and the drawing stands apart

    def test_no_store_is_named_and_no_project_is_counted(self):
        self.assertNotRegex(self.text, r"\b(?:google play|play store|app store)\b")
        self.assertNotRegex(self.text, r"\b(?:\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) projects\b")

    def test_a_project_that_is_left_out_stops_no_build(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(topo, "home_terrain", lambda projects: ""):   # minutes for a new set
            _, out = build_in(tmp, content_edit=lambda c: shutil.rmtree(c / "esc"))
            self.assertNotIn("work/esc/", read(out, "stack/"))

    def test_without_the_folder_nothing_is_left_of_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, content_edit=lambda c: shutil.rmtree(c / "stack"))
            self.assertFalse((out / "stack").exists())
            for path in ("", "process/", "method/", "about/"):   # row HUB: its row and its place in the switch go too
                self.assertNotIn("stack/", read(out, path))


class Record(unittest.TestCase):
    """tools/check.py on a copy of the folder: as it is, it passes; each planted fault is found."""

    def rules(self, edit=None, drop=None):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "stack"
            shutil.copytree(FOLDER, folder)
            if drop:
                (folder / drop).unlink()
            if edit:
                f = folder / edit[0]
                text = f.read_text(encoding="utf-8")
                self.assertIn(edit[1], text)
                f.write_text(text.replace(edit[1], edit[2], 1), encoding="utf-8")
            return {i["rule"] for i in check.check_folder(folder, sources=check.source_ids(ROOT / "sources.toml")).errors()}

    def test_the_folder_passes(self):
        self.assertEqual(self.rules(), set())

    def test_each_fault_is_found(self):
        for edit, rule in ((("page.toml", "145 kB", "146 kB"), "ledger.fact"), (("diagrams/layers.json", "about 210", "about 310"), "ledger.fact"),
                           (("page.toml", '["rdr", "rlx"]', '["rdr", "rlxx"]'), "page.project"), (("page.toml", 'drawing = "layers"', 'drawing = "nope"'), "page.shape"),
                           (("page.toml", 'title = "Desktop"', ""), "page.shape"), (("page.toml", 'use = "Keep an app', 'uses = "Keep an app'), "page.shape"), (("page.toml", "https://github.com", "http://github.com"), "link.https"),
                           (("diagrams/layers.json", '"label": "Idea"', '"name": "Idea"'), "diagram.shape"), (("page.toml", "opening = ", "opening "), "toml.parse")):
            with self.subTest(edit[1]):
                self.assertIn(rule, self.rules(edit))
        self.assertIn("ledger.missing", self.rules(drop="ledger.jsonl"))


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class Finger(unittest.TestCase):
    """The drawing in a browser: a slider, a tap and a finger that goes sideways take it apart; less motion, no motion."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        _, out = build_in(cls.tmp.name)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(out)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/stack/"
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=CHROME)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def page(self, **kw):
        ctx = self.browser.new_context(viewport={"width": 412, "height": 900}, **kw)
        self.addCleanup(ctx.close)
        p = ctx.new_page()
        p.goto(self.url)
        return p

    TOP = "() => document.querySelector('#fig-layers .viz-n .layer:last-child').getBoundingClientRect().top - document.querySelector('#fig-layers .viz-n').getBoundingClientRect().top"

    def test_together_and_apart(self):
        p = self.page(reduced_motion="reduce")
        apart = p.evaluate(self.TOP)
        p.locator(".pull input").fill("0")
        shut = p.evaluate(self.TOP)
        self.assertGreater(shut, apart + 100)
        p.locator("#fig-layers .frame").click()
        self.assertAlmostEqual(p.evaluate(self.TOP), apart, delta=1)   # at once: less motion
        box = p.locator("#fig-layers .frame").bounding_box()
        p.mouse.move(box["x"] + 250, box["y"] + 100)
        p.mouse.down()
        p.mouse.move(box["x"] + 50, box["y"] + 104, steps=4)
        p.mouse.up()
        self.assertAlmostEqual(p.evaluate(self.TOP), shut, delta=1)

    def test_it_opens_once_when_it_comes_into_view(self):
        p = self.page(reduced_motion="no-preference")
        p.locator("#fig-layers").scroll_into_view_if_needed()
        p.wait_for_function("document.querySelector('.pull input').value === '100' && document.querySelector('.layer').hasAttribute('transform')")
        self.assertAlmostEqual(p.evaluate(self.TOP), self.page(reduced_motion="reduce").evaluate(self.TOP), delta=1)

    def test_whole_without_a_script(self):
        p = self.page(java_script_enabled=False)
        self.assertFalse(p.locator(".pull").is_visible())
        self.assertTrue(p.locator("#fig-layers .viz-n").is_visible())


if __name__ == "__main__":
    unittest.main()
