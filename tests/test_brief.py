"""Row R3: two pages per case, the brief (/work/<id>/) and the deep dive (/work/<id>/deep/). The tab bar on both,
each page's own title, description and canonical, what the brief carries, every link into the deep page landing on
an anchor that exists, the home, previous and next, the terrain and the method page pointing to the brief, and the
brief reading alone. The page lengths are measured in Chrome in test_coverage.Browser.

Standard library only: python3 -m unittest discover -s tests
"""
import pathlib
import re
import sys
import tempfile
import tomllib
import unittest
import urllib.parse
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import coverage  # noqa: E402

CASES = sorted(d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists())
SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))


class _Accessible(HTMLParser):
    """The text a screen reader is given: text nodes and role="img" aria-labels, leaving out anything under an
    aria-hidden="true" element and an <svg role="img">'s own children (its label stands for them)."""

    def __init__(self):
        super().__init__()
        self.stack, self.out = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = bool(self.stack and self.stack[-1]) or a.get("aria-hidden") == "true"
        if not hidden and a.get("role") == "img" and a.get("aria-label"):
            self.out.append(a["aria-label"])
            hidden = True
        if tag not in ("br", "img", "rect", "path", "circle", "line", "input", "meta", "link"):
            self.stack.append(hidden)

    def handle_endtag(self, tag):
        if tag not in ("br", "img", "rect", "path", "circle", "line", "input", "meta", "link") and self.stack:
            self.stack.pop()

    def handle_data(self, data):
        if not (self.stack and self.stack[-1]) and data.strip():
            self.out.append(data.strip())


def accessible_text(html):
    p = _Accessible()
    p.feed(html)
    return " ".join(p.out)


