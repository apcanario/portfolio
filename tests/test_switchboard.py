"""Rows PF5 and PF10: /systems/ as the switchboard, in a scratch build of its own pages.

    python3 -m unittest tests.test_switchboard                  the pin, the pages, the weight
    BROWSER_TESTS=1 python3 -m unittest tests.test_switchboard  and the swap, the widths, no script
"""
import functools
import gzip
import http.server
import io
import json
import pathlib
import re
import shutil
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _browser import CHROME  # noqa: E402
from _switchboard import ROOT, build, make, switchboard  # noqa: E402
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
        cls.board = switchboard.kit().read(switchboard.VENDOR, check=False)
        cls.looks = list(cls.board.looks)
        cls.apps = [n for n, k in cls.board.looks.items() if not k.invented]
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
                switchboard.kit(ui)

    def test_a_look_whose_case_is_not_a_source_stops_the_build(self):
        board = switchboard.kit().read(switchboard.VENDOR, check=False)
        projects = [{"id": k.app["case"]} for k in board.looks.values() if "case" in k.app]
        self.assertIsNone(switchboard.looks_of(board, ROOT, projects)["portfolio"])   # the site has no case of itself
        board.looks["ram"].app["case"] = "nobody"
        with self.assertRaisesRegex(SystemExit, "nobody"):
            switchboard.looks_of(board, ROOT, projects)

    def test_the_board_has_the_parts_that_every_look_draws_and_no_other(self):
        lib, order = switchboard.VENDOR / "lib", json.loads((switchboard.VENDOR / "gallery" / "board.json").read_text(encoding="utf-8"))
        waits = {n for names in json.loads((lib / "undrawn.json").read_text(encoding="utf-8"))["looks"].values() for n in names}
        for f in (switchboard.VENDOR / "each").glob("*.json"):   # since 0.6.0 a component can have a file of its own, and stand in neither list
            own = json.loads(f.read_text(encoding="utf-8"))
            order["desk"][f.stem] = own["word"]
            waits |= {f.stem} if own.get("undrawn") else set()
        board = switchboard.kit().read(switchboard.VENDOR, check=False)
        self.assertEqual([*board.form], [n for n in (*order["form"], *order["desk"]) if n not in waits])
        for name, k in board.looks.items():
            self.assertLessEqual({*board.bare, *board.form}, set(k.markup), name)

    def test_the_kit_leaves_no_name_and_no_path_behind(self):
        """Another copy can be loaded after it, and must not get a file of this one (board_each.py and board_base.py came with 0.6.0)."""
        left = lambda: [n for n in sys.modules if n.startswith("board_")]  # noqa: E731
        for n in left():   # of a test before this one
            sys.modules.pop(n)
        path = list(sys.path)
        switchboard.kit()
        self.assertEqual(left(), [])
        self.assertEqual(sys.path, path)

    def test_every_look_of_the_copy_draws_every_instrument(self):
        board = switchboard.kit().read(switchboard.VENDOR, check=False)
        self.assertGreater(len(board.played), 0)
        for name, k in board.looks.items():
            self.assertEqual(list(k.played), list(board.played), name)


class Script(unittest.TestCase):
    def test_only_the_comments_that_have_lines_of_their_own_go(self):
        js = "// one\nconst a = 'x'; // stays\n  /* two\n     lines */\n/** three */\nconst b = `\n// text\n`;\n    // four\nconst c = 1 / 2;\n"
        self.assertEqual(switchboard.uncommented(js), "const a = 'x'; // stays\nconst b = `\n// text\n`;\nconst c = 1 / 2;\n")


    def test_a_look_keeps_each_drawing_that_names_a_part_or_a_tile_of_the_site(self):
        css = "a{}/*part:*/b{}/*part:slider sheet*/c{}/*part:month*/d{}/*form*//*part:text-field form*/e{}/*part:form*/f{}"
        self.assertEqual(switchboard.used(css, {"slider", "text-field"}), "a{}/*part:*/b{}/*part:slider sheet*/c{}/*part:month*/d{}/*form*//*part:text-field form*/e{}")

    def test_the_board_in_two_files_is_the_whole_board(self):
        kit = switchboard.kit()
        board = kit.read(switchboard.VENDOR, check=False)
        soon, late = switchboard.halves(kit, board)
        one, two, every = (switchboard.modules(x) for x in (soon, late, kit.script(board)))
        self.assertEqual([*one, *two], sorted(every, key=lambda n: n in two))
        self.assertGreater(len(late), len(soon))


