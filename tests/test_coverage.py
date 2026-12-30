"""Row C1: every field of every content folder reaches its page or is listed as not shown, with the reason
(tools/coverage.py); nothing on a page that is not from the data, a fixed UI string or a computed number; the brief and
home rules of PLAN §7 and docs/CONTRACT.md.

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
import viz  # noqa: E402
import _home  # noqa: E402

CASES = sorted(d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists())
# row 113: the case of site.toml [method] has no brief and no deep page on the site: its texts are /method/ (tests/test_pages.py).
# In the fixture sites (pilot_root, old_home, build_squares, tests/_home.py) there is no [method], and it is a case like the others.
PAGED = [c for c in CASES if c != build.method_id(tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8")))]
# row A5: the folders with a written passage; a new folder's placeholder `why` is shown on no page
WHY_CASES = [c for c in PAGED if not build.why_pending(tomllib.loads((ROOT / "content" / c / "case.toml").read_text(encoding="utf-8")).get("why"))]


# row PF9: the cases with four numbers; one with `notes` has four texts, and no shots
STAT_CASES = [c for c in CASES if "stats" in tomllib.loads((ROOT / "content" / c / "case.toml").read_text(encoding="utf-8"))]
SHOT_CASES = [c for c in CASES if (ROOT / "content" / c / "shots").is_dir()]


def built(root=ROOT):
    tmp = tempfile.TemporaryDirectory()
    out = pathlib.Path(tmp.name) / "site"
    build.build(root=root, out=out)
    return tmp, out


PILOT = ROOT / "tests" / "fixtures" / "pilot" / "content" / "groovebox"


def pilot_root(tmp):
    """A copy of the build's inputs under `tmp` with content/groovebox/ replaced by the pilot fixture
    (docs/archive/2026-12-10-groovebox-pilot.md), whose words do not move: what is measured in pixels or words is
    measured on it. site.toml is without its [method]. The repo's content/ is not touched."""
    root = pathlib.Path(tmp) / "pilot"
    for name in ("content", "design", "templates"):
        shutil.copytree(ROOT / name, root / name)
    if (ROOT / "cv.toml").exists():
        shutil.copyfile(ROOT / "cv.toml", root / "cv.toml")
    site = (ROOT / "site.toml").read_text(encoding="utf-8")
    site = _home.no_method(site)   # row 113: here every folder is a case with its two pages
    (root / "site.toml").write_text(site, encoding="utf-8")
    shutil.rmtree(root / "content" / "groovebox", ignore_errors=True)
    shutil.copytree(PILOT, root / "content" / "groovebox")
    return root


def build_pilot(root, out):
    """The site without the home's terrain, which takes minutes to lay out for a set of projects the cache does not
    hold; nothing of the home is read or measured there."""
    import topo
    with mock.patch.object(topo, "home_terrain", lambda projects: ""):
        build.build(root=root, out=out)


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


# ---------------------------------------------------------------- the opening passage (row N2)

def text_of(fragment):
    """What a reader is shown of an HTML fragment, normalised: an SVG's title and desc left out."""
    p = coverage.Page()
    p.feed(re.sub(r"<(title|desc)>.*?</\1>", "", fragment, flags=re.S))
    return " ".join(norm for norm in (coverage.norm(t) for t in p.text) if norm)


