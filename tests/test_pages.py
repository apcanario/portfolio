"""Row M1: /method/, /about/ and /cv/. Each page's content comes from the data (site.toml, cv.toml, the projects'
case.toml); a reference reaches no page before Pedro confirms it (H4); empty contact and no employer stay off the
page; a project with no [method] is a ruled gap; the CV has its print rules and prints on one A4 page.

Standard library only (the print test needs Playwright and Chrome, and is skipped without them):
python3 -m unittest discover -s tests
"""
import functools
import http.server
import io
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

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build  # noqa: E402
import contrast  # noqa: E402
import coverage  # noqa: E402
import viz  # noqa: E402
from test_coverage import Texts, allowed, corpus_strings  # noqa: E402

PAGES = ("method/", "about/", "cv/")
SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
CV = tomllib.loads((ROOT / "cv.toml").read_text(encoding="utf-8"))
THEME = contrast.theme_css(ROOT)


def make_root(tmp, site_edit=None, content_edit=None):
    """A copy of what the build reads, in tmp/repo; site_edit(text) and content_edit(content_dir) change it."""
    root = pathlib.Path(tmp) / "repo"
    root.mkdir()
    for d in ("content", "templates", "design"):
        shutil.copytree(ROOT / d, root / d)
    shutil.copyfile(ROOT / "cv.toml", root / "cv.toml")
    text = (ROOT / "site.toml").read_text(encoding="utf-8")
    (root / "site.toml").write_text(site_edit(text) if site_edit else text, encoding="utf-8")
    if content_edit:
        content_edit(root / "content")
    return root


# site.toml's `lessons`, empty (`lessons = []`) or an array of inline tables closed by a line that is `]` (row T4)
LESSONS_RE = r"(?ms)^lessons = \[\]\n|^lessons = \[\n.*?^\]\n"


def build_in(tmp, **edits):
    root = make_root(tmp, **edits)
    out = root / "site"
    build.build(root=root, out=out)
    return root, out


def read(out, path=""):
    return (out / path / "index.html").read_text(encoding="utf-8")


def every_file_text(out):
    return "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in out.rglob("*")
                     if f.is_file() and f.suffix in (".html", ".css", ".xml", ".txt", ".json", ""))


# A confirmed reference, for the fixture: its words are the test's own, never Pedro's referees'.
FIXTURE_REF = '''
[[references]]
name = "Ada Fixture"
role = "Head of Testing @ Example"
link = "https://example.org/ada"
text = """First paragraph of the fixture text. It names the work.

Second paragraph, the pull line is here."""
pull = "the pull line is here."
home = true
confirmed = true
'''


def unconfirm_all(text):
    """Row S2 (13 Dec 2026): the four references of site.toml are confirmed. The rule that an unconfirmed one reaches
    no page is tested on a copy of the data with each switched off."""
    return text.replace("confirmed = true", "confirmed = false")


def confirm_fixture(text):
    return unconfirm_all(text) + FIXTURE_REF


class LeadFigure(unittest.TestCase):
    """Row P2: a case with `lead_figure` shows that diagram open in How it was built and folds the loop under it."""

    def test_the_lead_figure_is_open_and_the_loop_folds(self):
        leads = {}
        for d in (ROOT / "content").iterdir():
            f = d / "case.toml"
            if f.exists():
                lead = tomllib.loads(f.read_text(encoding="utf-8")).get("lead_figure")
                if lead and lead != "loop":
                    leads[d.name] = lead
        if not leads:
            self.skipTest("no case names a lead figure")
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp)
            for pid, lead in leads.items():
                page = read(out, f"work/{pid}/deep/")
                self.assertIn(f'<figure class="diagram" id="fig-{lead}"', page, pid)
                self.assertIn('<details class="fold" id="fig-loop"', page, pid)
                self.assertLess(page.index(f'id="fig-{lead}"'), page.index('id="fig-loop"'), pid)


