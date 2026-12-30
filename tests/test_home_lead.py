"""Row PF4: the home in its new order, the bar's list, and the story bank. Each key of
site.toml is off in the repo; here each one is turned on with tests/fixtures/home (tests/_home.py), whose case
`pipeline`, main line and opening are placeholders. The browser class runs with BROWSER_TESTS=1."""
import contextlib
import functools
import http.server
import io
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
import _home  # noqa: E402
import build  # noqa: E402
import check  # noqa: E402
import contrast  # noqa: E402
import coverage  # noqa: E402
import story_bank  # noqa: E402
import viz  # noqa: E402
from _browser import CHROME  # noqa: E402
from test_coverage import Texts, allowed, corpus  # noqa: E402
try:
    from playwright.sync_api import sync_playwright
except ImportError:   # pragma: no cover
    sync_playwright = None

WIDTHS = (390, 768, 1024, 1280, 1440, 1920)


def read(out, path=""):
    return (out / path / "index.html").read_text(encoding="utf-8")


def order_of(html, *marks):
    return [html.index(m) for m in marks]


class Keys(unittest.TestCase):
    """Each key alone: the home drawn from data in memory, with no terrain."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root = _home.make_root(cls._tmp.name)
        cls.today = tomllib.loads(_home.off_site((ROOT / "site.toml").read_text(encoding="utf-8")))
        cls.on = build.load_toml(cls.root / "site.toml")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def draw(self, base, top=None, entries=(), **home):
        site = {**base, **(top or {}), "home": {**base.get("home", {}), **home}}
        projects = build.load_projects(self.root / "content", site)
        self.said = io.StringIO()
        with contextlib.redirect_stderr(self.said):
            return build.home(site, projects, None, entries)

    def test_the_lead_home_with_the_sites_own_texts(self):
        """Row PF9: the site's own keys under layout "lead": every text of [home] on the page as written, no count of the projects, and the case with no shot shows its drawing."""
        site = build.load_toml(ROOT / "site.toml")
        site["home"]["layout"] = "lead"
        projects = build.load_projects(ROOT / "content", site)
        with mock.patch.object(build, "PROCESS", build.process_of(site, True, build.stack_record(ROOT / "content"))):
            page = build.home(site, projects, None)
        h = site["home"]
        text = coverage.norm(re.sub(r"<[^>]+>", " ", page).replace("\u00a0", " "))
        for said in (h["small"], h["main"], h["opening"], *(n["label"] for n in h["numbers"])):
            self.assertIn(coverage.norm(build.esc(said)), text)
        self.assertNotIn("systems-band", page)   # row HUB: the Process band is in its place
        band = re.search(r'<section class="band hub bare".*?</section>', page, re.S).group(0)
        self.assertEqual(re.findall(r'href="([^"]+)"', band), ["method/", "stack/", "systems/"])
        self.assertNotRegex(re.sub(r"<[^>]+>|&#x27;", " ", band), r"\d")
        self.assertNotRegex(page, r"\d\d / \d\d")
        self.assertEqual(re.findall(r'<li class="project" id="p-([\w-]+)">', page), site["featured"])
        tile = re.search(r'id="p-pipeline".*?</li>', page, re.S).group(0)
        self.assertIn('<span class="shot drawn" aria-hidden="true"><svg', tile)
        self.assertNotIn("<title>", tile)

    def test_the_old_home_has_every_key_at_its_default(self):
        self.assertEqual(self.today["home"], build.HOME)
        self.assertEqual(tuple(self.today["nav"]), build.NAV_TODAY)
        self.assertFalse(build.wants_lead_css(self.today))

    def test_no_key_is_the_same_as_the_defaults(self):
        bare = {k: v for k, v in self.today.items() if k not in ("home", "nav")}
        self.assertEqual(self.draw(bare), self.draw(self.today))
        self.assertEqual(build.nav_of(bare, True), build.nav_of(self.today, True))

    def test_nav(self):
        with_method = {**self.on, "method": {"case": "pipeline"}}
        self.assertEqual([w for _, w in build.nav_of(with_method, True)], ["Method", "Systems", "About", "CV"])
        self.assertEqual([w for _, w in build.nav_of(with_method, False)], ["Method", "About", "CV"], "no /systems/, no link")
        self.assertEqual([w for _, w in build.nav_of(self.on, True)], ["Systems", "About", "CV"], "no [method], no /method/, no link")
        hub = {**with_method, "nav": ["process", "about", "cv"], "process": {"opening": "case.md 4"}}   # row HUB
        self.assertEqual(build.nav_of(hub, True), [("process/", "Process"), ("about/", "About"), ("cv/", "CV")])
        self.assertEqual([w for _, w in build.nav_of({**hub, "process": {}}, True)], ["About", "CV"], "no [process], no /process/, no link")
        with self.assertRaises(SystemExit):
            build.nav_of({"nav": ["news"]}, True)

    def test_layout(self):
        page = self.draw(self.on)
        marks = ('class="who"', "<h1", 'class="opening-text"', 'class="numbers"', 'id="leading"', 'id="reference"',
                 'class="band thesis-band"', 'terrain-band', 'id="more"', 'id="suite"', 'id="about"')
        at = order_of(page, *marks)
        self.assertEqual(at, sorted(at))
        self.assertEqual(page.count("<h1"), 1)
        with self.assertRaises(SystemExit):
            self.draw(self.on, layout="other")

    def test_small(self):
        said = '<span class="headline">A line of its own</span>'
        self.assertIn(said, self.draw(self.on, small="A line of its own"))
        self.assertIn(said, self.draw(self.today, small="A line of its own"))
        self.assertIn(f'<span class="headline">{build.inline(self.on["about"]["headline"])}</span>', self.draw(self.on))

    def test_main(self):
        self.assertRegex(self.draw(self.on, main="Ship the *right* thing"), r'<h1 class="display fit-\d+ one-row">Ship the <em>right</em> thing</h1>')
        none = self.draw(self.on, main="")
        self.assertRegex(none, r"<h1[^>]*>[^<]*<em>find\.</em></h1>")
        self.assertNotIn("thesis-band", none, "the thesis is said once")
        with self.assertRaises(SystemExit):
            self.draw(self.on, main="one two three four five six seven eight nine ten eleven")

    def test_main_takes_the_rows_it_needs(self):
        self.assertIn("one-row", build.fit_class("I build the tools I can't find."))
        self.assertNotIn("one-row", build.fit_class("One main line of ten rather long words at display size"))
        for words in ("Go", "W" * 60, "a b", "One main line of ten rather long words at display size"):
            self.assertRegex(build.fit_class(words), r"^fit-(?:[5-9]|1\d|20)(?: one-row)?$")

    def test_opening(self):
        self.assertNotIn("opening-text", self.draw(self.on, opening=""))
        self.assertNotIn('id="opening"', self.draw(self.on, opening="", numbers=[]))
        with self.assertRaises(SystemExit):
            self.draw(self.on, opening="word " * 91)

    def test_numbers(self):
        page = self.draw(self.on, numbers=[{"value": "666,260", "label": "of our own"},
                                           {"from": "pipeline / stats[1]"}, {"value": "1234", "label": "four"}])
        self.assertIn('<span class="value long">666,260</span> <span class="stat-label">of our own', page)
        self.assertIn('00</span> <span class="stat-label">placeholder number two', page)
        self.assertIn('<span class="value long">1234</span>', page)
        for bad in (["pipeline / stats[1]"], [{"from": "pipeline / stats[1]", "label": "said otherwise"}], [{"value": "1", "label": "a"}] * 4):
            with self.assertRaises(SystemExit):
                self.draw(self.on, numbers=bad)

    def test_pictures_and_the_one_sentence_of_a_large_tile(self):
        first = re.search(r'id="p-brain".*?</li>', self.draw(self.on, pictures={}), re.S).group(0)
        other = re.search(r'id="p-brain".*?</li>', self.draw(self.on, pictures={"brain": "planet.jpg"}), re.S).group(0)
        self.assertIn("shots/planet.jpg", other)
        self.assertNotIn("shots/planet.jpg", first)
        self.assertIn("shots/", re.search(r'id="p-brain".*?</li>', self.draw(self.on, pictures={"brain": "gone.jpg"}), re.S).group(0))
        self.assertIn("gone.jpg", self.said.getvalue())
        tile = re.search(r'id="p-pipeline".*?</li>', self.draw(self.on), re.S).group(0)
        self.assertIn("other large tiles.</p>", tile)
        self.assertNotIn("A second sentence", tile)

    def test_no_lead_project_no_band(self):
        self.assertNotIn('id="leading"', self.draw({**self.on, "featured": []}))

    def test_a_cases_own_change_never_stops_the_site(self):
        page = self.draw(self.on, numbers=[{"from": "academy / stats[9]"}, {"from": "gone / stats[0]"},
                                           {"from": "pipeline / stats[0]"}])
        self.assertEqual(page.count("<li><span class=\"value"), 1)
        self.assertEqual(self.said.getvalue().count("left out"), 2)
        with self.assertRaises(SystemExit, msg="the site's own row is a mistake to repair"):
            self.draw(self.on, numbers=[{"value": "12", "label": "word " * 13}])

    def test_systems(self):
        entry = {"p": {"id": "x", "case": {"name": "Named"}}, "facts": {"swatches": ["#112233", "#445566"]}}
        off = {**self.on, "switchboard": {"on": False}}   # row PF10: the band of the token files
        page = self.draw(off, entries=[entry])
        band = re.search(r'<section class="band systems-band".*?</section>', page, re.S).group(0)
        self.assertEqual(re.findall(r'href="([^"]+)"', band), ["systems/"])
        self.assertEqual(re.findall(r'fill="([^"]+)"', band), ["#112233", "#445566"])
        self.assertNotIn("systems-band", self.draw(self.on, entries=[entry], systems=False))
        self.assertNotIn("systems-band", self.draw(off), "no system, no band")

    def test_pace_totals_and_method_in_both_orders(self):
        for key in ("pace", "totals", "method"):
            for base in (self.today, self.on):
                with self.subTest(key=key, layout=base["home"]["layout"]):
                    self.assertIn(f'id="{key}"', self.draw(base, **{key: True}))
                    self.assertNotIn(f'id="{key}"', self.draw(base, **{key: False}))

    def test_an_unknown_key_or_type_stops_the_build(self):
        for bad in ({"layuot": "lead"}, {"pace": "no"}, {"numbers": "3"}):
            with self.assertRaises(SystemExit):
                self.draw(self.today, **bad)

    def test_rows_of_tiles(self):
        self.assertEqual(build.tile_rows(7, 4), [4, 3])
        self.assertEqual(build.tile_rows(7, 3), [3, 2, 2])
        self.assertEqual(build.tile_rows(7, 7), [7])
        for most in (3, 4, 7):
            for n in range(2, 40):
                rows = build.tile_rows(n, most)
                self.assertEqual(sum(rows), n)
                self.assertTrue(all(1 < k <= most for k in rows), (n, most, rows))

    def test_every_width_of_a_tile_is_in_the_stylesheet(self):
        css = (ROOT / "design" / "lead.css").read_text(encoding="utf-8")
        for step, most in build.TILE_STEPS:
            for k in range(1, most + 1):
                self.assertIn(f".small > .{step}{k} {{", css)

    def test_contrast_of_the_joined_stylesheet(self):
        uses, _ = contrast.measure_uses(contrast.theme_css(ROOT, lead=True))
        self.assertEqual([u for u in uses if not u[6]], [])
        self.assertNotRegex((ROOT / "design" / "lead.css").read_text(encoding="utf-8"), r"(?m)[{;]\s*--[\w-]+\s*:", "no token here")