class Passage(unittest.TestCase):
    """Row N2: `why` is the first text under the name, above the result, on the brief and in the deep page's head; the
    deep page's lead list keeps What it is and drops Why, so no `why` shows twice on a page; home, method, about and
    CV show no `why`."""

    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.out = built()
        cls.cases = {pid: tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8")) for pid in WHY_CASES}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_why_leads_both_pages(self):
        self.assertTrue(WHY_CASES)
        for pid, case in self.cases.items():
            why = f'<p class="why">{build.inline(case["why"])}</p>'
            result = f'<p class="result">{build.inline(case["outcome"]["result"])}</p>'
            brief = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            sheet = brief[brief.index('id="brief"'):]
            head = re.search(r'<section class="cell c-head">.*?</section>', sheet, re.S).group(0)
            cell = re.search(r'<section class="cell c-summary">(.*?)</section>', sheet, re.S).group(1)
            self.assertLess(sheet.index("</h1>"), sheet.index(why), pid)
            self.assertLess(sheet.index(why), sheet.index(result), pid)
            self.assertNotIn('class="why"', head, pid)
            self.assertEqual(text_of(cell[:cell.index(why)]), "", pid)   # the first text after the name
            deep = (self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")
            top = re.search(r'<section class="band deep-head" id="top">.*?</section>', deep, re.S).group(0)
            self.assertRegex(top, r"</h1>\s*" + re.escape(why) + (r'\s*<ul class="stats">' if pid in STAT_CASES else
                                                                  r'\s*<ul class="links">'), pid)
            lead = re.search(r'<dl class="lead">(.*?)</dl>', deep, re.S).group(1)
            self.assertEqual(re.findall(r"<dt>([^<]*)</dt>", lead), ["What it is"], pid)

    def test_no_why_shows_twice(self):
        """No `why` text appears twice on a page: once on the brief, once on the deep page (its head), on no other."""
        others = {name: text_of((self.out / name / "index.html").read_text(encoding="utf-8"))
                  for name in ("", "method", "about", "cv")}
        for pid, case in self.cases.items():
            w = coverage.plain(case["why"])
            for rel in ("index.html", "deep/index.html"):
                text = text_of((self.out / "work" / pid / rel).read_text(encoding="utf-8"))
                self.assertEqual(text.count(w), 1, f"{pid} {rel}")
            for name, text in others.items():
                self.assertNotIn(w, text, f"{pid}: shown on /{name}")

    def test_a_folder_without_why_shows_no_empty_passage(self):
        p = {"id": "x", "case": {"name": "x", "why": "  "}}
        self.assertEqual(build.case_common(p, {})["why"], "")

    def test_coverage_finds_why_on_both_pages(self):
        rows = coverage.coverage(ROOT, self.out)
        for pid in WHY_CASES:
            self.assertIn((pid, "why", "shown", "brief and deep head"), rows, pid)
        # spoiled: the passage dropped from the brief, then from the deep head
        pid = WHY_CASES[0]
        for rel in ("index.html", "deep/index.html"):
            site = pathlib.Path(self.tmp.name) / rel.replace("/", "-")
            shutil.copytree(self.out, site)
            f = site / "work" / pid / rel
            f.write_text(re.sub(r'<p class="why">.*?</p>', "", f.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
            missing = {(r[0], r[1]) for r in coverage.coverage(ROOT, site) if r[2] == "MISSING"}
            self.assertEqual(missing, {(pid, "why")}, rel)


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pilot_root(cls.tmp.name)
        # one more fixture folder: every kept field and every diagram kind (tests/fixtures/check)
        good = cls.root / "content" / "good"
        shutil.copytree(ROOT / "tests" / "fixtures" / "check" / "good", good)
        shutil.copyfile(ROOT / "tests" / "fixtures" / "check" / "pass" / "kept-fields" / "case.toml", good / "case.toml")
        with (good / "case.md").open("a", encoding="utf-8") as fh:   # every diagram named, so the page shows it folded
            fh.write("".join(f"\n```diagram\n{f.stem}\n```\n" for f in sorted((good / "diagrams").glob("*.json"))
                             if f.stem != "loop"))
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build_pilot(cls.root, cls.out)
        cls.rows = coverage.coverage(cls.root, cls.out)
        cls.ids = sorted(d.name for d in (cls.root / "content").iterdir() if (d / "case.toml").exists())

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_no_field_is_missing(self):
        missing = [r for r in self.rows if r[2] == "MISSING"]
        self.assertEqual(missing, [], "\n".join(f"{r[0]} {r[1]}: {r[3]}" for r in missing))

    def test_every_folder_is_covered(self):
        self.assertEqual(sorted({r[0] for r in self.rows}), self.ids)
        for pid in self.ids:
            fields = {r[1] for r in self.rows if r[0] == pid}
            for must in ("role.me", "outcome.result", *(["outcome.learned"] if pid not in ("rcl", "hikite") else []), "case.md (text)",
                         *(("case.md (shots)",) if pid == "rcl" else ("facts.commits", "case.md (shots)") if pid in SHOT_CASES or pid == "good" else ("notes", "early.lead"))):
                self.assertIn(must, fields, pid)
            self.assertTrue(any(f.startswith("diagrams/") for f in fields), pid)
            self.assertEqual(any(f.startswith("shots/") for f in fields), pid in SHOT_CASES or pid == "good", pid)

    def test_not_shown_only_from_the_list(self):
        for pid, field, status, note in self.rows:
            if status == "not shown":
                self.assertIn(note, coverage.NOT_SHOWN.values(), field)

    def test_a_dropped_field_is_caught(self):
        """The check itself: a page that loses its role, a call, a story paragraph, What I took from it or a diagram
        fails, and so does a folded figure whose summary is gone (row R8)."""
        def missing(pid, edits):
            site = pathlib.Path(self.tmp.name) / "broken"
            shutil.rmtree(site, ignore_errors=True)
            shutil.copytree(self.out, site)
            for rel, pattern, put in edits:
                f = site / "work" / pid / rel
                text, n = re.subn(pattern, put, f.read_text(encoding="utf-8"), count=1, flags=re.S)
                self.assertEqual(n, 1, pattern)
                f.write_text(text, encoding="utf-8")
            return {r[1] for r in coverage.coverage(self.root, site) if r[0] == pid and r[2] == "MISSING"}
        deep, case = "deep/index.html", tomllib.loads((PILOT / "case.toml").read_text(encoding="utf-8"))
        n, _ = build.calls(case)[-1]
        did = build.decision_id(case["decisions"], n)
        for edit, field in (((deep, r'<dl class="role">.*?</dl>', ""), "role.me"),
                            ((deep, r'<figure class="diagram" id="fig-loop".*?</figure>', ""), "diagrams/loop.json"),
                            ((deep, rf'<article class="decision call" id="{did}">.*?</article>', ""), f"decisions[{n}].title"),
                            ((deep, r'<article class="decision change">.*?</article>', ""), "changes[0].text"),
                            ((deep, r'<p class="learned">.*?</p>', ""), "outcome.learned"),
                            (("index.html", r'<p class="learned">.*?</p>', ""), "outcome.learned"),
                            (("index.html", r'<p class="result">.*?</p>', ""), "outcome.result"),
                            ((deep, r"Four files in the repo", ""), "case.md (text)")):
            with self.subTest(field=field, page=edit[0]):
                self.assertIn(field, missing("groovebox", [edit]))
        # a folded figure whose summary is gone: its caption's first sentence is nowhere, so the figure is missing
        self.assertEqual(missing("good", [(deep, r'(<details class="fold" id="fig-gate"[^>]*>)<summary>.*?</summary>', r"\1")]),
                         {"diagrams/gate.json"})

    def test_what_left_the_page_is_listed_with_its_reason(self):
        """Row T2b: the verdicts, evidence, trade-offs, insights, not_measured, timeline, [shows] and evidence trail a
        folder keeps are each `not shown` with the reason."""
        rows = {r[1]: r for r in self.rows if r[0] == "good"}
        for f in ("summary", "role.ai", "outcome.not_measured", "outcome.evidence", "timeline[0].text", "evidence[0].url",
                  "orchestration[0].model", "checks[0].what", "shows.ai",
                  *(f"decisions[1].{k}" for k in ("verdict", "section", "what", "tradeoff", "evidence", "insight"))):
            self.assertEqual(rows[f][2], "not shown", f)
        for n in range(4):
            self.assertEqual(rows[f"decisions[{n}].title"][2], "shown", n)

    def test_a_decision_past_the_four_calls_is_not_shown(self):
        case = {"decisions": [{"title": str(n), "key": n > 2} for n in range(6)]}
        self.assertEqual([n for n in range(6) if coverage.call_reason(f"decisions[{n}].title", case)], [1, 2])

    def test_a_field_drawn_in_pieces_is_found_in_the_drawing(self):
        """A label broken between characters over two <text> lines is not in the page's text as written; check_field
        finds it in the drawings' labels ("deep drawing", row R8: the deep page's), and not when no drawing carries it."""
        pg = coverage.Page()
        pg.feed('<svg class="viz viz-timeline viz-n"><text>Supercalifragil</text><text>isticexpialidocious</text></svg>')
        self.assertEqual(coverage.check_field("timeline[0].text", "Supercalifragilisticexpialidocious", {}, pg),
                         (True, "deep drawing"))
        self.assertFalse(coverage.check_field("timeline[0].text", "Antidisestablishment", {}, pg)[0])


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
    """The words a page may carry: the folders `pids` (case.toml, case.md, diagrams, facts.json), site.toml, and the
    names and ids of every project (the pager and the home name them)."""
    parts = list(corpus_strings(tomllib.loads((root / "site.toml").read_text(encoding="utf-8"))))
    for d in (root / "content").iterdir():
        if not d.is_dir():
            continue
        parts.append(d.name)
        case = tomllib.loads((d / "case.toml").read_text(encoding="utf-8")) if (d / "case.toml").exists() else {}
        parts.append(case.get("name", ""))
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
        cls.ui = {coverage.norm(s) for s in build.UI} | {coverage.norm(w) for w in viz.UI_WORDS}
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
        for pid in PAGED:
            self.assertEqual(self.unexplained(self.out / "work" / pid / "index.html", {pid}), [], pid)
            self.assertEqual(self.unexplained(self.out / "work" / pid / "deep" / "index.html", {pid}), [], f"{pid} deep")

    def test_an_invented_word_is_caught(self):
        page = self.out / "work" / PAGED[0] / "index.html"
        text = page.read_text(encoding="utf-8")
        page.write_text(text.replace('<div class="decisions key">', '<p>Award-winning</p><div class="decisions key">'),
                        encoding="utf-8")
        try:
            self.assertEqual(self.unexplained(page, {PAGED[0]}), ["Award-winning"])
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
        self.assertEqual(totals["case studies"], len(CASES))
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

    def test_home_row_shows_five_things_in_one_link_to_the_brief(self):
        """Row R9: a project's row is code, name, kind, its `line` and its first stat (value and label), nothing else
        from the folder, in one link, to the brief: no second link, none to the deep page. Source order: code, kind,
        name, line, stat, the order a phone shows them, so a screen reader reads the row as it is seen."""
        for pid in PAGED:
            row = re.search(rf'<li class="project[^"]*" id="p-{re.escape(pid)}">(.*?)</li>', self.home, re.S).group(1)
            case = tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            live = (case.get("links") or {}).get("live")   # row S2: a second link, to the app itself, when stated
            self.assertEqual(re.findall(r'<a\b[^>]*href="([^"]*)"', row), [f"work/{pid}/"] + ([live] if live else []), pid)
            self.assertNotIn("deep/", row, pid)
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

    def test_case_pages_have_title_description_share_and_canonical(self):
        base = self.site["url"]
        for pid in PAGED:
            found = re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)',
                               (ROOT / "content" / pid / "case.md").read_text(encoding="utf-8"))
            first = next((f for f in found if not re.match(r"(m|v1)-", f.split("/")[-1])), found[0] if found else None)
            for rel, path in (("index.html", f"work/{pid}/"), ("deep/index.html", f"work/{pid}/deep/")):
                page = (self.out / "work" / pid / rel).read_text(encoding="utf-8")
                self.assertIn(f'<link rel="canonical" href="{base}{path}">', page)
                self.assertRegex(page, r'<meta name="description" content="[^"]{20,}">')
                if (ROOT / "design" / "root" / f"link-{pid}.jpg").is_file():   # row WP-2: its link picture, on both pages
                    self.assertEqual(re.findall(r'<meta property="og:image" content="([^"]+)">', page), [f"{base}link-{pid}.jpg"])
                    self.assertTrue((self.out / f"link-{pid}.jpg").is_file())
                    continue
                if not first:   # row PF9: a case with no shot has no share image
                    self.assertNotIn("og:image", page)
                    continue
                img = re.search(r'<meta property="og:image" content="([^"]+)">', page).group(1)
                self.assertEqual(img, f"{base}work/{pid}/{first}")   # both pages share the brief's first shot
                self.assertNotRegex(img, r"/(m|v1)-[^/]+$", pid)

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
from _browser import CHROME, WIDTHS, clamp_boxes  # noqa: E402
try:
    from playwright.sync_api import sync_playwright
except ImportError:   # pragma: no cover
    sync_playwright = None
PHONE = (412, 915)      # the phone the brief is measured on
TABLET_WIDE = (1024, 800)   # the laptop grid's narrowest width (row R4 fix: the diagram in its own column from here)
LAPTOP = (1280, 800)    # the laptop screen
# The brief's height, the whole page: PLAN §7's ceilings, the hard limit no budget may be raised past without a new row
# (2600 px at 412, under three screens of 915; 1900 at 1024; 1600 at 1280, two screens of 800). Each budget is the
# tallest measured in that face at that size plus 40, so a brief that grows past it fails, and raising a budget is a
# decision made in this file. Rows T2b and T2e: measured on the groovebox pilot (tests/fixtures/pilot/), Playwright's
# Chromium, light and dark the same; its shots fill the row from 1024 px, so it is taller at 1280 than at 1024:
#   web 412: 1847  1024: 1446  1280: 1530      system 412: 1842  1024: 1424  1280: 1527
#   Liberation 412: 1848  1024: 1429  1280: 1532
# Row PF-13 raised the three at 412 (1769, 1764, 1769 before): on a phone the three shots are whole, no longer cut to
# 150 px, so the pilot is 118 or 119 px taller there. The wide sizes did not change.
# Row PV-8 raised the three at 412 by 44 px (1887, 1882, 1888 before): that is the height of the foot of the site, which stands
# under each page now. The brief itself has the room it had. The wide sizes hold the foot within the old budgets.
# Row PF-36: a budget is the brief under the bar, for the menu is 60 and 72 px high now. Each number is that of before less the height
# of the bar of before (44, 47 and 48 px), so the brief has the room it had and no more. A ceiling is still the whole page, the bar too.
BUDGETS = {
    "web fonts":       {412: 1887, 1024: 1439, 1280: 1522},
    "system fallback": {412: 1882, 1024: 1417, 1280: 1519},
    "Liberation Sans": {412: 1888, 1024: 1422, 1280: 1524},
}
CEILINGS = {412: 2600, 1024: 1900, 1280: 1600}
# The faces a brief is measured in: the web fonts; the system's fallback for them (every .woff2 request fails, so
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
    """Rows R3, R4 and R7: the pilot's brief, from under the bar to the end of the page, is within its
    budget (BUDGETS: per face, at 412, 1024 and 1280 px) in both themes and in fallback faces too, and no budget is
    past its ceiling; no case page scrolls sideways at 360, 412, 768 or 1280 px."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.site = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=ROOT, out=cls.site)
        build_pilot(pilot_root(cls.tmp.name), cls.site / "pilot")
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

    def height(self, width, height, scheme, face="web fonts"):
        """(the whole page, the page without its bar): the heights of the pilot's brief at one screen size in one of FACES, fonts and images loaded."""
        block, css = FACES[face]
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                ctx = b.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
                page = ctx.new_page()
                if block:
                    page.route("**/*.woff2", lambda r: r.abort())
                page.goto(f"{self.base}/pilot/work/groovebox/")
                if css:
                    page.add_style_tag(content=css)
                page.evaluate("""async () => { await document.fonts.ready; for (const i of document.images) i.loading = 'eager';
                                 await Promise.all([...document.images].map(i => i.decode().catch(() => null))); }""")
                return page.evaluate("(h => [h, h - document.querySelector('.bar').offsetHeight])(document.documentElement.scrollHeight)")
            finally:
                b.close()

    def within(self, size, faces):
        for face in faces:
            for scheme in ("light", "dark") if face == "web fonts" else ("light",):   # the scheme changes no metric
                (whole, h), budget = self.height(*size, scheme, face), BUDGETS[face][size[0]]
                self.assertLessEqual(whole, CEILINGS[size[0]], f"{scheme}, {face}: the whole page at {size[0]} px")
                self.assertLessEqual(h, budget, f"{scheme}, {face}: the brief is {h} px at {size[0]} px, over its "
                                                f"budget of {budget}")

    def test_budgets_under_their_ceilings(self):
        """No budget is past its ceiling, and every face has one at every measured width."""
        self.assertEqual(set(BUDGETS), set(FACES))
        for face, sizes in BUDGETS.items():
            self.assertEqual(set(sizes), set(CEILINGS), face)
            for width, budget in sizes.items():
                self.assertLessEqual(budget, CEILINGS[width], f"{face} at {width} px")

    def test_brief_within_budget_on_a_phone(self):
        self.within(PHONE, ["web fonts"])

    def test_brief_within_budget_at_1024(self):
        self.within(TABLET_WIDE, ["web fonts"])

    def test_brief_within_budget_on_a_laptop(self):
        self.within(LAPTOP, ["web fonts"])

    def test_brief_within_budget_in_fallback_faces(self):
        for size in (PHONE, TABLET_WIDE, LAPTOP):
            self.within(size, ["system fallback", "Liberation Sans"])

    # ---------------------------------------------------------------- the rhythm the brief's small parts keep (row R4 fix)

    LH_LABEL = 1.6   # theme.css --lh-label, as the design states it: the small mono labels' line, 1.6 times their size
    RHYTHM_JS = """() => {
      const r = e => e.getBoundingClientRect(), cs = e => getComputedStyle(e);
      const labels = [...document.querySelectorAll('.sheet :is(.stat-label, .c-head .kind)')]
        .map(e => ({what: e.tagName + '.' + e.className, lh: parseFloat(cs(e).lineHeight), fs: parseFloat(cs(e).fontSize)}));
      const stats = [...document.querySelectorAll('.c-stats .stats li')].map(li =>
        r(li.querySelector('.stat-label')).top - r(li.querySelector('.value')).bottom);
      const tabs = document.querySelector('.band.tabs');
      const kids = [...tabs.children].map(k => ({what: k.className, top: r(k).top, bottom: r(k).bottom, fs: parseFloat(cs(k).fontSize)}));
      const pager = [...document.querySelectorAll('.sheet + .pager a')].map(a => ({pt: parseFloat(cs(a).paddingTop),
        pb: parseFloat(cs(a).paddingBottom), h: r(a).height, inner: a.scrollHeight}));
      return {labels, stats, kids, tabsH: r(tabs).height, tabsSW: tabs.scrollWidth, tabsCW: tabs.clientWidth, pager};
    }"""

    def rhythm(self, widths):
        """{(width, pid): what RHYTHM_JS measures on the brief}, web fonts, light."""
        out = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in widths:
                    ctx = b.new_context(viewport={"width": width, "height": 900})
                    page = ctx.new_page()
                    for pid in PAGED:
                        page.goto(f"{self.base}/work/{pid}/")
                        page.evaluate("document.fonts.ready.then(() => true)")
                        out[width, pid] = page.evaluate(self.RHYTHM_JS)
                    ctx.close()
            finally:
                b.close()
        return out

    @classmethod
    def measured(cls):
        if not hasattr(cls, "_rhythm"):
            cls._rhythm = cls.rhythm(cls, (320, 340, 359, 360, 412, 768, 1024, 1280, 1920))
        return cls._rhythm

    def test_small_labels_keep_the_label_line(self):
        """--lh-label: every small mono label of the brief (the stat labels, the kind) is set on a line 1.6 times its size, at every width."""
        for (width, pid), m in self.measured().items():
            for lab in m["labels"]:
                self.assertAlmostEqual(lab["lh"], self.LH_LABEL * lab["fs"], delta=0.5,
                                       msg=f"{pid} at {width} px: {lab['what']} line {lab['lh']} for {lab['fs']} px")

    def test_stat_label_sits_a_step_under_its_value(self):
        """Each stat's label is at least --s2 (8 px) under its number and no more than --rh-gap (16 px): apart, and
        still read as the number's."""
        for (width, pid), m in self.measured().items():
            for gap in m["stats"]:
                self.assertTrue(8 - 0.5 <= gap <= 16 + 0.5, f"{pid} at {width} px: the stat label is {gap:.1f} px "
                                                             f"under its value")

    def test_tab_bar_keeps_one_line(self):
        """The tab bar never wraps, from 320 px: the case code and both tabs share one line, the bar is one tab tall,
        nothing in it scrolls; its labels stay at 11 px or more."""
        for (width, pid), m in self.measured().items():
            tops = {round(k["top"]) for k in m["kids"]}
            self.assertEqual(len(tops), 1, f"{pid} at {width} px: the tab bar wraps ({m['kids']})")
            self.assertLessEqual(m["tabsH"], 44, f"{pid} at {width} px: the tab bar is {m['tabsH']} px")
            self.assertLessEqual(m["tabsSW"], m["tabsCW"], f"{pid} at {width} px: the tab bar overflows")
            for k in m["kids"]:
                self.assertGreaterEqual(k["fs"], 11, f"{pid} at {width} px: {k['what']}")

    def test_pager_keeps_its_padding(self):
        """The pager under the brief: each link at least --s2 (8 px) above and below its words, the same on both
        sides, and as tall as its words need."""
        for (width, pid), m in self.measured().items():
            for a in m["pager"]:
                self.assertGreaterEqual(min(a["pt"], a["pb"]), 8, f"{pid} at {width} px: pager padding {a}")
                self.assertEqual(a["pt"], a["pb"], f"{pid} at {width} px")
                self.assertLessEqual(a["inner"], a["h"] + 0.5, f"{pid} at {width} px: the pager clips its words")

    LEDGER_MAX = 1500   # row R8: Decisions in review closed at most this tall at 412 px; row T2b: The calls that shaped it

    def test_the_calls_within_their_height(self):
        """Row T2b (it replaces R8's closed ledger, at most LEDGER_MAX at 412): The calls that shaped it, four calls,
        each its title and one text, is within LEDGER_MAX at 412 px in both themes, web fonts, on every folder. The
        heights go to stderr."""
        heights = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for scheme in ("light", "dark"):
                    ctx = b.new_context(viewport={"width": 412, "height": 915}, color_scheme=scheme)
                    page = ctx.new_page()
                    for pid in PAGED:
                        page.goto(f"{self.base}/work/{pid}/deep/")
                        page.evaluate("document.fonts.ready.then(() => true)")
                        h = page.evaluate("document.querySelector('#calls').getBoundingClientRect().height")
                        heights[(pid, scheme)] = h
                        self.assertLessEqual(h, self.LEDGER_MAX, f"{pid} {scheme}: The calls is {h:.0f} px, "
                                                                 f"{h - self.LEDGER_MAX:.0f} over {self.LEDGER_MAX}")
                        self.assertEqual(page.evaluate("document.querySelectorAll('#calls details').length"), 0)
                    ctx.close()
            finally:
                b.close()
        sys.stderr.write("\nThe calls that shaped it at 412 (ceiling %d): %s\n" % (
            self.LEDGER_MAX, ", ".join(f"{pid} {scheme} {h:.0f}" for (pid, scheme), h in sorted(heights.items()))))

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
        (width and height within 1 px), each one link to the brief, with no text running out of a square or over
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
        self.assertIn(".project .stat-label", clamp_boxes(self.site))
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
                        for path in [""] + [f"work/{pid}/{deep}" for pid in PAGED for deep in ("", "deep/")]:
                            page.goto(f"{self.base}/{path}")
                            page.evaluate("document.fonts.ready.then(() => true)")
                            sw = page.evaluate("document.documentElement.scrollWidth")
                            self.assertLessEqual(sw, width, f"/{path} {width}px {scheme}")
                        ctx.close()
            finally:
                b.close()


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class PassageBrowser(unittest.TestCase):
    """Row N2, in Chrome, on every case: `why` is the first text under the name and above the result at each of the five
    widths (WIDTHS) (under the name, or beside it in the head's row from 1024 px, where the opening cell sits beside the
    head); at 412 x 915 the four stats end above the fold."""

    ORDER_JS = """() => {
      const R = e => e.getBoundingClientRect(), s = document.querySelector('.sheet');
      const name = R(s.querySelector('.c-head h1')), why = R(s.querySelector('.why')), res = R(s.querySelector('.result'));
      return {name: [name.left, name.right, name.top, name.bottom], why: [why.left, why.right, why.top, why.bottom],
              result: [res.left, res.right, res.top, res.bottom], stats: R(s.querySelector('.c-stats')).bottom + scrollY};
    }"""

    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.site = built()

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

    def measure(self, sizes, scheme="light"):
        """{(width, pid): ORDER_JS's result} on every brief with a passage."""
        out = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width, height in sizes:
                    ctx = b.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
                    page = ctx.new_page()
                    for pid in WHY_CASES:
                        page.goto(f"{self.base}/work/{pid}/")
                        page.evaluate("document.fonts.ready.then(() => true)")
                        out[width, pid] = page.evaluate(self.ORDER_JS)
                    ctx.close()
            finally:
                b.close()
        return out

    def test_the_order_at_every_width(self):
        for (width, pid), m in self.measure([(w, 915 if w < 600 else 800) for w in WIDTHS]).items():
            at = f"{pid} at {width} px"
            (_, nr, _, nb), (wl, _, wt, wb), (_, _, rt, _) = m["name"], m["why"], m["result"]
            under = wt >= nb - 0.5
            beside = width >= 1024 and wl >= nr - 0.5 and wt < nb
            self.assertTrue(under or beside, f"{at}: why {m['why']} is neither under nor beside the name {m['name']}")
            self.assertGreaterEqual(rt, wb - 0.5, f"{at}: the result starts above the end of why")

    def test_the_stats_end_above_the_fold(self):
        for scheme in ("light", "dark"):
            for (_, pid), m in self.measure([PHONE], scheme).items():
                if pid not in STAT_CASES:   # row PF9: four texts, read after the drawing; no number to see at once
                    continue
                self.assertLessEqual(m["stats"], PHONE[1], f"{pid} {scheme}: the stats end at {m['stats']:.0f} px")


# ---------------------------------------------------------------- the groovebox pilot (rows T2a, T2b)

# Row T2b (docs/TONE.md, its length table): a deep page is at most nine phone screens at 412 px (915 px a screen), and a
# brief holds at most coverage.SHEET_MAX_WORDS words read from the folder. At 1280 the deep page is held to nine screens
# of 800 too (not in the row; it costs nothing today).
DEEP_SCREENS = 9
SCREEN_H = {412: 915, 1280: 800}


class Pilot(unittest.TestCase):
    """Row T2b, done when: the groovebox pilot, put into a fixture folder, renders within the budgets. The fast
    half: the check, the fields, the words."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pilot_root(cls.tmp.name)
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build_pilot(cls.root, cls.out)
        cls.case = tomllib.loads((PILOT / "case.toml").read_text(encoding="utf-8"))
        cls.brief = (cls.out / "work" / "groovebox" / "index.html").read_text(encoding="utf-8")
        cls.deep = (cls.out / "work" / "groovebox" / "deep" / "index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_pilot_checks_with_warnings_only(self):
        import check
        rep = check.check_folder(self.root / "content" / "groovebox", sources=check.source_ids(ROOT / "sources.toml"))
        self.assertEqual([check.fmt(i) for i in rep.errors()], [])

    def test_every_field_is_on_a_page_or_listed(self):
        rows = coverage.coverage(self.root, self.out)
        self.assertEqual([r for r in rows if r[2] == "MISSING"], [])
        mine = {r[1]: r[2] for r in rows if r[0] == "groovebox"}
        self.assertEqual(mine["outcome.learned"], "shown")
        self.assertEqual(mine["changes[0].text"], "shown")
        self.assertEqual(mine["case.md (text)"], "shown")
        self.assertEqual(mine["case.md (shots)"], "shown")

    def test_the_brief_within_its_words(self):
        counts = coverage.brief_words(self.root, self.out)
        self.assertLessEqual(counts["groovebox"], coverage.SHEET_MAX_WORDS)
        sys.stderr.write(f"\nPilot brief: {counts['groovebox']} words (at most {coverage.SHEET_MAX_WORDS})\n")

    def test_the_brief(self):
        """Result, stats, three shots, the three key calls (title and text, row T2e), learned; no Who did what, no
        stamp, no summary, no verdict, no "Not measured"."""
        b = self.brief
        out = self.case["outcome"]
        self.assertIn(f'<p class="result">{build.inline(out["result"])}</p>', b)
        self.assertIn(f'<p class="learned">{build.inline(out["learned"])}</p>', b)
        self.assertEqual(b.count('<li><span class="value">'), 4)
        self.assertEqual(len(re.findall(r'<figure[^>]*><a href="[^"]+"><img src="shots/', b)), 3)
        keys = re.search(r'<div class="decisions key">(.*?)</div>', b, re.S).group(1)
        titles = re.findall(r'<span class="title">(.*?)</span>', keys)
        self.assertEqual(titles, [build.inline(d["title"]) for d in self.case["decisions"] if d["key"]])
        # row T2e (Pedro's pick, P-brief-calls): each title, then its text, whole
        self.assertEqual(re.findall(r"<p>(.*?)</p>", keys),
                         [build.inline(d["text"]) for d in self.case["decisions"] if d["key"]])
        for gone in ('id="who"', 'class="stamp"', 'class="summary"', "viz-verdicts", "Not measured", 'class="verdict'):
            self.assertNotIn(gone, b)
        self.assertLess(b.index('class="why"'), b.index('class="result"'))
        self.assertLess(b.index('class="result"'), b.index('class="cell c-stats'))

    def test_the_deep_page_is_five_parts(self):
        d = self.deep
        parts = re.findall(r'<section class="band story" id="([\w-]+)"><h2>([^<]+)</h2>', d)
        self.assertEqual(parts, [(a, t) for a, t in build.PARTS if a not in ("early", "next")])
        got = re.search(r'id="what-i-got">.*?</section>', d, re.S).group(0)
        self.assertEqual(len(re.findall(r'<img src="\.\./shots/', got)), 6)   # every shot of case.md, here
        self.assertNotIn('class="use"', got)    # no line from Pedro yet: nothing shown
        how = re.search(r'id="how-it-was-built">.*?</section>', d, re.S).group(0)
        self.assertIn('<dl class="role">', how)
        # row T2e (P-deep-words): [role].me alone, and the loop drawn with the roles' names only, no job
        role = re.search(r'<dl class="role">(.*?)</dl>', how, re.S).group(1)
        self.assertEqual(re.findall(r"<dt>(.*?)</dt>", role), ["Me"])
        loop = json.loads((PILOT / "diagrams" / "loop.json").read_text(encoding="utf-8"))
        fig = re.search(r'<figure class="diagram" id="fig-loop".*?</figure>', how, re.S).group(0)
        self.assertEqual(len(re.findall(r'<svg class="viz viz-loop viz-names viz-[nw]"', fig)), 2)
        for r in loop["roles"]:
            self.assertNotIn(build.esc(r["job"]), fig)
        for one in re.findall(r'<svg class="viz viz-loop viz-names viz-[nw]".*?</svg>', fig, re.S):
            said = re.sub(r"<(title|desc)>.*?</\1>", "", one, flags=re.S)
            drawn = re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", said)))
            self.assertEqual(drawn, re.sub(r"\s+", "", "".join(r["who"] for r in loop["roles"])))
        self.assertIn('id="fig-loop"', how)
        self.assertIn("Four files in the repo carry the product", how)
        self.assertLess(how.index('<dl class="role">'), how.index('id="fig-loop"'))
        self.assertLess(how.index('id="fig-loop"'), how.index("Four files in the repo"))
        self.assertEqual(len(re.findall(r'<article class="decision change">', d)), len(self.case["changes"]))
        self.assertEqual(len(re.findall(r'<article class="decision call"', d)), 4)
        self.assertNotIn('class="summary"', d)
        for gone in ("Not measured", "Where it went wrong", "Evidence trail", "Decisions in review", "Timeline"):
            self.assertNotIn(f">{gone}<", d)


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class PilotBrowser(unittest.TestCase):
    """Row T2b, done when: the groovebox pilot renders within the budgets in both themes at 412 and 1280 px: its
    deep page within DEEP_SCREENS screens (its brief: Browser), and the brief keeps the rules of tools/sheet.py."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pilot_root(cls.tmp.name)
        cls.site = pathlib.Path(cls.tmp.name) / "site"
        build_pilot(cls.root, cls.site)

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

    def test_the_deep_page_within_its_screens(self):
        found = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (412, 1280):
                    for scheme in ("light", "dark"):
                        ctx = b.new_context(viewport={"width": width, "height": SCREEN_H[width]}, color_scheme=scheme)
                        page = ctx.new_page()
                        page.goto(f"{self.base}/work/groovebox/deep/")
                        page.evaluate("""async () => { await document.fonts.ready;
                            for (const i of document.images) i.loading = 'eager';
                            await Promise.all([...document.images].map(i => i.decode().catch(() => null))); }""")
                        found[(width, scheme)] = page.evaluate("document.documentElement.scrollHeight")
                        ctx.close()
            finally:
                b.close()
        for (width, scheme), h in found.items():
            self.assertLessEqual(h, DEEP_SCREENS * SCREEN_H[width], f"{scheme} {width}")

    def test_the_sheet_rules_hold(self):
        """tools/sheet.py's rules (order, fold, tall, blank, beside, small) on the pilot's brief at 412, 1024 and
        1280 px (row T2b review: the shots row left its right third blank at 1280 before)."""
        import sheet
        got = sheet.measure(self.site, ["work/groovebox/"], (412, 1024, 1280))
        bad = [(path, w, f) for (path, w), m in got.items() for f in sheet.findings(m, w, sheet.viewport(w))]
        self.assertEqual(bad, [])
        for (path, w), m in got.items():
            if w == 1280:
                shots = next(c for c in m["cells"] if c["cls"].startswith("c-shots"))
                self.assertLessEqual(shots["beside"], sheet.BESIDE_MAX, path)


if __name__ == "__main__":
    unittest.main()