class Unconfirmed(unittest.TestCase):
    """With every reference set to confirmed = false, none of their words reaches site/."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name, site_edit=unconfirm_all)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_all_references_unconfirmed_in_the_data(self):
        self.assertTrue(SITE.get("references"))
        site = tomllib.loads((self.root / "site.toml").read_text(encoding="utf-8"))
        self.assertTrue(all(r.get("confirmed") is False for r in site["references"]))

    def test_no_reference_text_or_name_anywhere_in_site(self):
        blob = every_file_text(self.out)
        low = blob.casefold()
        for r in SITE["references"]:
            for key in ("name", "role", "link", "text", "pull"):
                v = r.get(key, "")
                if v.strip():
                    self.assertNotIn(v.casefold(), low, f"{r['name']} {key}")
                    self.assertNotIn(build.esc(v).casefold(), low, f"{r['name']} {key} (escaped)")
            for word in r["name"].replace("'", " ").split():
                if len(word) > 3:
                    self.assertNotIn(word.casefold(), low, word)
        for page in ("", "about/", "cv/"):
            html = read(self.out, page)
            self.assertNotIn('id="references"', html)
            self.assertNotIn('id="referees"', html)
            self.assertNotIn('id="reference"', html)
            self.assertNotIn("<blockquote", html if page != "" else re.sub(r'<section class="band story".*', "", html))

    def test_no_placeholder_text(self):
        for page in PAGES + ("",):
            self.assertNotRegex(read(self.out, page).casefold(), r"coming soon|to come|tbd|placeholder", page)


class Confirmed(unittest.TestCase):
    """The fixture: one confirmed reference. It shows in full on /about/, quoted on the home, named on /cv/."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name, site_edit=confirm_fixture)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_about_shows_it_in_full(self):
        html = read(self.out, "about/")
        band = html[html.index('id="references"'):]
        self.assertIn("<p>First paragraph of the fixture text. It names the work.</p>", band)
        self.assertIn("<p>Second paragraph, the pull line is here.</p>", band)
        self.assertIn('<a href="https://example.org/ada">Ada Fixture</a>', band)
        self.assertIn("Head of Testing @ Example", band)

    def test_home_quotes_its_pull(self):
        html = read(self.out)
        q = re.search(r'<section class="band" id="reference">(.*?)</section>', html, re.S).group(1)
        self.assertIn("the pull line is here.", q)
        self.assertNotIn("First paragraph", q)
        self.assertIn('href="about/#references"', q)
        self.assertLess(html.index('id="leading"'), html.index('id="reference"'))   # under the projects

    def test_cv_names_the_referee_and_links_about(self):
        html = read(self.out, "cv/")
        self.assertIn('<a href="../about/#references">Ada Fixture</a>', html)
        self.assertNotIn("First paragraph", html)

    def test_the_unconfirmed_still_stay_out(self):
        low = every_file_text(self.out).casefold()
        for r in SITE["references"]:
            self.assertNotIn(r["name"].casefold(), low)

    def test_coverage_counts_the_confirmed_fields(self):
        rows = coverage.site_rows(self.root, self.out)
        self.assertEqual([r for r in rows if r[2] == "MISSING"], [])
        n = len(SITE["references"])
        shown = {r[1] for r in rows if r[2] == "shown"}
        for key in ("name", "role", "link", "text", "pull"):
            self.assertIn(f"references[{n}].{key}", shown)

    def test_confirmed_without_text_stops_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "no text"):
                build_in(tmp, site_edit=lambda t: t + FIXTURE_REF.replace('text = """', 'xtext = """'))

    def test_pull_not_in_text_stops_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "pull is not in its text"):
                build_in(tmp, site_edit=lambda t: t + FIXTURE_REF.replace('pull = "the pull', 'pull = "an invented'))