class Chapters(unittest.TestCase):
    """Row HOME-HUB: the repo's own home, a number and the thing it leads to in each chapter, and /work/, all projects."""

    def setUp(self):
        self.site = build.load_toml(ROOT / "site.toml")
        self.projects = build.load_projects(ROOT / "content", self.site)
        patch = mock.patch.object(build, "PROCESS", build.process_of(self.site, True, build.stack_record(ROOT / "content")))
        patch.start()
        self.addCleanup(patch.stop)

    def home(self, chapters=None):
        site = {**self.site, "home": {**self.site["home"], **({"chapters": chapters} if chapters is not None else {})}}
        return build.home(site, self.projects, None)

    def work(self, groups=None):
        return build.work_page({**self.site, **({"work": {"group": groups}} if groups is not None else {})}, self.projects, None)

    def test_the_home_of_the_repo(self):
        page, h = self.home(), self.site["home"]
        self.assertEqual((h["layout"], self.site["nav"]), ("chapters", ["process", "work", "blog", "about", "cv"]))
        text = coverage.norm(re.sub(r"<[^>]+>", " ", page).replace("\u00a0", " "))
        for said in (h["small"], h["main"], h["opening"], *(c["label"] for c in h["chapters"] if "label" in c)):
            self.assertIn(coverage.norm(build.esc(said)), text)
        self.assertNotIn("<img", page)
        self.assertEqual((page.count("<h1"), page.count("<h2")), (1, len(h["chapters"]) + 1), "one for each chapter, and About")

    def test_the_chapters_keep_the_order_of_the_table(self):
        ids = {"process": "process", "work": "projects"}
        for rows in (self.site["home"]["chapters"], self.site["home"]["chapters"][::-1]):
            want = [ids.get(c["to"], f'p-{c["to"]}') for c in rows]
            self.assertEqual(re.findall(r'<section class="band chap" id="([\w-]+)"', self.home(rows)), want)

    def test_a_chapter_does_not_say_its_number_twice(self):
        page = self.home([{"from": "academy / stats[0]", "to": "academy"}])
        band = re.search(r'<section class="band chap" id="p-academy">.*?</section>', page, re.S).group(0)
        self.assertEqual(band.count('class="stat-label"'), 1)
        self.assertIn('class="line"', band)

    def test_every_address_of_the_home_before_lands(self):
        """The ids of the bands and tiles of layout "lead" are all on the new home, each once."""
        lead = {**self.site, "home": {**self.site["home"], "layout": "lead"}}
        before = set(re.findall(r'<(?:section|li|div)[^>]* id="([\w-]+)"', build.home(lead, self.projects, None)))
        ids = re.findall(r' id="([\w-]+)"', self.home())
        self.assertGreater(len(before), 10)
        self.assertEqual(before - set(ids), set())
        self.assertEqual(len(ids), len(set(ids)))

    def test_a_wrong_chapter_stops_the_build_and_a_lost_number_does_not(self):
        for bad in ([], [{"value": "1", "label": "a", "to": "nowhere"}], [{"value": "1", "to": "work"}], [{"value": "1", "label": "a", "to": "work", "note": "x"}]):
            with self.assertRaises(SystemExit):
                self.home(bad)
        with contextlib.redirect_stderr(io.StringIO()) as said:
            page = self.home([{"from": "academy / stats[9]", "to": "academy"}])
        self.assertIn('id="p-academy"', page)
        self.assertIn("left out", said.getvalue())

    def test_a_project_that_is_left_out_does_not_stop_the_home(self):
        """tools/gate.py takes a folder that fails its check out of the site; the others still publish."""
        self.projects = [p for p in self.projects if p["id"] != "academy"]
        with contextlib.redirect_stderr(io.StringIO()) as said:
            page = self.home()
        self.assertNotIn('id="p-academy"', page)
        self.assertIn('id="p-brain"', page)
        self.assertIn("academy is not on the site", said.getvalue())
        self.assertNotIn('id="p-academy"', self.work())

    def test_work_has_every_project_once(self):
        page = self.work()
        ids = re.findall(r'<(?:li class="project[^"]*"|div class="child") id="p-([\w-]+)">', page)
        self.assertEqual(sorted(ids), sorted(p["id"] for p in self.projects))
        for t in self.site["suite"]["text"]:
            self.assertIn(build.inline(t), page)
        self.assertNotRegex(page, r'href="(?:work|method)/')

    def test_hikite_is_first_then_the_suite_then_the_six_apps(self):
        """Row PF-34, 30 Dec 2026: hikiteOS is the hero of /work/, the suite its first chapter with its own text, and the apps fall under both."""
        page = self.work()
        bands = re.findall(r'<section class="band group[^"]*" id="([\w-]+)">(.*?)</section>', page, re.S)
        self.assertEqual([b for b, _ in bands], ["hikiteos", "system", "more-work"])
        tiles = {b: re.findall(r'<(?:li class="project[^"]*"|div class="child") id="(?:p|live)-([\w-]+)">', html) for b, html in bands}
        self.assertEqual(tiles, {"hikiteos": ["hikite", "suite", "fnt", "rstr", "vdo", "rdr", "groovebox", "esc"],
                                 "system": ["brain", "rcl", "pipeline", "armory"], "more-work": ["academy", "wado-ryu", "ram", "rlx"]})
        hero = dict(bands)["hikiteos"]
        places = [hero.index(s) for s in ('id="p-hikite"', 'id="suite"', 'id="p-suite"', build.inline(self.site["suite"]["text"][0]), 'class="projects small under"', 'id="live-fnt"')]
        self.assertEqual(places, sorted(places), "hikiteOS, the suite, its text, then the apps")
        for part in [*re.findall(r"<li .*?</li>", hero, re.S), re.search(r'<div class="child".*?</div>', hero, re.S).group(0)]:
            shot = re.search(r'<img src="\.\./work/([\w-]+)/(shots/[^"]+)"', part)
            self.assertTrue(shot and (ROOT / "content" / shot[1] / shot[2]).is_file(), part[:80])
        names = re.match(r"(.+?) are one creative suite\.", self.site["suite"]["text"][0])[1]
        shown = [x.lower() for x in re.findall(r"<h3>([^<]+)</h3>", hero) if x != "hikiteOS"]   # its own name stands in a span (build.as_written)
        self.assertEqual(re.split(r", | and ", names), shown)

    def test_one_of_hikite_and_the_suite_is_left_out(self):
        """tools/gate.py can leave a folder out: the other then has the first place, and the text of [suite] and its address stay."""
        everyone = self.projects
        for gone, left in (("hikite", "suite"), ("suite", "hikite")):
            self.projects = [p for p in everyone if p["id"] != gone]
            page = self.work()
            hero = page[:page.index('id="system"')]
            self.assertNotIn(f'id="p-{gone}"', page)
            self.assertRegex(hero, rf'<li class="project[^"]*" id="p-{left}">')
            self.assertNotIn('class="child"', hero)
            self.assertIn('id="suite"', hero)
            self.assertIn(build.inline(self.site["suite"]["text"][0]), hero)
        self.projects = everyone

    def test_each_app_names_both_homes(self):
        """Row PF-34: the app's own address and its address in hikiteOS, on its tile and on both pages of its case; the suite leads to the case."""
        conf, by_id = self.site["inside"], {p["id"]: p for p in self.projects}
        name = build.name_of(by_id[conf["case"]])
        own = {x["name"]: x["live"] for g in self.site["work"]["group"] for x in g.get("live", [])}
        self.assertEqual(sorted(conf["homes"]), sorted(self.site["work"]["group"][0]["projects"][2:]))
        with mock.patch.object(build, "INSIDE", build.inside_of(self.site, self.projects)):
            page = self.work()
            for pid, second in conf["homes"].items():
                first = own.get(pid) or by_id[pid]["case"]["links"]["live"]
                tile = re.search(rf'<li class="[^"]*" id="(?:p|live)-{pid}">.*?</li>', page, re.S).group(0)
                self.assertEqual(re.findall(r'<a class="live[^"]*" href="([^"]+)">([^<]+)</a>', tile.replace('<span class="as-is">hikiteOS</span>', "hikiteOS")), [(first, "Live"), (second, name)], pid)
                if pid in by_id:
                    self.assertTrue(build.case_links(by_id[pid], "../../").startswith(f'<li class="live"><a href="{first}">Live</a></li><li><a href="{second}">{name}</a></li>'), pid)
            for root in ("../../", "../../../"):
                self.assertIn(f'<li><a href="{root}work/{conf["case"]}/">{name}</a></li>', build.case_links(by_id["suite"], root))
            self.assertNotIn(name, build.case_links(by_id["ram"], "../../"))
        gone = [p for p in self.projects if p["id"] != conf["case"]]
        self.assertIsNone(build.inside_of(self.site, gone))   # its folder is left out: no page leads to it
        for bad in ({"case": "hikite", "apps": []}, {"case": "hikite", "homes": {"esc": "http://x"}}, {"homes": {}}):
            with self.assertRaises(SystemExit):
                build.inside_of({"inside": bad}, self.projects)

    def test_rcl_is_inside_the_second_brain(self):
        """Pedro, 26 Dec 2026: "It's the second brain's child". Its picture, its name and one link, to its case; private, so no Live."""
        page = self.work()
        tile = re.search(r'<li class="[^"]*has-child[^"]*" id="p-brain">.*?</li>', page, re.S).group(0)
        child = tile[tile.index('<div class="child" id="p-rcl"'):]
        self.assertEqual(re.findall(r'href="([^"]+)"', tile), ["../work/brain/", "../work/rcl/"])
        self.assertIn('src="../work/rcl/shots/', child)
        self.assertNotIn(">Live<", tile)
        self.assertEqual(page[page.index('id="system"'):].count('class="child"'), 1)   # the suite is the child of hikiteOS, above (row PF-34)
        everyone = self.projects
        for gone, left in (("brain", "rcl"), ("rcl", "brain")):   # a folder is left out: the other has a plain tile
            self.projects = [p for p in everyone if p["id"] != gone]
            page = self.work()
            self.assertNotIn(f'id="p-{gone}"', page)
            self.assertRegex(page, rf'<li class="project[^"]*" id="p-{left}">')
            self.assertNotIn("has-child", page)
        self.projects = everyone
        for bad in ({"projects": ["rlx"], "child": "ram"}, {"projects": ["rlx", "ram"], "child": "rlx"}):
            with self.assertRaises(SystemExit):
                self.work([{"title": "A", **bad}, {"title": "B"}])

    def test_the_way_to_work_counts_the_case_studies(self):
        def said():
            band = re.search(r'id="projects">.*?</section>', self.home(), re.S).group(0)
            return coverage.norm(re.sub(r"<[^>]+>", " ", re.search(r"<h2.*?</h2>", band).group(0)))
        cases = [d for d in (ROOT / "content").iterdir() if (d / "case.toml").is_file()]
        self.assertEqual(said(), f"{len(cases)} project case studies")
        self.projects[-1]["page"] = False   # no case study yet: not counted
        self.assertEqual(said(), f"{len(cases) - 1} project case studies")
        for bad in ({"count": "apps", "label": "a", "to": "work"}, {"count": "cases", "value": "3", "label": "a", "to": "work"}, {"count": "cases", "to": "work"}):
            with self.assertRaises(SystemExit):
                self.home([bad])

    def test_a_lost_picture_does_not_stop_the_page(self):
        x = {"name": "vdo", "shot": "suite/gone.jpg"}
        with contextlib.redirect_stderr(io.StringIO()) as said:
            self.assertEqual(build.live_shot(x, {p["id"]: p for p in self.projects}, "../"), "")
        self.assertIn("suite/gone.jpg", said.getvalue())

    def test_a_project_no_group_names_is_in_the_last_group(self):
        page = self.work([{"title": "One", "projects": ["rlx"]}, {"title": "Two"}])
        self.assertEqual(re.findall(r'id="p-([\w-]+)"', page[page.index('id="two"'):]), [p["id"] for p in self.projects if p["id"] != "rlx"])

    def test_a_wrong_group_stops_the_build(self):
        for bad in ([], [{"projects": ["rlx"]}], [{"title": "A", "projects": ["rlx"]}, {"title": "B", "projects": ["rlx"]}], [{"title": "A", "colour": "red"}]):
            with self.assertRaises(SystemExit):
                self.work(bad)


