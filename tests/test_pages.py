"""Row M1: /about/ and /cv/; row 113: /method/. Each page's content comes from the data (site.toml, cv.toml, the
projects' folders); a reference reaches no page before Pedro confirms it (H4); empty contact and no employer stay off the
page; /method/ is the texts of one case in the order of site.toml [method]; the CV has its print rules and prints on one A4 page.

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
import unittest.mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import _home  # noqa: E402
import build  # noqa: E402
import contrast  # noqa: E402
import coverage  # noqa: E402
import viz  # noqa: E402
from test_coverage import Texts, allowed, corpus_strings  # noqa: E402

PAGES = ("process/", "about/", "cv/")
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
                if lead and lead != "loop" and d.name != build.method_id(SITE):   # row 113: that case has no deep page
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
            for key in ("name", "role", "link", "text", "pull", "quote"):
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
            self.assertNotRegex(read(self.out, page).casefold(), r"coming soon|to come(?! from)|tbd|placeholder", page)


class Confirmed(unittest.TestCase):
    """The fixture: one confirmed reference. It shows in full on /about/, quoted on the home, named on /cv/. The layout is the
    one with a quote: the home that tells one story has none (row PF-36)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name, site_edit=lambda t: confirm_fixture(t).replace('layout = "story"', 'layout = "lead"'))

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

    def test_quote_not_in_text_stops_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "quote is not in its text"):
                build_in(tmp, site_edit=lambda t: t + FIXTURE_REF + 'quote = "…an invented line"\n')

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
        self.assertIn(f'<h1 class="display title">{build.thesis_html(a["headline"])}</h1>', self.html)   # row PF-36: his title is the headline
        self.assertEqual(a["headline"].replace("*", ""), CV["role"][0]["title"])
        for key in ("location", "education"):
            self.assertIn(build.inline(a[key]), self.html, key)
        ps = [p for p in a["bio"].split("\n\n") if p.strip()]
        self.assertEqual(len(ps), 2)   # row PF9: a blank line starts a paragraph
        for p in ps:
            self.assertIn(f'<p class="bio">{build.inline(p.strip())}</p>', self.html)
        self.assertEqual(build.bio_html({"bio": "One."}, "bio"), '<p class="bio">One.</p>')
        self.assertIn(f'href="{a["linkedin"]}"', self.html)
        for text in SITE["outside"].values():
            self.assertIn(build.inline(text), self.html)

    def test_the_photo_is_whole_named_and_light_on_a_phone(self):
        """Row PF-35. Both files come from tools/photo.py: one shape, no data of the camera (it can hold a place)."""
        photo = re.search(r'<picture class="portrait">.*?</picture>(?=\s*<div class="bio-text">)', self.html).group(0)
        size = {n: build.image_size(self.out / "about" / n) for n in ("pedro.jpg", "pedro-phone.jpg")}
        at = {n: f'width="{w}" height="{h}"' for n, (w, h) in size.items()}
        self.assertIn(f'<img src="pedro.jpg" alt="Pedro Canário" {at["pedro.jpg"]}>', photo)
        self.assertIn(f'<source media="(max-width: 1023px)" srcset="pedro-phone.jpg" {at["pedro-phone.jpg"]}>', photo)
        (w, h), (pw, ph) = size.values()
        self.assertLessEqual(abs(pw * h / w - ph), 1, "a new photo: python3 tools/photo.py <file> writes both")
        for n, most in (("pedro.jpg", 400_000), ("pedro-phone.jpg", 120_000)):
            data = (self.out / "about" / n).read_bytes()
            self.assertLess(len(data), most, n)
            self.assertNotIn(b"Exif", data, n)
            self.assertNotIn(b"http://ns.adobe.com", data, n)

    def test_without_the_photo_the_page_is_as_before(self):
        with tempfile.TemporaryDirectory() as tmp, unittest.mock.patch.object(build, "ROOT", pathlib.Path(tmp)):
            self.assertEqual(build.photo_html(SITE), "")

    def test_the_mail_address_stands_beside_linkedin_on_about_and_cv(self):
        a = SITE["about"]
        self.assertTrue(a["contact"])
        for path, url in (("about/", a["linkedin"]), ("cv/", CV["linkedin"])):
            links = re.search(r'<ul class="links">(?:(?!</ul>).)*linkedin(?:(?!</ul>).)*</ul>', read(self.out, path)).group(0)
            self.assertEqual(re.findall(r'href="([^"]*)"', links), [url, f'mailto:{a["contact"]}'], path)
            self.assertIn(f'>{a["contact"]}</a>', links)

    def test_empty_contact_is_left_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, site_edit=lambda t: t.replace(f'contact = "{SITE["about"]["contact"]}"', 'contact = ""'))
            for path in ("about/", "cv/"):
                self.assertNotIn("mailto:", read(out, path))
                self.assertIn("linkedin.com/in/", read(out, path))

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

    def test_each_reference_is_a_quote_that_opens_to_the_whole(self):
        """Row PF-36: four references in the order of `place`: words of the text, then who says them, then the whole text behind a press."""
        said = re.findall(r'<article class="said">.*?</article>', self.html, re.S)
        refs = sorted(SITE["references"], key=lambda r: r["place"])
        self.assertEqual(len(said), len(refs))
        for html, r in zip(said, refs):
            self.assertIn(r["quote"].strip("…"), " ".join(r["text"].split()))
            shown, whole = html.split("<details>")
            self.assertIn(f'<blockquote>{build.inline(r["quote"])}</blockquote>', shown)
            self.assertIn(f'<a href="{r["link"]}">{build.esc(r["name"])}</a></cite> <span class="role">{build.inline(r["role"])}</span>', shown)
            self.assertIn(f'<summary>Read the full reference</summary>{build.paras(r["text"])}</details>', whole)

    def test_no_list_of_the_repos_and_its_address_stays(self):
        """Row PF-36: the list is out; a link to /about/#repos still lands."""
        self.assertNotIn("github.com", self.html)
        self.assertIn('<span class="old" id="repos"></span>', self.html)