class About(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)
        cls.html = read(cls.out, "about/")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_from_site_toml(self):
        a = SITE["about"]
        for key in ("headline", "location", "education"):
            self.assertIn(build.inline(a[key]), self.html, key)
        ps = [p for p in a["bio"].split("\n\n") if p.strip()]
        self.assertEqual(len(ps), 2)   # row PF9: a blank line starts a paragraph
        for p in ps:
            self.assertIn(f'<p class="bio">{build.inline(p.strip())}</p>', self.html)
        self.assertEqual(build.bio_html({"bio": "One."}, "bio"), '<p class="bio">One.</p>')
        self.assertIn(f'href="{a["linkedin"]}"', self.html)
        self.assertIn(f"<h1 class=\"display\">{build.thesis_html(SITE['title'])}</h1>", self.html)   # row S4: one orange word

    def test_empty_contact_is_left_out(self):
        self.assertEqual(SITE["about"]["contact"], "")
        self.assertNotIn("mailto:", self.html)
        self.assertNotIn(">Contact<", self.html)
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, site_edit=lambda t: t.replace('contact = ""', 'contact = "me@example.org"'))
            self.assertIn('<a href="mailto:me@example.org">me@example.org</a>', read(out, "about/"))

    def test_no_employer_unless_named(self):
        """The switch name_employer: off, his own text on /about/ names no employer (a referee's role may); on, the
        page states it as a fact. It is on since 13 Dec 2026 (Pedro: name Infios); the off case is built on a copy."""
        company = build.employer(CV)
        self.assertTrue(company)
        self.assertIs(SITE["about"]["name_employer"], True)
        self.assertIn(f"<dt>Employer</dt><dd>{company}</dd>", self.html)
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, site_edit=lambda t: t.replace("name_employer = true ", "name_employer = false"))
            self.assertNotIn(">Employer<", read(out, "about/"))

    def test_repo_links_from_facts(self):
        for d in (ROOT / "content").iterdir():
            f = d / "facts.json"
            if f.exists():
                repo = json.loads(f.read_text(encoding="utf-8"))["repo"]
                if not repo:   # row P1: a private project names no repo, so the page links none
                    self.assertNotIn('href="https://github.com/"', self.html)
                    continue
                self.assertIn(f'href="https://github.com/{repo}"', self.html)
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, site_edit=lambda t: t.replace("link_repos = true", "link_repos = false"))
            self.assertNotIn("<h2>Repos</h2>", read(out, "about/"))   # row PF10: the band stays for its link to /systems/
            self.assertNotIn('class="links repos"', read(out, "about/"))


