"""Row PF5: /systems/ as the switchboard. The key is off in site.toml; these tests turn it on in a scratch build.

    python3 -m unittest tests.test_switchboard                  the pin, the pages, the weight
    BROWSER_TESTS=1 python3 -m unittest tests.test_switchboard  and the swap, the widths, no script
"""
import functools
import gzip
import http.server
import json
import pathlib
import re
import shutil
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _browser import CHROME  # noqa: E402
from _switchboard import ROOT, build, make, many, switchboard  # noqa: E402
import fetch  # noqa: E402

BUDGET = 150_000   # bytes of the first view of /systems/, without fonts, as the host sends them (gzip)
WIDTHS = ((390, 844), (768, 1024), (1024, 768), (1280, 800), (1440, 900), (1920, 1080))


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        cls.pages = make(cls.out)
        cls.top = cls.out / "systems"
        cls.looks = list(switchboard.pieces()["fronts"])
        cls.index = (cls.top / "index.html").read_text(encoding="utf-8")


class Pinned(unittest.TestCase):
    def copy(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return pathlib.Path(shutil.copytree(switchboard.VENDOR, pathlib.Path(tmp.name) / "ui"))

    def test_the_copy_is_the_pinned_one(self):
        switchboard.check_copy()
        self.assertEqual(fetch.ui_differs(switchboard.VENDOR), [])
        pin = build.load_toml(switchboard.VENDOR / "PIN.toml")
        self.assertRegex(pin["commit"], r"^[0-9a-f]{40}$")

    def test_a_changed_byte_a_missing_file_and_a_new_file_stop_the_build(self):
        def changed(ui):
            path = ui / "lib" / "core.js"
            path.write_bytes(path.read_bytes().replace(b"a", b"b", 1))
        for spoil in (changed, lambda ui: (ui / "gallery" / "board.js").unlink(), lambda ui: (ui / "lib" / "more.js").write_text("")):
            ui = self.copy()
            spoil(ui)
            self.assertEqual(len(fetch.ui_differs(ui)), 1)
            with self.assertRaisesRegex(RuntimeError, "not the pinned file"):
                switchboard.pieces(ui)

    def test_a_look_whose_case_is_not_a_source_stops_the_build(self):
        parts = switchboard.pieces()
        ui = self.copy()
        app = ui / "fronts" / "ram" / "app.toml"
        app.write_text('case = "nobody"\n' + app.read_text(encoding="utf-8"), encoding="utf-8")
        parts["folders"]["ram"] = ui / "fronts" / "ram"
        projects = [{"id": i} for i in ("esc", "ram")]
        with self.assertRaisesRegex(SystemExit, "nobody"):
            switchboard.looks_of(parts, ROOT, {}, projects, None)


class Pages(Site):
    def test_a_page_for_each_look_and_the_token_pages_of_the_rest(self):
        ids = {p.parent.name for p in self.pages}
        self.assertLessEqual({"systems", *self.looks}, ids)
        listed = re.findall(r'<h3><a href="([\w-]+)/">', self.index)
        self.assertTrue(listed)
        self.assertFalse(set(listed) & set(self.looks))
        for pid in listed:
            self.assertTrue((self.top / pid / "index.html").is_file())

    def test_the_first_look_is_in_the_page_and_each_switch_is_a_link(self):
        for path, up in ((self.top / "index.html", ""), *((self.top / n / "index.html", "../") for n in self.looks)):
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count('<template shadowrootmode="open">'), 1)
            self.assertEqual(re.findall(r'<a class="switch" href="([^"]+)"', text), [f"{up}{n}/" for n in self.looks])
            self.assertEqual(len(re.findall(r"<div data-cell=", text)), 12)
            self.assertEqual(text.count(f"<noscript><b>{switchboard.NEEDS}</b></noscript>"), 2)

    def test_every_live_element_is_dressed_once(self):
        for name in self.looks:
            front = switchboard.pieces()["fronts"][name]
            for part, bare in switchboard.pieces()["cells"].items():
                names = lambda text: sorted(re.findall(r'data-el="(\w+)"', text))
                self.assertEqual(names(switchboard.dress(bare, front["markup"][part])), names(bare), f"{name} {part}")

    def test_the_exception_is_these_files_and_no_more(self):
        good = ["../theme.css", "board.css"]
        text = "".join(f'<link rel="stylesheet" href="{s}">' for s in good) + '<script src="board.js" defer></script>'
        self.assertEqual(switchboard.held(text, "p", good, ["board.js"]), text)
        for bad in (text + '<link rel="stylesheet" href="more.css">', text + "<style>p{}</style>", text + '<p style="color:red">',
                    text + '<script src="more.js" defer></script>', text + "<script>1</script>"):
            with self.assertRaises(ValueError):
                switchboard.held(bad, "p", good, ["board.js"])
        with self.assertRaises(ValueError):   # and every other page keeps the rule
            build.only_stylesheet(self.top / "index.html")

    def test_what_a_page_names_is_there(self):
        for path in self.pages:
            text = path.read_text(encoding="utf-8")
            for ref in re.findall(r'(?:src|href)="([^"#?:]+)"', text):
                if re.search(r"\.\w+$", ref):
                    self.assertTrue((path.parent / ref).resolve().is_file(), f"{path}: {ref}")
        for css in self.top.glob("*/page.css"):
            for ref in re.findall(r"url\(([^)]+)\)", css.read_text(encoding="utf-8")):
                self.assertTrue((css.parent / ref).is_file(), ref)

    def test_the_library_text_is_the_keys_and_nothing_without_it(self):
        self.assertNotIn('id="library"', self.index)
        with tempfile.TemporaryDirectory() as tmp:
            make(tmp, library=["One text.", "And one more."])
            text = (pathlib.Path(tmp) / "systems" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<h2>Library</h2><p>One text.</p><p>And one more.</p>', text)

    def test_the_first_view_is_in_the_budget(self):
        first = self.looks[0]
        files = ["index.html", "../theme.css", "board.css", "grid.css", "board.js", *(f"{first}/{f}" for f in ("page.css", "look.css", "look.json"))]
        self.assertLessEqual(sum(len(gzip.compress((self.top / f).read_bytes())) for f in files), BUDGET)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@unittest.skipUnless(CHROME, "no Chromium, or BROWSER_TESTS is not 1")
class Browser(Site):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from playwright.sync_api import sync_playwright
        cls.nine = pathlib.Path(cls.tmp.name) / "nine"
        with mock.patch.object(switchboard, "check_copy"):
            make(cls.nine, vendor=many(pathlib.Path(cls.tmp.name) / "ui"))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=cls.tmp.name))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        cls.base = f"http://127.0.0.1:{server.server_address[1]}/"
        play = sync_playwright().start()
        cls.addClassCleanup(play.stop)
        cls.browser = play.chromium.launch(executable_path=CHROME)
        cls.addClassCleanup(cls.browser.close)

    def open(self, address="site/systems/", size=(390, 844), ready=True, **kw):
        context = self.browser.new_context(viewport={"width": size[0], "height": size[1]}, **kw)
        self.addCleanup(context.close)
        page = context.new_page()
        self.errors, self.asked = [], []
        page.on("pageerror", lambda e: self.errors.append(str(e)))
        page.on("response", lambda r: self.asked.append(r))
        page.add_init_script("window.moved=0;new PerformanceObserver(l=>{for(const e of l.getEntries())moved+=e.value}).observe({type:'layout-shift',buffered:true})")
        page.goto(self.base + address)
        if ready:
            page.wait_for_selector("#themes[data-part]")
        return page

    def look(self, page, name):
        page.click(f'#themes [value="{name}"]')
        page.wait_for_selector(f'#themes [value="{name}"][aria-checked="true"]')
        page.wait_for_timeout(80)

    CELLS = """() => [...document.getElementById('grid').shadowRoot.querySelectorAll('[data-item]')].concat(document.getElementById('app'))
        .map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.width, e.id ? 0 : r.height].map(Math.round) })"""

    def test_no_sideways_scroll_and_no_shift_between_looks_at_six_widths(self):
        for site in ("site", "nine"):
            for size in WIDTHS:
                with self.subTest(site=site, width=size[0]):
                    page = self.open(f"{site}/systems/", size)
                    self.assertEqual(page.evaluate("[...document.querySelectorAll('.switch')].filter(s => { const b = s.getBoundingClientRect();"
                                                   "return [...s.children, s].some(c => c.scrollWidth > c.clientWidth + 1 && c !== s) || s.scrollWidth > s.clientWidth"
                                                   "|| [...s.children].some(c => c.getBoundingClientRect().right > b.right + .5) }).map(s => s.value)"), [])
                    page.evaluate("document.fonts.ready")
                    page.wait_for_timeout(100)
                    self.assertLess(page.evaluate("moved"), .01)   # the site's own fonts come in, as on each page
                    page.evaluate("moved = 0")
                    before = page.evaluate(self.CELLS)
                    for name in (*self.looks[1:], self.looks[0]):
                        self.look(page, name)
                        self.assertEqual(page.evaluate(self.CELLS), before)
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), size[0])
                    self.assertEqual(page.evaluate("moved"), 0)
                    self.assertEqual(self.errors, [])

    def test_the_swap_keeps_the_nodes_and_brings_the_app(self):
        page = self.open(size=(1280, 800))
        page.evaluate("window.kept = document.getElementById('grid').shadowRoot.querySelector('#day')")
        page.fill("#day", "17")
        page.focus("#level")
        page.keyboard.press("ArrowRight")
        first, second = self.looks[:2]
        page.keyboard.press("2")   # a digit is a switch too
        page.wait_for_selector(f'#themes [value="{second}"][aria-checked="true"]')
        self.assertTrue(page.evaluate("kept.isConnected && kept.value === '17' && document.getElementById('grid').shadowRoot.activeElement.id === 'level'"))
        self.assertEqual(page.input_value("#level"), "71")
        self.assertEqual(page.inner_text("#app .r"), f"02 / {len(self.looks):02d}")
        self.assertIn(f"theme={second}", page.url)
        self.look(page, first)
        self.assertEqual(page.inner_text("#app .r"), f"01 / {len(self.looks):02d}")
        self.assertEqual(self.errors, [])

    def test_the_mode_the_address_and_the_sheet(self):
        second = self.looks[1]
        page = self.open(f"site/systems/?theme={second}&mode=dark")
        state = "() => [document.documentElement.dataset.theme, document.getElementById('grid').dataset.mode]"
        self.assertEqual(page.evaluate(state), ["dark", "dark"])
        self.assertEqual(page.get_attribute(f'#themes [value="{second}"]', "aria-checked"), "true")
        page.click("#mode")
        self.assertEqual(page.evaluate(state), ["light", "light"])
        page.click('#grid [data-el="opener"][data-opens]')
        page.click('#grid [data-el="next"]')   # the first look is not here yet: it loads, and the sheet stays open
        page.wait_for_selector(f'#themes [value="{self.looks[0]}"][aria-checked="true"]')
        self.assertTrue(page.evaluate("document.getElementById('grid').shadowRoot.querySelector('dialog').open"))
        self.assertEqual(self.errors, [])

    def test_a_look_loads_when_its_switch_is_touched_and_the_first_view_is_in_the_budget(self):
        for size in ((390, 844), (1440, 900), (1920, 1080)):
            page = self.open(size=size)
            page.wait_for_timeout(500)
            weight = sum(len(gzip.compress(r.body())) for r in self.asked if not r.url.endswith(".woff2"))
            self.assertLessEqual(weight, BUDGET)
            second = self.looks[1]
            self.assertFalse([r.url for r in self.asked if f"/{second}/" in r.url])
            page.hover(f'#themes [value="{second}"]')
            page.wait_for_timeout(500)
            got = {r.url.rsplit("/", 1)[-1] for r in self.asked if f"/{second}/" in r.url}
            self.assertLessEqual({"look.css", "look.json", "page.css"}, got)
            self.assertTrue(any(f.endswith(".woff2") for f in got))

    def test_the_last_switch_wins_and_a_look_that_does_not_come_leaves_the_board(self):
        first, second = self.looks[:2]
        page = self.open()
        held = []
        page.route(f"**/{second}/look.json", lambda r: held.append(r))
        page.click(f'#themes [value="{second}"]')
        page.wait_for_selector(f'#themes [value="{second}"][aria-busy]')
        page.click(f'#themes [value="{first}"]')
        self.assertEqual(page.locator("[aria-busy]").count(), 0)
        page.wait_for_timeout(100)
        for r in held:
            r.continue_()
        page.wait_for_timeout(900)
        self.assertEqual(page.get_attribute(f'#themes [value="{first}"]', "aria-checked"), "true")
        page = self.open()
        page.route(f"**/{second}/look.json", lambda r: r.abort())
        page.click(f'#themes [value="{second}"]')
        page.wait_for_timeout(400)
        self.assertEqual(page.locator("[aria-busy]").count(), 0)
        self.assertEqual(page.get_attribute(f'#themes [value="{first}"]', "aria-checked"), "true")
        page.click(f'#themes [value="{second}"]')
        page.wait_for_url(f"**/systems/{second}/")

    def test_the_switches_stay_in_view(self):
        for size in WIDTHS:
            page = self.open(size=size)
            page.evaluate("document.getElementById('foundations').scrollIntoView()")
            box = page.locator("#bar").bounding_box()
            self.assertGreaterEqual(box["y"], 0)
            self.assertLessEqual(box["y"] + box["height"], size[1])

    def test_with_no_script_the_grid_is_there_and_the_switches_are_links(self):
        page = self.open(ready=False, java_script_enabled=False)
        for part in ("button", "slider", "toast"):
            box = page.locator(f'#grid [data-item="{part}"]').bounding_box()
            self.assertGreater(min(box["width"], box["height"]), 100)
        self.assertEqual(page.locator("#grid .cap noscript b").count(), 2)
        page.click(f'a.switch[href="{self.looks[1]}/"]')
        page.wait_for_url(f"**/systems/{self.looks[1]}/")
        self.assertTrue(page.locator("#grid [data-el=button]").first.is_visible())
        self.assertTrue(page.locator("#foundations .chips").is_visible())

    def test_the_page_of_a_look_works_with_script(self):
        page = self.open(f"site/systems/{self.looks[1]}/", ready=False)
        page.click('#grid [data-part="tabs"] [value="week"]')
        self.assertTrue(page.locator("#grid #view-week").is_visible())
        page.click('#grid [data-opens]')
        self.assertTrue(page.locator("#grid dialog").is_visible())
        self.assertEqual(self.errors, [])


if __name__ == "__main__":
    unittest.main()
