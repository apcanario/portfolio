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
        """The check itself: a page that loses its role, a story paragraph or a diagram fails."""
        site = pathlib.Path(self.tmp.name) / "broken"
        shutil.copytree(self.out, site)
        brief = site / "work" / "rlx" / "index.html"
        text = brief.read_text(encoding="utf-8")
        text = re.sub(r'<dl class="role">.*?</dl>', "", text, flags=re.S)
        text = re.sub(r'<section class="cell c-shows".*?</section>', "", text, flags=re.S)
        brief.write_text(text, encoding="utf-8")
        deep = site / "work" / "rlx" / "deep" / "index.html"
        text = deep.read_text(encoding="utf-8")
        text = re.sub(r'<figure class="diagram" id="fig-ia".*?</figure>', "", text, flags=re.S)
        text = re.sub(r'<div class="decisions" id="needs-work">.*?</div>\s*</section>', "</section>", text, flags=re.S)
        deep.write_text(text, encoding="utf-8")
        missing = {r[1] for r in coverage.coverage(ROOT, site) if r[0] == "rlx" and r[2] == "MISSING"}
        self.assertIn("role.me", missing)
        self.assertIn("shows.strategy", missing)      # on the deep page too, but the brief must carry it (row R3)
        self.assertIn("diagrams/ia.json", missing)
        self.assertTrue(any(m.startswith("decisions[") and m.endswith(".verdict") for m in missing))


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
    a number ("Fig. 01"), or pieces of those joined by a separator: a page title joins with a middle dot, a source
    line with a colon, a diagram's accessible description joins its labels with full stops."""
    def one(t):
        t = t.strip()
        if not t or COMPUTED.match(t) or t in ui or t in text:
            return True
        core = re.sub(r"\s*\d+$", "", t)
        return core != t and core in ui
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
            else:
                self.assertNotIn('href="work/', row)
                self.assertIn("No case study yet", row)
                facts = json.loads((ROOT / "content" / pid / "facts.json").read_text(encoding="utf-8"))
                self.assertIn(f'<span class="value">{facts["commits"]}</span>', row)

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
PHONE = (412, 915)      # the phone the brief is measured on (row R3: at most three of its screens)
LAPTOP = (1280, 800)    # the laptop screen (row R3: at most two of its heights)
# The budgets keep a margin under the limits for a face that renders wider than ours (a fallback when the web fonts
# fail, another engine's metrics): 60 px under three phone screens, 40 px under two laptop heights. Each brief is
# measured in the web fonts and again in fallback faces, and must be within its budget in all of them.
PHONE_BUDGET = 3 * PHONE[1] - 60      # 2685
LAPTOP_BUDGET = 2 * LAPTOP[1] - 40    # 1560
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
    """Row R3: each brief, the whole page from the top of the bar to the end of the pager, is at most three phone
    screens high at 412 px and two screen heights at 1280 px, in both themes, with a margin (PHONE_BUDGET,
    LAPTOP_BUDGET) that holds in fallback faces too; no case page scrolls sideways at 360, 412, 768 or 1280 px."""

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

    def within(self, size, budget, faces):
        for face in faces:
            for scheme in ("light", "dark") if face == "web fonts" else ("light",):   # the scheme changes no metric
                for pid, h in self.heights(*size, scheme, face).items():
                    self.assertLessEqual(h, budget, f"{pid} {scheme}, {face}: the brief is {h} px at {size[0]} px, "
                                                    f"over its budget of {budget}")

    def test_brief_at_most_three_phone_screens(self):
        self.within(PHONE, PHONE_BUDGET, ["web fonts"])

    def test_brief_at_most_two_laptop_screens(self):
        self.within(LAPTOP, LAPTOP_BUDGET, ["web fonts"])

    def test_brief_within_budget_in_fallback_faces(self):
        self.within(PHONE, PHONE_BUDGET, ["system fallback", "Liberation Sans"])
        self.within(LAPTOP, LAPTOP_BUDGET, ["system fallback", "Liberation Sans"])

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