class Method(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)
        cls.html = read(cls.out, "method/")
        cls.projects = build.load_projects(ROOT / "content", SITE)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_loop_is_the_chosen_projects_loop_json(self):
        pid = SITE["method_loop"]
        data = json.loads((ROOT / "content" / pid / "diagrams" / "loop.json").read_text(encoding="utf-8"))
        fig = re.search(r'<figure class="diagram" id="fig-loop"[^>]*data-project="([^"]+)"', self.html)
        self.assertEqual(fig.group(1), pid)
        self.assertIn(build.esc(data["caption"]), self.html)
        self.assertIn(build.esc(data["source"]), self.html)
        for r in data["roles"]:
            self.assertIn(build.esc(r["who"]), self.html)
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, site_edit=lambda t: re.sub(r'(?m)^method_loop = "[^"]+"', 'method_loop = "academy"', t))
            self.assertIn('data-project="academy"', read(out, "method/"))

    def test_habits_lettered_and_sourced(self):
        band = re.search(r'<section class="band" id="habits">.*?</section>', self.html, re.S).group(0)   # row T4: the
        letters = re.findall(r'<span class="letter value">([^<]+)</span>', band)   # lessons band numbers its own
        self.assertEqual(letters, [h["letter"] for h in SITE["habits"]])
        self.assertEqual(letters, list("ABCDEFGHI")[:len(letters)])
        by_id = {p["id"]: p for p in self.projects}
        for h in SITE["habits"]:
            pid, _, path = (x.strip() for x in h["from"].partition("/"))
            src = build.field(by_id[pid]["case"], path)
            self.assertIn(" ".join(h["text"].split()), " ".join(src.split()), h["letter"])
            self.assertIn(build.inline(h["text"]), self.html)

    def test_a_habit_not_in_its_source_stops_the_build(self):
        for edit, msg in ((lambda t: t.replace("Managing AI is managing a budget.", "Managing AI is easy."), "not the words"),
                          (lambda t: t.replace('from = "academy / decisions[2].text"', 'from = "nope / x"'), "no project"),
                          (lambda t: t.replace('from = "academy / decisions[2].text"', 'from = "academy / decisions[99].text"'),
                           "no text field")):
            with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, msg):
                build_in(tmp, site_edit=edit)

    def test_habit_from_names_the_project_and_keeps_the_path(self):
        by_id = {p["id"]: p for p in self.projects}
        for h in SITE["habits"]:
            pid = h["from"].partition("/")[0].strip()
            a = re.search(r'<a href="\.\./work/' + re.escape(pid) + r'/" title="' + re.escape(build.esc(h["from"]))
                          + r'" data-from="[^"]+">([^<]+)</a>', self.html)
            self.assertTrue(a, h["letter"])
            self.assertEqual(a.group(1), build.esc(build.name_of(by_id[pid])))
        self.assertNotIn(">academy / ", self.html)

    def test_a_needs_work_source_is_a_lesson(self):
        lessons = [h for h in SITE["habits"] if h.get("kind") == "lesson"]
        self.assertEqual(self.html.count("Lesson learnt"), len(lessons))
        by_id = {p["id"]: p for p in self.projects}
        for h in SITE["habits"]:
            pid, _, path = (x.strip() for x in h["from"].partition("/"))
            if path.startswith("decisions["):
                d = build.field(by_id[pid]["case"], path.rpartition(".")[0])
                self.assertEqual(d.get("verdict") == "needs work", h.get("kind") == "lesson", h["letter"])
        if lessons:   # row T4: no new-shape call has a verdict, so today no habit is a lesson learnt; the old shape's
            with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, "needs-work decision"):   # rule
                build_in(tmp, site_edit=lambda t: t.replace('kind = "lesson"', ''))   # is held by test_build on the fixture

    def test_side_by_side_is_each_method(self):
        table = re.search(r'<div class="table side">(.*?)</div>', self.html, re.S).group(1)
        heads = re.findall(r'<th scope="col"><span class="code">([^<]+)</span> ([^<]+)</th>', table)
        self.assertEqual([h[1] for h in heads], [build.esc(build.name_of(p)) for p in self.projects])
        rows = re.findall(r'<tr><th scope="row">([^<]+)</th>(.*?)</tr>', table, re.S)
        self.assertEqual([r[0] for r in rows], [build.label_of(k) for k in build.METHOD_KEYS])
        for (label, cells), key in zip(rows, build.METHOD_KEYS):
            tds = re.findall(r'<td( class="gap")? data-label="[^"]+"( data-gap="[^"]+")?>(.*?)</td>', cells)
            self.assertEqual(len(tds), len(self.projects))
            for (gap, said, text), p in zip(tds, self.projects):
                v = p["case"].get("method", {}).get(key) if p["page"] else None
                if v:
                    self.assertEqual((gap, said, text), ("", "", build.inline(v)), f"{p['id']} {key}")
                else:   # empty: the words a phone shows in its place are the home's, in data-gap, only with no case study
                    want = "" if p["page"] else ' data-gap="No case study yet"'
                    self.assertEqual((gap, said, text), (' class="gap"', want, ""), f"{p['id']} {key}")

    def test_a_project_without_method_is_a_ruled_gap(self):
        def drop(content):
            f = content / "academy" / "case.toml"
            f.write_text(re.sub(r"(?ms)^\[method\]\n.*?(?=^\[|\Z)", "", f.read_text(encoding="utf-8")), encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            root, out = build_in(tmp, content_edit=drop)
            self.assertNotIn("method", tomllib.loads((root / "content/academy/case.toml").read_text(encoding="utf-8")))
            html = read(out, "method/")
            n = [p["id"] for p in self.projects].index("academy")
            for _, cells in re.findall(r'<tr><th scope="row">([^<]+)</th>(.*?)</tr>', html, re.S):
                tds = re.findall(r'<td( class="gap")? data-label="[^"]+"( data-gap="[^"]+")?>(.*?)</td>', cells)
                self.assertEqual(tds[n], (' class="gap"', "", ""))

    def test_the_argument_and_no_limits(self):
        """Row T2d: the page opens on the argument, its count the projects with a case study; no "Limits", no
        not_measured and no needs-work count of any project."""
        cases = [p for p in self.projects if p["page"]]
        head = re.search(r'<section class="band hero page-head">.*?</section>', self.html, re.S).group(0)
        self.assertIn('<p class="argument">One way of building, one common tool, <span class="n">'
                      f'{len(cases)}</span> products in different fields.</p>', head)
        self.assertNotIn('id="limits"', self.html)
        for gone in ("Limits", "Not measured", "Needs work", "need work"):
            self.assertNotIn(f">{gone}<", self.html)
        for p in cases:
            nm = p["case"].get("outcome", {}).get("not_measured")
            if nm:
                self.assertNotIn(build.inline(nm), self.html, p["id"])

    def test_what_the_process_learned(self):
        """Row T2d: site.toml [[lessons]] as What the process learned, each its title, text and a link to the project
        it left; none, no band; a lesson without a project stops the build."""
        if not SITE.get("lessons"):
            self.assertNotIn('id="lessons"', self.html)
        else:   # row T4: each lesson of site.toml is on the page, with its project
            band = re.search(r'<section class="band" id="lessons">.*?</section>', self.html, re.S).group(0)
            for x in SITE["lessons"]:
                self.assertIn(f"<h3>{build.inline(x['title'])}</h3><p>{build.inline(x['text'])}</p>", band, x["title"])
                self.assertIn(f'data-from="{x["from"]}"', band)
        pid = next(p["id"] for p in self.projects if p["page"])
        add = ('lessons = [{title = "A lesson title", text = "The lesson, said once.", from = "%s"}]\n' % pid)
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, site_edit=lambda t: re.sub(LESSONS_RE, add, t))
            html = read(out, "method/")
            band = re.search(r'<section class="band" id="lessons">.*?</section>', html, re.S).group(0)
            self.assertIn("<h2>What the process learned", band)
            self.assertIn("<h3>A lesson title</h3><p>The lesson, said once.</p>", band)
            self.assertIn(f'href="../work/{pid}/" data-from="{pid}"', band)
            self.assertLess(html.index('id="side-by-side"'), html.index('id="lessons"'))
        for bad, msg in (('{title = "T", text = "X", from = "nope"}', "no project"), ('{title = "T", from = "%s"}' % pid,
                                                                                       "has no text")):
            with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError, msg):
                build_in(tmp, site_edit=lambda t, b=bad: re.sub(LESSONS_RE, f"lessons = [{b}]\n", t))


class CVPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)
        cls.html = read(cls.out, "cv/")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_from_cv_toml_roles_newest_first(self):
        titles = re.findall(r'<li><span class="at">.*?</span><div><h3>(.*?)</h3>', self.html[self.html.index('id="experience"'):
                                                                                           self.html.index('id="education"')])
        self.assertEqual(titles, [build.inline(r["title"]) for r in CV["role"]])
        for key in ("summary", "headline", "location"):
            self.assertIn(build.inline(CV[key]), self.html)
        for v in CV["skills"] + CV["languages"] + [c["name"] for c in CV["certificate"]]:
            self.assertIn(build.inline(v), self.html)
        for e in CV["education"]:
            self.assertIn(build.inline(e["what"]), self.html)

    def test_not_in_the_project_list(self):
        home = read(self.out)
        for band in ("leading", "more"):
            self.assertNotIn("cv/", re.search(rf'<section class="band[^"]*" id="{band}">(.*?)</section>', home, re.S).group(1))

    def test_print_block(self):
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        m = re.search(r"@media print\s*\{((?:(?!@media print).)*)\}\s*$", css, re.S)
        self.assertTrue(m, "an @media print block in theme.css")
        block = m.group(1)
        self.assertRegex(block, r"\.bar[^{]*\{[^}]*display:\s*none")
        self.assertRegex(block, r"@page\s*\{[^}]*size:\s*A4")
        self.assertRegex(block, r"body\s*\{[^}]*font-size:\s*(9|9\.5|10)pt")
        contrast.rules(THEME)   # print sets no colour property: contrast.py still reads the whole theme
        self.assertNotRegex(block, r"(?<![\w-])(color|background|fill|stroke)\s*:")