class Pages(Site):
    def test_a_page_for_each_look_and_the_old_address_of_an_app(self):
        ids = {p.parent.name for p in self.pages}
        self.assertLessEqual({"systems", "wado-ryu", *self.looks}, ids)

    def test_the_first_look_is_in_the_page_and_each_switch_is_a_link(self):
        for path, up in ((self.top / "index.html", ""), *((self.top / n / "index.html", "../") for n in self.looks)):
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count('<template shadowrootmode="open">'), 1)   # one root for the parts of all groups
            self.assertEqual(re.findall(r'<a class="switch" href="([^"]+)"', text), [f"{up}{n}/" for n in self.looks])
            self.assertEqual(text.count("<noscript><b>needs JavaScript</b></noscript>"), 2)

    def group_of(self, name):
        """The group that the contract of a part says, read here and not with the board: a tile that is no part (text-field) is one of its first part."""
        lib = switchboard.VENDOR / "lib"
        bare = self.board.bare.get(name) or self.board.played.get(name) or self.board.form[name]["bare"]
        part = name if name in self.board.bare else re.search(r'data-part="([\w-]+)"', bare)[1]
        return next(json.loads(f.read_text(encoding="utf-8"))["group"] for f in (lib / "parts" / f"{part}.json", lib / "instruments" / f"{part}.json") if f.exists())

    def test_every_part_of_the_board_is_on_the_page_once_in_the_group_that_its_contract_says(self):
        words = json.loads((switchboard.VENDOR / "lib" / "groups.json").read_text(encoding="utf-8"))
        tiles, played = [*self.board.bare, *self.board.form], [*self.board.played]
        for name in ("", *self.looks):   # the page of one look has no script for the parts that the board's script puts in: they are not there
            text, every = (self.top / name / "index.html").read_text(encoding="utf-8"), tiles if name else tiles + played
            shadow, light = re.search(r'<template shadowrootmode="open">(.*?)</template>(.*?)<div id="under"', text, re.S).groups()
            stands = {g: re.findall(r'<div data-cell="([\w-]+)"', inside) for g, inside in re.findall(r'<section data-board-group="([\w-]+)"(.*?)</section>', shadow, re.S)}
            for g, inside in re.findall(r'<div class="played"[^>]* slot="played-([\w-]+)"[^>]*>(.*?)</div>', light, re.S):
                stands[g] += re.findall(r'<h3 class="played-cap" slot="([\w-]+)"', inside)
            self.assertEqual(sorted(n for g in stands.values() for n in g), sorted(every), name)
            self.assertEqual({n: g for g, names in stands.items() for n in names}, {n: self.group_of(n) for n in every}, name)
            self.assertEqual(sorted(re.findall(r'<h3 class="(?:played-)?cap" slot="([\w-]+)"', light)), sorted(every), name)   # and each has its name one time
            self.assertEqual(re.findall(r'<div class="group" id="group-[\w-]+"[^>]*><h2>([^<]+)</h2>', light), [w for g, w in words.items() if g in stands], name)
            self.assertIn("slider", stands["inputs"])
        self.assertNotRegex(self.index, r"<h[23][^>]*>(?:Instruments|Form)</h")

    def test_the_frame_of_a_still_page_has_the_mode_of_its_tiles(self):
        for name in self.looks:
            text = (self.top / name / "index.html").read_text(encoding="utf-8")
            self.assertEqual({re.search(r'<html [^>]*data-theme="(\w+)"', text)[1]}, set(re.findall(r'<div id="grid" data-first data-groups data-mode="(\w+)"', text)), name)

    def test_the_parts_that_the_board_puts_in_are_on_the_board_alone_and_silent(self):
        self.assertEqual(sorted(re.findall(r'<h3 class="played-cap" slot="([\w-]+)"', self.index)), sorted(self.board.played))
        self.assertEqual(re.findall(r'<button class="sound" type="button" aria-pressed="(\w+)">', self.index), ["false"] * 3)   # at the inputs, at the music, and beside the way back from one part
        for name in self.looks:
            self.assertNotRegex((self.top / name / "index.html").read_text(encoding="utf-8"), 'class="(?:played|played-cap|sound)"')

    def test_two_groups_and_only_an_app_has_a_way_to_it(self):
        groups = re.findall(r'<div class="looks" role="group" aria-label="([^"]+)">(.*?)</div>', self.index, re.S)
        self.assertEqual([g for g, _ in groups], ["Apps", "Playground systems"])
        self.assertEqual(re.findall(r'data-value="([\w-]+)"', groups[1][1]), [n for n in self.looks if n not in self.apps])
        for name in self.looks:
            text = (self.top / name / "index.html").read_text(encoding="utf-8")
            ways = re.search(r'<ul class="links" id="ways"[^>]*>(.*?)</ul>', text)[1]
            # an app may have no public address (its case says so): then it has no Live link, and its case is there
            case = self.board.looks[name].app.get("case")
            live = build.load_toml(ROOT / "content" / case / "case.toml").get("links", {}).get("live") if case else True
            self.assertEqual("Live" in ways, name in self.apps and bool(live), name)
            self.assertEqual(">Case<" in ways, bool(case), name)
            self.assertEqual('id="app"' in text, name in self.apps and name != "portfolio", name)
            self.assertNotRegex(re.sub(r"<[^>]+>", " ", text), r"(?i)\binvented\b|new for the gallery")

    def test_every_look_has_its_foundations_with_no_style_attribute(self):
        for name in self.looks:
            under = json.loads((self.top / name / "look.json").read_text(encoding="utf-8"))["under"]
            self.assertNotRegex(under, r"\sstyle=")
            css = (self.top / name / "page.css").read_text(encoding="utf-8")
            used = set(re.findall(r'class="(?:[\w-]+ )*(x\d+)"', under))
            self.assertGreater(len(used), 5, name)
            self.assertEqual(used, set(re.findall(rf"\.f-{name} \.(x\d+)\{{", css)), name)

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
        for text in build.load_toml(ROOT / "site.toml")["switchboard"]["library"]:
            self.assertIn(build.inline(text), self.index)   # none since row PF-ARMORY
        with tempfile.TemporaryDirectory() as tmp:
            make(tmp, library=[], public=False)   # public, the band has the ways to the documentation (tests/test_library.py)
            self.assertNotRegex((pathlib.Path(tmp) / "systems" / "index.html").read_text(encoding="utf-8"), 'id="(?:library|told)"')
        with tempfile.TemporaryDirectory() as tmp:
            make(tmp, library=["One text.", "And one more."])
            text = (pathlib.Path(tmp) / "systems" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<h2>Library</h2><p>One text.</p><p>And one more.</p>', text)

    def test_the_style_sheet_of_a_look_has_the_drawings_of_all_its_tiles(self):
        tiles = {*self.board.bare, *self.board.form, *self.board.played}
        with tempfile.TemporaryDirectory() as tmp:
            switchboard.kit().write_files(self.board, pathlib.Path(tmp), {n: "" for n in self.looks})
            for name in self.looks:
                whole, here = (re.findall(r"/\*part:([\w -]+)\*/", (folder / name / "look.css").read_text(encoding="utf-8")) for folder in (pathlib.Path(tmp), self.top))
                self.assertEqual([n for n in here if tiles & {*n.split()}], [n for n in whole if tiles & {*n.split()}], name)

    def test_the_first_view_is_in_the_budget(self):
        first = self.looks[0]
        files = ["index.html", "../theme.css", "board.css", "grid.css", "board.js", *(f"{first}/{f}" for f in ("page.css", "look.css", "look.json", "instruments.js"))]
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
        # one thing moves by design: the dot of 7 px that travels in the busy button of rcl. It alone does not count: no larger thing, and nothing outside that tile
        page.add_init_script("""window.moved = 0; new PerformanceObserver(l => { for (const e of l.getEntries()) {
            const tile = document.getElementById('grid')?.shadowRoot?.querySelector('[data-item="form-buttons"]')?.getBoundingClientRect();
            const dot = r => tile && r.width <= 8 && r.height <= 8 && r.left >= tile.left && r.right <= tile.right && r.top >= tile.top && r.bottom <= tile.bottom;
            if (!e.sources.length || !e.sources.every(s => dot(s.previousRect) && dot(s.currentRect))) moved += e.value; } }).observe({ type: 'layout-shift', buffered: true })""")
        page.goto(self.base + address)
        if ready:
            page.wait_for_selector("#themes [aria-checked=true]")
        return page

    def look(self, page, name):
        page.click(f'#themes [value="{name}"]')
        page.wait_for_selector(f'#themes [value="{name}"][aria-checked="true"]')
        page.wait_for_timeout(80)

    CELLS = """() => [...document.getElementById('grid').shadowRoot.querySelectorAll('[data-item]')].concat([...document.querySelectorAll('.group, .played')], ['jumps', 'library', 'bar'].map(id => document.getElementById(id)))
        .map(e => { const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.width, e.id ? 0 : r.height].map(Math.round) })"""

    def test_no_sideways_scroll_and_no_shift_between_looks_at_six_widths(self):
        for size in WIDTHS:
            with self.subTest(width=size[0]):
                page = self.open(size=size)
                self.assertEqual(page.evaluate("[...document.querySelectorAll('.switch')].filter(s => { const b = s.getBoundingClientRect();"
                                               "return [...s.children].some(c => c.scrollWidth > c.clientWidth + 1 || c.getBoundingClientRect().right > b.right + .5) || s.scrollWidth > s.clientWidth"
                                               "}).map(s => s.value)"), [])
                page.evaluate("document.fonts.ready")
                page.wait_for_timeout(100)
                self.assertLess(page.evaluate("moved"), .01)   # the site's own fonts come in, as on each page
                page.evaluate("moved = 0")
                before = page.evaluate(self.CELLS)
                for name in (*self.looks[1:], self.looks[0]):
                    self.look(page, name)
                    self.assertEqual(page.evaluate(self.CELLS), before, name)
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), size[0])
                self.assertEqual(page.evaluate("moved"), 0)
                self.assertEqual(self.errors, [])

    def test_the_grid_takes_the_width(self):
        for size in WIDTHS:
            page = self.open(size=size)
            box = page.evaluate("(() => { const r = document.getElementById('grid').shadowRoot.querySelector('[data-board]').getBoundingClientRect(); return [r.left, innerWidth - r.right] })()")
            self.assertLessEqual(max(box), 64, size)

    def test_one_part_in_all_looks_and_the_way_back(self):
        for size in ((390, 844), (1440, 900)):
            page = self.open(size=size)
            page.click('.cap[slot="slider"] .name')
            page.wait_for_function("n => document.querySelectorAll('#compare-list .one').length === n && [...document.querySelectorAll('#compare-list .one')].every(o => o.shadowRoot.querySelector('[data-part=slider]'))", arg=len(self.looks))
            self.assertFalse(page.locator("#grid").is_visible())
            self.assertIn("part=slider", page.url)
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), size[0])
            self.assertEqual(page.locator(".group:visible, .played:visible, #jumps:visible").count(), 0)
            page.click('#compare-list .name[value="scifi"]')
            page.wait_for_selector('#themes [value="scifi"][aria-checked="true"]')
            self.assertTrue(page.locator("#grid").is_visible())
            self.assertFalse(page.locator("#compare").is_visible())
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
        page.wait_for_function("n => document.querySelector('#foundations .r').textContent === n", arg=second)
        live = page.get_attribute("#ways .live a", "href")
        self.assertIn(live, (self.top / second / "index.html").read_text(encoding="utf-8"))
        self.assertIn(f"theme={second}", page.url)
        self.look(page, first)
        page.wait_for_function("n => document.querySelector('#foundations .r').textContent === n", arg=first)
        self.assertNotEqual(page.get_attribute("#ways .live a", "href"), live)
        self.look(page, "minimal")
        self.assertEqual(page.locator("#ways a:visible").count(), 0)
        self.assertEqual(self.errors, [])

    def test_an_app_with_no_public_address_keeps_its_name_beside_its_case(self):
        page = self.open()
        self.look(page, "rcl")
        self.assertEqual(page.inner_text("#of"), "rcl")
        self.assertEqual(page.eval_on_selector_all("#ways li:not([hidden]) a", "a => a.map(x => x.getAttribute('href'))"), ["../work/rcl/"])

    def test_the_mode_the_address_and_the_sheet(self):
        second = self.looks[1]
        page = self.open(f"site/systems/?theme={second}&mode=dark")
        state = "() => [document.documentElement.dataset.theme, document.getElementById('grid').dataset.mode]"
        self.assertEqual(page.evaluate(state), ["dark", "dark"])
        self.assertEqual(page.get_attribute(f'#themes [value="{second}"]', "aria-checked"), "true")
        page.click("#mode")
        self.assertEqual(page.evaluate(state), ["light", "light"])
        page.click('#grid [data-el="opener"][data-opens]')
        page.click('#grid [data-el="next"]')   # that look is not here yet: it loads, and the sheet stays open
        page.wait_for_selector(f'#themes [value="{self.looks[2]}"][aria-checked="true"]')
        self.assertTrue(page.evaluate("document.getElementById('grid').shadowRoot.querySelector('dialog').open"))
        self.assertEqual(self.errors, [])

    def test_an_address_with_a_part_keeps_its_mode(self):
        for mode in ("light", "dark"):
            page = self.open(f"site/systems/?theme=ram&mode={mode}&part=button")
            page.wait_for_selector('#themes [value="ram"][aria-checked="true"]')
            page.wait_for_timeout(100)
            self.assertEqual(page.evaluate("[document.documentElement.dataset.theme, document.querySelector('#compare-list .one').dataset.mode]"), [mode, mode])
            self.assertIn(f"mode={mode}", page.url)

    def test_no_other_look_is_seen_before_the_one_in_the_address(self):
        page = self.open("site/systems/?theme=wado", ready=False)
        page.goto("about:blank")
        held = []
        page.route("**/wado/look.json", lambda r: held.append(r))
        page.goto(self.base + "site/systems/?theme=wado")
        page.wait_for_selector("#themes[data-part]")
        page.wait_for_timeout(200)
        state = "() => [getComputedStyle(document.getElementById('grid')).opacity, document.documentElement.dataset.theme]"
        self.assertEqual(page.evaluate(state), ["0", "light"])
        for r in held:
            r.continue_()
        page.wait_for_selector('#themes [value="wado"][aria-checked="true"]')
        self.assertEqual(page.evaluate(state), ["1", "light"])

    def test_a_reader_at_the_foundations_stays_there(self):
        for size in ((390, 844), (1440, 900)):
            page = self.open(size=size)
            page.evaluate("document.getElementById('foundations').scrollIntoView()")
            page.wait_for_timeout(300)
            top = lambda: page.evaluate("Math.round(document.getElementById('foundations').getBoundingClientRect().top)")
            before = top()
            for name in ("minimal", "wado", "esc"):
                self.look(page, name)
                page.wait_for_function("n => document.querySelector('#foundations .r').textContent === n", arg=name)
                page.wait_for_timeout(100)
                self.assertLessEqual(abs(top() - before), 2, name)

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
        self.assertEqual(page.locator("#themes [aria-busy]").count(), 0)
        page.wait_for_timeout(100)
        for r in held:
            r.continue_()
        page.wait_for_timeout(900)
        self.assertEqual(page.get_attribute(f'#themes [value="{first}"]', "aria-checked"), "true")
        page = self.open()
        page.route(f"**/{second}/look.json", lambda r: r.abort())
        page.click(f'#themes [value="{second}"]')
        page.wait_for_timeout(400)
        self.assertEqual(page.locator("#themes [aria-busy]").count(), 0)
        self.assertEqual(page.get_attribute(f'#themes [value="{first}"]', "aria-checked"), "true")
        self.assertIn(second, page.inner_text("#said"))   # it says so, and a second press asks again
        page.unroute(f"**/{second}/look.json")
        self.look(page, second)

    def test_a_name_that_is_pressed_before_its_file_is_here_opens_when_it_comes(self):
        # 912 px high, not 844: where Space Mono does not draw and the font in its place is wide, the ways of the library take one more row. In 844 px the name is then under the bar (693 against 689), and the click itself scrolls the page
        page = self.open(size=(390, 912))
        held = []   # of the first part: what is under it ends at the bar, and a click there scrolls the page first
        page.route("**/played.js", lambda r: r.abort() if not held.append(r) and len(held) == 1 else None)
        name, view = page.locator('.cap[slot="button"] .name'), page.locator("#compare")
        before = name.bounding_box()
        name.click()   # the file does not come: the next press asks again
        page.wait_for_function("() => ![...document.scripts].some(s => s.src.endsWith('played.js'))")
        name.click()
        page.wait_for_function("() => [...document.scripts].some(s => s.src.endsWith('played.js'))")
        self.assertEqual((len(held), view.is_visible(), name.bounding_box()), (2, False, before))
        held[1].continue_()
        view.wait_for()
        self.assertEqual(page.inner_text("#compare-name"), "Button")
        page.click("#compare-close")
        self.assertEqual((page.evaluate("document.activeElement.value"), name.bounding_box()), ("button", before))
        self.assertEqual(self.errors, [])

    def test_a_look_that_throws_by_chance_has_its_seed_in_the_place_of_the_title(self):
        for size in ((320, 640), *WIDTHS):
            page = self.open(size=size)
            seed, ways = page.locator("#seed"), page.locator("#ways")
            self.assertFalse(seed.is_visible())
            self.look(page, "rstr")
            box, beside, bar = seed.bounding_box(), ways.bounding_box(), page.locator("#bar").bounding_box()
            self.assertTrue(box["x"] + box["width"] <= beside["x"] or box["y"] + box["height"] <= beside["y"], size)
            self.assertTrue(box["x"] + box["width"] <= bar["x"] or box["y"] + box["height"] <= bar["y"], size)
            now = "() => new URLSearchParams(location.search).get('seed')"
            was = page.evaluate(now)
            seed.locator('[value="new"]').click()
            self.assertNotEqual(page.evaluate(now), was)
            seed.locator('[value="back"]').click()
            self.assertEqual(page.evaluate(now), was)
            self.look(page, "esc")
            self.assertFalse(seed.is_visible())
            self.assertEqual(self.errors, [])

    def test_the_switches_stay_in_view(self):
        for size in WIDTHS:
            page = self.open(size=size)
            page.evaluate("document.getElementById('foundations').scrollIntoView()")
            box = page.locator("#bar").bounding_box()
            self.assertGreaterEqual(box["y"], 0)
            self.assertLessEqual(box["y"] + box["height"], size[1])

    def test_a_part_that_waits_for_its_look_is_written_in_the_ink_of_the_page(self):
        for mode in ("light", "dark"):
            page = self.open(color_scheme=mode)
            self.assertEqual(page.evaluate("[...new Set([...document.querySelectorAll('.played')].map(p => getComputedStyle(p).color))]"), [page.evaluate("getComputedStyle(document.body).color")], mode)

    def test_each_group_has_its_parts_at_each_width_and_a_link_to_it(self):
        words = [(g, name, sorted([*tiles, *played])) for g, name, tiles, played in switchboard.kit().standing(self.board)]
        where = """() => { const box = e => e.getBoundingClientRect(), names = [...document.querySelectorAll('.group')], out = names.map(n => [n.id.slice(6), n.innerText.split('\\n')[0], []]);
            const tops = names.map(n => box(n).top), put = (cell, tile) => { const b = box(tile); if (b.width > 100 && b.height > 90) out[tops.findLastIndex(t => t <= b.top)][2].push(cell); };
            for (const i of document.getElementById('grid').shadowRoot.querySelectorAll('[data-item]')) put(i.dataset.item, i);
            for (const p of document.querySelectorAll('.played')) for (const s of p.shadowRoot.querySelectorAll('slot')) put(s.name, s.parentElement);
            return out.map(([g, name, parts]) => [g, name, parts.sort()]); }"""
        for size in WIDTHS:
            page = self.open(size=size)
            page.keyboard.press("Shift")   # what the board puts in comes with the first thing that a person does
            page.wait_for_function("n => [...document.querySelectorAll('.played')].flatMap(p => [...p.shadowRoot?.querySelectorAll('slot') ?? []]).length === n", arg=len(self.board.played))
            page.locator(".played").first.scroll_into_view_if_needed()
            page.wait_for_function("() => !document.querySelector('.played[hidden]')")
            page.evaluate("scrollTo(0, 0)")
            self.assertEqual([tuple(x) for x in page.evaluate(where)], words, size)   # where a person sees them: under the name of the group, and over the next one
            for g, name, _ in words:
                page.evaluate("scrollTo(0, 0)")
                page.click(f'#jumps a[href="#group-{g}"]')
                page.wait_for_timeout(60)
                at = page.evaluate("g => { const h = document.querySelector(`#group-${g} h2`), b = h.getBoundingClientRect(); return [document.elementFromPoint(b.x + 5, b.y + b.height / 2) === h, b.y - document.querySelector('.bar').getBoundingClientRect().height] }", g)
                self.assertTrue(at[0] and at[1] < 152, (size, name, at))
            self.assertEqual(self.errors, [])
            page = self.open(f"site/systems/{self.looks[1]}/", size=size, ready=False)   # and on the page of one look: the tiles alone
            tiles = {*self.board.bare, *self.board.form}
            self.assertEqual([tuple(x) for x in page.evaluate(where)], [(g, name, own) for g, name, parts in words if (own := [n for n in parts if n in tiles])], size)

    def test_the_name_of_a_group_stays_while_its_parts_go_by_in_each_look(self):
        top = "g => { const h = document.querySelector(`#group-${g} h2`), b = h.getBoundingClientRect(); return [Math.round(b.y), document.elementFromPoint(b.x + 5, b.y + b.height / 2) === h] }"
        for size in ((390, 844), (1280, 800)):
            page = self.open(size=size)
            for name in (self.looks[0], *self.looks[1:], self.looks[0]):   # and in the first one again: the board has taken the linked style sheet away then
                self.look(page, name)
                for tile, group in (("slider", "inputs"), ("tabs", "navigation")):
                    page.evaluate("t => document.getElementById('grid').shadowRoot.querySelector(`[data-item=\"${t}\"]`).scrollIntoView({ block: 'end' })", tile)
                    y, seen = page.evaluate(top, group)
                    self.assertTrue(seen, (size, name, group))
                    if group == "inputs":   # its name is more than a screen over the slider: it is where it stays
                        self.assertLess(y, 200, (size, name))

    def test_the_tiles_work_with_a_finger_a_mouse_and_keys(self):
        """One control of each native part, on the board and on the page of one look: what a tap changes, and then what a key changes."""
        root = "document.getElementById('grid').shadowRoot"
        does = {   # tile: (what is tapped, the key, what one reads)
            "button": ('[aria-pressed]', "Enter", "e.ariaPressed"), "choice": ('[data-el="item"]:not([aria-checked="true"], [aria-pressed="true"])', "ArrowRight", "[...c.querySelectorAll('[data-el=item]')].map(i => i.ariaChecked + i.ariaPressed).join()"),
            "switch": ('[role="switch"], input', "Space", "e.checked + e.ariaChecked"), "slider": ("input", "ArrowRight", "e.value"), "checkbox": ("input", "Space", "e.checked"),
            "radio": ("input:not(:checked)", "ArrowDown", "[...c.querySelectorAll('input')].map(i => i.checked).join()"), "tabs": ('[value="week"]', "ArrowLeft", "c.querySelector('[aria-selected=true]').value"),
            "field": ("input", "8", "e.value + (c.getRootNode().activeElement === e)"), "text-field": ("input", "a", "e.value + (c.getRootNode().activeElement === e)"), "typed-fields": ("textarea", "a", "e.value + (c.getRootNode().activeElement === e)"),
            "search": ("input", "a", "e.value + (c.getRootNode().activeElement === e)"), "disclosure": ("summary, button", "Enter", "c.innerHTML + !!c.querySelector('details[open]')"),
            "sheet": ("[data-opens]", "Enter", "c.querySelector('dialog').open"),
        }
        self.assertLessEqual(set(does), {*self.board.bare, *self.board.form})
        for size, touch in (((390, 844), True), ((1280, 800), False)):
            for address in ("site/systems/", f"site/systems/{self.looks[1]}/"):
                page = self.open(address, size=size, ready="/systems/" == address[4:], has_touch=touch)
                page.wait_for_function("() => !document.querySelector('[data-first]')")
                for tile, (what, key, said) in does.items():
                    one = page.locator(f'#grid [data-cell="{tile}"]').locator(what).first
                    handle = one.element_handle()
                    read = lambda: handle.evaluate(f"e => {{ const c = e.closest('[data-cell]'); return String({said}) }}")
                    handle.evaluate("e => e.scrollIntoView({ block: 'center' })")
                    was = read()
                    handle.tap() if touch else handle.click()
                    page.wait_for_timeout(600 if touch and "activeElement" in said else 60)   # Chromium drops a letter that comes under half a second after two taps on two fields, on the page before the groups too
                    tapped = read()
                    self.assertNotEqual(tapped, was, (size, address, tile, "a tap"))
                    if tile == "sheet":
                        page.keyboard.press("Escape")
                        page.wait_for_function(f"() => !{root}.querySelector('dialog').open")
                        tapped = read()
                    handle.focus()
                    page.keyboard.press(key)
                    page.wait_for_timeout(60)
                    self.assertNotEqual(read(), tapped, (size, address, tile, "a key"))
                    if tile == "sheet":
                        page.keyboard.press("Escape")
                self.assertEqual(self.errors, [])

    def test_a_finger_and_the_focus_reach_a_control_of_every_part(self):
        cell = "c => [...document.querySelectorAll('.played')].flatMap(p => [...p.shadowRoot.querySelectorAll('div')]).map(d => d.shadowRoot).concat(document.getElementById('grid').shadowRoot).map(r => r?.querySelector(`[data-cell=\"${c}\"]`)).find(Boolean)"
        reach = f"""c => {{ const cell = ({cell})(c); cell.scrollIntoView({{ block: 'center' }});
            const all = [...cell.querySelectorAll('a[href], button, input, select, textarea, summary, [tabindex]')].filter(e => !e.disabled && e.checkVisibility()), deep = (x, y) => {{ let e = document.elementFromPoint(x, y); while (e?.shadowRoot && e.shadowRoot.elementFromPoint(x, y) !== e && e.shadowRoot.elementFromPoint(x, y)) e = e.shadowRoot.elementFromPoint(x, y); return e; }};
            if (!all.length) return ['no control'];
            return [all.some(e => {{ const b = e.getBoundingClientRect(); return cell.contains(deep(b.x + b.width / 2, b.y + b.height / 2)); }}) ? '' : 'covered', all.some(e => {{ e.focus({{ preventScroll: true }}); return cell.getRootNode().activeElement === e; }}) ? '' : 'no focus'].filter(Boolean); }}"""
        still = {"alert", "card", "row", "strip"}   # they show, and nobody can press them (a tap on the tile of the strip lets its clock go)
        for size, touch in (((390, 844), True), ((1440, 900), False)):
            page = self.open(size=size, has_touch=touch)
            page.keyboard.press("Shift")
            page.locator(".played").first.scroll_into_view_if_needed()
            page.wait_for_function("n => [...document.querySelectorAll('.played')].flatMap(p => [...p.shadowRoot?.querySelectorAll('slot') ?? []]).filter(s => s.parentElement.style.display === 'grid').length === n", arg=len(self.board.played))
            found = {}
            for name in (*self.board.bare, *self.board.form, *self.board.played):
                page.evaluate(f"c => ({cell})(c).scrollIntoView({{ block: 'center' }})", name)
                page.wait_for_timeout(50)   # a tile gets its look when it is near
                if faults := page.evaluate(reach, name):
                    found[name] = faults
            self.assertEqual(found, {n: ["no control"] for n in still}, size)
            self.assertEqual(self.errors, [])

    # what takes the finger on the whole tile: a surface to play on, or a list that scrolls in its tile
    WHOLE = ("thread", "task-cards", "facets", "ladder", "glossary", "picture-dictionary", "language", "trail-reader", "find-all", "line-in-place", "work-steps")
    SOUND = "#group-music > .sound"
    # what the board's script puts in: each part has a shadow root of its own, in that of the .played of its group
    PART = "c => [...document.querySelectorAll('.played')].flatMap(p => [...p.shadowRoot.querySelectorAll('div')]).map(d => d.shadowRoot?.querySelector(`[data-cell=\"${c}\"]`)).find(Boolean)"

    def test_the_parts_that_the_board_puts_in_have_their_place_until_their_drawings_are_here(self):
        for size in WIDTHS:
            page = self.open(size=size, ready=False)
            page.goto("about:blank")
            held = []
            page.route("**/esc/look.json", lambda r: held.append(r))
            page.goto(self.base + "site/systems/")
            page.wait_for_timeout(300)
            box = "[...document.querySelectorAll('.group, .played')].map(e => { const b = e.getBoundingClientRect(); return [b.y, b.height].map(Math.round) })"
            before = page.evaluate(box)
            for r in held:
                r.continue_()
            page.evaluate("document.querySelector('.played').scrollIntoView()")
            page.wait_for_function("n => [...document.querySelectorAll('.played')].flatMap(p => [...p.shadowRoot?.querySelectorAll('slot') ?? []]).filter(s => s.parentElement.style.display === 'grid').length === n", arg=len(self.board.played))
            page.evaluate("scrollTo(0, 0)")
            self.assertEqual(page.evaluate(box), before, size)

    def test_the_instruments_play_with_a_finger_a_mouse_and_keys_and_are_silent_until_asked(self):
        value = f"([c, el]) => +({self.PART})(c).querySelector(`[data-el=\"${{el}}\"]`).value"
        for size, touch in (((390, 844), True), ((1440, 900), False)):
            page = self.open(size=size, has_touch=touch)
            page.evaluate("() => { window.made = 0; const Real = AudioContext; window.AudioContext = class extends Real { constructor(o) { super(o); made++; } } }")
            page.locator(".played").first.scroll_into_view_if_needed()
            field = page.locator('.played [data-cell="handpan"] [data-el="field"]').nth(4)
            field.tap() if touch else field.click()
            self.assertIsNotNone(field.get_attribute("data-hit"))
            page.keyboard.press("5")   # it plays the fifth field, and the look stays
            page.wait_for_timeout(200)
            self.assertEqual(page.get_attribute(f'#themes [value="{self.looks[0]}"]', "aria-checked"), "true")
            for cell, el, key in (("touch-pad", "x", "ArrowRight"), ("harmony-pad", "x", "ArrowRight"), ("dial", "input", "ArrowUp"), ("number-drag", "input", "ArrowUp"), ("fader", "input", "ArrowUp")):
                box = page.locator(f'.played [data-cell="{cell}"] [data-el="surface"]')
                box.evaluate("e => e.scrollIntoView({ block: 'center' })")
                at = box.bounding_box()
                was = page.evaluate(value, [cell, el])
                x, y = at["x"] + at["width"] * .3, at["y"] + at["height"] * .5
                page.mouse.move(x, y)
                page.mouse.down()
                page.mouse.move(x + 12, y - 30, steps=4)
                page.mouse.up()
                moved = page.evaluate(value, [cell, el])
                self.assertNotEqual(moved, was, cell)
                page.locator(f'.played [data-cell="{cell}"] [data-el="{el}"]').focus()
                page.keyboard.press(key)
                self.assertNotEqual(page.evaluate(value, [cell, el]), moved, cell)
            for cell, el, state in (("step-grid", "step", "aria-pressed"), ("queued-switch", "switch", None), ("radar", "mark", "aria-pressed"), ("thread", "turn", None)):   # and those that a tap plays
                one, said = page.locator(f'.played [data-cell="{cell}"] [data-el="{el}"]').nth(0 if el == "turn" else 1), page.locator(f'.played [data-cell="{cell}"]')
                one.evaluate("e => e.scrollIntoView({ block: 'center' })")
                read = lambda: one.get_attribute(state) if state else said.inner_text()
                was = read()
                at = one.bounding_box()   # the drawing of a radar lies over its marks and takes the finger for them
                (page.touchscreen.tap if touch else page.mouse.click)(at["x"] + at["width"] / 2, at["y"] + at["height"] / 2)
                page.wait_for_timeout(100)
                self.assertNotEqual(read(), was, cell)
            self.assertEqual(page.evaluate("made"), 0)
            for group, last in (("inputs", "queued-switch"), ("music", "harmony-pad")):   # in reach at the last tile of its group too, and not behind the bars
                page.locator(f'.played [data-cell="{last}"]').evaluate("e => e.scrollIntoView({ block: 'end' })")
                sound = page.locator(f"#group-{group} > .sound")
                self.assertLess(sound.bounding_box()["y"], 260, group)
                self.assertTrue(sound.evaluate("e => { const b = e.getBoundingClientRect(); return document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2) === e }"), group)
            page.click(self.SOUND)
            self.assertEqual([page.evaluate("made"), page.get_attribute(self.SOUND, "aria-pressed")], [1, "true"])
            self.assertEqual(self.errors, [])

    def test_a_look_that_the_library_draws_has_the_signs_and_the_rows_of_its_instruments(self):
        """Row AM-14: with armory 0.7.0 a queued switch had no switch, a search no lens, a fader no thumb and the rows of `facets` no drawing in esc, grv, portfolio and rcl (mended())."""
        page = self.open(size=(1024, 900))

        def cell(part, name):
            found = page.locator(f'[data-cell="{part}"]').first
            found.scroll_into_view_if_needed()
            page.wait_for_function("([cell, name]) => cell.getRootNode().host.dataset.wears === name", arg=[found.element_handle(), name])
            return found

        for name in ("grv", "academy", "portfolio", "rcl", "esc"):   # academy is drawn by hand and has signs of its own: a sign is there one time, not two
            self.look(page, name)
            for part, count in {"fader": 1, "queued-switch": 4, "glossary": 1, "picture-dictionary": 1}.items():
                with self.subTest(look=name, part=part):
                    seen = "cell => [...cell.querySelectorAll('[data-lamp], [data-lens], [data-thumb]')].filter(sign => sign.getBoundingClientRect().width > 4).length"
                    self.assertEqual(cell(part, name).evaluate(seen), count)
            if name != "academy":
                with self.subTest(look=name, part="facets"):   # a row there is drawn as a task card
                    row = "cell => { const s = getComputedStyle(cell.querySelector('[data-card] > details')); return [s.backgroundColor, s.borderBottomWidth, s.borderBottomStyle, s.borderRadius] }"
                    self.assertEqual(cell("facets", name).evaluate(row), cell("task-cards", name).evaluate(row))
        self.assertEqual(self.errors, [])

    def test_the_ornament_of_a_look_is_there_on_each_way_to_it(self):
        """Row AM-14: the lines on the card of portfolio came with its address and not with its switch, for the library asks a grid one time (adorn() of templates/switchboard.js)."""
        page = self.open("site/systems/?theme=academy", size=(1440, 900))
        art = "() => document.getElementById('grid').shadowRoot.querySelector('[data-cell=\"card\"] [data-art]')?.getBoundingClientRect().width ?? 0"
        for name, there in (("portfolio", True), ("academy", False), ("rcl", True)):
            self.look(page, name)
            page.wait_for_timeout(300)
            self.assertEqual(page.evaluate(art) > 10, there, name)

    def test_a_finger_scrolls_the_page_beside_an_instrument_and_plays_on_it(self):
        page = self.open(has_touch=True, is_mobile=True)
        cdp = page.context.new_cdp_session(page)

        def still():
            page.wait_for_function("() => new Promise(done => { const at = scrollY; setTimeout(() => done(scrollY === at), 150) })")

        def centre(part):
            still()   # the swipe before it runs out: a place that is measured in that time is not the place that the finger finds
            part.evaluate("e => e.scrollIntoView({ block: 'center' })")
            still()

        def swipe(x, y):
            before = page.evaluate("scrollY")
            for kind, dy in (("touchStart", 0), *(("touchMove", -20 * i) for i in range(1, 9)), ("touchEnd", None)):
                cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [] if dy is None else [{"x": x, "y": y + dy}]})
                page.wait_for_timeout(16)
            page.wait_for_timeout(150)
            return page.evaluate("scrollY") - before
        page.locator(".played").first.scroll_into_view_if_needed()   # the tiles come with played.js, when somebody does something
        for cell in self.board.played:
            part = page.locator(f'.played [data-cell="{cell}"]')
            centre(part)
            tile = part.bounding_box()
            # the edge of the tile. Those of WHOLE take the finger on the whole tile (docs/plans/docs-pin-2/toolkit.md): there it is the margin of the page
            self.assertGreater(swipe(4 if cell in self.WHOLE else tile["x"] + 4, tile["y"] + tile["height"] * .55), 60, cell)
            centre(part)
            if cell in ("queued-switch", "strip", "filter-rail", "role-rows", "film", "cited-answer", "radar", "bloom", "picked-card"):   # a tap, or a stroke to the side, is all that they take: a finger that moves up scrolls the page
                self.assertGreater(swipe(tile["x"] + tile["width"] / 2, part.bounding_box()["y"] + tile["height"] / 2), 60, cell)
                continue
            if cell in self.WHOLE and cell != "thread" or cell == "sphere-swap":   # a list of its own, or two balls with a gap between them
                continue
            box = part.locator(f'[data-el="{ {"handpan": "field", "step-grid": "step", "sphere": "grip", "thread": "years"}.get(cell, "surface") }"]').first.bounding_box()
            self.assertEqual(swipe(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2), 0, cell)
        self.assertEqual(self.errors, [])

    def test_one_instrument_in_all_looks_has_the_sound_beside_the_way_back(self):
        for size in ((390, 844), (768, 1024), (1440, 900)):
            page = self.open(size=size)
            self.assertIsNotNone(page.get_attribute(".played", "data-held"))   # under the fold it is not painted until a person does something
            page.keyboard.press("Shift")
            self.assertIsNone(page.get_attribute(".played", "data-held"))
            page.click('.played-cap[slot="handpan"] .name')
            page.wait_for_function("n => [...document.querySelectorAll('#compare-list .one')].filter(o => o.shadowRoot?.querySelector('[data-part=handpan]')).length === n", arg=len(self.looks))
            page.evaluate("scrollTo(0, 900)")
            page.wait_for_timeout(100)
            beside = "#compare .sound"
            sound, back = page.locator(beside).bounding_box(), page.locator("#compare-close").bounding_box()
            self.assertEqual(round(sound["y"]), round(back["y"]), size)
            self.assertGreaterEqual(sound["x"], back["x"] + back["width"])
            page.click(beside)
            self.assertEqual(page.eval_on_selector_all(".sound", "all => all.map(b => b.ariaPressed)"), ["true"] * 3)   # one sound for the page
            page.click("#compare-close")
            self.assertTrue(page.locator(".played").first.is_visible())
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), size[0])
            self.assertEqual(self.errors, [])

    def test_nothing_changes_on_the_screen_after_the_load(self):
        from PIL import Image, ImageChops
        for scheme in ("light", "dark"):
            for size in ((390, 844), (1440, 900)):
                page = self.open(size=size, color_scheme=scheme, reduced_motion="reduce")
                page.evaluate("document.fonts.ready.then(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))))")
                shots = [Image.open(io.BytesIO(page.screenshot())).convert("RGB")]
                for _ in range(3):
                    page.wait_for_timeout(600)
                    shots.append(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
                    # a busy browser paints parts of a tile again: gradients 2 of 255 off, and about 150 dots on the edge of thin lines. A fade is over 1000 dots
                    dots = sum(ImageChops.difference(shots[-2], shots[-1]).convert("L").histogram()[4:])
                    self.assertLess(dots, 300, (scheme, size))
                self.assertIsNone(page.get_attribute("#grid", "data-first"))   # and a panel that a person opens fades in as before: asked of the disclosure where motion is wanted, for since armory 0.7.0 the panel of the tabs comes at once, and with less motion nothing fades
                page = self.open(size=size, color_scheme=scheme)
                page.wait_for_function("() => !document.querySelector('[data-first]')")
                faded = "document.getElementById('grid').shadowRoot.getAnimations().filter(a => a.transitionProperty === 'opacity').length"
                self.assertEqual(page.evaluate(faded), 0)
                page.click('#grid [data-cell="disclosure"] details:not([open]) summary')
                self.assertGreater(page.evaluate(faded), 0)

    def test_with_no_script_the_grid_is_there_and_the_switches_are_links(self):
        page = self.open(ready=False, java_script_enabled=False)
        for part in ("button", "slider", "toast"):
            box = page.locator(f'#grid [data-item="{part}"]').bounding_box()
            self.assertGreater(min(box["width"], box["height"]), 100)
        self.assertEqual(page.locator("#grid .cap noscript b").count(), 2)
        self.assertEqual(page.locator(".played:visible, .sound:visible, #group-music:visible, #jumps a[href='#group-music']:visible").count(), 0)   # with no script nothing plays
        page.click(f'a.switch[href="{self.looks[1]}/"]')
        page.wait_for_url(f"**/systems/{self.looks[1]}/")
        self.assertTrue(page.locator("#grid [data-el=button]").first.is_visible())
        self.assertTrue(page.locator("#foundations .chips").first.is_visible())

    def test_nothing_fades_in_with_the_page_of_a_look_and_a_panel_that_a_person_opens_does(self):
        for name in self.looks:
            page = self.open(f"site/systems/{name}/", ready=False)
            faded = "document.getElementById('grid').shadowRoot.getAnimations().filter(a => a.transitionProperty === 'opacity').length"
            self.assertEqual(page.evaluate(faded), 0, name)
            page.wait_for_function("() => !document.querySelector('[data-first]')")
            page.wait_for_timeout(60)
            self.assertEqual(page.evaluate(faded), 0, name)
            page.evaluate("document.getElementById('grid').shadowRoot.querySelector('[data-item=disclosure]').scrollIntoView({ block: 'center' })")   # nor does a tile that the browser had left out until it came near
            for _ in range(3):
                page.evaluate("new Promise(done => requestAnimationFrame(done))")
                self.assertEqual(page.evaluate(faded), 0, name)
        page = self.open("site/systems/rcl/", ready=False)
        page.wait_for_function("() => !document.querySelector('[data-first]')")
        page.click('#grid [data-part="tabs"] [value="week"]')
        self.assertGreater(page.evaluate("document.getElementById('grid').shadowRoot.getAnimations().length"), 0)

    def test_the_page_of_a_look_works_with_script(self):
        page = self.open(f"site/systems/{self.looks[1]}/", ready=False)
        page.click('#grid [data-part="tabs"] [value="week"]')
        self.assertTrue(page.locator("#grid #view-week").is_visible())
        page.click('#grid [data-opens]')
        self.assertTrue(page.locator("#grid dialog").is_visible())
        self.assertEqual(self.errors, [])


if __name__ == "__main__":
    unittest.main()
