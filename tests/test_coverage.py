"""Rows C1 and PF-37: every text of content/pages/ stands on its page, once and in its place, or is listed as not shown, with the
reason (tools/coverage.py); nothing is on a page that is not from the data, a fixed UI string or a computed number; no page is over its words; and the
rules of the two older homes (PLAN §7), which stay behind a key of site.toml.

Standard library only: python3 -m unittest discover -s tests
"""
import functools
import html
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
from html.parser import HTMLParser
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import coverage  # noqa: E402
import drawings  # noqa: E402
import pictures  # noqa: E402
import project  # noqa: E402
import viz  # noqa: E402
import _home  # noqa: E402

CASES = sorted(d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists())
STAT_CASES = [c for c in CASES if "stats" in tomllib.loads((ROOT / "content" / c / "case.toml").read_text(encoding="utf-8"))]   # row PF9: the cases with four numbers


def built(root=ROOT):
    tmp = tempfile.TemporaryDirectory()
    out = pathlib.Path(tmp.name) / "site"
    build.build(root=root, out=out)
    return tmp, out


PILOT = ROOT / "tests" / "fixtures" / "pilot" / "content" / "groovebox"


def old_home(tmp):
    """(root, site): the site with the home as it was before row PF9 (fixtures/home/off.toml), without its terrain: the
    tests of that order read its rows and its bands."""
    import topo
    root = pathlib.Path(tmp) / "old"
    for name in ("content", "design", "templates"):
        shutil.copytree(ROOT / name, root / name)
    shutil.copyfile(ROOT / "cv.toml", root / "cv.toml")
    (root / "site.toml").write_text(_home.off_site((ROOT / "site.toml").read_text(encoding="utf-8")), encoding="utf-8")
    with mock.patch.object(topo, "home_terrain", lambda projects: ""):
        build.build(root=root, out=root / "site")
    return root, root / "site"


def build_squares(tmp, out):
    """The site with every case in site.toml's `featured`, so the home sets each as a row and a square (rows R9, R10):
    five across, as many rows as they need. The terrain is the real home's, already in the cache. A case with four
    texts has no number for its square, so it is left out (row PF9: it stands on the new home alone)."""
    import topo
    root = pathlib.Path(tmp) / "squares"
    for name in ("content", "design", "templates"):
        shutil.copytree(ROOT / name, root / name, ignore=lambda d, names: [n for n in names if n in CASES and n not in STAT_CASES])
    shutil.copyfile(ROOT / "cv.toml", root / "cv.toml")
    text, n = re.subn(r"(?m)^featured = \[.*?\]", "featured = " + json.dumps(STAT_CASES),
                      _home.off_site((ROOT / "site.toml").read_text(encoding="utf-8")))
    assert n == 1
    (root / "site.toml").write_text(text, encoding="utf-8")
    real = topo.home_terrain(build.terrain_input(build.load_projects(ROOT / "content", build.load_toml(ROOT / "site.toml"))))
    with mock.patch.object(topo, "home_terrain", lambda projects: real):
        build.build(root=root, out=out)


# ---------------------------------------------------------------- each text on its page