class Every(unittest.TestCase):
    """Each new page: title, description, canonical, share image, the bar's links; every word from the data."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_head(self):
        base = SITE["url"]
        home_img = re.search(r'<meta property="og:image" content="([^"]+)">', read(self.out)).group(1)
        for path in PAGES:
            html = read(self.out, path)
            self.assertIn(f'<link rel="canonical" href="{base}{path}">', html)
            self.assertRegex(html, r"<title>[^<]+ · " + re.escape(build.esc(SITE["title"])) + "</title>")
            self.assertRegex(html, r'<meta name="description" content="[^"]{20,}">')
            self.assertIn(f'<meta property="og:image" content="{home_img}">', html)
            self.assertIn(f'<a href="../{path}" aria-current="page">', html)
            for other in PAGES:
                self.assertIn(f'href="../{other}"', html)
        self.assertIn('<nav class="bar-nav" aria-label="Pages"><a href="./method/">Method</a>', read(self.out))

    def test_no_external_request(self):
        for path in PAGES:
            html = read(self.out, path)
            fetched = re.findall(r'<(?:script|img)\b[^>]*\bsrc="([^"]+)"', html) + \
                re.findall(r'<link\b(?![^>]*rel="canonical")[^>]*\bhref="([^"]+)"', html)
            self.assertTrue(fetched)
            for url in fetched:
                self.assertNotRegex(url, r"^(https?:)?//", f"{path}: {url}")

    def test_every_text_node_is_accounted_for(self):
        parts = list(corpus_strings(SITE)) + list(corpus_strings(CV)) + [build.label_of(k) for k in build.METHOD_KEYS]
        for d in (self.root / "content").iterdir():
            if (d / "case.toml").exists():
                parts += corpus_strings(tomllib.loads((d / "case.toml").read_text(encoding="utf-8")))
            if (d / "facts.json").exists():
                parts += corpus_strings(json.loads((d / "facts.json").read_text(encoding="utf-8")))
            if (d / "diagrams" / "loop.json").exists():
                parts += corpus_strings(json.loads((d / "diagrams" / "loop.json").read_text(encoding="utf-8")))
            parts.append(d.name)
        text = "\n".join(coverage.plain(p) for p in parts)
        ui = {coverage.norm(s) for s in build.UI} | {coverage.norm(w) for w in viz.UI_WORDS}
        ui.add(coverage.norm(build.initials(SITE["title"])))
        ui |= {coverage.norm(build.short({"id": d.name})) for d in (self.root / "content").iterdir()}
        for path in PAGES:
            p = Texts()
            p.feed(read(self.out, path))
            bad = [n for _, n in p.out if not allowed(n, text, ui)]
            self.assertEqual(bad, [], path)

    def test_site_coverage_none_missing(self):
        rows = coverage.site_rows(self.root, self.out)
        self.assertEqual([r for r in rows if r[2] == "MISSING"], [])
        fields = {r[1] for r in rows}
        for f in ("about.bio", "habits[0].text", "summary", "role[0].title", "certificate[0].name"):
            self.assertIn(f, fields)

    def test_templates_words_are_ui(self):
        ui = {coverage.norm(s) for s in build.UI}
        for name in ("method.html", "about.html", "cv.html", "base.html"):
            p = Texts()
            p.feed(re.sub(r"\{\{\s*\w+\s*\}\}", " ", (ROOT / "templates" / name).read_text(encoding="utf-8")))
            for _, node in p.out:
                self.assertTrue(allowed(node, "", ui), f"{name}: {node!r}")


# ---------------------------------------------------------------- print, in Chrome

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _browser import CHROME  # noqa: E402
try:
    from playwright.sync_api import sync_playwright
except ImportError:   # pragma: no cover
    sync_playwright = None


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class Print(unittest.TestCase):
    """The CV saves as one A4 page from Chrome, in either theme, with no clipped line; the bar is not printed."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name, site_edit=confirm_fixture)   # the referee line printed too

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(cls.out)))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}/"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.tmp.cleanup()

    def test_one_a4_page_nothing_clipped(self):
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            for scheme in ("light", "dark"):
                pg = b.new_context(color_scheme=scheme).new_page()
                pg.goto(self.base + "cv/")
                pg.wait_for_load_state("networkidle")
                pdf = pg.pdf(format="A4", print_background=True)
                try:
                    from pypdf import PdfReader
                    pages = len(PdfReader(io.BytesIO(pdf)).pages)
                except ImportError:   # pragma: no cover
                    pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf))
                self.assertEqual(pages, 1, scheme)
                pg.emulate_media(media="print")
                pg.set_viewport_size({"width": 718, "height": 1040})   # A4 less the @page margins, at 96 dpi
                bar = pg.evaluate("getComputedStyle(document.querySelector('.bar')).display")
                self.assertEqual(bar, "none")
                clipped = pg.evaluate("""() => [...document.querySelectorAll('.cv *')].filter(e => {
                    const s = getComputedStyle(e);
                    return e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && s.overflowX !== 'visible'
                        || e.getBoundingClientRect().right > document.documentElement.clientWidth + 1;
                }).map(e => e.tagName + '.' + e.className)""")
                self.assertEqual(clipped, [], scheme)
                # every element that carries text, labels included, is set at 8.5 pt or more in print
                small = pg.evaluate("""() => [...document.body.querySelectorAll('*')].filter(e =>
                    [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())
                    && e.getClientRects().length).map(e => [e.tagName + '.' + e.className + ' ' +
                    e.textContent.trim().slice(0, 30), parseFloat(getComputedStyle(e).fontSize) * 0.75])
                    .filter(([, pt]) => pt < 8.49)""")   # px to pt (8.5 pt is 11.333 px: a rounding margin)
                self.assertEqual(small, [], scheme)
                # every element inside the page box, vertically too (A4 less the @page margins: 718 x 1040 px)
                out = pg.evaluate("""() => [...document.body.querySelectorAll('*')].filter(e => {
                    const r = e.getBoundingClientRect();
                    return r.width && r.height && (r.top + scrollY < -0.5 || r.bottom + scrollY > 1040.5
                        || r.left < -0.5 || r.right > 718.5);
                }).map(e => e.tagName + '.' + e.className)""")
                self.assertEqual(out, [], scheme)
                self.assertIn("Ada Fixture", pdf.decode("latin-1", "replace") + pg.content())
                self.assert_no_ink_on_the_page_box(pdf, scheme)
            b.close()

    def assert_no_ink_on_the_page_box(self, pdf, scheme):
        """Glyphs reach past their line boxes (the accent of CANÁRIO above a tight h1), so boxes alone cannot see a
        cut: the printed page itself is drawn, and no ink may touch the edge of the page box, where Chrome cuts."""
        try:
            import pypdfium2
        except ImportError:   # pragma: no cover
            self.skipTest("needs pypdfium2 to draw the PDF")
        img = pypdfium2.PdfDocument(pdf)[0].render(scale=2).to_pil().convert("L")
        w, h = img.size
        px = img.load()
        mx, my = round(13 / 25.4 * 144), round(11 / 25.4 * 144)   # @page margins at 144 dpi
        # the page box's first and last rows, one pixel in (the ground is drawn to the box edge). Its sides are not
        # read: the text is set flush to them on purpose (--pad: 0), and the box test above holds them
        edges = [(x, my + 1) for x in range(mx, w - mx)] + [(x, h - my - 2) for x in range(mx, w - mx)]
        ink = [p for p in edges if px[p] < 128]
        self.assertEqual(ink[:5], [], f"{scheme}: ink on the page box edge, cut by the printer")


if __name__ == "__main__":
    unittest.main()