class Built(unittest.TestCase):
    """The whole site with every key on."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = _home.build_on(cls._tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_every_text_node_is_accounted_for(self):
        ui = {coverage.norm(s) for s in build.UI} | {coverage.norm(w) for w in viz.UI_WORDS}
        ui.add(coverage.norm(build.initials(build.load_toml(self.root / "site.toml")["title"])))
        text = corpus(self.root, [d.name for d in (self.root / "content").iterdir() if d.is_dir()])
        for path in ("",):
            p = Texts()
            p.feed(read(self.out, path))
            self.assertEqual([n for _, n in p.out if not allowed(n, text, ui)], [], path)

    def test_every_field_of_site_toml_is_shown_or_has_its_reason(self):
        rows = coverage.site_rows(self.root, self.out)
        self.assertEqual([r for r in rows if r[2] == "MISSING"], [])

    def test_the_built_site_and_the_fixture_case_pass_the_checks(self):
        import library   # build.main() writes this folder, build.build() does not (row PF-10)
        self.addCleanup(shutil.rmtree, library.write(self.out, build))
        self.assertEqual(check.check_site(self.out, root=ROOT).errors(), [])
        rep = check.check_folder(_home.FIX / "content" / "pipeline", sources=check.source_ids(ROOT / "sources.toml"))
        self.assertEqual(rep.errors(), [])

    def test_no_page_has_the_story_bank(self):
        self.assertEqual([f for f in self.out.rglob("*") if "story-bank" in f.name], [])


class StoryBank(unittest.TestCase):
    CASE = ('why = "The why."\n[outcome]\nresult = "The result."\n[[decisions]]\ntitle = "Parked under a slot"\nkey = true\n'
            'text = "A declined task is parked under its slot."\n[[decisions]]\ntitle = "Other"\nkey = false\ntext = "No."\n')
    ROWS = [{"id": "a", "text": "Declined task goes parked under the slot"}, {"id": "b", "text": "Something else entirely"},
            {"id": "c", "text": "Declined task goes parked under the slot"}]

    def test_one_unit_for_each_key_call_with_its_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("one", "no-ledger"):
                d = pathlib.Path(tmp) / name
                d.mkdir()
                (d / "case.toml").write_text(self.CASE, encoding="utf-8")
            (pathlib.Path(tmp) / "one" / "ledger.jsonl").write_text("\n".join(map(json.dumps, self.ROWS)), encoding="utf-8")
            found = story_bank.units(tmp)
        self.assertEqual(len(found), 1)
        self.assertEqual({k: found[0][k] for k in ("project", "situation", "decision", "result", "ledger")},
                         {"project": "one", "situation": "The why.", "result": "The result.",
                          "decision": "A declined task is parked under its slot.", "ledger": ["a"]})
        self.assertEqual(tomllib.loads(story_bank.text_of(found))["unit"], found)

    def test_the_kept_file_reads(self):
        """Not that it is current: a daily fetch can move a ledger, and that is no fault of the code."""
        kept = tomllib.loads((ROOT / "content" / "story-bank.toml").read_text(encoding="utf-8"))["unit"]
        self.assertTrue(kept)
        for u in kept:
            self.assertTrue(all(u[k] for k in ("project", "call", "situation", "decision", "result")), u["call"])


MEASURE = """() => {
  const lines = [];
  for (const p of document.querySelectorAll('main p, main dd')) {
    if (!p.offsetParent || getComputedStyle(p).fontFamily.includes('Mono')) continue;
    const rows = new Map(), walk = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), r = document.createRange();
    for (let t; (t = walk.nextNode());) for (let i = 0; i < t.length; i++) {
      r.setStart(t, i); r.setEnd(t, i + 1);
      const b = r.getBoundingClientRect();
      if (b.width) rows.set(Math.round(b.bottom), (rows.get(Math.round(b.bottom)) || '') + t.data[i]);
    }
    for (const s of rows.values()) lines.push(s.trim());
  }
  const grids = {};
  for (const ul of document.querySelectorAll('.leading, .small, .numbers, .lessons')) {
    const tops = {};
    for (const li of ul.children) { const b = li.getBoundingClientRect(); (tops[Math.round(b.top)] ||= []).push(Math.round(b.width)); }
    grids[ul.className] = {rows: Object.values(tops), width: ul.clientWidth};
  }
  const h = document.querySelector('h1'), box = q => { const e = document.querySelector(q); return e && e.getBoundingClientRect().toJSON(); };
  return {over: document.documentElement.scrollWidth - innerWidth, longest: lines.sort((a, b) => b.length - a.length)[0] || '',
    grids, height: document.documentElement.scrollHeight, h1: {size: parseFloat(getComputedStyle(h).fontSize), box: h.getBoundingClientRect().toJSON()},
    opening: box('.opening-text'), numbers: box('.numbers'), quote: box('#reference'), terrain: box('.products .terrain')};
}"""


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class Responsive(unittest.TestCase):
    """The home with every key on, at six widths (the real /method/: tests/test_pages.py); and the home with the longest figures and shortest labels."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        _, out = _home.build_on(cls._tmp.name)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(out)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.got = {}
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=CHROME)
            page = browser.new_page(reduced_motion="reduce")
            for path in ("",):
                page.goto(f"http://127.0.0.1:{server.server_port}/{path}")
                page.evaluate("document.fonts.ready")
                for w in WIDTHS:
                    page.set_viewport_size({"width": w, "height": 844 if w < 700 else 900})
                    cls.got[path, w] = page.evaluate(MEASURE)
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.evaluate("""document.querySelectorAll('.numbers li').forEach((li, n) => {
                const v = li.querySelector('.value'); v.textContent = ['666,260', '888', '88888888'][n]; v.classList.toggle('long', n !== 1);
                li.querySelector('.stat-label').textContent = 'lines'; })""")
            cls.long = {}
            for w in (320, *WIDTHS, 2560):
                page.set_viewport_size({"width": w, "height": 900})
                cls.long[w] = page.evaluate("""() => [...document.querySelectorAll('.numbers li, #reference > h2')].map(e => {
                    const v = e.querySelector('.value') || e, l = e.querySelector('.stat-label'), a = v.getBoundingClientRect(), r = document.createRange();
                    r.selectNodeContents(l || e); const b = r.getBoundingClientRect(), box = e.parentElement.getBoundingClientRect();
                    return {rows: Math.round(a.height / parseFloat(getComputedStyle(v).lineHeight)), clear: !l || b.left >= a.right - 1 || b.top >= a.bottom - 1,
                      inside: a.right <= box.right + 1, near: !l || b.top < a.bottom - 1 || Math.abs(b.left - a.left) < 4}; })""")
            browser.close()
        server.shutdown()
        server.server_close()

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_no_sideways_scroll(self):
        self.assertEqual({k: g["over"] for k, g in self.got.items() if g["over"] > 0}, {})

    def test_lines_of_about_75_characters_at_most(self):
        self.assertEqual({k: g["longest"] for k, g in self.got.items() if len(g["longest"]) > 77}, {})
        self.assertTrue(all(len(self.got["", w]["longest"]) > 30 for w in WIDTHS), "nothing was measured")

    def test_no_tile_alone_and_every_row_full(self):
        for (path, w), g in self.got.items():
            for name, grid in g["grids"].items():
                rows = grid["rows"]
                if max(map(len, rows)) == 1:
                    self.assertLess(w, 768 if name != "numbers" else 1440, f"{name} is a list on a phone only")
                    continue
                for row in rows:
                    self.assertGreater(len(row), 1, (path, w, name))
                    self.assertAlmostEqual(sum(row), grid["width"], delta=16 + 2 * len(row), msg=(path, w, name))

    def test_the_wide_screen_uses_its_width(self):
        small = {w: [len(r) for r in self.got["", w]["grids"]["projects small"]["rows"]] for w in WIDTHS}
        self.assertEqual(small[1280], build.tile_rows(sum(small[1280]), 4))
        self.assertEqual(small[1440], build.tile_rows(sum(small[1440]), 7))   # 7 at the most; 8 tiles are 4 and 4 on both
        for w in (1280, 1440, 1920):
            g = self.got["", w]
            self.assertLess(g["opening"]["right"], g["numbers"]["left"], w)
            self.assertLess(g["quote"]["right"], g["terrain"]["left"] + 4, w)
            self.assertLess(abs(g["quote"]["bottom"] - g["terrain"]["bottom"]), 8, w)

    def test_long_figures_and_short_labels(self):
        """A figure of up to eight characters keeps one row, clear of its label and in its column; a label of one word
        starts under its figure; the reference's head keeps its band."""
        for w, items in self.long.items():
            self.assertEqual(len(items), 4, w)
            for n, got in enumerate(items):
                if n < 3:
                    self.assertEqual(got["rows"], 1, (w, n))
                self.assertTrue(got["clear"] and got["inside"] and got["near"], (w, n, got))

    def test_the_headline_is_the_largest_text_and_fits(self):
        for w in WIDTHS:
            h1 = self.got["", w]["h1"]
            self.assertGreaterEqual(h1["size"], 48 if w < 768 else 64, w)
            self.assertLessEqual(h1["box"]["right"], w)


if __name__ == "__main__":
    unittest.main()
