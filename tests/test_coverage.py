"""Row C1: every field of every content folder reaches its page or is listed as not shown, with the reason
(tools/coverage.py); nothing on a page that is not from the data, a fixed UI string or a computed number; the brief and
home rules of PLAN §7 and docs/CONTRACT.md.

Standard library only: python3 -m unittest discover -s tests
"""
import functools
import html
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
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _old import OLD, OLD_CASES, OLD_SITE  # noqa: E402  (row T4: the old shape is tested on a fixture)
import coverage  # noqa: E402
import verify  # noqa: E402
import viz  # noqa: E402

CASES = sorted(d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists())
# row A5: the folders with a written passage; a new folder's placeholder `why` is shown on no page
WHY_CASES = [c for c in CASES if not build.why_pending(tomllib.loads((ROOT / "content" / c / "case.toml").read_text(encoding="utf-8")).get("why"))]
OLD_WHY_CASES = [c for c in OLD_CASES if not build.why_pending(tomllib.loads((OLD / "content" / c / "case.toml").read_text(encoding="utf-8")).get("why"))]


def built(root=ROOT):
    tmp = tempfile.TemporaryDirectory()
    out = pathlib.Path(tmp.name) / "site"
    build.build(root=root, out=out)
    return tmp, out


# ---------------------------------------------------------------- the opening passage (row N2)

def passages(root=ROOT):
    """{id: passage} from docs/NARRATIVE.md, as written there (row N2: copied, never reworded)."""
    md = (root / "docs" / "NARRATIVE.md").read_text(encoding="utf-8")
    return dict(re.findall(r"^\*\*([\w-]+)\*\*[^\n]*\n\n> ([^\n]+)$", md, re.M))


def cut_to(text, n):
    """`text` up to the end of its n-th word, as tools/check.py counts words (the limit N3 brings `summary` to)."""
    found = list(re.finditer(r"[\w’'\-]+", text))
    return text if len(found) <= n else text[:found[n - 1].end()]


def patched_root(tmp, summary_words=None, base=ROOT):
    """A copy of the build's inputs under `tmp` (content/, design/, templates/, site.toml, cv.toml) with only `why`
    of each folder replaced by its passage of docs/NARRATIVE.md, byte for byte; with `summary_words`, each `summary`
    cut to that many words too. The repo's content/ is not touched."""
    root = pathlib.Path(tmp) / "patched"
    for name in ("content", "design", "templates"):
        shutil.copytree(base / name, root / name)
    for name in ("site.toml", "cv.toml"):
        if (base / name).exists():
            shutil.copyfile(base / name, root / name)
    for pid, text in passages(base).items():
        f = root / "content" / pid / "case.toml"
        raw = f.read_text(encoding="utf-8")
        raw, n = re.subn(r'^why = "[^"\n]*"$', lambda m: "why = " + json.dumps(text, ensure_ascii=False), raw,
                         count=1, flags=re.M)
        assert n == 1, pid
        case = tomllib.loads(raw)
        if summary_words:
            short = cut_to(case["summary"], summary_words)
            raw = raw.replace("summary = " + json.dumps(case["summary"], ensure_ascii=False),
                              "summary = " + json.dumps(short, ensure_ascii=False), 1)
            case = tomllib.loads(raw)
            assert case["summary"] == short, pid
        assert case["why"] == text, pid
        f.write_text(raw, encoding="utf-8")
    return root


def text_of(fragment):
    """What a reader is shown of an HTML fragment, normalised: an SVG's title and desc left out."""
    p = coverage.Page()
    p.feed(re.sub(r"<(title|desc)>.*?</\1>", "", fragment, flags=re.S))
    return " ".join(norm for norm in (coverage.norm(t) for t in p.text) if norm)