class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.out = built()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.pages = project.load(ROOT / "content")
        cls.site = build.load_toml(ROOT / "site.toml")
        cls.rows = coverage.coverage(ROOT, cls.out)

    def wrong(self, rows):
        return [r for r in rows if r[2] in ("MISSING", "NO FIELD")]

    def test_every_text_stands_in_its_place_and_nothing_else(self):
        self.assertEqual(self.wrong(self.rows), [])

    def test_every_field_of_every_file_is_read(self):
        for pid, p in self.pages.items():
            read = {re.sub(r"\.text\[\d+\]$", ".text", r[1]) for r in self.rows if r[0] == pid}
            self.assertEqual({path for path, _ in coverage.walk({k: v for k, v in p.items() if k != "id"}, "")} - read, set(), pid)
        self.assertLessEqual({d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists()}, {r[0] for r in self.rows})

    def test_the_parts_stand_in_the_order_of_the_drawing(self):
        import sheet
        seen = set()
        for pid in self.pages:
            parts = [part for part, _ in coverage.said((self.out / "work" / pid / "index.html").read_text(encoding="utf-8"))]
            self.assertEqual(parts, [x for x in sheet.ORDER if x in parts], pid)
            self.assertLessEqual(set(sheet.NEEDED), set(parts), pid)
            seen |= set(parts)
        self.assertEqual(seen, set(sheet.ORDER))

    def test_a_dropped_a_doubled_a_moved_and_a_new_text_are_caught(self):
        page = (self.out / "work" / "hikite" / "index.html").read_text(encoding="utf-8")
        p = self.pages["hikite"]
        said = lambda text: build.inline(text)
        why, ethos = f'<p class="lede">{said(p["why"]["text"])}</p>', f'<p class="lede">{said(p["ethos"]["text"])}</p>'
        step = [f'<h3><a href="../{x["page"]}/">{said(x["title"])}</a></h3><p>{said(x["text"])}</p>' for x in p["strategy"]["part"]]
        built_, here = '<section class="band sec built" id="built">', '<section class="band sec split" id="here">'
        for name, spoiled, want in (
                ("dropped", page.replace(why, ""), {("why.text", "MISSING")}), ("doubled", page.replace(why, why + why), {(repr(p["why"]["text"][:60]), "NO FIELD")}),
                ("in another part", page.replace(why, "\0").replace(ethos, why).replace("\0", ethos),
                 {("why.text", "MISSING"), ("ethos.text", "MISSING"), (repr(p["ethos"]["text"][:60]), "NO FIELD"), (repr(p["why"]["text"][:60]), "NO FIELD")}),
                ("in another order", page.replace(step[0], "\0").replace(step[1], step[0]).replace("\0", step[1]), {("the order of #strategy", "MISSING")}),
                ("the parts in another order", page.replace(built_, "\0").replace(here, built_).replace("\0", here).replace('id="built"', "\0"), None),
                ("a letter changed", re.sub(r"(<h1[^>]*>.*?)hikiteOS", r"\1HikiteOS", page, count=1), {("name", "MISSING"), ("'HikiteOS'", "NO FIELD")}),
                ("invented", page.replace(why, why + "<p>Award-winning</p>"), {("'Award-winning'", "NO FIELD")}),
                ("invented, in no paragraph", page.replace(why, why + "Award-winning"), {("'Award-winning'", "NO FIELD")})):
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                self.assertNotEqual(spoiled, page)
                f = pathlib.Path(tmp) / "work" / "hikite" / "index.html"
                f.parent.mkdir(parents=True)
                f.write_text(spoiled, encoding="utf-8")
                got = {(r[1], r[2]) for r in self.wrong(coverage.page_rows(p, self.pages, self.site, tmp))}
                self.assertEqual(got, want) if want is not None else self.assertIn(("the order of the parts", "MISSING"), got)

    def test_not_shown_only_with_a_reason(self):
        known = {*coverage.NOT_TEXT.values(), *coverage.NOT_SHOWN.values(), coverage.KEPT, coverage.NO_PAGE, coverage.METHOD_OUT, coverage.METHOD_INPUT, "a switch, not content"}
        for pid, field, status, note in self.rows:
            if status == "not shown" and not note.startswith("[work.moved]"):
                self.assertIn(note, known, f"{pid} {field}")

    def test_the_folder_gives_the_head_its_kind_and_its_summary(self):
        got = {r[0]: r for r in self.rows if r[1] == "summary" and r[2] == "shown" and r[3] == "the head of its page"}
        self.assertEqual(set(got), set(self.pages) & set(CASES))
        for pid, p in self.pages.items():
            if pid not in CASES:   # a page with no folder says its line
                self.assertIn(f'<meta name="description" content="{build.esc(p["line"])}">', (self.out / "work" / pid / "index.html").read_text(encoding="utf-8"))

    def test_no_page_is_over_its_words(self):
        counts = coverage.page_words(ROOT, self.out)
        self.assertEqual(set(counts), set(self.pages))
        for pid, n in counts.items():
            self.assertLessEqual(n, coverage.PAGE_WORDS, f"{pid}: {n} words")
            self.assertGreater(n, 300, pid)   # the count reads the page, not nothing

    def test_a_page_over_its_words_fails(self):
        import contextlib
        import io
        with mock.patch.object(coverage, "PAGE_WORDS", 300), contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(coverage.main(["coverage.py", str(self.out)]), 1)
        self.assertIn("OVER: the page of hikite has ", said.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(coverage.main(["coverage.py", str(self.out)]), 0)


# ---------------------------------------------------------------- provenance

class Texts(HTMLParser):
    """Every text node of a page outside <script>, with the tag it sits in."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.stack = [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        if tag not in coverage.Page.VOID | {"meta", "link"}:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.out.append((self.stack[-1] if self.stack else "", data))


def corpus_strings(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from corpus_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from corpus_strings(v)
    else:
        yield str(value)


def corpus(root, pids):
    """The words a page may carry: the folders `pids` (case.toml, case.md, diagrams, facts.json; `pages`: the texts of the pages of the projects),
    site.toml, and the names and ids of every project (the home names them)."""
    parts = list(corpus_strings(tomllib.loads((root / "site.toml").read_text(encoding="utf-8"))))
    for d in (root / "content").iterdir():
        if not d.is_dir():
            continue
        parts.append(d.name)
        case = tomllib.loads((d / "case.toml").read_text(encoding="utf-8")) if (d / "case.toml").exists() else {}
        parts.append(case.get("name", ""))
        if d.name == project.FOLDER:
            parts += [t for p in project.load(root / "content").values() for t in (corpus_strings(p) if d.name in pids else [p["name"]])]
            continue
        if d.name not in pids:
            continue
        parts += corpus_strings(case)
        for table in ("shows", "links", "role", "outcome"):   # keys a page uses as labels
            parts += list(case.get(table, {}))
        if (d / "case.md").exists():
            parts.append((d / "case.md").read_text(encoding="utf-8"))
        if (d / "facts.json").exists():
            parts += corpus_strings(json.loads((d / "facts.json").read_text(encoding="utf-8")))
        for f in sorted((d / "diagrams").glob("*.json")) if (d / "diagrams").is_dir() else []:
            parts += corpus_strings(json.loads(f.read_text(encoding="utf-8")))
    return "\n".join(coverage.plain(p) for p in parts)


COMPUTED = re.compile(r"^[\d\W_]+$")   # counts, code numbers, dates and the punctuation between them
_DAY = r"\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(?: \d{4})?"
DAYS = re.compile(rf"^{_DAY}(?: – {_DAY})?$", re.I)   # row S1: a computed day, or two with a dash (the home's Pace band)


def allowed(node, text, ui):
    """A text node is data (a substring of `text`), a fixed UI string, a computed number, a fixed string followed by
    a number ("Fig. 01") or a count followed by one ("6 held"), or pieces of those joined by a separator: a page title joins with a middle dot, a source
    line with a colon, a diagram's accessible description joins its labels with full stops."""
    def one(t):
        t = t.strip()
        if not t or COMPUTED.match(t) or DAYS.match(t) or t in ui or t in text:
            return True
        core = re.sub(r"\s*\d+$", "", t)
        if core != t and core in ui:
            return True
        count = re.sub(r"^\d+\s+", "", t)   # a count before a fixed word: the verdict bar's "6 held" (row R7)
        return count != t and count in ui
    t = coverage.norm(node)
    if one(t):
        return True
    parts = re.split(r"\s+·\s+|·|[.:;?]\s+", t)
    return len(parts) > 1 and all(one(p) or one(p.rstrip(".?")) for p in parts)


class Provenance(unittest.TestCase):
    """Nothing appears on a page that is not in the folder, site.toml, the fixed UI strings or a computed number."""

    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.out = built()
        cls.ui = {coverage.norm(s) for s in (*build.UI, *project.UI)} | {coverage.norm(w) for w in viz.UI_WORDS}
        # computed: the bar's initials, from site.toml's title
        cls.ui.add(coverage.norm(build.load_toml(ROOT / "site.toml").get("title", "")))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def unexplained(self, page, pids, root=ROOT):
        text = corpus(root, pids)
        p = Texts()
        p.feed(page.read_text(encoding="utf-8"))
        return [n for _, n in p.out if not allowed(n, text, self.ui)]

    def test_every_text_node_is_accounted_for(self):
        every = [d.name for d in (ROOT / "content").iterdir() if d.is_dir()]
        self.assertEqual(self.unexplained(self.out / "index.html", every), [], "home")
        self.assertEqual(self.unexplained(self.out / "work" / "index.html", every), [], "work")

    def test_the_page_of_a_project(self):
        """Its texts are Coverage's; here the rest of it: the bar, the foot, and the words of the pictures, which are the project's name, its own
        logo, or the word of a step, and those of its drawing (tools/drawings.py)."""
        logos = {"grv", "handbook"}   # what a logo says that no name does: groovebox signs with three letters, the reference is a handbook
        for pid, p in project.load(ROOT / "content").items():
            page = self.out / "work" / pid / "index.html"
            drawn = {coverage.norm(t) for t in re.findall(r">([^<]+)<", drawings.draw(pid, p["name"]))}
            self.assertEqual([n for n in self.unexplained(page, {"pages", pid}) if coverage.norm(n) not in logos | drawn], [], pid)
        self.assertLessEqual(logos, {coverage.norm(w) for pid in ("groovebox", "wado-ryu") for w in re.findall(r"<text[^>]*>([^<]+)<", pictures.brand(pid, ""))})

    def test_an_invented_word_is_caught(self):
        page = self.out / "work" / "index.html"
        text = page.read_text(encoding="utf-8")
        page.write_text(text.replace("</h1>", "</h1><p>Award-winning</p>", 1), encoding="utf-8")
        try:
            self.assertEqual(self.unexplained(page, {"pages"}), ["Award-winning"])
        finally:
            page.write_text(text, encoding="utf-8")

    def test_fixed_strings_live_in_one_list(self):
        """Every literal word in templates/ is one of build.UI."""
        for f in sorted((ROOT / "templates").glob("*.html")):
            p = Texts()
            p.feed(re.sub(r"\{\{\s*\w+\s*\}\}", " ", f.read_text(encoding="utf-8")))
            for _, node in p.out:
                self.assertTrue(allowed(node, "", self.ui), f"{f.name}: {node.strip()!r} is not in build.UI")


# ---------------------------------------------------------------- the pages

class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.out = built()
        # the home's own tests here are of the order "today"; the new order's are tests/test_home_lead.py
        root, site = old_home(cls.tmp.name)
        cls.home = (site / "index.html").read_text(encoding="utf-8")
        cls.site = tomllib.loads((root / "site.toml").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_home_counts_and_totals_come_from_the_data(self):
        dirs = [d for d in (ROOT / "content").iterdir() if (d / "case.toml").exists() or (d / "facts.json").exists()]   # row STACK: content/stack/ is no project
        facts = [json.loads((d / "facts.json").read_text(encoding="utf-8")) for d in dirs if (d / "facts.json").exists()]
        decisions = [x for pid in CASES for x in tomllib.loads(
            (ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8")).get("decisions", [])]
        totals = dict((w, int(n)) for n, w in re.findall(r'<li><span class="value">(\d+)</span> ([a-z ]+)</li>', self.home))
        self.assertEqual(totals["projects"], len(dirs))
        self.assertEqual(totals["case studies"], sum(p["page"] for p in build.load_projects(ROOT / "content", self.site)))   # row PF-37: those with a page
        self.assertEqual(totals["commits"], sum(f.get("commits", 0) for f in facts))
        # row T2b: no verdict on any page, so no count of decisions held or needing work
        self.assertEqual(set(totals), {"projects", "case studies", "commits"})
        self.assertTrue(decisions)
        self.assertIn(f'<span class="big count">{len(dirs):02d}</span>', self.home)

    def test_home_rows_codes_and_first_stat(self):
        shown = [p["id"] for p in build.load_projects(ROOT / "content", self.site)]   # featured, then the rest
        for pid in self.site["featured"]:
            row = re.search(rf'<li class="project[^"]*" id="p-{re.escape(pid)}">(.*?)</li>', self.home, re.S).group(1)
            n = shown.index(pid) + 1
            self.assertIn(f'<span class="code">{n:02d} / {len(shown):02d}</span>', row)
            if pid in CASES:
                case = tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8"))
                self.assertIn(f'href="work/{pid}/"', row)
                self.assertIn(build.inline(case["stats"][0]["label"]), row)
                self.assertNotIn(build.inline(case["stats"][1]["label"]), row)
                self.assertIn(f'<p class="line">{build.inline(case["line"])}</p>', row)
            else:
                self.assertNotIn('href="work/', row)
                self.assertIn("No case study yet", row)
                facts = json.loads((ROOT / "content" / pid / "facts.json").read_text(encoding="utf-8"))
                self.assertIn(f'<span class="value">{facts["commits"]}</span>', row)

    def test_home_row_shows_five_things_in_one_link_to_the_page(self):
        """Row R9: a project's row is code, name, kind, its `line` and its first stat (value and label), nothing else
        from the folder, in one link, to its page, or to the one that took it in. Source order: code, kind,
        name, line, stat, the order a phone shows them, so a screen reader reads the row as it is seen."""
        for pid in CASES:
            row = re.search(rf'<li class="project[^"]*" id="p-{re.escape(pid)}">(.*?)</li>', self.home, re.S).group(1)
            case = tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            live = (case.get("links") or {}).get("live")   # row S2: a second link, to the app itself, when stated
            self.assertEqual(re.findall(r'<a\b[^>]*href="([^"]*)"', row), [f"work/{self.site['work']['moved'].get(pid, pid)}/"] + ([live] if live else []), pid)
            p = Texts()
            p.feed(row)
            shown = [coverage.norm(t) for _, t in p.out if t.strip()]
            want = [None, case["kind"], case["name"], case["line"]]
            if pid in STAT_CASES:
                want += [case["stats"][0]["value"], case["stats"][0]["label"]]
            if live:
                want.append("Live")
            self.assertEqual(len(shown), len(want), f"{pid}: {shown}")
            self.assertRegex(shown[0], r"^\d\d / \d\d$", pid)    # the code, computed
            for got, exp in zip(shown[1:], want[1:]):
                self.assertEqual(got, coverage.norm(coverage.plain(exp)), pid)

    def test_thesis_has_one_orange_word_of_its_own(self):
        h1 = re.search(r'<section class="band hero">\s*(?:<p class="who">.*?</p>)?<h1 class="display">(.*?)</h1>', self.home, re.S).group(1)
        self.assertEqual(len(re.findall(r"<em>", h1)), 1)
        # the words are the data's; only a one-letter word's space is a no-break one (build.keep_short)
        self.assertEqual(re.sub(r"</?em>", "", h1).replace("\u00a0", " "), build.esc(self.site["thesis"].replace("*", "")))

    def test_method_tiles_are_the_shows_keys(self):
        tiles = re.findall(r'<li><span class="label">([^<]+)</span><p>', self.home)
        self.assertEqual(tiles, [build.label_of(k) for k in build.SHOWS_ORDER])

    def test_misplaced_summary_is_a_data_defect(self):
        # a fixture, not the real rlx (its summary is at the top level since F3's X3 fix)
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "content" / "rlx").mkdir(parents=True)
            (root / "content" / "rlx" / "case.toml").write_text('id = "rlx"\n[method]\nsummary = "s"\n', encoding="utf-8")
            bad = coverage.defects(root)
            self.assertIn(("rlx", "content/rlx/case.toml", "method.summary"), [r[:3] for r in bad])
        self.assertNotIn("method.summary", [r[2] for r in coverage.defects(ROOT)])
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "content" / "x").mkdir(parents=True)
            (root / "content" / "x" / "case.toml").write_text('summary = "ok"\n[method]\nsummary = "m"\n', encoding="utf-8")
            self.assertEqual(coverage.defects(root), [])


# ---------------------------------------------------------------- in Chrome

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _browser import CHROME, clamp_boxes  # noqa: E402
try:
    from playwright.sync_api import sync_playwright
except ImportError:   # pragma: no cover
    sync_playwright = None
# The faces the older home is measured in: the web fonts; the system's fallback for them (every .woff2 request fails, so
# theme.css's stacks fall through to Arial Narrow, Arial, sans-serif and the system monospace); Liberation Sans and
# Liberation Mono named outright (metric twins of Arial and Courier New, the common fallback on Linux).
FACES = {
    "web fonts": (False, ""),
    "system fallback": (True, ""),
    "Liberation Sans": (True, ':root { --sans: "Liberation Sans", Arial, sans-serif !important; '
                              '--mono: "Liberation Mono", "Courier New", monospace !important; }'),
}


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class Browser(unittest.TestCase):
    """The home of layout "today" (rows R9 and R10) with every case as a row and a square. The page of a project: tests/test_sheet.py."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.site = pathlib.Path(cls.tmp.name) / "site"
        build_squares(cls.tmp.name, cls.site / "squares")

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(cls.site)))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # ---------------------------------------------------------------- the home's rows (row R9)

    # row R9: the Work band, its head bar and the five rows, at most this tall at 412 px (1150 under R9; row R10 makes
    # each first stat a large number beside its label and sets the phone list's ceiling at 1250)
    # row G1 (Pedro, 6 Dec 2026: "projects will come"): the ceiling is per project, 250 px a row, so it was 1250 at five
    HOME_ROW_MAX = 250
    HOME_ROWS_MAX = HOME_ROW_MAX * len(CASES)
    HOME_JS = """() => {
      const r = e => e.getBoundingClientRect(), band = document.querySelector('#work');
      const rows = [...band.querySelectorAll('ul.projects > li')];
      const lines = [...band.querySelectorAll('ul.projects .line')].map(p => {   // characters on each drawn line
        const words = [], walk = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
        for (let n; (n = walk.nextNode());)
          for (const m of n.textContent.matchAll(/\\S+/g)) {
            const g = document.createRange(); g.setStart(n, m.index); g.setEnd(n, m.index + m[0].length);
            words.push({top: Math.round(g.getClientRects()[0].top), n: m[0].length});
          }
        const by = {};
        for (const w of words) by[w.top] = (by[w.top] || -1) + w.n + 1;
        return {most: Math.max(...Object.values(by)), fs: parseFloat(getComputedStyle(p).fontSize)};
      });
      return {band: r(band).height, rows: r(rows[rows.length - 1]).bottom - r(rows[0]).top, n: rows.length, lines};
    }"""

    def home(self, widths, schemes=("light",), face="web fonts", spoil=""):
        """{(width, scheme): what HOME_JS measures on the home}; `spoil` is a script run first (the failing proof)."""
        block, css = FACES[face]
        out = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for scheme in schemes:
                    for width in widths:
                        ctx = b.new_context(viewport={"width": width, "height": 915}, color_scheme=scheme)
                        page = ctx.new_page()
                        if block:
                            page.route("**/*.woff2", lambda r: r.abort())
                        page.goto(f"{self.base}/squares/")
                        if css:
                            page.add_style_tag(content=css)
                        page.evaluate("document.fonts.ready.then(() => true)")
                        if spoil:
                            page.evaluate(spoil)
                        out[width, scheme] = page.evaluate(self.HOME_JS)
                        ctx.close()
            finally:
                b.close()
        return out

    def over_ceiling(self, measured):
        return [f"{w} px {s}: the Work band is {m['band']:.0f} px, {m['band'] - self.HOME_ROWS_MAX:.0f} over "
                f"{self.HOME_ROWS_MAX}" for (w, s), m in measured.items() if m["band"] > self.HOME_ROWS_MAX]

    def test_the_home_rows_within_their_height(self):
        """Rows R9 and R10: at 412 px the Work band (its head bar and the five rows, as R9's 765 px before was measured)
        is at most 1250 px (R10; 1150 under R9) in both themes and in the fallback faces; the heights are written to stderr. The five rows
        themselves are less (the band less its head bar)."""
        seen = {}
        for face in FACES:
            m = self.home([412], ("light", "dark") if face == "web fonts" else ("light",), face)
            self.assertEqual(self.over_ceiling(m), [], face)
            for k, v in m.items():
                self.assertEqual(v["n"], len(STAT_CASES))
                self.assertLess(v["rows"], v["band"])
                seen[(face,) + k] = v
        sys.stderr.write("\nHome at 412 (ceiling %d): %s\n" % (self.HOME_ROWS_MAX, ", ".join(
            f"{f} {s}: band {v['band']:.0f}, rows {v['rows']:.0f}" for (f, w, s), v in sorted(seen.items()))))

    def test_the_home_ceiling_catches_a_taller_row(self):
        """The failing proof of the ceiling: each row's line said three times (as a longer `line` would be) takes the
        band past 1250 px at 412, and the same check reports it."""
        spoil = "document.querySelectorAll('ul.projects .line').forEach(p => p.textContent = (p.textContent + ' ').repeat(3))"
        found = self.over_ceiling(self.home([412], spoil=spoil))
        self.assertEqual(len(found), 1, found)
        self.assertIn("412 px light: the Work band is", found[0])

    def test_the_home_line_keeps_the_measure(self):
        """Row R9: the line on each row is reading text (at least 14 px) and no drawn line of it holds more than 75
        characters, from 320 to 2560 px."""
        for (width, _), m in self.home((320, 360, 412, 600, 768, 1024, 1280, 1440, 1920, 2560)).items():
            self.assertEqual(len(m["lines"]), m["n"], width)
            for ln in m["lines"]:
                self.assertGreaterEqual(ln["fs"], 14, f"{width} px: the line is {ln['fs']} px")
                self.assertLessEqual(ln["most"], 75, f"{width} px: a line of {ln['most']} characters")

    # ---------------------------------------------------------------- the home, second cut (row R10)

    FOLD_SIZES = ((1280, 800), (1440, 900), (1920, 1080))   # the hero ends at the fold at these screens
    SQUARE_WIDTHS = (1024, 1280, 1440, 1920, 2560)           # the projects are one row of square links
    FOLD_SLACK = 8        # px: the terrain's bottom edge within this of the fold
    SQUARE_SLACK = 1      # px: a square's width and height differ by at most this
    # row G1: the Work band at 1440 by 900 is at most 300 px a row of five squares (a square is about 260 px wide there)
    WORK_MAX_1440 = 300 * -(-len(CASES) // 5)
    R10_JS = """() => {
      const R = e => e.getBoundingClientRect(), shown = e => e && getComputedStyle(e).display !== 'none';
      const hit = (a, b) => a.left < b.right - .5 && b.left < a.right - .5 && a.top < b.bottom - .5 && b.top < a.bottom - .5;
      const h1 = document.querySelector('.hero h1'), fs = parseFloat(getComputedStyle(h1).fontSize);
      const terrain = R(document.querySelector('.terrain')), work = R(document.querySelector('#work'));
      const sq = document.querySelector('.stance-sq.in-terrain'), fig = document.querySelector('.terrain-band .fig');
      const svg = [...document.querySelectorAll('.terrain svg.topo')].find(shown);
      const covers = [shown(sq) ? R(sq) : null, R(fig)].filter(Boolean);
      const peaks = [...svg.querySelectorAll('.pk')].map(a => {
        const r = R(a);
        return {name: a.getAttribute('aria-label'), inside: r.left >= terrain.left - .5 && r.right <= terrain.right + .5 &&
                r.top >= terrain.top - .5 && r.bottom <= terrain.bottom + .5, covered: covers.some(c => hit(r, c))};
      });
      const squares = [...document.querySelectorAll('#work > .projects > .project')].map(li => {
        const r = R(li), a = li.querySelector(':scope > a, :scope > .row'), cs = getComputedStyle(a);
        const box = {left: r.left + parseFloat(cs.paddingLeft) - 1, right: r.right - parseFloat(cs.paddingRight) + 1,
                     top: r.top + parseFloat(cs.paddingTop) - 1, bottom: r.bottom - parseFloat(cs.paddingBottom) + 1};
        // each text block of the square (the code, the kind, the name, the line, the stat's value and label) and the
        // arrow: inside the square's padding box (the code's orange block may reach 2 px past it, X28), none on another
        const parts = [...a.querySelectorAll('.code, .kind, h3, .line, .value, .stat-label')].map(e => ({c: e.className || e.tagName, r: R(e)}));
        const arrow = getComputedStyle(a, '::after');
        const out = parts.filter(p => p.r.left < box.left - 2 || p.r.right > box.right + 2 || p.r.top < box.top - 2 ||
                                      p.r.bottom > box.bottom + 2).map(p => p.c);
        const over = [];
        for (let i = 0; i < parts.length; i++)
          for (let j = i + 1; j < parts.length; j++)
            if (parts[i].r.width && parts[j].r.width && hit(parts[i].r, parts[j].r)) over.push(parts[i].c + ' / ' + parts[j].c);
        const line = li.querySelector('.line'), lcs = getComputedStyle(line);
        const lab = li.querySelector('.stat-label'), scs = getComputedStyle(lab);
        const top = e => R(li.querySelector(e)).top, bot = e => R(li.querySelector(e)).bottom;
        return {w: r.width, h: r.height, out, over, arrow: arrow.content, line: line.textContent,
                lines: Math.round(line.clientHeight / parseFloat(lcs.lineHeight)), cut: line.scrollHeight > line.clientHeight + 1,
                clamp: parseInt(lcs.webkitLineClamp) || 0,
                inner: li.clientWidth, gaps: {code_kind: top('.kind') - bot('.code'), name_line: top('.line') - bot('h3'),
                                              line_stat: top('.value') - bot('.line')},   // row S5: the name is the headline
                label: {clamp: parseInt(scs.webkitLineClamp) || 0, lines: Math.round(lab.clientHeight / parseFloat(scs.lineHeight)),
                        cut: lab.scrollHeight > lab.clientHeight + 1}};
      });
      return {fold: innerHeight, page: document.documentElement.scrollHeight, h1: R(h1).height / fs,
              terrainBottom: terrain.bottom, workTop: work.top, workH: work.height, heading: shown(document.querySelector('#work > h2')),
              band: shown(document.querySelector('.stance-band')), square: shown(sq) ? [R(sq).left, R(sq).top, R(sq).width, R(sq).height] : null,
              first: squares.length ? R(document.querySelector('#work .project')).left : null, peaks, squares};
    }"""

    def r10(self, sizes, schemes=("light", "dark"), spoil=""):
        """{(width, height, scheme): what R10_JS measures on the home, from the top}; `spoil` a script run first."""
        out = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for scheme in schemes:
                    for width, height in sizes:
                        ctx = b.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
                        page = ctx.new_page()
                        page.goto(f"{self.base}/squares/")
                        page.evaluate("document.fonts.ready.then(() => true)")
                        if spoil:
                            page.evaluate(spoil)
                        out[width, height, scheme] = page.evaluate(self.R10_JS)
                        ctx.close()
            finally:
                b.close()
        return out

    def fold_faults(self, measured):
        bad = []
        for (w, h, s), m in measured.items():
            at = f"{w} x {h} {s}"
            if abs(m["fold"] - m["terrainBottom"]) > self.FOLD_SLACK:
                bad.append(f"{at}: the terrain ends at {m['terrainBottom']:.1f} px, the fold is {m['fold']}")
            if m["workTop"] < m["terrainBottom"] - .5:
                bad.append(f"{at}: the squares begin at {m['workTop']:.1f} px, above the terrain's end")
            if m["h1"] > 1.5:
                bad.append(f"{at}: the headline is {m['h1']:.2f} of its size tall, more than one line")
            bad += [f"{at}: the peak {k['name']} is " + ("covered" if k["covered"] else "clipped")
                    for k in m["peaks"] if k["covered"] or not k["inside"]]
        return bad

    def square_faults(self, measured):
        bad = []
        for (w, h, s), m in measured.items():
            for n, q in enumerate(m["squares"], 1):
                at = f"{w} px {s}, square {n}"
                if abs(q["w"] - q["h"]) > self.SQUARE_SLACK:
                    bad.append(f"{at}: {q['w']:.1f} x {q['h']:.1f}, not square")
                bad += [f"{at}: {c} runs out of the square" for c in q["out"]]
                bad += [f"{at}: {c} overlap" for c in q["over"]]
        return bad

    def test_the_hero_ends_at_the_fold(self):
        """Row R10: at 1280 x 800, 1440 x 900 and 1920 x 1080, in both themes, the headline is one line, the terrain's
        bottom edge is within 8 px of the fold, the squares begin under it, and every peak (cross, code, count plate) is
        inside the terrain and under neither the orange stance square nor the Fig. 01 plate; the stance square sits on
        the first square's column, at the terrain's top, as wide as a square. No script: the page's only scripts are the
        theme's (templates/base.html), and the home's layout reads none."""
        m = self.r10(self.FOLD_SIZES)
        self.assertEqual(self.fold_faults(m), [])
        for (w, h, s), v in m.items():
            self.assertFalse(v["band"], (w, s))
            left, top, side, tall = v["square"]
            self.assertAlmostEqual(left, v["first"], delta=.5)
            self.assertAlmostEqual(side, v["squares"][0]["w"], delta=1)
            self.assertAlmostEqual(side, tall, delta=1)
            self.assertEqual(len(v["peaks"]), len(STAT_CASES) - 1)   # rcl has no commit count, so no peak (row PF-WORK)
        sys.stderr.write("\nHome first screen (terrain end vs fold): %s\n" % ", ".join(
            f"{w}x{h} {s} {v['terrainBottom']:.1f}/{v['fold']}" for (w, h, s), v in sorted(m.items())))

    def test_the_fold_check_catches_a_short_terrain(self):
        """The failing proof: without the first screen's height the terrain stops short of the fold, a wider headline
        breaks onto two lines, and a peak under the stance square is reported."""
        spoil = ("document.querySelector('.first').style.minHeight = '0';"
                 "document.querySelector('.hero h1').style.fontSize = '200px';"
                 "document.querySelector('.hero h1').style.whiteSpace = 'normal';"
                 "const sq = document.querySelector('.stance-sq.in-terrain'); sq.style.width = '100%';")
        found = self.fold_faults(self.r10([(1440, 900)], ("dark",), spoil))
        self.assertTrue(any("the fold is 900" in f for f in found), found)
        self.assertTrue(any("more than one line" in f for f in found), found)
        self.assertTrue(any("is covered" in f for f in found), found)

    def test_the_squares_are_square(self):
        """Row R10: at 1024, 1280, 1440, 1920 and 2560 px, in both themes, the five projects are one row of squares
        (width and height within 1 px), each one link to its page, with no text running out of a square or over
        another text of it; no Work heading; the arrow is drawn; a `line` longer than two lines is cut to two by a line
        clamp (an ellipsis) and its whole text is in the page. At 1440 x 900 the Work band is at most 300 px a row."""
        m = self.r10([(w, 900) for w in self.SQUARE_WIDTHS])
        self.assertEqual(self.square_faults(m), [])
        lines = {pid: tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8"))["line"] for pid in CASES}
        for (w, h, s), v in m.items():
            self.assertFalse(v["heading"], (w, s))
            tops = {round(q["w"]) for q in v["squares"]}
            self.assertEqual(len(tops), 1, (w, s, tops))
            for q in v["squares"]:
                self.assertEqual(q["arrow"], '"↗"')
                self.assertEqual(q["clamp"], 2)
                self.assertLessEqual(q["lines"], 2)
                self.assertIn(coverage.norm(q["line"]), [coverage.norm(coverage.plain(t)) for t in lines.values()])
        heights = {s: v["workH"] for (w, h, s), v in m.items() if w == 1440}
        for s, height in heights.items():
            self.assertLessEqual(height, self.WORK_MAX_1440, s)
        sys.stderr.write("\nHome squares: %s; Work at 1440 x 900: %s\n" % (
            ", ".join(f"{w} {s} {v['squares'][0]['w']:.1f}x{v['squares'][0]['h']:.1f}" for (w, h, s), v in sorted(m.items())),
            ", ".join(f"{s} {x:.0f}" for s, x in sorted(heights.items()))))

    def test_the_square_check_catches_a_long_name(self):
        """The failing proof: a name many times as long, which no square holds, runs into the text above it; a square
        stretched taller than wide is reported."""
        spoil = "const h = document.querySelector('#work .project h3'); h.textContent = (h.textContent + ' ').repeat(8);"
        found = self.square_faults(self.r10([(1280, 800)], ("light",), spoil))
        self.assertTrue(any("square 1:" in f and ("overlap" in f or "runs out" in f) for f in found), found)   # row S5: the name is over the line and pushes it into the stat or out of the square
        spoil = "document.querySelector('#work .project').style.aspectRatio = '1 / 1.2';"
        found = self.square_faults(self.r10([(1280, 800)], ("light",), spoil))
        self.assertTrue(any("square 1: 256.0 x 307.2, not square" in f for f in found), found)

    # the rhythm in a square (design/theme.css, --sq-top and --sq-gap): by the square's inner width, the least gap
    # between the code and the kind, the name and the line, the line and the stat (row S5: the name is the headline); under 248 px and from 248
    # to 275 px the declared exemption (half the rhythm, 8 px), from 276 px the rhythm (16 px)
    def square_rhythm(self, inner):
        half, full = 8, 16
        if inner >= 276:
            return {"code_kind": full, "name_line": full, "line_stat": full}
        if inner >= 248:
            return {"code_kind": half, "name_line": full, "line_stat": full}
        return {"code_kind": half, "name_line": half, "line_stat": half}

    def rhythm_faults(self, measured):
        bad = []
        for (w, h, s), m in measured.items():
            for n, q in enumerate(m["squares"], 1):
                for k, least in self.square_rhythm(q["inner"]).items():
                    if q["gaps"][k] < least - .5:
                        bad.append(f"{w} px {s}, square {n}: {k} {q['gaps'][k]:.1f} px, under {least}")
        return bad

    def test_the_square_keeps_the_rhythm(self):
        """Row R10 (fix): in every square at 1024, 1280, 1440, 1920 and 2560 px, in both themes, the stat's label to the
        line and the line to the kind are at least 16 px apart from a square 248 px wide inside (8 px under it, the
        declared exemption: a three-line label leaves no more at 1024), the code to the number 16 px from 276 px (8 under
        it); the gaps are written to stderr."""
        m = self.r10([(w, 900) for w in self.SQUARE_WIDTHS])
        self.assertEqual(self.rhythm_faults(m), [])
        self.assertTrue(all(q["inner"] >= 276 for (w, h, s), v in m.items() if w >= 1440 for q in v["squares"]))
        sys.stderr.write("\nSquare gaps (code-value / label-line / line-kind, least of five): %s\n" % ", ".join(
            f"{w} {s} " + " / ".join(f"{min(q['gaps'][k] for q in v['squares']):.1f}" for k in ("code_kind", "name_line", "line_stat"))
            for (w, h, s), v in sorted(m.items())))

    def test_the_rhythm_check_catches_a_tight_square(self):
        """The failing proof: the line and the kind set with no margin, at 1440 (where 16 px is due) and at 1024 (where
        8 px is), are reported."""
        spoil = ("document.querySelectorAll('#work .project .line, #work .project .kind')"
                 ".forEach(e => e.style.marginTop = '0');")
        found = self.rhythm_faults(self.r10([(1440, 900), (1024, 900)], ("dark",), spoil))
        self.assertTrue(any(f.startswith("1440 px dark, square 1: name_line") and "under 16" in f for f in found), found)
        self.assertTrue(any(f.startswith("1024 px dark, square 1: name_line") and "under 8" in f for f in found), found)

    def test_the_stat_label_is_cut_at_three_lines(self):
        """Row R10 (fix): in a square the first stat's label is cut at three lines by a declared line clamp (@clamp
        .project .stat-label), so a label four times as long leaves the kind and the name inside the square at 1024 px,
        the narrowest square, and the rhythm held; without the clamp the same label pushes them out (the failing proof)."""
        self.assertIn(".project .stat-label", clamp_boxes(self.site / "squares"))
        long = "document.querySelectorAll('#work .project .stat-label').forEach(e => e.textContent = (e.textContent + ' ').repeat(4));"
        m = self.r10([(1024, 900)], ("light",), long)
        self.assertEqual(self.square_faults(m) + self.rhythm_faults(m), [])
        for q in m[1024, 900, "light"]["squares"]:
            self.assertEqual(q["label"]["clamp"], 3)
            self.assertEqual(q["label"]["lines"], 3)
            self.assertTrue(q["label"]["cut"])
        unclamped = long + "document.querySelectorAll('#work .project .stat-label').forEach(e => e.style.webkitLineClamp = 'none');"
        found = self.square_faults(self.r10([(1024, 900)], ("light",), unclamped))
        self.assertTrue(any("runs out of the square" in f or "overlap" in f for f in found), found)

    def test_the_phone_keeps_the_list(self):
        """Row R10: below 768 px the R9 list stays (one row each, the Work heading, the stance band full width), with
        each first stat a large number beside its label; at 412 x 915 the headline and the terrain end above the fold.
        From 768 to 1023 px the squares are three across and the stance square is the sixth."""
        m = self.r10([(412, 915)], ("light", "dark"))
        for k, v in m.items():
            self.assertLessEqual(v["terrainBottom"], 915, k)
            self.assertTrue(v["heading"] and v["band"], k)
            self.assertIsNone(v["square"], k)
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                ctx = b.new_context(viewport={"width": 412, "height": 915})
                page = ctx.new_page()
                page.goto(f"{self.base}/squares/")
                page.evaluate("document.fonts.ready.then(() => true)")
                side = page.evaluate("""() => [...document.querySelectorAll('#work .project .fact')].map(f => {
                  const v = f.querySelector('.value').getBoundingClientRect(), l = f.querySelector('.stat-label').getBoundingClientRect();
                  return [parseFloat(getComputedStyle(f.querySelector('.value')).fontSize), l.left >= v.right, l.top < v.bottom];
                })""")
                self.assertTrue(side)
                for fs, beside, level in side:
                    self.assertGreaterEqual(fs, 30)
                    self.assertTrue(beside and level, side)
                page.set_viewport_size({"width": 820, "height": 1180})
                grid = page.evaluate("""() => {
                  const R = e => e.getBoundingClientRect();
                  const items = [...document.querySelectorAll('#work .project'), document.querySelector('.stance-sq.in-grid')];
                  return items.map(e => [Math.round(R(e).left), Math.round(R(e).top), R(e).width, R(e).height]);
                }""")
                ctx.close()
            finally:
                b.close()
        # row G1: three across, as many rows as the projects and the stance square need
        self.assertEqual(len({t for _, t, _, _ in grid}), -(-len(grid) // 3))
        self.assertEqual(sum(1 for _, t, _, _ in grid if t == grid[0][1]), min(3, len(grid)))
        self.assertEqual(grid[-1][1], max(t for _, t, _, _ in grid))   # the stance square follows the last project
        for _, _, w, h in grid:
            self.assertAlmostEqual(w, h, delta=1)

    def test_no_sideways_scroll(self):
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (360, 412, 768, 1280):
                    for scheme in ("light", "dark"):
                        ctx = b.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme)
                        page = ctx.new_page()
                        page.goto(f"{self.base}/squares/")
                        page.evaluate("document.fonts.ready.then(() => true)")
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width, f"{width}px {scheme}")
                        ctx.close()
            finally:
                b.close()


class Pilot(unittest.TestCase):
    """The worked example of docs/CONTRACT.md: the folder of a project as one is written (tests/fixtures/pilot/)."""

    def test_the_pilot_checks_with_warnings_only(self):
        import check
        rep = check.check_folder(PILOT, sources=check.source_ids(ROOT / "sources.toml"))
        self.assertEqual([check.fmt(i) for i in rep.errors()], [])


if __name__ == "__main__":
    unittest.main()
