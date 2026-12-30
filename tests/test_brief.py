"""Row R3: two pages per case, the brief (/work/<id>/) and the deep dive (/work/<id>/deep/). The tab bar on both,
each page's own title, description and canonical, what the brief carries, every link into the deep page landing on
an anchor that exists, the home, previous and next, the terrain and the method page pointing to the brief, and the
brief reading alone. The page lengths are measured in Chrome in test_coverage.Browser.

Standard library only: python3 -m unittest discover -s tests
"""
import pathlib
import re
import shutil
import sys
import tempfile
import tomllib
import unittest
import urllib.parse
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import coverage  # noqa: E402
from test_coverage import SHOT_CASES, STAT_CASES, build_pilot, pilot_root  # noqa: E402
from test_theme import lead_home  # noqa: E402

# the case of site.toml [method] has no brief and no deep page: its texts are /method/ (row 113, tests/test_pages.py)
CASES = sorted(d.name for d in (ROOT / "content").iterdir()
               if (d / "case.toml").exists() and d.name != build.method_id(tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))))
SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))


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
                # row R8: the deep page repeats the tab bar at its foot, above the pager
                times = 2 if deep else 1
                tabs = [a for a in self.page(pid, deep).a if a["class"] == "tab"]
                self.assertEqual([a["text"] for a in tabs], ["Brief", "Deep dive"] * times, path)
                self.assertEqual([a["current"] for a in tabs], ([None, "page"] if deep else ["page", None]) * times, path)
                targets = [self.resolve(path, a["href"])[0] for a in tabs]
                self.assertEqual(targets, [self.out / "work" / pid / "index.html",
                                           self.out / "work" / pid / "deep" / "index.html"] * times, path)
                if deep:
                    text = (self.out / path / "index.html").read_text(encoding="utf-8")
                    foot = text[text.rindex('<nav class="band tabs"'):]
                    self.assertRegex(foot, r'^<nav class="band tabs".*?</nav>\s*<nav class="band pager">', path)

    def test_no_two_landmarks_share_a_name(self):
        # R8 review: the deep page's two tab bars were both nav "Case"; the foot one is "Case (end)"
        landmark = re.compile(r'<(nav|aside|section|header|footer|main|form)\b[^>]*\baria-label="([^"]*)"')
        for pid in CASES:
            for deep, path in ((False, f"work/{pid}/"), (True, f"work/{pid}/deep/")):
                text = (self.out / path / "index.html").read_text(encoding="utf-8")
                names = [(m.group(1), m.group(2)) for m in landmark.finditer(text)]
                self.assertEqual(len(names), len(set(names)), f"{path}: {names}")
                if deep:
                    self.assertEqual([n for t, n in names if n.startswith("Case")], ["Case", "Case (end)"], path)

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
        """Row T2b: why and the result, the four stats, the shots, the three key calls (title and text), What I took from
        it; one drawing, the lead figure, only where a case names one (row P3). No verdict, no cost, no "Not measured", no
        Who did what, no evidence trail, no [shows]."""
        for pid in CASES:
            c = self.cases[pid]
            html = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            pg = coverage.Page()
            pg.feed(re.sub(r"<desc>.*?</desc>", "", html, flags=re.S))   # what is drawn or read, not a drawing's desc
            self.assertIn(coverage.plain(c["outcome"]["result"]), pg.of("brief"), pid)
            if "learned" in c["outcome"]:   # row PF-WORK: a case may have none, and then no heading for it
                self.assertIn(coverage.plain(c["outcome"]["learned"]), pg.of("learned"), pid)
            else:
                self.assertNotIn("What I took from it", html, pid)
            for k in ("evidence", "next", "not_measured"):   # rows R7, T2b: never on the brief
                if c["outcome"].get(k):
                    self.assertNotIn(coverage.plain(c["outcome"][k]), pg.all(), f"{pid}: outcome.{k}")
            self.assertEqual(html.count('<li><span class="value">'), 4 if pid in STAT_CASES else 0, pid)   # the four stats
            for t in c.get("notes", []):   # row PF9: or four texts
                self.assertIn(coverage.plain(t), pg.of("notes"), pid)
            for k, v in c.get("shows", {}).items():
                self.assertNotIn(coverage.plain(v), pg.all(), f"{pid} shows.{k}")
            self.assertNotIn(coverage.plain(c["role"]["me"]), pg.all(), pid)
            for d in c["decisions"]:
                for k in ("title", "text"):
                    if d.get("key") and (k == "title" or pid in STAT_CASES):   # row PF9: with four texts, the titles alone
                        self.assertIn(coverage.plain(d[k]), pg.of("key-decisions"), f"{pid} {k}")
                    else:
                        self.assertNotIn(coverage.plain(d[k]), pg.all(), f"{pid} {k}")
            lead = build.lead_figure({"case": c, "dir": ROOT / "content" / pid})
            self.assertEqual(html.count('<figure class="diagram"'), 1 if lead else 0, pid)
            for gone in ("Call", "Cost", "Trade-off", "Not measured", "Decisions in review", "Who did what"):
                self.assertNotIn(f">{gone}<", html, pid)
            deep = coverage.Page()
            deep.feed((self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8"))
            for e in c.get("evidence", []):   # row T2b: no evidence trail on either page
                self.assertNotIn(e["url"], pg.hrefs, pid)
                self.assertNotIn(e["url"], deep.hrefs, pid)
            self.assertIn('<a href="deep/">', html, pid)
            for url in c["links"].values():
                self.assertIn(url, pg.hrefs, pid)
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
        for pid in SHOT_CASES:
            md = (ROOT / "content" / pid / "case.md").read_text(encoding="utf-8")
            lines = re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)(?:\s+"((?:[^"\\]|\\.)*)")?', md)[:3]
            want = [l for l in lines if not build.is_mockup(l[0])] + [l for l in lines if build.is_mockup(l[0])]
            html = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            strip = html[html.index('class="strip'):html.index('id="key-decisions"')]
            figs = re.findall(r'<figure( class="[^"]*")?><a href="[^"]+"><img src="([^"]+)"[^>]*></a>(?:<figcaption>(.*?)</figcaption>)?', strip)
            self.assertEqual([f[1] for f in figs], [w[0] for w in want], pid)
            for (cls, src, cap), (_, title) in zip(figs, want):
                mock = build.is_mockup(src)
                self.assertEqual("mock" in cls, mock, f"{pid} {src}")
                self.assertEqual(cap.startswith('<span class="mock-tag">Mockup</span>'), mock, f"{pid} {src}")
                label = re.sub(r"^\d+\.\s+", "", title.partition("|")[0].strip()) if "|" in title else ""
                if label:
                    self.assertIn(build.as_written(f'<span class="label">{build.inline(label)}</span>'), cap, f"{pid} {src}")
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
        for pid in SHOT_CASES:
            srcs = self.page(pid, True).srcs
            self.assertTrue(srcs, pid)
            for s in srcs:
                target, _ = self.resolve(f"work/{pid}/deep/", s)
                self.assertTrue(target.exists() if not s.endswith("/") else False, f"{pid}: {s}")

    def test_no_verdict_bar(self):
        """Row T2b: the brief draws no verdict bar and shows no verdict tag, tally or list of verdicts."""
        for pid in CASES:
            html = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            for gone in ("viz-verdicts", 'class="verdict', 'id="review"', "bar-link", 'class="tally"'):
                self.assertNotIn(gone, html, pid)

    def test_every_deep_anchor_the_brief_links_exists(self):
        for pid in CASES:
            deep_ids = self.page(pid, True).ids
            links = [a["href"] for a in self.page(pid).a if a["href"].startswith("deep/")]
            anchors = [h.partition("#")[2] for h in links if "#" in h and not h.partition("#")[2].startswith("fig-")]
            keys = [build.decision_id(self.cases[pid]["decisions"], n) for n, d in enumerate(self.cases[pid]["decisions"])
                    if d.get("key")]
            # each cell its part (rows R7, T2b): the shots' count What I got, the calls' heading the calls, What I took
            # from it its part; a lead figure's cell How it was built (row P3)
            lead = build.lead_figure({"case": self.cases[pid], "dir": ROOT / "content" / pid})
            self.assertEqual(sorted(anchors), sorted(keys + ["calls"] + (["what-i-took"] if "learned" in self.cases[pid]["outcome"] else []) + (["what-i-got"] if pid in SHOT_CASES else [])
                                                     + (["early"] if self.cases[pid].get("early") else [])
                                                     + (["how-it-was-built"] if lead else [])), pid)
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
            text = (self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")
            contents = re.search(r'<nav class="band contents".*?</nav>', text, re.S).group(0)
            parts = re.findall(r'href="#([^"]+)"', contents)
            # row R8: the contents list still names every part, in order
            self.assertEqual(parts, [a for a, _ in build.deep_parts({"case": self.cases[pid]})], pid)
            # row T2b: the five parts, in order (a part the case has nothing for is left out)
            self.assertEqual([a for a in parts], [a for a, _ in build.PARTS if a in parts], pid)
            self.assertEqual(parts[:3], ["what-i-got", "calls", "how-it-was-built"], pid)
            for anchor in parts:
                self.assertIn(anchor, p.ids, f"{pid}: #{anchor}")

    # ---------------------------------------------------------------- every way in lands on the brief

    def test_home_peaks_previous_next_and_method_point_to_the_brief(self):
        briefs = {self.out / "work" / pid / "index.html" for pid in CASES}
        home = parse(self.out / "index.html")
        board = parse(self.out / "work" / "index.html")   # row HOME-HUB: the list is on /work/
        for path, page in (("", home), ("work/", board)):
            to_work = [a["href"] for a in page.a if re.search(r"work/\w|^\.\./work/", a["href"])]
            self.assertTrue(to_work)
            for h in to_work:
                target, frag = self.resolve(path, h)
                self.assertIn(target, briefs | {self.out / "work" / "index.html"}, h)
        svg = lead_home()   # row PF-36: the terrain of all projects is on the home of layout "lead"
        for pid in CASES:     # the terrain's peaks (SVG links, not parsed as <a> above in every engine)
            self.assertEqual(f'<a class="pk" href="work/{pid}/"' in svg, pid != "rcl", pid)   # no commit count, no peak (row PF-WORK)
        for pid in CASES:
            for deep, path in ((False, f"work/{pid}/"), (True, f"work/{pid}/deep/")):
                pager = [a for a in self.page(pid, deep).a if a["class"] in ("prev", "next")]
                self.assertTrue(pager, path)
                for a in pager:   # row 113: the neighbour of the method case links /method/
                    self.assertIn(self.resolve(path, a["href"])[0], briefs | {self.out / "method" / "index.html"}, f"{path}: {a['href']}")
        # the method page points to the brief, unless a link targets a part of the deep page (PLAN §7)
        deeps = {self.out / "work" / pid / "deep" / "index.html" for pid in CASES}
        method = parse(self.out / "method" / "index.html")
        for a in method.a:
            if "work/" in a["href"]:
                target, frag = self.resolve("method/", a["href"])
                self.assertIn(target, briefs | {self.out / "work" / "index.html"} | (deeps if frag else set()), a["href"])   # the bar links /work/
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
            (d / "case.toml").write_text('why = "Done in session 4, see below."\n[outcome]\nresult = "R12 and H4 closed, A3 export."\n'
                                         'evidence = "G0 closed."\n'   # row R7: the evidence is the deep page's
                                         '[[decisions]]\ntitle = "PF1 held"\nkey = true\n'
                                         '[[decisions]]\ntitle = "PF2 not key"\n', encoding="utf-8")
            hits = {(f, w) for _, f, _, w in coverage.brief_reading(pathlib.Path(tmp))}
            self.assertEqual(hits, {("why", "session 4"), ("why", "see below"), ("outcome.result", "R12"),
                                    ("outcome.result", "H4"), ("decisions[0].title", "PF1")})

    def test_brief_report_lists_the_known_offenders_with_file_line_and_place(self):
        """The report ignores case, knows the house words, file names, row ids and hashes, names the file and line of
        each, and says whether the built brief shows it. Plain words (A3, MP3, a version v2, Tone.js) pass."""
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "content" / "x"
            d.mkdir(parents=True)
            (d / "case.toml").write_text(
                'kind = "App"\n'                                                                  # 1
                'why = "Rows closed in Phase 2, see docs/BACKLOG.md."\n'                         # 2
                '[outcome]\n'                                                                    # 3
                'learned = "Fable for the spec; a bundle per chat; Tone.js in v2."\n'            # 4
                '\n'                                                                             # 5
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
                # line 7, not_measured: row T2b shows it on no page, so the report does not read it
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

    def test_report_covers_every_label_of_the_lead_figure(self):
        """The brief's lead figure (row P3): its caption and every label of its data, each with its file and line;
        on_brief says whether the brief shows it. A folder that names none has no diagram on its brief to report."""
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "content" / "x"
            (d / "diagrams").mkdir(parents=True)
            (d / "case.toml").write_text('kind = "App"\nlead_figure = "team"\n', encoding="utf-8")
            (d / "diagrams" / "team.json").write_text(
                '{"kind": "loop", "caption": "How it runs. Rows close in a bundle.", "source": "s",\n'   # 1
                ' "roles": [{"who": "Me", "job": "Reads the backlog"},\n'                                  # 2
                '           {"who": "Pull request", "job": "Merges the branch"}]}\n', encoding="utf-8")   # 3
            site = pathlib.Path(tmp) / "site" / "work" / "x"
            site.mkdir(parents=True)
            (site / "index.html").write_text('<div id="brief"><p>How it runs. Rows close in a bundle. Me. Pull request</p>'
                                             '</div>', encoding="utf-8")
            report = coverage.brief_report(pathlib.Path(tmp), pathlib.Path(tmp) / "site")
            got = {(r["line"], r["field"], r["words"], r["on_brief"]) for r in report}
            self.assertEqual(got, {(1, "diagram team: caption", "Rows", True),
                                   (1, "diagram team: caption", "bundle", True),
                                   (2, "diagram team: roles[0].job", "backlog", False),
                                   (3, "diagram team: roles[1].who", "Pull request", True),
                                   (3, "diagram team: roles[1].job", "branch", False)})
            (d / "case.toml").write_text('kind = "App"\n', encoding="utf-8")
            self.assertEqual(coverage.brief_report(pathlib.Path(tmp)), [])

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


class R8(unittest.TestCase):
    """Row R8: the deep dive holds everything. A head that stands alone, one figure open in How it was built and the
    others folded, the tab bar at the foot, and the brief's word count of the deep page with each figure counted once.
    On every case of content/, the groovebox pilot in groovebox's place with two more diagrams named in its case.md."""
    FOLDED = ["flow", "gate"]

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pilot_root(cls.tmp.name)
        pilot = cls.root / "content" / "groovebox"
        for name in cls.FOLDED:
            shutil.copyfile(ROOT / "tests" / "fixtures" / "check" / "good" / "diagrams" / f"{name}.json",
                            pilot / "diagrams" / f"{name}.json")
        with (pilot / "case.md").open("a", encoding="utf-8") as fh:
            fh.write("\n```diagram\nflow\n```\n\nA line between them.\n\n```diagram\ngate\n```\n")
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build_pilot(cls.root, cls.out)
        cls.ids = sorted(d.name for d in (cls.root / "content").iterdir() if (d / "case.toml").exists())
        cls.cases = {pid: tomllib.loads((cls.root / "content" / pid / "case.toml").read_text(encoding="utf-8")) for pid in cls.ids}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def deep(self, pid):
        return (self.out / "work" / pid / "deep" / "index.html").read_text(encoding="utf-8")

    def test_one_figure_open_the_rest_folded(self):
        """How it was built shows the lead figure open, else the loop; a loop that does not lead, then every other diagram
        case.md names, fold after it in order, each summary its number and its caption's first sentence."""
        seen = set()
        for pid in self.ids:
            text, folder = self.deep(pid), self.root / "content" / pid
            sec = re.search(r'<section class="band story" id="how-it-was-built">.*?</section>', text, re.S).group(0)
            lead = build.lead_figure({"case": self.cases[pid], "dir": folder})
            named = self.FOLDED if pid == "groovebox" else []
            self.assertEqual(re.findall(r'<figure class="diagram" id="fig-([\w-]+)"', sec), [lead or "loop"], pid)
            early = [r["figure"] for _, r in build.early_results(self.cases[pid]) if r.get("figure")]   # row PF9
            self.assertEqual(re.findall(r'<figure class="diagram" id="fig-([\w-]+)"', text), [lead or "loop"] + early, pid)
            fold = re.findall(r'<details class="fold" id="fig-([\w-]+)"[^>]*><summary><span class="fig-n">FIG\. '
                              r'(\d\d)</span> <span class="cap">([^<]*)</span></summary>', sec)
            self.assertEqual([n for n, _, _ in fold], (["loop"] if lead else []) + named, pid)
            seen |= {n for n, _, _ in fold}
            for name, _, cap in fold:   # the summary is its caption's first sentence
                data = __import__("json").loads((folder / "diagrams" / f"{name}.json").read_text(encoding="utf-8"))
                self.assertEqual(__import__("html").unescape(cap), build.sentences(data["caption"])[0], name)
                self.assertLess(sec.index(f'id="fig-{lead or "loop"}"'), sec.index(f'id="fig-{name}"'), pid)
            nums = [int(n) for n in re.findall(r'class="fig-n">FIG\. (\d\d)<', text)]
            self.assertEqual(nums, list(range(1, len(nums) + 1)), pid)
            self.assertNotIn("<details open", text)
        self.assertTrue(set(self.FOLDED) <= seen)

    def test_head_stands_without_the_brief(self):
        for pid in self.ids:
            text = self.deep(pid)
            head = re.search(r'<section class="band deep-head" id="top">.*?</section>', text, re.S).group(0)
            values = re.findall(r'<span class="value">', head)
            self.assertEqual(len(values), 4 if pid in STAT_CASES else 0, pid)
            for url in self.cases[pid].get("links", {}).values():
                self.assertIn(f'href="{url}"', head, pid)

    def test_the_calls(self):
        """Row T2a/T2b: The calls that shaped it shows at most four calls, the three key ones and the first other one,
        in the folder's order, each an article with its id, its title and its one text; no verdict, no trade-off,
        no evidence, no insight, no ledger."""
        for pid in self.ids:
            text = self.deep(pid)
            band = re.search(r'<section class="band story" id="calls">.*?</section>', text, re.S).group(0)
            decisions = self.cases[pid]["decisions"]
            arts = re.findall(r'<article class="decision call" id="([^"]+)"><h3>(.*?)</h3><p>(.*?)</p></article>',
                              band, re.S)
            shown = build.calls(self.cases[pid])
            self.assertEqual(len(arts), min(len(decisions), build.MAX_CALLS), pid)
            self.assertEqual([a[0] for a in arts], [build.decision_id(decisions, n) for n, _ in shown], pid)
            self.assertEqual(sum(1 for _, d in shown if d.get("key")), 3, pid)
            for (did, head, body), (n, d) in zip(arts, shown):
                self.assertIn(build.inline(d["title"]), head)
                self.assertEqual(body, build.inline(d["text"]), did)
            for d in decisions:
                for k in ("tradeoff", "evidence", "insight"):
                    if d.get(k) and len(d[k]) > 30:
                        self.assertFalse(build.inline(d[k]) in text, f"{pid}: {k}")
            for gone in ('<details class="decision"', 'class="verdict', 'aside class="insight"', "decisions-in-review"):
                self.assertFalse(gone in text, f"{pid}: {gone}")

    def test_calls_on_a_fixture(self):
        """The choice of calls: the key ones and the first others, in the folder's order, at most four."""
        ds = [{"title": "a"}, {"title": "b", "key": True}, {"title": "c"}, {"title": "d", "key": True},
              {"title": "e"}, {"title": "f", "key": True}]
        self.assertEqual([d["title"] for _, d in build.calls({"decisions": ds})], ["a", "b", "d", "f"])

    def test_the_brief_lands_on_an_entry_or_an_open_figure(self):
        """A key decision's link lands on its <details> (its summary shows, closed); FIG. 01 on an open figure."""
        for pid in self.ids:
            brief = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            text = self.deep(pid)
            for frag in re.findall(r'href="deep/#([^"]+)"', brief):
                tag = re.search(rf'<(\w+)[^>]*\bid="{re.escape(frag)}"', text)
                self.assertIsNotNone(tag, frag)
                if frag.startswith("d-"):   # row T2b: a call is an article on the deep page
                    self.assertEqual(tag.group(1), "article", frag)
                if frag.startswith("fig-"):
                    self.assertEqual(tag.group(1), "figure", frag)

    def test_none_of_the_removed_labels(self):
        """Row T2b: none of the removed labels on either page: no verdict tag or bar, no Held and Needs work ledger, no
        "Not measured", no "Where it went wrong" heading, no evidence trail, no timeline."""
        for pid in self.ids:
            for rel in ("index.html", "deep/index.html"):
                page = (self.out / "work" / pid / rel).read_text(encoding="utf-8")
                labels = re.findall(r'<(h\d|dt|span class="label")[^>]*>(.*?)</(?:h\d|dt|span)>', page, re.S)
                said = {re.sub(r"<[^>]+>", "", t).strip().casefold() for _, t in labels}
                for gone in ("held", "needs work", "not measured", "where it went wrong", "evidence trail",
                             "decisions in review", "trade-off", "insight", "cost", "timeline",
                             "what this shows", "outcome"):
                    self.assertNotIn(gone, said, f"{pid} {rel}")
                for cls in ("viz-verdicts", "viz-timeline", 'class="verdict', 'class="ledger', 'class="evidence"'):
                    self.assertFalse(cls in page, f"{pid} {rel}: {cls}")

    def test_the_word_count_counts_each_figure_once(self):
        """rstr showed 6,144 words, 2,184 of them in drawings drawn twice (phone and wide) with their title and desc;
        the count now takes the phone drawing's labels alone."""
        page = ('<nav class="band tabs"><a>Brief</a></nav><p>one two</p>'
                '<svg class="viz viz-x viz-n"><title>t t</title><desc>d d d</desc><text>alpha beta</text></svg>'
                '<svg class="viz viz-x viz-w"><title>t t</title><desc>d d d</desc><text>alpha beta</text></svg>'
                '<svg class="viz viz-y viz-1"><text>gamma</text></svg>')
        self.assertEqual(build.reader_words(page), 5)
        for pid in self.ids:
            brief = (self.out / "work" / pid / "index.html").read_text(encoding="utf-8")
            shown = int(re.search(r'<span class="n">([\d,]+)</span> words', brief).group(1).replace(",", ""))
            text = self.deep(pid)
            body = text[text.index("<main>"):text.index("</main>")]
            self.assertEqual(shown, build.reader_words(body), pid)
            twice = build.words_in(build.TAB_BAR.sub(" ", body))
            self.assertLess(shown, twice, pid)

    def test_the_site_check_passes_the_folds(self):
        import check
        rep = check.Report()
        check.check_folds(self.out, rep)
        self.assertEqual([check.fmt(i) for i in rep.errors()], [])


# ---------------------------------------------------------------- R8 review: links land below the sticky bar

from _browser import CHROME, WIDTHS  # noqa: E402
try:
    from playwright.sync_api import sync_playwright
except ImportError:   # pragma: no cover
    sync_playwright = None

# Every in-site #fragment link of a case's two pages, followed: the target's top is at least the sticky bar's bottom
# and inside the screen. The page loads with fonts and every shot decoded (as a reader who has scrolled has them); the
# fragment is then set as a click on the link sets it, and the browser scrolls as it would.
LAND = """async ({pages, strip}) => {
  await document.fonts.ready;
  for (const i of document.images) i.loading = 'eager';
  await Promise.all([...document.images].map(i => i.decode().catch(() => null)));
  if (strip) { const s = document.createElement('style'); s.textContent = 'html { scroll-padding-top: 0 !important; }';
               document.head.append(s); }
  const frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const out = [];
  for (const frag of pages) {
    location.hash = '';
    window.scrollTo(0, 0);
    await frame();
    location.hash = frag;
    await frame();
    const t = document.getElementById(decodeURIComponent(frag));
    const bar = document.querySelector('.bar').getBoundingClientRect();
    if (!t) { out.push({frag, missing: true}); continue; }
    const r = t.getBoundingClientRect();
    out.push({frag, top: r.top, bar: bar.bottom, vh: innerHeight, y: scrollY,
              maxy: document.documentElement.scrollHeight - innerHeight});
  }
  return out;
}"""


# Row PF-13: what of a brief is cut or runs off a phone. A picture is whole when its box has the shape of its file and
# lies inside the screen and inside every box that clips it; a box scrolls sideways when it can and its content is wider.
CUT = """async () => {
  await document.fonts.ready;
  for (const i of document.images) i.loading = 'eager';
  await Promise.all([...document.images].map(i => i.decode()));
  const bad = [], shots = [...document.querySelectorAll('.c-shots img')], clips = e => /auto|scroll|hidden|clip/.test(getComputedStyle(e).overflowX);
  for (const i of document.querySelectorAll('main img')) {
    const r = i.getBoundingClientRect(), s = getComputedStyle(i), name = i.getAttribute('src');
    const w = r.width - parseFloat(s.borderLeftWidth) - parseFloat(s.borderRightWidth), h = r.height - parseFloat(s.borderTopWidth) - parseFloat(s.borderBottomWidth);
    if (Math.abs(h - w * i.naturalHeight / i.naturalWidth) > 1 && !['contain', 'scale-down'].includes(s.objectFit)) bad.push(`${name} is cut: ${w} x ${h} of ${i.naturalWidth} x ${i.naturalHeight}`);
    if (r.left < 0 || r.right > innerWidth) bad.push(`${name} runs off the screen: ${r.left} to ${r.right}`);
    for (let e = i.parentElement; e !== document.body; e = e.parentElement) {
      const b = e.getBoundingClientRect();
      if (clips(e) && (r.left < b.left - .5 || r.right > b.right + .5 || r.top < b.top - .5 || r.bottom > b.bottom + .5)) bad.push(`${name} is cut by ${e.className || e.tagName}`);
    }
  }
  for (const e of [document.documentElement, ...document.querySelectorAll('main *')])
    if ((e === document.documentElement || clips(e)) && e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 1) bad.push(`${e.className || e.tagName} scrolls sideways: ${e.scrollWidth} in ${e.clientWidth}`);
  const row = shots.map(i => i.getBoundingClientRect()), edge = parseFloat(getComputedStyle(document.querySelector('.c-shots')).paddingLeft);
  if (row.length && (Math.abs(Math.min(...row.map(r => r.left)) - edge) > 1 || Math.abs(innerWidth - Math.max(...row.map(r => r.right)) - edge) > 1)) bad.push('the shots do not fill the width between the margins');
  return [bad, shots.length];
}"""


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class Landing(unittest.TestCase):
    """R8 review: the bar is sticky (theme.css .bar), so a link to #anything landed with its target at y = 0, under the
    bar. html's scroll-padding-top (--bar-h + --s4) holds every target below it. Every in-site #fragment link of each
    case's brief and deep page (the key calls, the lead figure, What I took from it, the shots' count, the contents
    list) is followed at 320, 412 and 1280 px; the bar's height is checked against the
    padding at all five widths (WIDTHS). A run with the padding stripped must fail, so the test can."""
    WIDTHS = (320, 412, 1280)

    @classmethod
    def setUpClass(cls):
        import functools
        import http.server
        import threading
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        class Server(http.server.ThreadingHTTPServer):
            def handle_error(self, request, client_address):
                pass   # a request the browser dropped as it moved on (a shot still loading): not a finding
        cls.srv = Server(("127.0.0.1", 0), functools.partial(Quiet, directory=str(cls.out)))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        cls.targets = cls.collect()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    @classmethod
    def collect(cls):
        """{page path: [fragment, ...]}: every #fragment an in-site link points at, from a case's brief or deep page, the
        home, the method, about and CV pages, grouped by the page it lands on (a link of the brief to deep/#outcome,
        or of the method page to a deep page's #needs-work, is followed on that deep page)."""
        out = {}
        pages = [f"/work/{pid}/{deep}" for pid in CASES for deep in ("", "deep/")] + ["/", "/method/", "/about/", "/cv/"]
        for path in pages:
            links = Links()
            links.feed((cls.out / path.lstrip("/") / "index.html").read_text(encoding="utf-8"))
            for a in links.a:
                u = urllib.parse.urlsplit(urllib.parse.urljoin("http://x" + path, a["href"] or ""))
                if u.netloc == "x" and u.fragment and u.path.endswith("/"):
                    frags = out.setdefault(u.path, [])
                    if u.fragment not in frags:
                        frags.append(u.fragment)
        return out

    def land(self, width, strip=False):
        """[(page, width, finding)] for every target that lands under the bar or off the screen."""
        bad = []
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                page = b.new_page(viewport={"width": width, "height": 800 if width > 800 else 915})
                for path, frags in self.targets.items():
                    page.goto(self.base + path)
                    for r in page.evaluate(LAND, {"pages": frags, "strip": strip}):
                        if r.get("missing"):
                            bad.append((path, width, f"#{r['frag']} not on the page"))
                        elif r["top"] < r["bar"] - 0.5 or r["top"] >= r["vh"]:
                            bad.append((path, width, f"#{r['frag']} top at {r['top']:.1f}, the bar ends at "
                                                     f"{r['bar']:.1f}, the screen at {r['vh']}"))
            finally:
                b.close()
        return bad

    def test_no_picture_of_a_brief_is_cut_on_a_phone(self):
        """Row PF-13: on every brief, at 360 and 390 px, each picture is whole, nothing scrolls sideways, and a tap on a
        shot opens its file, as wide as the screen. verify.spec.ts lets a brief's shot be smaller than the pack's 200 px for
        this, so here is what it no longer holds: from 560 px a shot is at least 200 px wide, and under it
        its part of the row: a third, or by its shape where the three differ (row PF-31: one height)."""
        paths = [p.parent.relative_to(self.out).as_posix() for p in sorted((self.out / "work").glob("*/index.html"))]
        paths = [p for p in paths if 'http-equiv="refresh"' not in (self.out / p / "index.html").read_text(encoding="utf-8")]
        self.assertGreaterEqual(set(paths), {f"work/{pid}" for pid in CASES})
        bad = []
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (360, 390):
                    page = b.new_page(viewport={"width": width, "height": 844}, is_mobile=True, has_touch=True)
                    for path in paths:
                        page.goto(f"{self.base}/{path}/")
                        found, shots = page.evaluate(CUT)
                        self.assertTrue(shots or path[5:] not in SHOT_CASES, path)
                        bad += [(path, width, f) for f in found]
                        links = page.locator(".c-shots figure a").evaluate_all("all => all.map(a => [a.href, a.querySelector('img').src])")
                        if len(links) != shots or any(to != src for to, src in links):
                            bad.append((path, width, "a shot does not open its file"))
                        for wide in (*WIDTHS, 560) if width == 390 else ():
                            page.set_viewport_size({"width": wide, "height": 844})
                            row = 0 if wide >= 560 else wide - 2 * 14 - 2 * 8
                            thin = page.locator(".c-shots img").evaluate_all("""(all, row) => { const of = all.map(i => i.naturalWidth / i.naturalHeight), sum = of.reduce((a, b) => a + b, 0);
                                return all.map((i, n) => [i.getBoundingClientRect().width, row ? row * of[n] / sum : 200]).filter(([w, least]) => w < least - 1); }""", row)
                            bad += [(path, wide, f"a shot is {w} px wide, under {least}") for w, least in thin]
                        page.set_viewport_size({"width": width, "height": 844})
                    if links:   # one tap, for real, on the last brief: the file, as wide as the screen
                        page.locator(".c-shots figure a").first.tap()
                        page.wait_for_url(links[0][0])
                        self.assertGreater(page.locator("img").bounding_box()["width"], .85 * width)
                    page.close()
            finally:
                b.close()
        self.assertEqual(bad, [])

    def test_a_shot_shows_the_focus_of_the_keyboard(self):
        """Row PF-13: a shot is a link, so its focus shows: over the picture, in both themes, on a phone and in the strip; and on the deep page (row PF-31)."""
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for scheme in ("light", "dark"):
                    for width in (390, 600, 1280):
                        page = b.new_page(viewport={"width": width, "height": 900}, color_scheme=scheme)
                        for path, i in [("", 0), ("", 1), ("", 2), ("deep/", 0), ("deep/", 5)]:
                            page.goto(f"{self.base}/work/rstr/{path}")
                            page.keyboard.press("Tab")
                            page.locator(":is(.strip, .gallery) a").nth(i).focus()
                            got = page.evaluate("""() => { const a = document.activeElement, i = a.firstElementChild, s = getComputedStyle(a), t = getComputedStyle(i), r = a.getBoundingClientRect(), q = i.getBoundingClientRect(), root = getComputedStyle(document.documentElement);
                                const c = v => { const e = document.createElement('i'); e.style.color = `var(${v})`; document.body.append(e); const got = getComputedStyle(e).color; e.remove(); return got; };
                                return [a.matches(':focus-visible'), Math.abs(r.width - q.width) < 1 && Math.abs(r.height - q.height) < 1, s.outlineColor === c('--orange') && s.outlineStyle, t.outlineColor === c('--on-orange') && t.outlineStyle,
                                        parseFloat(s.outlineOffset) <= -parseFloat(s.outlineWidth), parseFloat(t.outlineOffset) <= -parseFloat(s.outlineWidth) - parseFloat(t.outlineWidth)]; }""")
                            self.assertEqual(got, [True, True, "solid", "solid", True, True], (scheme, width, path, i))   # two rings inside the picture, so no box cuts them and one of the two stands out on any picture
                        page.close()
            finally:
                b.close()

    def test_two_shots_and_a_landscape_one_are_whole_on_a_phone(self):
        """Row PF-13: no brief of today has them, so the page is changed here: a landscape shot takes the row, two shots the half each."""
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (360, 390):
                    page = b.new_page(viewport={"width": width, "height": 844})
                    page.goto(f"{self.base}/work/suite/")
                    page.evaluate("""() => { const f = document.querySelector('.strip figure'), i = f.querySelector('img'); f.className = 'landscape';
                        i.width = 1600; i.height = 900; i.src = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900"/>'); }""")
                    self.assertEqual(page.evaluate(CUT), [[], 3], width)
                    page.evaluate("document.querySelector('.strip figure').remove()")
                    self.assertEqual(page.evaluate(CUT), [[], 2], width)
                    wide = page.locator(".strip img").evaluate_all("all => all.map(i => i.getBoundingClientRect().width)")
                    self.assertAlmostEqual(wide[0], (width - 28 - 8) / 2, delta=1)
                    page.close()
            finally:
                b.close()

    def test_the_links_followed(self):
        # the brief's own anchors lead to the deep page; the deep page's contents and insight links stay on it
        for pid in CASES:
            deep = self.targets.get(f"/work/{pid}/deep/", [])
            # row T2b: the contents' five parts, each call
            for frag in ("what-i-got", "calls", "how-it-was-built", "what-changed", "next" if pid in ("rcl", "hikite") else "what-i-took"):
                self.assertIn(frag, deep, pid)
            self.assertTrue(any(f.startswith("d-") for f in deep), pid)
        self.assertGreater(sum(map(len, self.targets.values())), 60)

    def test_every_target_lands_below_the_bar(self):
        for w in self.WIDTHS:
            with self.subTest(width=w):
                self.assertEqual(self.land(w), [])

    def test_without_the_padding_the_targets_land_under_the_bar(self):
        """The proof the test can fail: the same run with html's scroll-padding-top stripped finds targets under the
        bar at every width (the state before the R8 fix)."""
        for w in self.WIDTHS:
            with self.subTest(width=w):
                bad = self.land(w, strip=True)
                self.assertGreater(len(bad), 20, bad[:3])

    def test_the_padding_clears_the_bar_at_every_width(self):
        """At each of the five widths (WIDTHS) the bar is --bar-h tall on every page with a bar (one line of words),
        and html's scroll padding is that plus --s4 (16 px)."""
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for w in WIDTHS:
                    page = b.new_page(viewport={"width": w, "height": 900})
                    for path in ("/", "/method/", "/about/", "/cv/", "/work/rstr/", "/work/groovebox/deep/"):
                        page.goto(self.base + path)
                        bar, pad = page.evaluate("""async () => { await document.fonts.ready;
                            return [document.querySelector('.bar').getBoundingClientRect().height,
                                    parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)]; }""")
                        self.assertAlmostEqual(pad, bar + 16, delta=0.5, msg=f"{path} at {w}: bar {bar}, padding {pad}")
                    page.close()
            finally:
                b.close()


# The deep page's contents grid (X26, Bundle 3 end-of-bundle pass): where its last row has fewer parts than columns, the
# area right of the last part is the page's ground, never a block of ink. The rules between the parts are drawn by each
# part (a bar as wide as the gap to its right and below it), not by an ink ground showing through the gaps. The area right of the last
# part, 4 px in from every edge (the rules around it), is drawn and every pixel compared with the body's ground.
EMPTY = """() => {
  const ol = document.querySelector('.band > ol.parts'), lis = [...ol.children];
  const o = ol.getBoundingClientRect(), cs = getComputedStyle(ol);
  const right = o.right - parseFloat(cs.borderRightWidth), last = lis[lis.length - 1].getBoundingClientRect();
  const cols = new Set(lis.map(l => Math.round(l.getBoundingClientRect().left))).size;
  const g = getComputedStyle(document.body).backgroundColor.match(/[\\d.]+/g).map(Number).slice(0, 3);
  if (right - last.right < 12) return {cols, ground: g, box: null};
  window.scrollTo(0, scrollY + last.top - 100);
  const l2 = lis[lis.length - 1].getBoundingClientRect();
  return {cols, ground: g, box: {x: l2.right + 4, y: l2.top + 4, width: right - l2.right - 8, height: l2.height - 8}};
}"""


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class ContentsGrid(unittest.TestCase):
    """X26: no empty cell of the deep page's contents grid shows as an ink block, on every case's deep page at
    the five widths (WIDTHS) in both themes; the same run with the ink ground behind the grid put back finds blocks
    (the state before the fix), so the test can fail."""
    INK = (".band > ol.parts { background: var(--ink) !important; } "
           ".band > ol.parts > li::before, .band > ol.parts > li::after { display: none !important; }")

    @classmethod
    def setUpClass(cls):
        import functools
        import http.server
        import threading
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(cls.out)))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def blocks(self, widths, old=False):
        """([(page, width, theme, pixels not the ground)], how many empty areas were drawn)."""
        import io
        from PIL import Image
        bad, seen = [], 0
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for theme in ("light", "dark"):
                    for w in widths:
                        pg = b.new_page(viewport={"width": w, "height": 900}, color_scheme=theme)
                        for pid in CASES:
                            pg.goto(f"{self.base}/work/{pid}/deep/")
                            pg.evaluate("document.fonts.ready")
                            if old:
                                pg.add_style_tag(content=self.INK)
                            r = pg.evaluate(EMPTY)
                            if not r["box"]:
                                continue
                            seen += 1
                            img = Image.open(io.BytesIO(pg.screenshot(clip=r["box"]))).convert("RGB")
                            raw = img.tobytes()
                            off = sum(1 for k in range(0, len(raw), 3)
                                      if max(abs(raw[k + j] - r["ground"][j]) for j in range(3)) > 8)
                            if off:
                                bad.append((pid, w, theme, off))
                        pg.close()
            finally:
                b.close()
        return bad, seen

    def test_no_empty_cell_is_an_ink_block(self):
        bad, seen = self.blocks(WIDTHS)
        self.assertGreater(seen, 20)   # 9 and 11 parts leave a last row short at most widths
        self.assertEqual(bad, [])

    def test_with_the_ink_ground_back_the_blocks_are_found(self):
        bad, seen = self.blocks((1024,), old=True)
        self.assertGreater(seen, 0)
        self.assertGreaterEqual(len(bad), seen, bad)


if __name__ == "__main__":
    unittest.main()
