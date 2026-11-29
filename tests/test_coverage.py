"""Row C1: every field of every content folder reaches its page or is listed as not shown, with the reason
(tools/coverage.py); nothing on a page that is not from the data, a fixed UI string or a computed number; the brief and
home rules of PLAN §7 and docs/CONTRACT.md.

Standard library only: python3 -m unittest discover -s tests
"""
import functools
import http.server
import json
import os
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
import coverage  # noqa: E402
import viz  # noqa: E402

CASES = sorted(d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists())


def built(root=ROOT):
    tmp = tempfile.TemporaryDirectory()
    out = pathlib.Path(tmp.name) / "site"
    build.build(root=root, out=out)
    return tmp, out


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.out = built()
        cls.rows = coverage.coverage(ROOT, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_no_field_is_missing(self):
        missing = [r for r in self.rows if r[2] == "MISSING"]
        self.assertEqual(missing, [], "\n".join(f"{r[0]} {r[1]}: {r[3]}" for r in missing))

    def test_every_folder_is_covered(self):
        self.assertTrue(CASES)
        self.assertEqual(sorted({r[0] for r in self.rows}), CASES)
        for pid in CASES:
            fields = {r[1] for r in self.rows if r[0] == pid}
            for must in ("summary", "role.me", "outcome.not_measured", "shows.delivery", "facts.commits"):
                self.assertTrue(must in fields or (must == "summary" and "method.summary" in fields), f"{pid} {must}")
            self.assertTrue(any(f.startswith("diagrams/") for f in fields), pid)
            self.assertTrue(any(f.startswith("shots/") for f in fields), pid)
            self.assertTrue(any(f.startswith("case.md ## ") for f in fields), pid)

    def test_not_shown_only_from_the_list(self):
        for pid, field, status, note in self.rows:
            if status == "not shown":
                self.assertIn(note, coverage.NOT_SHOWN.values(), field)

    def test_a_dropped_field_is_caught(self):
        """The check itself: a page that loses its role, a story paragraph or a diagram fails; row R8: an insight's
        aside, a ledger entry's summary (what it holds is then out of reach) and a folded figure's summary too."""
        site = pathlib.Path(self.tmp.name) / "broken"
        shutil.copytree(self.out, site)
        brief = site / "work" / "rlx" / "index.html"
        text = brief.read_text(encoding="utf-8")
        text = re.sub(r'<p class="me">.*?</p>', "", text, flags=re.S)
        text = re.sub(r'<a class="bar-link".*?</a>', "", text, flags=re.S)
        brief.write_text(text, encoding="utf-8")
        deep = site / "work" / "rlx" / "deep" / "index.html"
        text = deep.read_text(encoding="utf-8")
        text = re.sub(r'(<h2>What this shows</h2>\s*)<dl>.*?</dl>', r"\1", text, flags=re.S)
        text = re.sub(r'<dl class="role">.*?</dl>', "", text, flags=re.S)
        text = re.sub(r'<figure class="diagram" id="fig-ia".*?</figure>', "", text, flags=re.S)
        text = re.sub(r'<div class="decisions ledger" id="needs-work">.*?</div>\s*</section>', "</section>", text, flags=re.S)
        # row R8: an insight's aside taken away; a folded figure gone; a held decision whose <details> lost its summary
        # (its trade-off is then in the page but no reader can reach it)
        text = re.sub(r'<aside class="insight" id="i-d-one-shared-value-for-thumb-travel".*?</aside>', "",
                      text, flags=re.S)
        held = re.search(r'<div class="decisions ledger" id="held"><details class="decision" id="([^"]+)"><summary>.*?</summary>',
                         text, re.S)
        text = text.replace(held.group(0), held.group(0).split("<summary>")[0], 1)
        deep.write_text(text, encoding="utf-8")
        missing = {r[1] for r in coverage.coverage(ROOT, site) if r[0] == "rlx" and r[2] == "MISSING"}
        self.assertIn("role.me", missing)
        self.assertIn("role.ai", missing)             # row R7: at the head of the deep page's Orchestration
        self.assertIn("shows.strategy", missing)      # row R7: the deep page's alone
        self.assertIn("drawing: the verdict bar", missing)   # row R7: the brief draws every verdict
        self.assertIn("diagrams/ia.json", missing)
        self.assertTrue(any(m.startswith("decisions[") and m.endswith(".verdict") for m in missing))
        import tomllib
        case = tomllib.loads((ROOT / "content" / "rlx" / "case.toml").read_text(encoding="utf-8"))
        ids = [build.decision_id(case["decisions"], n) for n in range(len(case["decisions"]))]
        first_held = ids.index(held.group(1))
        self.assertIn(f"decisions[{first_held}].tradeoff", missing)   # in a <details> with no summary: unreachable
        self.assertIn(f"decisions[{ids.index('d-one-shared-value-for-thumb-travel')}].insight", missing)
        # a folded figure whose summary is gone: its caption's first sentence is nowhere, so the figure is missing
        gb = site / "work" / "groovebox" / "deep" / "index.html"
        g = gb.read_text(encoding="utf-8")
        g = re.sub(r'(<details class="fold" id="fig-fx-cap"[^>]*>)<summary>.*?</summary>', r"\1", g, flags=re.S)
        gb.write_text(g, encoding="utf-8")
        missing = {r[1] for r in coverage.coverage(ROOT, site) if r[0] == "groovebox" and r[2] == "MISSING"}
        self.assertEqual(missing, {"diagrams/fx-cap.json"})


    def test_the_three_drawings_are_counted(self):
        """Row R6: coverage.py reads the labels of the drawings made from the folder. The brief's chain is a row of
        its own (every role's who, in order); a verdict bar or a timeline, once a page carries it, is checked label by
        label; and a [[timeline]] field drawn only in the timeline (its list taken away) is still found, in the
        drawing."""
        import tomllib
        site = pathlib.Path(self.tmp.name) / "drawn"
        shutil.copytree(self.out, site)
        p = {"id": "rstr", "case": tomllib.loads((ROOT / "content" / "rstr" / "case.toml").read_text(encoding="utf-8"))}
        deep = site / "work" / "rstr" / "deep" / "index.html"
        text = deep.read_text(encoding="utf-8")   # row R8: the deep page draws the bar and the timeline itself
        self.assertIn(build.timeline_svg(p, viz), text)
        self.assertIn(build.verdict_bar(p, viz), text)
        rows = {(r[1], r[3]): r[2] for r in coverage.coverage(ROOT, site) if r[0] == "rstr"}
        self.assertEqual(rows[("drawing: the loop's chain", "brief svg.viz-chain")], "shown")
        self.assertEqual(rows[("drawing: the verdict bar", "deep svg.viz-verdicts")], "shown")
        self.assertEqual(rows[("drawing: the timeline", "deep svg.viz-timeline")], "shown")
        self.assertEqual([k for k, v in rows.items() if v == "MISSING"], [])
        self.assertNotIn('<ol class="timeline">', deep.read_text(encoding="utf-8"))   # drawn only
        self.assertTrue(all(v == "shown" for (f, _), v in rows.items() if f.startswith("timeline[")))
        pg = coverage.page_of(deep)   # a word broken between characters over two lines is found in the drawing
        self.assertIn(coverage.compact("photocopy"), pg.drawn())
        # spoiled: a segment lost, a timeline entry and a role dropped from their drawings
        text = deep.read_text(encoding="utf-8")
        text = text.replace('<rect class="seg-held"', '<rect class="seg-gone"', 1)
        text = re.sub(r'(<svg class="viz viz-timeline viz-n".*?)<text class="t-body"[^>]*>[^<]*</text>', r"\1", text,
                      count=1, flags=re.S)
        deep.write_text(text, encoding="utf-8")
        brief = site / "work" / "rstr" / "index.html"
        b = brief.read_text(encoding="utf-8")
        brief.write_text(re.sub(r'(<svg class="viz viz-loop viz-brief viz-chain viz-1".*?)<g class="box">.*?</g>', r"\1",
                                b, count=1, flags=re.S), encoding="utf-8")
        missing = {r[1] for r in coverage.coverage(ROOT, site) if r[0] == "rstr" and r[2] == "MISSING"}
        self.assertTrue({"drawing: the loop's chain", "drawing: the verdict bar", "drawing: the timeline"} <= missing,
                        missing)


    def test_the_chain_only_when_the_brief_draws_the_loop(self):
        """Row R6 fix: build.brief_diagram_name falls back to another kind when the loop's phone drawing is wider
        than viz.NARROW; the brief then draws no chain and coverage.py asks for none. Fallback case: every loop
        reported wider than NARROW, the site built so; passing: no chain row and nothing missing; failing: the same
        site read as if the brief drew the loop, where the chain is missing."""
        real = build.phone_width
        wide = lambda svg: viz.NARROW + 40 if "viz-loop" in svg else real(svg)   # noqa: E731
        with mock.patch.object(build, "phone_width", wide):
            tmp, out = built()
            try:
                self.assertTrue(all(coverage.brief_name(ROOT / "content" / pid) != "loop" for pid in CASES))
                rows = coverage.coverage(ROOT, out)
                self.assertFalse(any(r[1] == "drawing: the loop's chain" for r in rows))
                self.assertEqual([r for r in rows if r[2] == "MISSING"], [])
                with mock.patch.object(coverage, "brief_name", lambda folder: "loop"):
                    missing = {(r[0], r[1]) for r in coverage.coverage(ROOT, out) if r[2] == "MISSING"}
                self.assertEqual({pid for pid, f in missing if f == "drawing: the loop's chain"}, set(CASES))
            finally:
                tmp.cleanup()
        self.assertTrue(all(coverage.brief_name(ROOT / "content" / pid) == "loop" for pid in CASES))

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


def allowed(node, text, ui):
    """A text node is data (a substring of `text`), a fixed UI string, a computed number, a fixed string followed by
    a number ("Fig. 01") or a count followed by one ("6 held"), or pieces of those joined by a separator: a page title joins with a middle dot, a source
    line with a colon, a diagram's accessible description joins its labels with full stops."""
    def one(t):
        t = t.strip()
        if not t or COMPUTED.match(t) or t in ui or t in text:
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
        cls.ui.add(coverage.norm(build.initials(build.load_toml(ROOT / "site.toml").get("title", ""))))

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
        for pid in CASES:
            self.assertEqual(self.unexplained(self.out / "work" / pid / "index.html", {pid}), [], pid)
            self.assertEqual(self.unexplained(self.out / "work" / pid / "deep" / "index.html", {pid}), [], f"{pid} deep")

    def test_an_invented_word_is_caught(self):
        page = self.out / "work" / CASES[0] / "index.html"
        text = page.read_text(encoding="utf-8")
        page.write_text(text.replace('<h2 class="sub">Key decisions</h2>', '<h2 class="sub">Key decisions</h2><p>Award-winning</p>'),
                        encoding="utf-8")
        try:
            self.assertEqual(self.unexplained(page, {CASES[0]}), ["Award-winning"])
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
        cls.home = (cls.out / "index.html").read_text(encoding="utf-8")
        cls.site = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_home_counts_and_totals_come_from_the_data(self):
        dirs = [d for d in (ROOT / "content").iterdir() if d.is_dir()]
        facts = [json.loads((d / "facts.json").read_text(encoding="utf-8")) for d in dirs if (d / "facts.json").exists()]
        decisions = [x for pid in CASES for x in tomllib.loads(
            (ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8")).get("decisions", [])]
        totals = dict((w, int(n)) for n, w in re.findall(r'<li><span class="value">(\d+)</span> ([a-z ]+)</li>', self.home))
        self.assertEqual(totals["projects"], len(dirs))
        self.assertEqual(totals["case studies"], len(CASES))
        self.assertEqual(totals["commits"], sum(f["commits"] for f in facts))
        self.assertEqual(totals["decisions held"], sum(d["verdict"] == "held" for d in decisions))
        self.assertEqual(totals["decisions need work"], sum(d["verdict"] == "needs work" for d in decisions))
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
        for pid in CASES:
            row = re.search(rf'<li class="project[^"]*" id="p-{re.escape(pid)}">(.*?)</li>', self.home, re.S).group(1)
            case = tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            self.assertEqual(re.findall(r'<a\b[^>]*href="([^"]*)"', row), [f"work/{pid}/"], pid)
            self.assertNotIn("deep/", row, pid)
            p = Texts()
            p.feed(row)
            shown = [coverage.norm(t) for _, t in p.out if t.strip()]
            stat = case["stats"][0]
            want = [None, case["kind"], case["name"], case["line"], stat["value"], stat["label"]]
            self.assertEqual(len(shown), len(want), f"{pid}: {shown}")
            self.assertRegex(shown[0], r"^\d\d / \d\d$", pid)    # the code, computed
            for got, exp in zip(shown[1:], want[1:]):
                self.assertEqual(got, coverage.norm(coverage.plain(exp)), pid)

    def test_thesis_has_one_orange_word_of_its_own(self):
        h1 = re.search(r'<section class="band hero">\s*<h1 class="display">(.*?)</h1>', self.home, re.S).group(1)
        self.assertEqual(len(re.findall(r"<em>", h1)), 1)
        # the words are the data's; only a one-letter word's space is a no-break one (build.keep_short)
        self.assertEqual(re.sub(r"</?em>", "", h1).replace("\u00a0", " "), build.esc(self.site["thesis"].replace("*", "")))

    def test_method_tiles_are_the_shows_keys(self):
        tiles = re.findall(r'<li><span class="label">([^<]+)</span><p>', self.home)
        self.assertEqual(tiles, [build.label_of(k) for k in build.SHOWS_ORDER])

    def test_case_pages_have_title_description_share_and_canonical(self):
        base = self.site["url"]
        for pid in CASES:
            found = re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)',
                               (ROOT / "content" / pid / "case.md").read_text(encoding="utf-8"))
            first = next((f for f in found if not re.match(r"(m|v1)-", f.split("/")[-1])), found[0])
            for rel, path in (("index.html", f"work/{pid}/"), ("deep/index.html", f"work/{pid}/deep/")):
                page = (self.out / "work" / pid / rel).read_text(encoding="utf-8")
                self.assertIn(f'<link rel="canonical" href="{base}{path}">', page)
                self.assertRegex(page, r'<meta name="description" content="[^"]{20,}">')
                img = re.search(r'<meta property="og:image" content="([^"]+)">', page).group(1)
                self.assertEqual(img, f"{base}work/{pid}/{first}")   # both pages share the brief's first shot
                self.assertNotRegex(img, r"/(m|v1)-[^/]+$", pid)

    def test_case_order_brief_story_review_outcome_shows(self):
        """The deep page keeps the ten parts in the contract's order (row R3: its head and contents first)."""
        for pid in CASES:
            page = (self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")
            ids = ["top", "contents", "s-problem", "s-strategy", "s-product", "s-leadership", "s-orchestration",
                   "s-where-it-went-wrong", "decisions-in-review", "outcome", "what-this-shows"]
            pos = [page.index(f'id="{i}"') for i in ids]
            self.assertEqual(pos, sorted(pos), pid)
            orch = page[page.index('id="s-orchestration"'):page.index('id="s-where-it-went-wrong"')]
            self.assertIn('id="fig-loop"', orch)
            # the [[orchestration]] table is the last Role table of the section: case.md prose may hold its own
            # (rstr's Orchestration section has a Who / Role table before the loop)
            role = orch.rindex("<th>Role</th>")
            self.assertLess(orch.rindex('id="fig-loop"'), role, pid)
            self.assertLess(role, orch.index('id="checks"'), pid)

    def test_stamp_carries_a_held_key_decision(self):
        for pid in CASES:
            page = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            case = tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            held = [d["title"] for d in case["decisions"] if d.get("key") and d["verdict"] == "held"]
            m = re.search(r'<svg class="stamp".*?<textPath[^>]*>([^<]+)</textPath>.*?<text class="m"[^>]*>([^<]+)</text>',
                          page, re.S)
            if not held:
                self.assertIsNone(m, pid)
                continue
            self.assertEqual(m.group(2), "held")
            self.assertTrue(m.group(1).startswith(build.esc(held[0].rstrip("."))), pid)
            self.assertEqual(page.count('<svg class="stamp"'), 1)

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

    def test_no_stamp_without_a_held_key_decision(self):
        p = {"id": "x", "case": {"decisions": [{"title": "A", "key": True, "verdict": "needs work"}]}}
        self.assertEqual(build.case_stamp(p), "")


# ---------------------------------------------------------------- in Chrome

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _browser import CHROME  # noqa: E402
try:
    from playwright.sync_api import sync_playwright
except ImportError:   # pragma: no cover
    sync_playwright = None
PHONE = (412, 915)      # the phone the brief is measured on
TABLET_WIDE = (1024, 800)   # the laptop grid's narrowest width (row R4 fix: the diagram in its own column from here)
LAPTOP = (1280, 800)    # the laptop screen
# Row R7 (PLAN §7, the brief's second cut, 28 Nov 2026): the shots on the first screen, Who did what ([role].me and
# the loop's chain), the key decisions as a ledger, the outcome without its evidence, the verdict bar in place of the
# list of titles; [role]'s other fields, [shows] and the evidence on the deep page. The ceilings are PLAN §7's, the
# hard limit no budget may be raised past without a new row: 2600 px at 412 (under three screens of 915), 1900 at
# 1024, 1600 at 1280 (two screens of 800). Each budget below is the tallest brief measured after R7, in that face at
# that size, plus 40 (tests/test_coverage.py, 28 Nov 2026, re-measured after R7's fixes: the key decisions' arrow,
# the pager's number on one line):
#   web fonts        412: 2366 (rstr)   1024: 1332 (groovebox)   1280: 1381 (wado-ryu)
#   system fallback  412: 2383 (rstr)   1024: 1357 (groovebox)   1280: 1434 (wado-ryu)
#   Liberation Sans  412: 2395 (rstr)   1024: 1362 (groovebox)   1280: 1439 (wado-ryu)
# Re-measured 29 Nov 2026 after the Bundle 3 end-of-bundle pass (the verdict bar spans its cell, up to 432 px: about
# 15 to 19 px taller at 412 and 1280), the same rule, tallest plus 40:
#   web fonts        412: 2385   1024: 1334   1280: 1397
#   system fallback  412: 2402   1024: 1360   1280: 1450
#   Liberation Sans  412: 2414   1024: 1364   1280: 1455
# so a brief that grows past its budget fails, and raising a budget is a decision made in this file.
BUDGETS = {
    "web fonts":       {412: 2425, 1024: 1374, 1280: 1437},
    "system fallback": {412: 2442, 1024: 1400, 1280: 1490},
    "Liberation Sans": {412: 2454, 1024: 1404, 1280: 1495},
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
    """Rows R3, R4 and R7: each brief, the whole page from the top of the bar to the end of the pager, is within its
    budget (BUDGETS: per face, at 412, 1024 and 1280 px) in both themes and in fallback faces too, and no budget is
    past its ceiling; no case page scrolls sideways at 360, 412, 768 or 1280 px."""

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

    def heights(self, width, height, scheme, face="web fonts"):
        """{pid: the brief's page height} at one screen size in one of FACES, fonts and images loaded."""
        block, css = FACES[face]
        out = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                ctx = b.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
                page = ctx.new_page()
                if block:
                    page.route("**/*.woff2", lambda r: r.abort())
                for pid in CASES:
                    page.goto(f"{self.base}/work/{pid}/")
                    if css:
                        page.add_style_tag(content=css)
                    page.evaluate("""async () => { await document.fonts.ready; for (const i of document.images) i.loading = 'eager';
                                     await Promise.all([...document.images].map(i => i.decode().catch(() => null))); }""")
                    out[pid] = page.evaluate("document.documentElement.scrollHeight")
                ctx.close()
            finally:
                b.close()
        return out

    def within(self, size, faces):
        for face in faces:
            budget = BUDGETS[face][size[0]]
            for scheme in ("light", "dark") if face == "web fonts" else ("light",):   # the scheme changes no metric
                for pid, h in self.heights(*size, scheme, face).items():
                    self.assertLessEqual(h, budget, f"{pid} {scheme}, {face}: the brief is {h} px at {size[0]} px, "
                                                    f"over its budget of {budget}")

    def test_budgets_under_their_ceilings(self):
        """No budget is past its ceiling, and every face has one at every measured width."""
        for face, sizes in BUDGETS.items():
            self.assertEqual(set(sizes), set(CEILINGS), face)
            for width, budget in sizes.items():
                self.assertLessEqual(budget, CEILINGS[width], f"{face} at {width} px")
        self.assertEqual(set(BUDGETS), set(FACES))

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
      const labels = [...document.querySelectorAll('.sheet :is(.stat-label, .runin .label, .c-head .kind, .c-who .me .label, .decisions.key p .label)')]
        .map(e => ({what: e.tagName + '.' + e.className, lh: parseFloat(cs(e).lineHeight), fs: parseFloat(cs(e).fontSize)}));
      const stats = [...document.querySelectorAll('.c-stats .stats li')].map(li =>
        r(li.querySelector('.stat-label')).top - r(li.querySelector('.value')).bottom);
      const tabs = document.querySelector('.band.tabs');
      const kids = [...tabs.children].map(k => ({what: k.className, top: r(k).top, bottom: r(k).bottom, fs: parseFloat(cs(k).fontSize)}));
      const pager = [...document.querySelectorAll('.sheet + .pager a')].map(a => ({pt: parseFloat(cs(a).paddingTop),
        pb: parseFloat(cs(a).paddingBottom), h: r(a).height, inner: a.scrollHeight}));
      const fr = document.querySelector('.c-who .frame'), sv = fr && fr.querySelector('svg');
      const fig = fr && {cw: fr.clientWidth, sw: fr.scrollWidth, fl: r(fr).left, fr: r(fr).right, sl: r(sv).left, sr: r(sv).right};
      return {labels, stats, kids, tabsH: r(tabs).height, tabsSW: tabs.scrollWidth, tabsCW: tabs.clientWidth, pager, fig};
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
                    for pid in CASES:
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
        """--lh-label: every small mono label of the brief (the stat labels, the run-in labels, the kind, the role's
        ME/AI/STACK/STATE) is set on a line 1.6 times its size, at every width."""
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

    def test_brief_diagram_fits_its_frame(self):
        """The brief's compact drawing fits its frame at every width from 320 px (nothing hidden, no scroll) and is
        centred in it."""
        for (width, pid), m in self.measured().items():
            f = m["fig"]
            self.assertIsNotNone(f, pid)
            self.assertLessEqual(f["sw"], f["cw"], f"{pid} at {width} px: the frame scrolls ({f})")
            self.assertTrue(f["sl"] >= f["fl"] - 0.5 and f["sr"] <= f["fr"] + 0.5, f"{pid} at {width} px: {f}")
            self.assertAlmostEqual(f["sl"] - f["fl"], f["fr"] - f["sr"], delta=1.5,
                                   msg=f"{pid} at {width} px: the drawing is not centred ({f})")

    LEDGER_MAX = 1500   # row R8: Decisions in review, every entry closed, at most this tall at 412 px

    def test_the_ledger_closed_within_its_height(self):
        """Row R8: Decisions in review, closed (3,425 to 5,214 px at 412 before), is at most 1,500 px tall at 412 px in
        both themes, web fonts; opened, every entry still shows the trade-off and the evidence. The margin to the
        ceiling of each project is written to stderr (R8: groovebox the closest, 1,476, 24 px under; a call for
        Pedro, docs/CHANGELOG.md), and a failure says by how much."""
        heights = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for scheme in ("light", "dark"):
                    ctx = b.new_context(viewport={"width": 412, "height": 915}, color_scheme=scheme)
                    page = ctx.new_page()
                    for pid in CASES:
                        page.goto(f"{self.base}/work/{pid}/deep/")
                        page.evaluate("document.fonts.ready.then(() => true)")
                        h = page.evaluate("document.querySelector('#decisions-in-review').getBoundingClientRect().height")
                        heights[(pid, scheme)] = h
                        self.assertLessEqual(h, self.LEDGER_MAX, f"{pid} {scheme}: Decisions in review is {h:.0f} px, "
                                                                 f"{h - self.LEDGER_MAX:.0f} over {self.LEDGER_MAX}")
                        self.assertEqual(page.evaluate("document.querySelectorAll('#decisions-in-review details[open]').length"), 0)
                        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
                        seen = page.evaluate("[...document.querySelectorAll('#decisions-in-review details .evidence')]"
                                             ".every(e => e.getBoundingClientRect().height > 0)")
                        self.assertTrue(seen, pid)
                    ctx.close()
            finally:
                b.close()
        tight = min(heights, key=lambda k: self.LEDGER_MAX - heights[k])
        sys.stderr.write("\nDecisions in review, closed, at 412 (ceiling %d): %s; closest %s %s, %.0f px under\n" % (
            self.LEDGER_MAX, ", ".join(f"{pid} {scheme} {h:.0f}" for (pid, scheme), h in sorted(heights.items())),
            tight[0], tight[1], self.LEDGER_MAX - heights[tight]))

    # ---------------------------------------------------------------- the home's rows (row R9)

    HOME_ROWS_MAX = 1150   # row R9: the Work band, its head bar and the five rows, at most this tall at 412 px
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
                        page.goto(f"{self.base}/")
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
        """Row R9: at 412 px the Work band (its head bar and the five rows, as R9's 765 px before was measured) is at
        most 1150 px in both themes and in the fallback faces; the heights are written to stderr. The five rows
        themselves are less (the band less its head bar)."""
        seen = {}
        for face in FACES:
            m = self.home([412], ("light", "dark") if face == "web fonts" else ("light",), face)
            self.assertEqual(self.over_ceiling(m), [], face)
            for k, v in m.items():
                self.assertEqual(v["n"], len(build.load_toml(ROOT / "site.toml")["featured"]))
                self.assertLess(v["rows"], v["band"])
                seen[(face,) + k] = v
        sys.stderr.write("\nHome at 412 (ceiling %d): %s\n" % (self.HOME_ROWS_MAX, ", ".join(
            f"{f} {s}: band {v['band']:.0f}, rows {v['rows']:.0f}" for (f, w, s), v in sorted(seen.items()))))

    def test_the_home_ceiling_catches_a_taller_row(self):
        """The failing proof of the ceiling: each row's line said three times (as a longer `line` would be) takes the
        band past 1150 px at 412, and the same check reports it."""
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

    def test_no_sideways_scroll(self):
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (360, 412, 768, 1280):
                    for scheme in ("light", "dark"):
                        ctx = b.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme)
                        page = ctx.new_page()
                        for path in [""] + [f"work/{pid}/{deep}" for pid in CASES for deep in ("", "deep/")]:
                            page.goto(f"{self.base}/{path}")
                            page.evaluate("document.fonts.ready.then(() => true)")
                            sw = page.evaluate("document.documentElement.scrollWidth")
                            self.assertLessEqual(sw, width, f"/{path} {width}px {scheme}")
                        ctx.close()
            finally:
                b.close()


if __name__ == "__main__":
    unittest.main()