class Links(HTMLParser):
    """Every <a> (href, class, aria-current, its text), every id, every img src, the <title> and the meta tags."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.a, self.ids, self.srcs, self.meta, self.title, self._a, self._t = [], set(), [], {}, "", None, False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if d.get("id"):
            self.ids.add(d["id"])
        if tag == "a":
            self._a = {"href": d.get("href", ""), "class": d.get("class", ""), "current": d.get("aria-current"), "text": ""}
            self.a.append(self._a)
        if tag == "img":
            self.srcs.append(d.get("src", ""))
        if tag == "title":
            self._t = True
        if tag == "meta" and (d.get("name") or d.get("property")):
            self.meta[d.get("name") or d.get("property")] = d.get("content", "")
        if tag == "link" and d.get("rel") == "canonical":
            self.meta["canonical"] = d.get("href", "")

    def handle_endtag(self, tag):
        if tag == "a":
            self._a = None
        if tag == "title":
            self._t = False

    def handle_data(self, data):
        if self._a is not None:
            self._a["text"] += data
        if self._t:
            self.title += data


def parse(path):
    text = path.read_text(encoding="utf-8")
    p = Links()
    p.feed(text)
    p.title = __import__("html").unescape(re.search(r"<title>(.*?)</title>", text, re.S).group(1))   # the <title> alone
    return p


class R3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)
        cls.cases = {pid: tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8")) for pid in CASES}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def page(self, pid, deep=False):
        return parse(self.out / "work" / pid / ("deep/index.html" if deep else "index.html"))

    def resolve(self, page_path, href):
        """The site file a relative href from `page_path` (a path under site/, ending in /) lands on, and its #anchor."""
        url = urllib.parse.urljoin("http://x/" + page_path, href)
        u = urllib.parse.urlsplit(url)
        target = self.out / u.path.lstrip("/")
        return (target / "index.html" if u.path.endswith("/") else target), u.fragment

    # ---------------------------------------------------------------- the two pages

    def test_two_pages_per_case(self):
        for pid in CASES:
            self.assertTrue((self.out / "work" / pid / "index.html").exists(), pid)
            self.assertTrue((self.out / "work" / pid / "deep" / "index.html").exists(), pid)
            self.assertIn('id="brief"', (self.out / "work" / pid / "index.html").read_text(encoding="utf-8"))

    def test_tab_bar_marks_the_current_page_and_links_the_other(self):
        for pid in CASES:
            for deep, path in ((False, f"work/{pid}/"), (True, f"work/{pid}/deep/")):
                tabs = [a for a in self.page(pid, deep).a if a["class"] == "tab"]
                self.assertEqual([a["text"] for a in tabs], ["Brief", "Deep dive"], path)
                self.assertEqual([a["current"] for a in tabs], [None, "page"] if deep else ["page", None], path)
                targets = [self.resolve(path, a["href"])[0] for a in tabs]
                self.assertEqual(targets, [self.out / "work" / pid / "index.html",
                                           self.out / "work" / pid / "deep" / "index.html"], path)

    def test_each_page_has_its_own_title_description_and_canonical(self):
        seen = {"title": set(), "description": set(), "canonical": set()}
        for pid in CASES:
            for deep in (False, True):
                p = self.page(pid, deep)
                for key, value in (("title", p.title), ("description", p.meta.get("description", "")),
                                   ("canonical", p.meta.get("canonical", ""))):
                    self.assertTrue(value, f"{pid} {key}")
                    self.assertNotIn(value, seen[key], f"{pid} {'deep' if deep else 'brief'}: {key} {value!r} repeats")
                    seen[key].add(value)
                self.assertEqual(p.meta.get("og:title"), p.title)
                self.assertEqual(p.meta.get("og:url"), p.meta["canonical"])
            self.assertIn("Deep dive", self.page(pid, True).title)

    # ---------------------------------------------------------------- what the brief carries

    def test_brief_carries_the_gist(self):
        for pid in CASES:
            c = self.cases[pid]
            html = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            pg = coverage.Page()
            pg.feed(re.sub(r"<desc>.*?</desc>", "", html, flags=re.S))   # what is drawn or read, not a drawing's desc
            for k in ("result", "not_measured"):
                self.assertIn(coverage.plain(c["outcome"][k]), pg.of("outcome"), f"{pid} outcome.{k}")
            for k in ("evidence", "next"):   # row R7: the deep page's
                self.assertNotIn(coverage.plain(c["outcome"][k]), pg.all(), f"{pid}: outcome.{k} is the deep page's")
            self.assertEqual(html.count('<li><span class="value">'), 4, pid)   # the four stats
            for k, v in c["shows"].items():   # row R7: [shows] is the deep page's (the decisions are the evidence)
                self.assertNotIn(coverage.plain(v), pg.all(), f"{pid} shows.{k}")
            self.assertNotIn('id="what-this-shows"', html, pid)
            self.assertIn(coverage.plain(c["role"]["me"]), pg.of("who"), pid)
            for k in ("ai", "stack", "state"):   # row R7: the chain draws who did what; [role] heads Orchestration
                self.assertNotIn(coverage.plain(c["role"][k]), pg.all(), f"{pid} role.{k}")
            keys = [d for d in c["decisions"] if d.get("key")]
            for d in keys:
                for k in ("title", "what", "tradeoff"):
                    self.assertIn(coverage.plain(d[k]), pg.of("key-decisions"), f"{pid} {k}")
            for d in c["decisions"]:   # the list of every decision's title is the deep page's; the bar counts them
                if not d.get("key"):
                    self.assertNotIn(coverage.plain(d["title"]), pg.all(), pid)
            self.assertEqual(html.count('<span class="label">Call</span>'), len(keys), pid)
            self.assertEqual(html.count('<span class="label">Cost</span>'), len(keys), pid)
            self.assertNotIn("Trade-off", html, pid)
            # the evidence trail is the deep page's (row R4 fix: the brief's length); the brief links the deep page
            deep = coverage.Page()
            deep.feed((self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8"))
            for e in c["evidence"]:
                self.assertNotIn(e["url"], pg.hrefs, f"{pid}: the evidence trail is the deep page's")
                self.assertIn(e["url"], deep.hrefs, pid)
            self.assertNotIn('id="trail"', html, pid)
            self.assertIn('<a href="deep/">', html, pid)
            self.assertIn(c["links"]["live"], pg.hrefs, pid)
            self.assertNotIn('class="story', html, f"{pid}: the story is the deep page's")
            self.assertNotIn('class="terrain"', html, f"{pid}: the terrain is the deep page's")

    def test_brief_shows_the_first_three_shots(self):
        for pid in CASES:
            md = (ROOT / "content" / pid / "case.md").read_text(encoding="utf-8")
            first = re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)', md)[:3]
            srcs = self.page(pid).srcs
            self.assertEqual(sorted(srcs), sorted(first), pid)
            for s in srcs:
                self.assertTrue((self.out / "work" / pid / s).exists(), s)

    def test_brief_shows_the_product_before_the_mockups_and_marks_them(self):
        """The strip's order is data-driven and stable: the shots that are not mockups (shots/m-*), then the mockups,
        each kind in case.md's order. A mockup is figure.mock with the word Mockup before its label; every shot is
        labelled by its title's part before `|`, the story's numbering off."""
        for pid in CASES:
            md = (ROOT / "content" / pid / "case.md").read_text(encoding="utf-8")
            lines = re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)(?:\s+"((?:[^"\\]|\\.)*)")?', md)[:3]
            want = [l for l in lines if not build.is_mockup(l[0])] + [l for l in lines if build.is_mockup(l[0])]
            html = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            strip = html[html.index('class="strip"'):html.index('id="outcome"')]
            figs = re.findall(r'<figure( class="[^"]*")?><img src="([^"]+)"[^>]*>(?:<figcaption>(.*?)</figcaption>)?', strip)
            self.assertEqual([f[1] for f in figs], [w[0] for w in want], pid)
            for (cls, src, cap), (_, title) in zip(figs, want):
                mock = build.is_mockup(src)
                self.assertEqual("mock" in cls, mock, f"{pid} {src}")
                self.assertEqual(cap.startswith('<span class="mock-tag">Mockup</span>'), mock, f"{pid} {src}")
                label = re.sub(r"^\d+\.\s+", "", title.partition("|")[0].strip()) if "|" in title else ""
                if label:
                    self.assertIn(f'<span class="label">{build.inline(label)}</span>', cap, f"{pid} {src}")
            total = len(set(re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)', md)))
            self.assertIn(f'<span class="n">{len(figs)}</span> of <span class="n">{total}</span> shots', html, pid)
            self.assertIn('<span class="cue" aria-hidden="true">Scroll</span>', html, pid)

    def test_product_first_order_on_a_fixture(self):
        p = {"md": '![a](shots/m-one.jpg "1. First | x")\n![b](shots/m-two.jpg "2. Second | y")\n'
                   '![c](shots/built.png "3. Built | z")\n![d](shots/more.png "More | w")\n', "dir": ROOT}
        figs = build.brief_shots(p)
        self.assertEqual([re.search(r'src="([^"]+)"', f).group(1) for f, _ in figs],
                         ["shots/built.png", "shots/m-one.jpg", "shots/m-two.jpg"])
        self.assertEqual([m for _, m in figs], [False, True, True])
        self.assertIn('<span class="label">Built</span>', figs[0][0])
        self.assertIn('<span class="mock-tag">Mockup</span> <span class="label">First</span>', figs[1][0])

    def test_deep_shots_load_from_beside_the_brief(self):
        for pid in CASES:
            srcs = self.page(pid, True).srcs
            self.assertTrue(srcs, pid)
            for s in srcs:
                target, _ = self.resolve(f"work/{pid}/deep/", s)
                self.assertTrue(target.exists() if not s.endswith("/") else False, f"{pid}: {s}")

    def test_the_verdict_bar_in_place_of_the_list(self):
        """Row R7: every decision's verdict as one bar (build.verdict_bar, row R6), linked to Decisions in review on the
        deep page, its heading too; no list of verdicts or titles, no tally of words."""
        sys.path.insert(0, str(ROOT / "tools"))
        import viz
        for pid in CASES:
            html = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            cell = html[html.index('id="review"'):html.index('class="cell block deep-link"')]
            p = {"id": pid, "case": self.cases[pid]}
            bar = build.verdict_bar(p, viz)
            self.assertTrue(bar, pid)
            self.assertIn(f'<a class="bar-link" href="deep/#decisions-in-review" tabindex="-1">{bar}</a>', cell, pid)
            # the counts are in the accessibility tree: the link is out of the tab order (its heading goes to the same
            # place) but hidden from nothing; its name is the bar's role="img" aria-label, the two counts (R7 fix)
            self.assertNotIn("aria-hidden", cell[:cell.index("<svg")], pid)
            label = re.search(r'<svg class="viz viz-verdicts[^>]*role="img" aria-label="([^"]+)"', cell)
            self.assertTrue(label, pid)
            held = sum(d["verdict"] == "held" for d in self.cases[pid]["decisions"])
            work = len(self.cases[pid]["decisions"]) - held
            self.assertIn(f"{held} held", label.group(1), pid)
            self.assertIn(f"{work} need", label.group(1), pid)
            self.assertIn(label.group(1), accessible_text(cell), pid)
            self.assertIn('<a class="to" href="deep/#decisions-in-review">Decisions in review</a>', cell, pid)
            self.assertEqual(html.count('class="viz viz-verdicts'), 1, pid)
            self.assertNotIn('class="verdicts"', html, pid)
            self.assertNotIn('class="tally"', html, pid)

    # ---------------------------------------------------------------- the brief's one diagram (row R4)

    def test_brief_shows_one_process_diagram_after_the_shots(self):
        """Each brief draws one diagram, its project's `loop` (build.brief_diagram_name), in a cell of its own between
        the shots and the outcome, in its compact drawing (viz.render mode "brief": the step names and the arrows, no
        job, BRIEF_W units, so it fits the frame from 320 px), under FIG. 01 and the caption by build.brief_caption,
        nothing else from the page's own words. The deep page draws the full figure."""
        import json
        sys.path.insert(0, str(ROOT / "tools"))
        import viz
        for pid in CASES:
            html = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            deep = (self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")
            self.assertEqual(html.count('<figure class="diagram"'), 1, pid)
            m = re.search(r'<figure class="diagram" id="fig-([\w-]+)" data-kind="(\w+)">(.*?)</figure>', html, re.S)
            name, kind, inner = m.groups()
            self.assertEqual(name, "loop", pid)
            data = json.loads((ROOT / "content" / pid / "diagrams" / f"{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(kind, data["kind"])
            svg = re.search(r'<div class="frame"[^>]*>(.*)</div>$', inner, re.S).group(1)
            self.assertEqual(svg, viz.render(name, data, "brief"), pid)
            self.assertEqual(svg.count("<svg"), 1, pid)
            self.assertIn('class="viz viz-loop viz-brief viz-chain viz-1"', svg, pid)   # row R6: the chain
            self.assertLessEqual(float(re.search(r' height="([\d.]+)"', svg).group(1)), viz.CHAIN_MAX_H, pid)
            self.assertLessEqual(float(re.search(r' width="([\d.]+)"', svg).group(1)), viz.BRIEF_W, pid)
            self.assertLessEqual(viz.BRIEF_W, 292 - 4, "the brief's frame is 292 px at 320 px")
            drawn = " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", svg))
            for r in data["roles"]:
                self.assertIn(r["who"].split()[0], drawn, pid)
                self.assertNotIn(r["job"], svg, f"{pid}: a job is the deep page's full drawing")
            self.assertIn(viz.render(name, data), deep, f"{pid}: the deep page draws the full figure")
            cap = re.search(r"<figcaption>(.*?)</figcaption>", inner, re.S).group(1)
            self.assertEqual(cap, f'<a class="fig-n to" href="deep/#fig-{name}">FIG. 01</a> '
                                  f'{build.esc(build.brief_caption(data["caption"]))}')
            self.assertLess(inner.index("<figcaption>"), inner.index('<div class="frame"'), f"{pid}: the chain under its caption")
            self.assertTrue(data["caption"].startswith(build.brief_caption(data["caption"])), pid)
            # its place (row R7): in Who did what, under [role].me, after the shots and before the key decisions;
            # FIG. 01 links the whole figure on the deep page
            who = html[html.index('id="who"'):html.index('id="key-decisions"')]
            self.assertIn(f'id="fig-{name}"', who, pid)
            self.assertLess(who.index('class="me"'), who.index(f'id="fig-{name}"'), pid)
            self.assertLess(html.index('id="shots"'), html.index('id="who"'), pid)
            self.assertLess(html.index('id="key-decisions"'), html.index('id="outcome"'), pid)
            self.assertIn(f'<a class="fig-n to" href="deep/#fig-{name}">', html, pid)
            self.assertIn(f'id="fig-{name}"', deep, pid)

    def test_brief_diagram_rule_on_fixtures(self):
        """The rule, as data: the loop; without one (or with one too wide for a phone), the first diagram in case.md's
        order of the first kind in BRIEF_KINDS that has one; never a sitemap, compare or timeline; none when nothing
        qualifies (and then no cell)."""
        class V:
            NARROW = 328
        wide = '<svg class="viz viz-n" viewBox="0 0 400 10" width="400" height="10"></svg>'
        ok = '<svg class="viz viz-n" viewBox="0 0 328 10" width="328" height="10"></svg>'
        md = "```diagram\nia\n```\n```diagram\ngate\n```\n```diagram\nsteps\n```\n"
        d = {"ia": ({"kind": "sitemap"}, ok), "gate": ({"kind": "decision"}, ok), "steps": ({"kind": "flow"}, ok),
             "nums": ({"kind": "compare"}, ok)}
        self.assertEqual(build.brief_diagram_name({"md": md}, {**d, "loop": ({"kind": "loop"}, ok)}, V), "loop")
        self.assertEqual(build.brief_diagram_name({"md": md}, {**d, "loop": ({"kind": "loop"}, wide)}, V), "steps")
        self.assertEqual(build.brief_diagram_name({"md": md}, d, V), "steps")
        self.assertEqual(build.brief_diagram_name({"md": md}, {k: v for k, v in d.items() if k != "steps"}, V), "gate")
        self.assertIsNone(build.brief_diagram_name({"md": md}, {"ia": d["ia"], "nums": d["nums"]}, V))
        self.assertEqual(build.first_sentence("How one phase ran."), "How one phase ran.")
        self.assertEqual(build.first_sentence("How one v1 build chat ran. v2 ran as one session."), "How one v1 build chat ran.")
        self.assertEqual(build.first_sentence("No full stop"), "No full stop")

    def test_brief_caption_rule(self):
        """The brief's caption: up to BRIEF_CAPTION_SENTENCES (2) sentences and BRIEF_CAPTION_CHARS (120, row R7)
        characters, the first sentence always, never a cut sentence (rlx: its second sentence says v1 is retired)."""
        self.assertEqual((build.BRIEF_CAPTION_SENTENCES, build.BRIEF_CAPTION_CHARS), (2, 120))
        self.assertEqual(build.brief_caption("How one phase ran."), "How one phase ran.")
        self.assertEqual(build.brief_caption("How one v1 build chat ran. v2 ran as one session."),
                         "How one v1 build chat ran. v2 ran as one session.")
        self.assertEqual(build.brief_caption("One. Two. Three."), "One. Two.")
        self.assertEqual(build.brief_caption("No full stop"), "No full stop")
        long2 = "Short one. " + "y" * 115 + "."
        self.assertEqual(build.brief_caption(long2), "Short one.")
        self.assertEqual(build.brief_caption("x" * 130 + ". Two."), "x" * 130 + ".")
        exact = "A" * 50 + ". " + "B" * 67 + "."        # 120 characters with the space
        self.assertEqual(build.brief_caption(exact), exact)
        self.assertEqual(build.brief_caption(exact[:-1] + "B."), "A" * 50 + ".")
        # the five folders: rlx and academy keep their short second sentence, rstr and groovebox show their first
        import json
        want = {"rlx": 2, "academy": 2, "rstr": 1, "groovebox": 1, "wado-ryu": 1}
        for pid, n in want.items():
            cap = json.loads((ROOT / "content" / pid / "diagrams" / "loop.json").read_text(encoding="utf-8"))["caption"]
            self.assertEqual(len(build.sentences(build.brief_caption(cap))), n, pid)

    def test_every_deep_anchor_the_brief_links_exists(self):
        for pid in CASES:
            deep_ids = self.page(pid, True).ids
            links = [a["href"] for a in self.page(pid).a if a["href"].startswith("deep/")]
            anchors = [h.partition("#")[2] for h in links if "#" in h and not h.partition("#")[2].startswith("fig-")]
            keys = [build.decision_id(self.cases[pid]["decisions"], n) for n, d in enumerate(self.cases[pid]["decisions"])
                    if d.get("key")]
            # each cell its part (row R7); Decisions in review twice, by its heading and by the bar
            self.assertEqual(sorted(anchors), sorted(keys + ["s-product", "outcome", "decisions-in-review",
                                                             "decisions-in-review"]), pid)
            for h in links:
                if "#fig-" in h:
                    self.assertIn(h.partition("#")[2], deep_ids, f"{pid}: {h}")
            self.assertEqual(len(set(keys)), len(keys), f"{pid}: two key decisions share an anchor")
            for a in anchors:
                self.assertIn(a, deep_ids, f"{pid}: deep/#{a}")
            self.assertIn("deep/", links, f"{pid}: the way into the deep dive")

    def test_deep_contents_list_its_parts(self):
        for pid in CASES:
            p = self.page(pid, True)
            parts = [a["href"][1:] for a in p.a if a["href"].startswith("#")]
            self.assertGreaterEqual(len(parts), 9, pid)
            for anchor in parts:
                self.assertIn(anchor, p.ids, f"{pid}: #{anchor}")
            self.assertEqual(parts[-3:], ["decisions-in-review", "outcome", "what-this-shows"])

    # ---------------------------------------------------------------- every way in lands on the brief

    def test_home_peaks_previous_next_and_method_point_to_the_brief(self):
        briefs = {self.out / "work" / pid / "index.html" for pid in CASES}
        home = parse(self.out / "index.html")
        to_work = [a["href"] for a in home.a if "work/" in a["href"]]
        self.assertTrue(to_work)
        for h in to_work:
            target, frag = self.resolve("", h)
            self.assertIn(target, briefs, h)
        svg = (self.out / "index.html").read_text(encoding="utf-8")
        for pid in CASES:     # the terrain's peaks (SVG links, not parsed as <a> above in every engine)
            self.assertIn(f'href="work/{pid}/"', svg)
        for pid in CASES:
            for deep, path in ((False, f"work/{pid}/"), (True, f"work/{pid}/deep/")):
                pager = [a for a in self.page(pid, deep).a if a["class"] in ("prev", "next")]
                self.assertTrue(pager, path)
                for a in pager:
                    self.assertIn(self.resolve(path, a["href"])[0], briefs, f"{path}: {a['href']}")
        # the method page points to the brief, unless a link targets a part of the deep page (PLAN §7): its "N decisions
        # need work" lands on the deep page's list of them (R7 fix; the brief no longer has the list)
        deeps = {self.out / "work" / pid / "deep" / "index.html" for pid in CASES}
        method = parse(self.out / "method" / "index.html")
        for a in method.a:
            if "work/" in a["href"]:
                target, frag = self.resolve("method/", a["href"])
                self.assertIn(target, briefs | (deeps if frag else set()), a["href"])
                if frag:
                    self.assertIn(frag, parse(target).ids, a["href"])

    # ---------------------------------------------------------------- the brief reads alone

    def test_the_brief_says_nothing_of_its_own_that_needs_the_deep_page(self):
        """The brief's own words (build.UI, templates/case.html) send the reader nowhere ("see below"), and every
        pointer or code on the brief comes from a data field, where coverage.brief_reading lists it."""
        for word in build.UI:
            self.assertIsNone(coverage.POINTERS.search(word), word)
            self.assertIsNone(coverage.CODES.search(word), word)
        listed = {(pid, words) for pid, _, _, words in coverage.brief_reading(ROOT)}
        for pid in CASES:
            text = re.sub(r"<script.*?</script>", " ", (self.out / "work" / pid / "index.html").read_text(encoding="utf-8"),
                          flags=re.S)
            text = __import__("html").unescape(re.sub(r"<[^>]+>", " ", text))   # &#x27; is a quote, not a code
            for m in list(coverage.POINTERS.finditer(text)) + list(coverage.CODES.finditer(text)):
                if coverage.plain_term(m.group(0)):
                    continue
                self.assertIn((pid, m.group(0)), listed, f"{pid}: {m.group(0)!r} on the brief is from no listed field")

    def test_brief_reading_catches_pointers_and_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "content" / "x"
            d.mkdir(parents=True)
            (d / "case.toml").write_text('summary = "Done in session 4, see below."\n[outcome]\nresult = "R12 and H4 closed, A3 export."\n'
                                         'evidence = "G0 closed."\n'   # row R7: the evidence is the deep page's
                                         '[[decisions]]\ntitle = "PF1 held"\nkey = true\n'
                                         '[[decisions]]\ntitle = "PF2 not key"\n', encoding="utf-8")
            hits = {(f, w) for _, f, _, w in coverage.brief_reading(pathlib.Path(tmp))}
            self.assertEqual(hits, {("summary", "session 4"), ("summary", "see below"), ("outcome.result", "R12"),
                                    ("outcome.result", "H4"), ("decisions[0].title", "PF1")})

    def test_brief_report_lists_the_known_offenders_with_file_line_and_place(self):
        """The report ignores case, knows the house words, file names, row ids and hashes, names the file and line of
        each, and says whether the built brief shows it. Plain words (A3, MP3, a version v2, Tone.js) pass."""
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "content" / "x"
            d.mkdir(parents=True)
            (d / "case.toml").write_text(
                'kind = "App"\n'                                                                  # 1
                'summary = "Rows closed in Phase 2, see docs/BACKLOG.md."\n'                     # 2
                '[role]\n'                                                                       # 3
                'me = "Fable for the spec; a bundle per chat; Tone.js in v2."\n'                 # 4
                '[outcome]\n'                                                                    # 5
                'result = "A Done-when line per row, a smoke test, session 3, head 3f9a2c1."\n'  # 6
                'not_measured = "G0 and PF1 closed; state in case.toml; A3 and MP3 export."\n'   # 7
                '[[decisions]]\ntitle = "Bundled by build.py"\nkey = true\n',                 # 8, 9, 10
                encoding="utf-8")
            (d / "case.md").write_text('![a](shots/a.png "R2 hub | caption")\n', encoding="utf-8")
            site = pathlib.Path(tmp) / "site" / "work" / "x"
            site.mkdir(parents=True)
            (site / "index.html").write_text('<div id="brief"><p>Rows closed in Phase 2</p></div>', encoding="utf-8")
            report = coverage.brief_report(pathlib.Path(tmp), pathlib.Path(tmp) / "site")
            got = {(r["file"].rpartition("/")[2], r["line"], r["kind"], r["words"], r["on_brief"]) for r in report}
            want = {
                ("case.toml", 2, "backlog word", "Rows", True), ("case.toml", 2, "backlog word", "Phase 2", True),
                ("case.toml", 2, "file name", "docs/BACKLOG.md", False),
                ("case.toml", 4, "backlog word", "Fable", False), ("case.toml", 4, "backlog word", "bundle", False),
                ("case.toml", 6, "backlog word", "Done-when", False), ("case.toml", 6, "backlog word", "row", False),
                ("case.toml", 6, "backlog word", "smoke test", False), ("case.toml", 6, "code", "session 3", False),
                ("case.toml", 6, "hash", "3f9a2c1", False),
                ("case.toml", 7, "code", "G0", False), ("case.toml", 7, "code", "PF1", False),
                ("case.toml", 7, "file name", "case.toml", False),
                ("case.toml", 9, "backlog word", "Bundled", False), ("case.toml", 9, "file name", "build.py", False),
                ("case.md", 1, "code", "R2", False),
            }
            self.assertEqual(got, want)
            self.assertEqual({r["field"] for r in report if r["file"].endswith("case.md")}, {"shot 1 label"})
            self.assertTrue(all(r["on_brief"] is None for r in coverage.brief_report(pathlib.Path(tmp))))

    def test_report_knows_the_review_words(self):
        """Row R4 fix: the words the fresh review found on the briefs (a backlog, packets, the vault, a branch, a pull
        request, a Notes line, a should-fix grade, a docs/*.md path) are each reported; docs/BACKLOG.md is one file
        name, not the word backlog inside it."""
        text = ("Reads the backlog, stages packets, files the vault, works on a branch, merges a pull request, "
                "writes a Notes line, grades should-fix, see docs/BACKLOG.md and docs/CHANGELOG.md.")
        got = [(k, w) for k, w, _ in coverage.hits(text)]
        self.assertEqual(got, [("backlog word", "backlog"), ("backlog word", "packets"), ("backlog word", "vault"),
                               ("backlog word", "branch"), ("backlog word", "pull request"),
                               ("backlog word", "Notes line"), ("backlog word", "should-fix"),
                               ("file name", "docs/BACKLOG.md"), ("file name", "docs/CHANGELOG.md")])

    def test_report_covers_every_label_of_the_brief_diagram(self):
        """The brief's diagram: its caption as the brief shows it and every label of its data, each with its file and
        line; on_brief says whether the compact drawing shows it (a job is the deep page's)."""
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "content" / "x"
            (d / "diagrams").mkdir(parents=True)
            (d / "case.toml").write_text('kind = "App"\n', encoding="utf-8")
            (d / "diagrams" / "loop.json").write_text(
                '{"kind": "loop", "caption": "How it runs. Rows close in a bundle.", "source": "s",\n'   # 1
                ' "roles": [{"who": "Me", "job": "Reads the backlog"},\n'                                  # 2
                '           {"who": "Pull request", "job": "Merges the branch"}]}\n', encoding="utf-8")   # 3
            site = pathlib.Path(tmp) / "site" / "work" / "x"
            site.mkdir(parents=True)
            (site / "index.html").write_text('<div id="brief"><p>How it runs. Rows close in a bundle. Me. Pull request</p>'
                                             '</div>', encoding="utf-8")
            report = coverage.brief_report(pathlib.Path(tmp), pathlib.Path(tmp) / "site")
            got = {(r["line"], r["field"], r["words"], r["on_brief"]) for r in report}
            self.assertEqual(got, {(1, "diagram loop: caption", "Rows", True),
                                   (1, "diagram loop: caption", "bundle", True),
                                   (2, "diagram loop: roles[0].job", "backlog", False),
                                   (3, "diagram loop: roles[1].who", "Pull request", True),
                                   (3, "diagram loop: roles[1].job", "branch", False)})

    def test_the_report_fails_nothing(self):
        """coverage.py exits 0 with offenders listed, and check.py --site does not read them."""
        import check
        with tempfile.TemporaryDirectory() as tmp:
            site = pathlib.Path(tmp) / "site"
            (site / "work" / "x").mkdir(parents=True)
            (site / "work" / "x" / "index.html").write_text("<p>Rows bundled in session 4, docs/BACKLOG.md, R3.</p>",
                                                           encoding="utf-8")
            deny = pathlib.Path(tmp) / "denylist.txt"
            deny.write_text("", encoding="utf-8")
            with __import__("contextlib").redirect_stdout(__import__("io").StringIO()):
                code = check.main(["--site", str(site), "--denylist", str(deny)])
            self.assertEqual(code, 0)
            self.assertTrue(coverage.brief_reading(ROOT) is not None)   # the scanner runs on the real folders


if __name__ == "__main__":
    unittest.main()