PF9B = ROOT / "docs" / "plans" / "pf9b"


class Method(unittest.TestCase):
    """Row 113: /method/ is one story, the texts of the case that site.toml [method] names, word for word and in that
    table's order, with at most five notes beside it. The case has no page of its own: its two addresses and each
    address of `moved` lead to /method/. No list of lessons, habits or beliefs, and no link from a sentence of a
    project's folder to the build."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)
        cls.html = read(cls.out, "method/")
        cls.conf = SITE["method"]
        cls.pid = cls.conf["case"]
        cls.projects = build.load_projects(ROOT / "content", SITE)
        cls.p = next(p for p in cls.projects if p["id"] == cls.pid)
        cls.text = coverage.norm(re.sub(r"<[^>]+>", " ", cls.html))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def said(self, value):
        return coverage.norm(re.sub(r"<[^>]+>", " ", build.inline(value)))

    def test_every_entry_is_the_folders_text_word_for_word(self):
        case = self.p["case"]
        paras = build.md_paragraphs(self.p)
        entries = [e for part in self.conf["part"] for e in part["body"]]
        self.assertEqual(len(entries), len(set(entries)), "no entry twice: the story says a thing once")
        for e in entries:
            how, path, para, sentence = build.METHOD_ITEM.fullmatch(e).groups()
            with self.subTest(entry=e):
                if how in ("figure", "drawing"):
                    self.assertIn(f'id="fig-{path}"', self.html)
                    caption = json.loads((self.p["dir"] / "diagrams" / f"{path}.json").read_text(encoding="utf-8"))["caption"]
                    fig = re.search(rf'<figure class="diagram" id="fig-{path}".*?</figure>', self.html, re.S).group(0)
                    self.assertEqual("<figcaption>" in fig, how == "figure")
                    if how == "figure":
                        self.assertIn(build.esc(caption), fig)
                    continue
                v = paras[int(para) - 1] if path == "case.md" else build.field(case, path)
                if sentence:
                    v = build.sentences(v)[int(sentence) - 1]
                for t in ([v] if isinstance(v, str) else
                          [v["title"], *([v["text"]] if v.get("text") else []), *(s["text"] for s in v.get("steps", [])), *v.get("points", [])]):
                    self.assertIn(self.said(t), self.text)

    def test_the_parts_in_the_order_of_site_toml(self):
        ids = re.findall(r'<section class="band story part" id="([\w-]+)"><h2 class="say">(.*?)</h2>', self.html)
        self.assertEqual([i for i, _ in ids], [part["id"] for part in self.conf["part"]])
        for (_, head), part in zip(ids, self.conf["part"]):
            self.assertEqual(head, build.esc(part["label"]) if "label" in part else build.inline(build.field(self.p["case"], part["title"])))
        self.assertNotIn('class="argument"', self.html)   # row HUB: the opening is on /process/ (tests/test_process.py), and said once

    def test_a_fold_is_closed_and_its_title_is_in_sight(self):
        for e in (e for part in self.conf["part"] for e in part["body"] if e.startswith("fold ")):
            v = build.field(self.p["case"], e.split()[1])
            self.assertRegex(self.html, r'<details class="early call" id="[\w-]+"><summary><h3 class="cap">'
                             + re.escape(build.inline(v["title"])) + "</h3></summary><p>" + re.escape(build.inline(v["text"])) + "</p></details>")

    def test_the_notes(self):
        notes = self.conf["note"]
        self.assertLessEqual(len(notes), 5)
        asides = re.findall(r'<aside class="note">(.*?)</aside>', self.html, re.S)
        self.assertEqual(len(asides), len(notes))
        by_id = {p["id"]: p for p in self.projects}
        for x, got in zip(sorted(notes, key=lambda x: self.html.index(build.inline(x["text"]))), asides):
            self.assertEqual(got, f'<p>{build.inline(x["text"])}</p><p class="from"><span class="label">From</span> '
                             f'<a href="../work/{x["from"]}/" data-from="{x["from"]}">{build.esc(build.name_of(by_id[x["from"]]))}</a>'
                             f' <span class="kind">{build.esc(by_id[x["from"]]["case"]["kind"])}</span></p>')
            self.assertNotRegex(got, r"<h\d|\d\d?\.|<li")   # a remark: no head, no number, no list
            self.assertTrue((self.out / "work" / x["from"] / "index.html").is_file())
        # each stands in the .beside of its entry, after it
        for block in re.findall(r'<div class="beside">(.*?)</aside></div>', self.html, re.S):
            self.assertRegex(block, r'^(?:<p>|<figure )')
        self.assertEqual(self.html.count('<div class="beside">'), len({x["beside"] for x in notes}))
        for word in ("belief", "principle", "habit", "rule of", "lesson"):
            self.assertNotIn(f">{word}", re.sub(r"<p>.*?</p>", "", self.html.casefold()))

    def test_a_sixth_note_or_a_note_beside_nothing_stops_the_build(self):
        one = '\n[[method.note]]\ntext = "A remark."\nfrom = "rlx"\nbeside = "%s"\n'
        for add, msg in ((one % "why" * (6 - len(self.conf["note"])), "at most five"), (one % "outcome.evidence", "is not one entry"),
                         (one.replace('"rlx"', '"nope"') % "why", "not a project")):
            with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(SystemExit, msg):
                build_in(tmp, site_edit=lambda t, a=add: t.replace("\n# /systems/<id>/ (row G3)", a + "\n# /systems/<id>/ (row G3)"))

    def test_an_entry_that_names_nothing_stops_the_build(self):
        for bad in ("outcome.evidence", "figure nope", "case.md 99", "why sentence 9", "fold why"):
            with tempfile.TemporaryDirectory() as tmp, self.assertRaises(SystemExit):
                build_in(tmp, site_edit=lambda t, b=bad: t.replace('body = ["why", ', f'body = ["{b}", '))

    def test_no_list_of_lessons_habits_or_beliefs(self):
        for key in ("lessons", "habits", "beliefs", "method_loop", "method_figure", "method_note"):
            self.assertNotIn(key, SITE)
        for mark in ('id="habits"', 'id="lessons"', 'id="side-by-side"', 'id="loop"', 'class="habits', "<table", "<ol"):
            self.assertNotIn(mark, self.html)
        self.assertNotIn("beliefs/", "".join(read(self.out, p) for p in ("", "about/", "cv/", "method/")))

    def test_the_addresses_of_before_lead_to_method(self):
        moved = build.moved_addresses(SITE, self.projects)
        self.assertEqual(moved, [f"work/{self.pid}/", f"work/{self.pid}/deep/", *self.conf["moved"]])
        self.assertIn("beliefs/", moved)
        for path in moved:
            page = read(self.out, path)
            up = "../" * path.count("/")
            self.assertIn(f'<meta http-equiv="refresh" content="0; url={up}method/">', page, path)
            self.assertIn(f'<a href="{up}method/">Method</a>', page, path)
            self.assertIn(f'<link rel="canonical" href="{SITE["url"]}method/">', page, path)
            self.assertTrue((self.out / path / up / "method" / "index.html").resolve().is_file(), path)
            self.assertEqual((self.out / path / up).resolve(), self.out.resolve(), path)

    def test_the_case_is_reached_from_the_home_and_from_the_list_of_work(self):
        work = read(self.out, "work/")   # row HOME-HUB: the list of all projects
        self.assertRegex(work, rf'<article id="p-{self.pid}"><a href="\.\./method/">')
        self.assertIn('href="method/"', read(self.out))
        for page in (work, read(self.out)):
            self.assertNotIn(f'work/{self.pid}/"', page)
        pages = [p for p in self.projects if p["page"]]
        n = pages.index(self.p)
        for q, rel in ((pages[n - 1], "next"), (pages[n + 1], "prev")):
            for deep, up in (("", "../../"), ("deep/", "../../../")):
                page = read(self.out, f"work/{q['id']}/{deep}")
                self.assertIn(f'<a class="{rel}" rel="{rel}" href="{up}method/">', page, (q["id"], deep))
        self.assertIn('<a href="../systems/">Design systems</a>', self.html)

    def test_no_link_of_any_page_is_dead(self):
        import library   # build.main() writes this folder, build.build() does not (row PF-10)
        self.addCleanup(shutil.rmtree, library.write(self.out, build))
        for f in self.out.rglob("index.html"):
            for href in re.findall(r'<a\b[^>]*\bhref="([^"#:?]+)(?:[#?][^"]*)?"', f.read_text(encoding="utf-8")):
                target = (f.parent / href).resolve()
                self.assertTrue((target / "index.html").is_file() or target.is_file(), f"{f.relative_to(self.out)}: {href}")

    def test_a_changed_sentence_in_a_project_does_not_stop_the_build(self):
        """Rows 105 and 113: no page quotes a project's folder under a check any more. The three folders of
        docs/plans/pf9b/ whose new texts took out a sentence that a habit quoted (groovebox, rlx, wado-ryu) go into a
        copy of content/: the site builds, and /method/ is the same page. A folder that is in its project by now (rlx since
        24 December 2026) is the same as its copy there, so a sentence of it is changed here."""
        ids = ("groovebox", "rlx", "wado-ryu")

        def put(content):
            for pid in ids:
                f = content / pid / "case.toml"
                before = f.read_text(encoding="utf-8")
                shutil.copytree(PF9B / pid, content / pid, dirs_exist_ok=True)
                if f.read_text(encoding="utf-8") == before:
                    f.write_text(re.sub(r'(?m)^learned = "', 'learned = "Another sentence. ', before, count=1), encoding="utf-8")
                self.assertNotEqual(f.read_text(encoding="utf-8"), before)
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, content_edit=put)
            self.assertEqual(read(out, "method/"), self.html)
            for pid in ids:
                self.assertTrue((out / "work" / pid / "deep" / "index.html").is_file())

    def test_without_the_table_no_method_page_and_the_case_has_its_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, site_edit=_home.no_method)
            self.assertFalse((out / "method").exists())
            self.assertFalse((out / "beliefs").exists())
            self.assertFalse((out / "process").exists())   # row HUB: its opening is a text of that case
            for gone in ("method/", "process/"):
                self.assertNotIn(gone, re.search(r'<nav class="bar-nav".*?</nav>', read(out)).group(0))
            self.assertIn('<nav class="band tabs"', read(out, f"work/{self.pid}/"))
            self.assertIn('id="early"', read(out, f"work/{self.pid}/deep/"))
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(SystemExit, "no project with a case.toml"):
            build_in(tmp, site_edit=lambda t: t.replace('case = "pipeline"', 'case = "nope"'))

    def test_the_wires_move_only_when_motion_is_welcome(self):
        css = THEME
        rule = ".part .viz .wire { stroke-dasharray: 6 4; animation: wire-run"
        self.assertEqual(css.count("animation: wire-run"), 1)
        block = css[css.rindex("@media", 0, css.index(rule)):css.index(rule)]
        self.assertIn("(prefers-reduced-motion: no-preference)", block)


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
        tiles = re.findall(r"<article.*?</article>", read(self.out, "work/"), re.S)
        self.assertTrue(tiles)
        for tile in tiles:
            self.assertNotIn("cv/", tile)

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
        self.assertIn('<nav class="bar-nav" aria-label="Pages"><a href="./process/">Process</a>', read(self.out))

    def test_no_external_request(self):
        for path in PAGES:
            html = read(self.out, path)
            fetched = re.findall(r'<(?:script|img)\b[^>]*\bsrc="([^"]+)"', html) + \
                re.findall(r'<link\b(?![^>]*rel="canonical")[^>]*\bhref="([^"]+)"', html)
            self.assertTrue(fetched)
            for url in fetched:
                self.assertNotRegex(url, r"^(https?:)?//", f"{path}: {url}")

    def test_every_text_node_is_accounted_for(self):
        parts = list(corpus_strings(SITE)) + list(corpus_strings(CV))
        for d in (self.root / "content").iterdir():
            if (d / "case.toml").exists():
                parts += corpus_strings(tomllib.loads((d / "case.toml").read_text(encoding="utf-8")))
            if (d / "facts.json").exists():
                parts += corpus_strings(json.loads((d / "facts.json").read_text(encoding="utf-8")))
            for f in sorted((d / "diagrams").glob("*.json")) if (d / "diagrams").is_dir() else []:   # row 113: /method/ draws its case's
                parts += corpus_strings(json.loads(f.read_text(encoding="utf-8")))
            if (d / "case.md").exists():
                parts.append((d / "case.md").read_text(encoding="utf-8"))
            parts.append(d.name)
        text = "\n".join(coverage.plain(p) for p in parts)
        ui = {coverage.norm(s) for s in build.UI} | {coverage.norm(w) for w in viz.UI_WORDS}
        ui.add(coverage.norm(SITE["title"]))
        ui |= {coverage.norm(build.short({"id": d.name, "case": {}})) for d in (self.root / "content").iterdir()}
        for path in PAGES:
            p = Texts()
            p.feed(read(self.out, path))
            bad = [n for _, n in p.out if not allowed(n, text, ui)]
            self.assertEqual(bad, [], path)

    def test_site_coverage_none_missing(self):
        rows = coverage.site_rows(self.root, self.out)
        self.assertEqual([r for r in rows if r[2] == "MISSING"], [])
        fields = {r[1] for r in rows}
        for f in ("about.bio", "method.note[0].text", "summary", "role[0].title", "certificate[0].name"):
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
                self.assertIn(b"mailto:" + SITE["about"]["contact"].encode(), pdf, scheme)   # printed, and still a link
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