class Passage(unittest.TestCase):
    """Row N2: `why` is the first text under the name, above `summary`, on the brief and in the deep page's head; the
    deep page's lead list keeps What it is and drops Why, so no `why` shows twice on a page; home, method, about and
    CV show no `why`. On the folders as they are (the old one sentence, shown in the same place) and on a copy with
    the five passages of docs/NARRATIVE.md patched in. The brief's word ceiling is 360 (320 before)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.out = built(OLD)
        cls.ptmp = tempfile.TemporaryDirectory()
        cls.proot = patched_root(cls.ptmp.name, base=OLD)
        cls.pout = pathlib.Path(cls.ptmp.name) / "site"
        build.build(root=cls.proot, out=cls.pout)
        cls.stmp = tempfile.TemporaryDirectory()
        cls.sroot = patched_root(cls.stmp.name, summary_words=25, base=OLD)
        cls.sout = pathlib.Path(cls.stmp.name) / "site"
        build.build(root=cls.sroot, out=cls.sout)

    @classmethod
    def tearDownClass(cls):
        for t in (cls.tmp, cls.ptmp, cls.stmp):
            t.cleanup()

    def sites(self):
        return (("as they are", OLD, self.out), ("passages in", self.proot, self.pout))

    def test_the_passages_are_read_as_written(self):
        got = passages(OLD)
        self.assertEqual(sorted(got), OLD_WHY_CASES)
        for pid, text in got.items():
            case = tomllib.loads((self.proot / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            self.assertEqual(case["why"], text, pid)
            self.assertIn(f"> {text}\n", (OLD / "docs" / "NARRATIVE.md").read_text(encoding="utf-8"))
        self.assertTrue(all(len(re.findall(r"[\w’'\-]+", t)) > 30 for t in got.values()))   # the passages, not a line

    def test_why_leads_both_pages(self):
        for label, root, out in self.sites():
            for pid in OLD_WHY_CASES:
                case = tomllib.loads((root / "content" / pid / "case.toml").read_text(encoding="utf-8"))
                why = f'<p class="why">{build.inline(case["why"])}</p>'
                summary = f'<p class="summary">{build.inline(case["summary"])}</p>'
                brief = (out / "work" / pid / "index.html").read_text(encoding="utf-8")
                sheet = brief[brief.index('id="brief"'):]
                head = re.search(r'<section class="cell c-head">.*?</section>', sheet, re.S).group(0)
                cell = re.search(r'<section class="cell c-summary">(.*?)</section>', sheet, re.S).group(1)
                self.assertLess(sheet.index("</h1>"), sheet.index(why), f"{label} {pid}")
                self.assertLess(sheet.index(why), sheet.index(summary), f"{label} {pid}")
                self.assertNotIn('class="why"', head, f"{label} {pid}")
                # the first text after the name: only the stamp (a drawing) comes between them
                between = re.sub(r"<svg.*?</svg>", "", cell[:cell.index(why)], flags=re.S)
                self.assertEqual(text_of(between), "", f"{label} {pid}")
                deep = (out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")
                top = re.search(r'<section class="band deep-head" id="top">.*?</section>', deep, re.S).group(0)
                self.assertRegex(top, r"</h1>\s*" + re.escape(why) + r"\s*" + re.escape(summary), f"{label} {pid}")
                lead = re.search(r'<dl class="lead">(.*?)</dl>', deep, re.S).group(1)
                self.assertEqual(re.findall(r"<dt>([^<]*)</dt>", lead), ["What it is"], f"{label} {pid}")

    def test_no_why_shows_twice(self):
        """No `why` text appears twice on a page: once on the brief, once on the deep page (its head), on no other."""
        for label, root, out in self.sites():
            others = {name: text_of((out / name / "index.html").read_text(encoding="utf-8"))
                      for name in ("", "method", "about", "cv")}
            for pid in OLD_WHY_CASES:
                case = tomllib.loads((root / "content" / pid / "case.toml").read_text(encoding="utf-8"))
                w = coverage.plain(case["why"])
                for rel in ("index.html", "deep/index.html"):
                    text = text_of((out / "work" / pid / rel).read_text(encoding="utf-8"))
                    self.assertEqual(text.count(w), 1, f"{label} {pid} {rel}")
                for name, text in others.items():
                    self.assertNotIn(w, text, f"{label} {pid}: shown on /{name}")

    def test_the_other_pages_do_not_change(self):
        """Home, method, about and CV are built the same with the passages in as without them."""
        for name in ("", "method", "about", "cv"):
            a = (self.out / name / "index.html").read_text(encoding="utf-8")
            b = (self.pout / name / "index.html").read_text(encoding="utf-8")
            self.assertEqual(a, b, f"/{name}")

    def test_a_folder_without_why_shows_no_empty_passage(self):
        p = {"id": "x", "case": {"name": "x", "why": "  "}}
        self.assertEqual(build.case_common(p, {})["why"], "")

    def test_coverage_finds_why_on_both_pages(self):
        for label, root, out in self.sites():
            rows = [r for r in coverage.coverage(root, out)]
            self.assertEqual([r for r in rows if r[2] == "MISSING"], [], label)
            for pid in OLD_WHY_CASES:
                self.assertIn((pid, "why", "shown", "brief and deep head"), rows, f"{label} {pid}")
        # spoiled: the passage dropped from the brief, then from the deep head
        site = pathlib.Path(self.ptmp.name) / "spoiled"
        shutil.copytree(self.pout, site)
        f = site / "work" / "rstr" / "index.html"
        f.write_text(re.sub(r'<p class="why">.*?</p>', "", f.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
        missing = {(r[0], r[1]) for r in coverage.coverage(self.proot, site) if r[2] == "MISSING"}
        self.assertEqual(missing, {("rstr", "why")})
        shutil.copytree(self.pout / "work" / "rstr", site / "work" / "rstr", dirs_exist_ok=True)   # the brief back
        f = site / "work" / "rstr" / "deep" / "index.html"
        f.write_text(re.sub(r'<p class="why">.*?</p>', "", f.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
        missing = {(r[0], r[1]) for r in coverage.coverage(self.proot, site) if r[2] == "MISSING"}
        self.assertEqual(missing, {("rstr", "why")})

    def test_the_word_ceiling(self):
        """The ceiling is 360 words read from the folder (PLAN §7, row N2), and it holds with the five passages in once
        `summary` is at its limit of 25 words (row N3). With `summary` as it is today the counts go to stderr: the
        ceiling is not asserted on them (rstr's 40-word summary takes it past)."""
        self.assertEqual(coverage.SHEET_MAX_WORDS, 360)
        counts = coverage.brief_words(self.sroot, self.sout)
        self.assertEqual(set(counts), set(OLD_CASES))
        for pid, n in counts.items():
            self.assertLessEqual(n, coverage.SHEET_MAX_WORDS, f"{pid}: {n} words with the passage in")
        today = coverage.brief_words(self.proot, self.pout)
        sys.stderr.write("\nBrief words with the passages in (ceiling %d): summary at 25 words %s; summary as it is %s\n" % (
            coverage.SHEET_MAX_WORDS, counts, today))
        for pid in OLD_WHY_CASES:   # cutting `summary` only takes words away
            self.assertLessEqual(counts[pid], today[pid])


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.out = built(OLD)
        cls.rows = coverage.coverage(OLD, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_no_field_is_missing(self):
        missing = [r for r in self.rows if r[2] == "MISSING"]
        self.assertEqual(missing, [], "\n".join(f"{r[0]} {r[1]}: {r[3]}" for r in missing))

    def test_every_folder_is_covered(self):
        self.assertTrue(OLD_CASES)
        self.assertEqual(sorted({r[0] for r in self.rows}), OLD_CASES)
        for pid in OLD_CASES:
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
        """The check itself: a page that loses its role, a call, a story paragraph, What I took from it or a diagram
        fails, and so does a folded figure whose summary is gone (row R8)."""
        site = pathlib.Path(self.tmp.name) / "broken"
        shutil.copytree(self.out, site)
        brief = site / "work" / "rlx" / "index.html"
        text = brief.read_text(encoding="utf-8")
        text = re.sub(r'<p class="me">.*?</p>', "", text, flags=re.S)
        brief.write_text(text, encoding="utf-8")
        deep = site / "work" / "rlx" / "deep" / "index.html"
        text = deep.read_text(encoding="utf-8")
        text = re.sub(r'<dl class="role">.*?</dl>', "", text, flags=re.S)
        text = re.sub(r'<figure class="diagram" id="fig-ia".*?</figure>', "", text, flags=re.S)
        case = tomllib.loads((OLD / "content" / "rlx" / "case.toml").read_text(encoding="utf-8"))
        n, d = build.calls(case)[-1]
        did = build.decision_id(case["decisions"], n)
        text = re.sub(rf'<article class="decision call" id="{did}">.*?</article>', "", text, flags=re.S)
        deep.write_text(text, encoding="utf-8")
        missing = {r[1] for r in coverage.coverage(OLD, site) if r[0] == "rlx" and r[2] == "MISSING"}
        self.assertIn("role.me", missing)
        self.assertIn("role.ai", missing)             # How it was built opens on [role]
        self.assertIn("diagrams/ia.json", missing)
        self.assertIn(f"decisions[{n}].title", missing)
        # a folded figure whose summary is gone: its caption's first sentence is nowhere, so the figure is missing
        gb = site / "work" / "groovebox" / "deep" / "index.html"
        g = gb.read_text(encoding="utf-8")
        g = re.sub(r'(<details class="fold" id="fig-fx-cap"[^>]*>)<summary>.*?</summary>', r"\1", g, flags=re.S)
        gb.write_text(g, encoding="utf-8")
        missing = {r[1] for r in coverage.coverage(OLD, site) if r[0] == "groovebox" and r[2] == "MISSING"}
        self.assertEqual(missing, {"diagrams/fx-cap.json"})

    def test_what_left_the_page_is_listed_with_its_reason(self):
        """Row T2b: an old folder's verdicts, evidence, trade-offs, insights, not_measured, timeline, [shows] and
        evidence trail are each `not shown` with the reason, and so is every decision past the four calls."""
        for pid in OLD_CASES:
            rows = {r[1]: r for r in self.rows if r[0] == pid}
            case = tomllib.loads((OLD / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            shown = {n for n, _ in build.calls(case)}
            for n in range(len(case["decisions"])):
                for k in ("verdict", "evidence", "tradeoff", "insight"):
                    self.assertEqual(rows[f"decisions[{n}].{k}"][2], "not shown", f"{pid} {n} {k}")
                self.assertEqual(rows[f"decisions[{n}].title"][2], "shown" if n in shown else "not shown", f"{pid} {n}")
            for f in ("outcome.not_measured", "outcome.evidence", "outcome.next", "timeline[0].text", "evidence[0].url",
                      "shows.ai"):
                if f in rows:
                    self.assertEqual(rows[f][2], "not shown", f"{pid} {f}")

    def test_the_chain_is_counted(self):
        """Row R6: coverage.py reads the labels of the brief's chain, a row of its own (every role's who, in order);
        a role dropped from the drawing is missing. Row T2b took the verdict bar and the timeline off the pages."""
        site = pathlib.Path(self.tmp.name) / "drawn"
        shutil.copytree(self.out, site)
        rows = {(r[1], r[3]): r[2] for r in coverage.coverage(OLD, site) if r[0] == "rstr"}
        self.assertEqual(rows[("drawing: the loop's chain", "brief svg.viz-chain")], "shown")
        self.assertFalse(any(f in ("drawing: the verdict bar", "drawing: the timeline") for f, _ in rows))
        brief = site / "work" / "rstr" / "index.html"
        b = brief.read_text(encoding="utf-8")
        brief.write_text(re.sub(r'(<svg class="viz viz-loop viz-brief viz-chain viz-1".*?)<g class="box">.*?</g>', r"\1",
                                b, count=1, flags=re.S), encoding="utf-8")
        missing = {r[1] for r in coverage.coverage(OLD, site) if r[0] == "rstr" and r[2] == "MISSING"}
        self.assertIn("drawing: the loop's chain", missing)

    def test_the_chain_only_when_the_brief_draws_the_loop(self):
        """Row R6 fix: build.brief_diagram_name falls back to another kind when the loop's phone drawing is wider
        than viz.NARROW; the brief then draws no chain and coverage.py asks for none. Fallback case: every loop
        reported wider than NARROW, the site built so; passing: no chain row and nothing missing; failing: the same
        site read as if the brief drew the loop, where the chain is missing."""
        real = build.phone_width
        wide = lambda svg: viz.NARROW + 40 if "viz-loop" in svg else real(svg)   # noqa: E731
        with mock.patch.object(build, "phone_width", wide):
            tmp, out = built(OLD)
            try:
                self.assertTrue(all(coverage.brief_name(OLD / "content" / pid) != "loop" for pid in OLD_CASES))
                rows = coverage.coverage(OLD, out)
                self.assertFalse(any(r[1] == "drawing: the loop's chain" for r in rows))
                self.assertEqual([r for r in rows if r[2] == "MISSING"], [])
                with mock.patch.object(coverage, "brief_name", lambda folder: "loop"):
                    missing = {(r[0], r[1]) for r in coverage.coverage(OLD, out) if r[2] == "MISSING"}
                self.assertEqual({pid for pid, f in missing if f == "drawing: the loop's chain"}, set(OLD_CASES))
            finally:
                tmp.cleanup()
        self.assertTrue(all(coverage.brief_name(OLD / "content" / pid) == "loop" for pid in OLD_CASES))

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
        page.write_text(text.replace('<div class="decisions key">', '<p>Award-winning</p><div class="decisions key">'),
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
        cls.tmp, cls.out = built(OLD)
        cls.home = (cls.out / "index.html").read_text(encoding="utf-8")
        cls.site = tomllib.loads((OLD / "site.toml").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_home_counts_and_totals_come_from_the_data(self):
        dirs = [d for d in (OLD / "content").iterdir() if d.is_dir()]
        facts = [json.loads((d / "facts.json").read_text(encoding="utf-8")) for d in dirs if (d / "facts.json").exists()]
        decisions = [x for pid in OLD_CASES for x in tomllib.loads(
            (OLD / "content" / pid / "case.toml").read_text(encoding="utf-8")).get("decisions", [])]
        totals = dict((w, int(n)) for n, w in re.findall(r'<li><span class="value">(\d+)</span> ([a-z ]+)</li>', self.home))
        self.assertEqual(totals["projects"], len(dirs))
        self.assertEqual(totals["case studies"], len(OLD_CASES))
        self.assertEqual(totals["commits"], sum(f["commits"] for f in facts))
        # row T2b: no verdict on any page, so no count of decisions held or needing work
        self.assertEqual(set(totals), {"projects", "case studies", "commits"})
        self.assertTrue(decisions)
        self.assertIn(f'<span class="big count">{len(dirs):02d}</span>', self.home)

    def test_home_rows_codes_and_first_stat(self):
        shown = [p["id"] for p in build.load_projects(OLD / "content", self.site)]   # featured, then the rest
        for pid in self.site["featured"]:
            row = re.search(rf'<li class="project[^"]*" id="p-{re.escape(pid)}">(.*?)</li>', self.home, re.S).group(1)
            n = shown.index(pid) + 1
            self.assertIn(f'<span class="code">{n:02d} / {len(shown):02d}</span>', row)
            if pid in OLD_CASES:
                case = tomllib.loads((OLD / "content" / pid / "case.toml").read_text(encoding="utf-8"))
                self.assertIn(f'href="work/{pid}/"', row)
                self.assertIn(build.inline(case["stats"][0]["label"]), row)
                self.assertNotIn(build.inline(case["stats"][1]["label"]), row)
                self.assertIn(f'<p class="line">{build.inline(case["line"])}</p>', row)
            else:
                self.assertNotIn('href="work/', row)
                self.assertIn("No case study yet", row)
                facts = json.loads((OLD / "content" / pid / "facts.json").read_text(encoding="utf-8"))
                self.assertIn(f'<span class="value">{facts["commits"]}</span>', row)

    def test_home_row_shows_five_things_in_one_link_to_the_brief(self):
        """Row R9: a project's row is code, name, kind, its `line` and its first stat (value and label), nothing else
        from the folder, in one link, to the brief: no second link, none to the deep page. Source order: code, kind,
        name, line, stat, the order a phone shows them, so a screen reader reads the row as it is seen."""
        for pid in OLD_CASES:
            row = re.search(rf'<li class="project[^"]*" id="p-{re.escape(pid)}">(.*?)</li>', self.home, re.S).group(1)
            case = tomllib.loads((OLD / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            live = (case.get("links") or {}).get("live")   # row S2: a second link, to the app itself, when stated
            self.assertEqual(re.findall(r'<a\b[^>]*href="([^"]*)"', row), [f"work/{pid}/"] + ([live] if live else []), pid)
            self.assertNotIn("deep/", row, pid)
            p = Texts()
            p.feed(row)
            shown = [coverage.norm(t) for _, t in p.out if t.strip()]
            stat = case["stats"][0]
            want = [None, case["kind"], case["name"], case["line"], stat["value"], stat["label"]]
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
        for pid in OLD_CASES:
            found = re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)',
                               (OLD / "content" / pid / "case.md").read_text(encoding="utf-8"))
            first = next((f for f in found if not re.match(r"(m|v1)-", f.split("/")[-1])), found[0])
            for rel, path in (("index.html", f"work/{pid}/"), ("deep/index.html", f"work/{pid}/deep/")):
                page = (self.out / "work" / pid / rel).read_text(encoding="utf-8")
                self.assertIn(f'<link rel="canonical" href="{base}{path}">', page)
                self.assertRegex(page, r'<meta name="description" content="[^"]{20,}">')
                img = re.search(r'<meta property="og:image" content="([^"]+)">', page).group(1)
                self.assertEqual(img, f"{base}work/{pid}/{first}")   # both pages share the brief's first shot
                self.assertNotRegex(img, r"/(m|v1)-[^/]+$", pid)

    def test_case_order_brief_story_review_outcome_shows(self):
        """Row T2b: the deep page is its head and contents, then the five parts in order; an old folder's Product
        under What I got, its other sections under How it was built (Orchestration with the loop, then its table and
        its checks), its "Where it went wrong" as What changed along the way."""
        for pid in OLD_CASES:
            page = (self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")
            ids = ["top", "contents", "what-i-got", "s-product", "calls", "how-it-was-built", "s-problem",
                   "s-strategy", "s-leadership", "s-orchestration", "what-changed"]
            pos = [page.index(f'id="{i}"') for i in ids]
            self.assertEqual(pos, sorted(pos), pid)
            orch = page[page.index('id="s-orchestration"'):page.index('id="what-changed"')]
            self.assertIn('id="fig-loop"', orch)
            role = orch.rindex("<th>Role</th>")
            self.assertLess(orch.rindex('id="fig-loop"'), role, pid)
            self.assertLess(role, orch.index('id="checks"'), pid)
            self.assertNotIn('id="s-where-it-went-wrong"', page, pid)
            # row T2b review: an old folder has no learned, so no What I took from it (its next alone is a plan)
            self.assertNotIn('id="what-i-took"', page, pid)

    def test_stamp_carries_the_first_key_call(self):
        """Row T2b: an old brief's stamp is its first key call's title round the ring and the word Key in the middle,
        never a verdict; a new-shape brief has none."""
        for pid in OLD_CASES:
            page = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            case = tomllib.loads((OLD / "content" / pid / "case.toml").read_text(encoding="utf-8"))
            key = [d["title"] for d in case["decisions"] if d.get("key")]
            m = re.search(r'<svg class="stamp".*?<textPath[^>]*>([^<]+)</textPath>.*?<text class="m"[^>]*>([^<]+)</text>',
                          page, re.S)
            if build.new_shape(case) or len(key[0]) + 3 > build.STAMP_RING:
                self.assertIsNone(m, pid)
                continue
            self.assertEqual(m.group(2), "Key")
            self.assertTrue(m.group(1).startswith(build.esc(key[0].rstrip("."))), pid)
            self.assertEqual(page.count('<svg class="stamp"'), 1)

    def test_misplaced_summary_is_a_data_defect(self):
        # a fixture, not the real rlx (its summary is at the top level since F3's X3 fix)
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "content" / "rlx").mkdir(parents=True)
            (root / "content" / "rlx" / "case.toml").write_text('id = "rlx"\n[method]\nsummary = "s"\n', encoding="utf-8")
            bad = coverage.defects(root)
            self.assertIn(("rlx", "content/rlx/case.toml", "method.summary"), [r[:3] for r in bad])
        self.assertNotIn("method.summary", [r[2] for r in coverage.defects(OLD)])
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "content" / "x").mkdir(parents=True)
            (root / "content" / "x" / "case.toml").write_text('summary = "ok"\n[method]\nsummary = "m"\n', encoding="utf-8")
            self.assertEqual(coverage.defects(root), [])

    def test_no_stamp_without_a_key_call(self):
        p = {"id": "x", "case": {"decisions": [{"title": "A", "key": False}]}}
        self.assertEqual(build.case_stamp(p), "")
        p = {"id": "x", "case": {"decisions": [{"title": "A", "key": True, "verdict": "needs work"}]}}
        self.assertIn(">Key</text>", build.case_stamp(p))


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
# Row N2 (29 Nov 2026): `why` leads the brief, above `summary`. Re-measured, the same rule, on the folders as they are
# (the old one-sentence `why`) and on a copy with the five passages of docs/NARRATIVE.md patched in and each `summary`
# as it is (the tallest case: N3 narrows `summary` to 25 words), the tallest of the two plus 40, and never past the
# ceiling (where tallest plus 40 is past it, the budget is the ceiling):
#   as they are      web 412: 2434 (groovebox)  1024: 1407 (groovebox)  1280: 1397 (wado-ryu)
#                    system 412: 2442  1024: 1400  1280: 1450      Liberation 412: 2454  1024: 1404  1280: 1455
#   passages in      web 412: 2521 (rstr)       1024: 1456 (rstr)       1280: 1446 (rstr)
#                    system 412: 2563  1024: 1454  1280: 1450      Liberation 412: 2575  1024: 1458  1280: 1455
# Row T2b (Bundle 14 review, 10 Dec 2026): the verdict bar, Not measured and the costs left the brief, so the budgets
# above were about 1,000 px loose. Re-measured, the same rule (tallest of "as they are" and "passages in", plus 40),
# Playwright's Chromium, for each shape apart. The old shape (the seven folders of content/):
#   web 412: 2096 (groovebox, passages in)  1024: 1255 (rstr)  1280: 1250 (rstr)
#   system 412: 2115  1024: 1251  1280: 1247      Liberation 412: 2122  1024: 1257  1280: 1252
# The new shape (the groovebox pilot, tests/fixtures/pilot/; its shots fill the row from 1024 px, so it is taller at
# 1280 than at 1024):
#   web 412: 1491  1024: 1306  1280: 1428      system 412: 1486  1024: 1284  1280: 1425
#   Liberation 412: 1491  1024: 1289  1280: 1430
BUDGETS = {   # the old shape
    "web fonts":       {412: 2136, 1024: 1295, 1280: 1290},
    "system fallback": {412: 2155, 1024: 1291, 1280: 1287},
    "Liberation Sans": {412: 2162, 1024: 1297, 1280: 1292},
}
# Row T2e (Pedro's pick of 10 Dec 2026, P-brief-calls): the new brief shows each key call's text under its title.
# The new shape re-measured, the same rule (the pilot, Playwright's Chromium, light and dark the same), plus 40:
#   web 412: 1729  1024: 1446  1280: 1530      system 412: 1724  1024: 1424  1280: 1527
#   Liberation 412: 1729  1024: 1429  1280: 1532
NEW_BUDGETS = {   # the new shape (rows T2b, T2e)
    "web fonts":       {412: 1769, 1024: 1486, 1280: 1570},
    "system fallback": {412: 1764, 1024: 1464, 1280: 1567},
    "Liberation Sans": {412: 1769, 1024: 1469, 1280: 1572},
}


def budget_for(pid, face, width, root=ROOT):
    """The brief's budget for one folder: NEW_BUDGETS once it is in the new shape, BUDGETS until then."""
    case = tomllib.loads((pathlib.Path(root) / "content" / pid / "case.toml").read_text(encoding="utf-8"))
    return (NEW_BUDGETS if build.new_shape(case) else BUDGETS)[face][width]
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
        cls.tmp, cls.site = built(OLD)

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
                for pid in OLD_CASES:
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
            for scheme in ("light", "dark") if face == "web fonts" else ("light",):   # the scheme changes no metric
                for pid, h in self.heights(*size, scheme, face).items():
                    budget = budget_for(pid, face, size[0], root=OLD)
                    self.assertLessEqual(h, budget, f"{pid} {scheme}, {face}: the brief is {h} px at {size[0]} px, "
                                                    f"over its budget of {budget}")

    def test_budgets_under_their_ceilings(self):
        """No budget is past its ceiling, and every face has one at every measured width."""
        for table in (BUDGETS, NEW_BUDGETS):
            for face, sizes in table.items():
                self.assertEqual(set(sizes), set(CEILINGS), face)
                for width, budget in sizes.items():
                    self.assertLessEqual(budget, CEILINGS[width], f"{face} at {width} px")
            self.assertEqual(set(table), set(FACES))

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
                    for pid in OLD_CASES:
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
                    for pid in OLD_CASES:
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
    HOME_ROWS_MAX = HOME_ROW_MAX * len(build.load_toml(OLD / "site.toml")["featured"])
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
        """Rows R9 and R10: at 412 px the Work band (its head bar and the five rows, as R9's 765 px before was measured)
        is at most 1250 px (R10; 1150 under R9) in both themes and in the fallback faces; the heights are written to stderr. The five rows
        themselves are less (the band less its head bar)."""
        seen = {}
        for face in FACES:
            m = self.home([412], ("light", "dark") if face == "web fonts" else ("light",), face)
            self.assertEqual(self.over_ceiling(m), [], face)
            for k, v in m.items():
                self.assertEqual(v["n"], len(build.load_toml(OLD / "site.toml")["featured"]))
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
    PAGE_MAX_1440 = 2400  # px: the home at 1440 by 900 with one row of squares (3153 on 29 Nov 2026, before R10)
    # row G1: each further row of five squares adds at most 300 px (a square is about 260 px wide at 1440)
    PAGE_MAX_1440 += 300 * (-(-len(build.load_toml(OLD / "site.toml")["featured"]) // 5) - 1)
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
              terrainBottom: terrain.bottom, workTop: work.top, heading: shown(document.querySelector('#work > h2')),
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
                        page.goto(f"{self.base}/")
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
            self.assertEqual(len(v["peaks"]), len(build.load_toml(OLD / "site.toml")["featured"]))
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
        clamp (an ellipsis) and its whole text is in the page. At 1440 x 900 the page is at most 2400 px tall."""
        m = self.r10([(w, 900) for w in self.SQUARE_WIDTHS])
        self.assertEqual(self.square_faults(m), [])
        lines = {pid: tomllib.loads((OLD / "content" / pid / "case.toml").read_text(encoding="utf-8"))["line"] for pid in OLD_CASES}
        for (w, h, s), v in m.items():
            self.assertFalse(v["heading"], (w, s))
            tops = {round(q["w"]) for q in v["squares"]}
            self.assertEqual(len(tops), 1, (w, s, tops))
            for q in v["squares"]:
                self.assertEqual(q["arrow"], '"↗"')
                self.assertEqual(q["clamp"], 2)
                self.assertLessEqual(q["lines"], 2)
                self.assertIn(coverage.norm(q["line"]), [coverage.norm(coverage.plain(t)) for t in lines.values()])
        heights = {s: v["page"] for (w, h, s), v in m.items() if w == 1440}
        for s, height in heights.items():
            self.assertLessEqual(height, self.PAGE_MAX_1440, s)
        sys.stderr.write("\nHome squares: %s; page at 1440 x 900: %s\n" % (
            ", ".join(f"{w} {s} {v['squares'][0]['w']:.1f}x{v['squares'][0]['h']:.1f}" for (w, h, s), v in sorted(m.items())),
            ", ".join(f"{s} {x}" for s, x in sorted(heights.items()))))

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
        self.assertIn(".project .stat-label", verify.clamp_boxes(self.site))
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
                page.goto(f"{self.base}/")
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
                        for path in [""] + [f"work/{pid}/{deep}" for pid in OLD_CASES for deep in ("", "deep/")]:
                            page.goto(f"{self.base}/{path}")
                            page.evaluate("document.fonts.ready.then(() => true)")
                            sw = page.evaluate("document.documentElement.scrollWidth")
                            self.assertLessEqual(sw, width, f"/{path} {width}px {scheme}")
                        ctx.close()
            finally:
                b.close()


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class PassageBrowser(unittest.TestCase):
    """Row N2, in Chrome, on the folders as they are and on a copy with the five passages of docs/NARRATIVE.md patched
    in (`summary` as it is: the tallest case): `why` is the first text under the name and above `summary` at each of
    tools/verify.py's twelve widths (under the name, or beside it in the head's row from 1024 px, where the summary
    cell sits beside the head); at 412 x 915 the four stats end above the fold; with the passages in, each brief is
    within its budget (BUDGETS, so under CEILINGS) at 412, 1024 and 1280 px, in both themes and in the fallback
    faces."""

    ORDER_JS = """() => {
      const R = e => e.getBoundingClientRect(), s = document.querySelector('.sheet');
      const name = R(s.querySelector('.c-head h1')), why = R(s.querySelector('.why')), sum = R(s.querySelector('.summary'));
      return {name: [name.left, name.right, name.top, name.bottom], why: [why.left, why.right, why.top, why.bottom],
              sum: [sum.left, sum.right, sum.top, sum.bottom], stats: R(s.querySelector('.c-stats')).bottom + scrollY};
    }"""

    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.real = built(OLD)
        cls.ptmp = tempfile.TemporaryDirectory()
        root = patched_root(cls.ptmp.name, base=OLD)
        cls.patched = pathlib.Path(cls.ptmp.name) / "site"
        build.build(root=root, out=cls.patched)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        cls.srvs, cls.bases = [], {}
        for label, site in (("as they are", cls.real), ("passages in", cls.patched)):
            srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site)))
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            cls.srvs.append(srv)
            cls.bases[label] = f"http://127.0.0.1:{srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        for srv in cls.srvs:
            srv.shutdown()
            srv.server_close()
        cls.tmp.cleanup()
        cls.ptmp.cleanup()

    def measure(self, label, sizes, schemes=("light",), face="web fonts", js=None):
        """{(width, scheme, pid): js's result, or the page's height} on the briefs of one site."""
        block, css = FACES[face]
        out = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for scheme in schemes:
                    for width, height in sizes:
                        ctx = b.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
                        page = ctx.new_page()
                        if block:
                            page.route("**/*.woff2", lambda r: r.abort())
                        for pid in OLD_WHY_CASES:
                            page.goto(f"{self.bases[label]}/work/{pid}/")
                            if css:
                                page.add_style_tag(content=css)
                            page.evaluate("""async () => { await document.fonts.ready; for (const i of document.images) i.loading = 'eager';
                                             await Promise.all([...document.images].map(i => i.decode().catch(() => null))); }""")
                            out[width, scheme, pid] = page.evaluate(js or "document.documentElement.scrollHeight")
                        ctx.close()
            finally:
                b.close()
        return out

    def test_the_order_at_every_width(self):
        import verify
        for label in self.bases:
            sizes = [(w, 915 if w < 600 else 800) for w in verify.WIDTHS]
            for (width, scheme, pid), m in self.measure(label, sizes, js=self.ORDER_JS).items():
                at = f"{label} {pid} at {width} px"
                (nl, nr, nt, nb), (wl, wr, wt, wb), (sl, sr, st, sb) = m["name"], m["why"], m["sum"]
                under = wt >= nb - 0.5
                beside = width >= 1024 and wl >= nr - 0.5 and wt < nb
                self.assertTrue(under or beside, f"{at}: why {m['why']} is neither under nor beside the name {m['name']}")
                self.assertGreaterEqual(st, wb - 0.5, f"{at}: the summary starts above the end of why")

    def test_the_stats_end_above_the_fold(self):
        for label in self.bases:
            for scheme in ("light", "dark"):
                got = self.measure(label, [PHONE], (scheme,), js=self.ORDER_JS)
                for (_, _, pid), m in got.items():
                    self.assertLessEqual(m["stats"], PHONE[1], f"{label} {pid} {scheme}: the stats end at "
                                                               f"{m['stats']:.0f} px")
                sys.stderr.write(f"\nStats' bottom at 412 x 915, {label}, {scheme}: " + ", ".join(
                    f"{pid} {m['stats']:.0f}" for (_, _, pid), m in sorted(got.items())) + "\n")

    def test_the_ceilings_hold_with_the_passages(self):
        seen = {}
        for face in FACES:
            for scheme in ("light", "dark") if face == "web fonts" else ("light",):
                for (width, _, pid), h in self.measure("passages in", (PHONE, TABLET_WIDE, LAPTOP), (scheme,), face).items():
                    budget = budget_for(pid, face, width, root=OLD)
                    self.assertLessEqual(budget, CEILINGS[width])
                    self.assertLessEqual(h, budget, f"{pid} {scheme}, {face}: {h} px at {width} px with the passage in, "
                                                    f"over its budget of {budget} (ceiling {CEILINGS[width]})")
                    key = (face, width)
                    seen[key] = max(seen.get(key, (0, "")), (h, f"{pid} {scheme}"))
        sys.stderr.write("\nTallest brief with the passages in: " + "; ".join(
            f"{f} {w}: {h} ({who})" for (f, w), (h, who) in sorted(seen.items())) + "\n")


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------- the new shape (rows T2a, T2b): the groovebox pilot

PILOT = ROOT / "tests" / "fixtures" / "pilot" / "content" / "groovebox"
# Row T2b (docs/TONE.md, its length table): a new-shape deep page is at most nine phone screens at 412 px (915 px a
# screen), and its brief holds at most coverage.SHEET_NEW_MAX_WORDS (300 since row T2e) words read from the
# folder. The brief's height budgets are NEW_BUDGETS above, under the CEILINGS of both shapes. At 1280 the builder holds the deep page to
# nine screens of 800 too (not in the row; it costs nothing today).
NEW_DEEP_SCREENS = 9
SCREEN_H = {412: 915, 1280: 800}


def pilot_root(tmp):
    """A copy of the build's inputs under `tmp` with content/groovebox/ replaced by the pilot fixture (the new shape,
    docs/archive/2026-12-10-groovebox-pilot.md). The repo's content/ is not touched."""
    root = pathlib.Path(tmp) / "pilot"
    for name in ("content", "design", "templates"):
        shutil.copytree(OLD / name, root / name)
    for name in ("site.toml", "cv.toml"):
        if (OLD / name).exists():
            shutil.copyfile(OLD / name, root / name)
    shutil.rmtree(root / "content" / "groovebox")
    shutil.copytree(PILOT, root / "content" / "groovebox")
    return root


def new_shape_ids(root):
    return sorted(d.name for d in (pathlib.Path(root) / "content").iterdir() if (d / "case.toml").exists()
                  and build.new_shape(tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))))


class Pilot(unittest.TestCase):
    """Row T2b, done when: the groovebox pilot, put into a fixture folder, renders within the budgets; an old folder
    still renders (the rest of content/ beside it). The fast half: the check, the fields, the words."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pilot_root(cls.tmp.name)
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=cls.root, out=cls.out)
        cls.case = tomllib.loads((PILOT / "case.toml").read_text(encoding="utf-8"))
        cls.brief = (cls.out / "work" / "groovebox" / "index.html").read_text(encoding="utf-8")
        cls.deep = (cls.out / "work" / "groovebox" / "deep" / "index.html").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_pilot_is_in_the_new_shape_and_checks_with_warnings_only(self):
        import check
        self.assertTrue(build.new_shape(self.case))
        self.assertEqual(new_shape_ids(self.root), ["groovebox"] + [p for p in new_shape_ids(OLD) if p != "groovebox"])
        rep = check.check_folder(self.root / "content" / "groovebox", sources=check.source_ids(OLD / "sources.toml"))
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
        for pid in new_shape_ids(self.root):
            self.assertLessEqual(counts[pid], coverage.SHEET_NEW_MAX_WORDS, pid)
        sys.stderr.write(f"\nPilot brief: {counts['groovebox']} words (at most {coverage.SHEET_NEW_MAX_WORDS})\n")

    def test_the_brief_is_the_new_one(self):
        """Result, stats, three shots, the three key calls (title and text, row T2e), learned; no Who did what, no
        stamp, no summary, no verdict, no "Not measured"."""
        b = self.brief
        out = self.case["outcome"]
        self.assertIn(f'<p class="result">{build.inline(out["result"])}</p>', b)
        self.assertIn(f'<p class="learned">{build.inline(out["learned"])}</p>', b)
        self.assertEqual(b.count('<li><span class="value">'), 4)
        self.assertEqual(len(re.findall(r'<figure[^>]*><img src="shots/', b)), 3)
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
        self.assertEqual(parts, [(a, t) for a, t in build.PARTS if a != "what-i-took"] + [("what-i-took", "What I took from it")])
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
    brief within BUDGETS (web fonts) and its deep page within NEW_DEEP_SCREENS screens; and so does every other
    folder of content/ already in the new shape."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pilot_root(cls.tmp.name)
        cls.site = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=cls.root, out=cls.site)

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

    def test_within_the_budgets(self):
        found = {}
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (412, 1280):
                    for scheme in ("light", "dark"):
                        ctx = b.new_context(viewport={"width": width, "height": SCREEN_H[width]}, color_scheme=scheme)
                        page = ctx.new_page()
                        for pid in new_shape_ids(self.root):
                            for rel in ("", "deep/"):
                                page.goto(f"{self.base}/work/{pid}/{rel}")
                                page.evaluate("""async () => { await document.fonts.ready;
                                    for (const i of document.images) i.loading = 'eager';
                                    await Promise.all([...document.images].map(i => i.decode().catch(() => null))); }""")
                                found[(pid, rel or "brief", width, scheme)] = page.evaluate(
                                    "document.documentElement.scrollHeight")
                        ctx.close()
            finally:
                b.close()
        sys.stderr.write("\nNew-shape pages (px): %s\n" % found)
        self.assertIn(("groovebox", "deep/", 412, "dark"), found)
        for (pid, which, width, scheme), h in found.items():
            if which == "brief":
                self.assertLessEqual(h, budget_for(pid, "web fonts", width, self.root), f"{pid} brief {scheme} {width}")
            else:
                self.assertLessEqual(h, NEW_DEEP_SCREENS * SCREEN_H[width], f"{pid} deep {scheme} {width}")

    def test_the_sheet_rules_hold(self):
        """tools/sheet.py's rules (order, fold, tall, blank, beside, small) on every new-shape brief at 412, 1024 and
        1280 px (row T2b review: the shots row left its right third blank at 1280 before)."""
        import sheet
        paths = [f"work/{pid}/" for pid in new_shape_ids(self.root)]
        got = sheet.measure(self.site, paths, (412, 1024, 1280))
        bad = [(path, w, f) for (path, w), m in got.items() for f in sheet.findings(m, w, sheet.viewport(w))]
        self.assertEqual(bad, [])
        for (path, w), m in got.items():
            if w == 1280:
                shots = next(c for c in m["cells"] if c["cls"].startswith("c-shots"))
                self.assertLessEqual(shots["beside"], sheet.BESIDE_MAX, path)
