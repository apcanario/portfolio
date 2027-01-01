"""Row PF-37: the page of a project, /work/<id>/, made from content/pages/<id>.toml by tools/project.py. What a fast test can see: one page for each
file, its head, its links and the round of the next projects, the addresses of before, the switch of the repos, the screens, and that all of it
is there without a script. In Chromium: the technical details, the screens, the focus of the keyboard, and links that land under the bar.
That each text stands in its place, once, and nothing else on the page: tests/test_coverage.py. What is measured of the page: tests/test_sheet.py.

Standard library only: python3 -m unittest discover -s tests
"""
import functools
import html
import http.server
import pathlib
import re
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import check  # noqa: E402
import contrast  # noqa: E402
import coverage  # noqa: E402
import drawings  # noqa: E402
import gate  # noqa: E402
import pictures  # noqa: E402
import project  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _browser import CHROME, WIDTHS  # noqa: E402
from test_pages import build_in, make_root, read  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:   # pragma: no cover
    sync_playwright = None

SITE = build.load_toml(ROOT / "site.toml")
PAGES = project.load(ROOT / "content")
SHOTS = ROOT / "content" / "pages" / "shots"


def main_of(text):
    return text[text.index("<main>"):text.index("</main>")]


def tags(text, name):
    """[{attribute: value}] of each `name` element of an HTML text."""
    tree = check.Tree()
    tree.feed(text)
    return [n.attrs for n in tree.root.walk() if n.tag == name]


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = pathlib.Path(tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)
        cls.html = {i: read(cls.out, f"work/{i}") for i in PAGES}
        cls.moved = [(path, to) for path, _, to in build.moved_addresses(SITE, build.load_projects(ROOT / "content", SITE), PAGES)]

    def lands(self, path, href):
        """(the file of the site that `href` of the page `path` leads to, its #anchor)."""
        u = urllib.parse.urlsplit(urllib.parse.urljoin(f"http://x/{path}", href))
        at = self.out / u.path.lstrip("/")
        return (at / "index.html" if at.is_dir() or u.path.endswith("/") else at), u.fragment

    def test_one_page_for_each_file_and_no_other(self):
        self.assertEqual(set(PAGES), {f.stem for f in (ROOT / "content" / "pages").glob("*.toml")})
        there = {f.parent.name for f in (self.out / "work").glob("*/index.html")}
        self.assertEqual(there, set(PAGES) | set(SITE["work"]["moved"]))
        for i, text in self.html.items():
            self.assertNotIn('http-equiv="refresh"', text, i)
            self.assertEqual(text.count("<h1"), 1, i)

    def test_a_new_page_asks_for_no_code(self):
        """Hard rule 1: a file of its own, and its place in the round, make a page, a tile and an address."""
        def add(content):
            text = (content / "pages" / "rlx.toml").read_text(encoding="utf-8")
            (content / "pages" / "new.toml").write_text(re.sub(r'(?m)^name = .*$', 'name = "A new one"', text), encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            _, out = build_in(tmp, content_edit=add)
            self.assertIn('<span class="as-is">A new one</span></h1>', read(out, "work/new"))
            self.assertIn('url=../../../work/new/"', read(out, "work/new/deep"))
            self.assertIn('<article id="p-new"><a href="new/">', read(out, "work"))

    def test_each_page_has_a_head_of_its_own(self):
        seen = {"title": set(), "description": set()}
        for i, text in self.html.items():
            head = text.split("</head>")[0]
            got = {"title": re.search(r"<title>(.*?)</title>", head).group(1), "description": re.search(r'<meta name="description" content="([^"]{20,})">', head).group(1)}
            for key, value in got.items():
                self.assertNotIn(value, seen[key], f"{i}: {key} {value!r} repeats")
                seen[key].add(value)
            self.assertIn(f'<link rel="canonical" href="{SITE["url"]}work/{i}/">', head)

    def test_no_two_landmarks_share_a_name(self):
        for i, text in self.html.items():
            names = re.findall(r'<(?:nav|aside|section|header|footer|main|form)\b[^>]*\baria-label="([^"]*)"', text)
            self.assertEqual(len(names), len(set(names)), f"{i}: {names}")

    # ---------------------------------------------------------------- the ways

    def test_every_link_leads_somewhere(self):
        for i, text in self.html.items():
            for a in tags(text, "a"):
                href = a["href"]
                with self.subTest(page=i, href=href):
                    if re.match(r"mailto:", href):
                        continue
                    if "://" in href:
                        self.assertTrue(href.startswith("https://"))
                        if "linkedin" not in href and href in main_of(text):   # the links of the page itself open beside it
                            self.assertEqual((a.get("target"), a.get("rel")), ("_blank", "noopener"))
                        continue
                    target, anchor = self.lands(f"work/{i}/", href)
                    self.assertTrue(target.is_file(), "a dead page")
                    self.assertNotIn('http-equiv="refresh"', target.read_text(encoding="utf-8"), "it leads to an address of before")
                    if anchor:
                        self.assertIn(f'id="{anchor}"', target.read_text(encoding="utf-8"))

    def test_the_button_is_the_way_to_the_app(self):
        for i, p in PAGES.items():
            go = re.findall(r'<a class="go" href="([^"]+)"[^>]*><span>(.*?)</span>', self.html[i])
            self.assertEqual(go, [(p["link"][0]["to"], build.inline(p["go"]))] if "go" in p else [], i)

    def test_the_next_projects_make_one_round(self):
        """From any page the way on leads through every project, and comes back. The parts of hikiteOS, the steps of its page, stand before the
        round: one leads to the other, and the last of them into it."""
        def way(i):
            seen = []
            while i not in seen:
                seen.append(i)
                i = PAGES[i]["next"]
            return seen, seen[seen.index(i):]
        ring = set(way(SITE["work"]["large"][0]["id"])[1])
        parts = [x["page"] for p in PAGES.values() for x in p["strategy"]["part"] if "page" in x]
        self.assertEqual(ring, set(PAGES) - set(parts))
        for i in PAGES:
            self.assertEqual(set(way(i)[1]), ring, i)
        for a, b in zip(parts, parts[1:]):
            self.assertEqual(PAGES[a]["next"], b)
        self.assertIn(PAGES[parts[-1]]["next"], ring)

    def test_every_way_in_lands_on_a_page(self):
        """The home and /work/ lead to the page of each project, and /work/ to every one that no other holds."""
        for path in ("", "work/"):
            found = {self.lands(path, a["href"])[0].parent.name for a in tags(main_of(read(self.out, path)), "a") if "://" not in a["href"]}
            self.assertLessEqual(found & {p.name for p in (self.out / "work").iterdir()}, set(PAGES), path)
            if path:
                inside = {i for v in SITE["work"]["inside"].values() for i in v}   # the page of the project that holds them leads to these
                self.assertEqual(found & set(PAGES), set(PAGES) - inside)

    def test_every_address_of_before_leads_to_its_page(self):
        want = {f"work/{i}/deep/": f"work/{i}/" for i in PAGES}
        for old, new in SITE["work"]["moved"].items():
            want |= {f"work/{old}/": f"work/{new}/", f"work/{old}/deep/": f"work/{new}/"}
        self.assertEqual({path: to for path, to in self.moved if path.startswith("work/")}, want)
        self.assertIn(("work/pipeline/deep/", "work/pipeline/"), self.moved)
        for path, to in self.moved:   # and those of /method/
            page, up = read(self.out, path), "../" * path.count("/")
            with self.subTest(path):
                self.assertIn(f'<meta http-equiv="refresh" content="0; url={up}{to}">', page)
                self.assertIn('<meta name="robots" content="noindex">', page)
                self.assertIn(f'<link rel="canonical" href="{SITE["url"]}{to}">', page)
                self.assertIn(f'<h1 class="display"><a href="{up}{to}">', page)
                target, _ = self.lands(path, up + to)
                self.assertNotIn('http-equiv="refresh"', target.read_text(encoding="utf-8"))

    def test_the_addresses_of_before_name_pages_that_are_there(self):
        self.assertLessEqual(set(build.moved_projects(SITE).values()), set(PAGES))
        self.assertLessEqual({x["id"] for x in [*SITE["work"]["large"], *SITE["work"]["tile"]]}, set(PAGES))
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(SystemExit, r"\[work.moved\]"):
            build_in(tmp, site_edit=lambda t: t.replace('suite = "hikite"', 'rlx = "hikite"', 1))

    def test_a_page_that_fails_its_check_takes_no_other_with_it(self):
        """tools/gate.py leaves it out before a deploy (README, hard rule 5). create is a step, a link and a next page of others; hikite is
        large on the home, a step's link and the place of an address of before."""
        with tempfile.TemporaryDirectory() as tmp:
            left = {}

            def spoil(content):
                for i in ("create", "hikite"):
                    f = content / "pages" / f"{i}.toml"
                    f.write_text("strange = 1\n" + f.read_text(encoding="utf-8"), encoding="utf-8")
                left["ids"] = [i for i, _, _ in gate.gate(content, pathlib.Path(tmp) / "left")]
            root = make_root(tmp)
            spoil(root / "content")
            out = root / "site"
            build.build(root=root, out=out)
            self.assertEqual(left["ids"], ["pages/create.toml, pages/hikite.toml"])
            there = {p.parent.name for p in (out / "work").glob("*/index.html")}
            self.assertEqual(there, set(PAGES) - {"create", "hikite"})
            for i in there:
                for a in tags(main_of(read(out, f"work/{i}")), "a"):
                    if not a["href"].startswith(("https://", "mailto:")):
                        self.assertTrue((out / "work" / i / a["href"] / "index.html").is_file(), f'{i}: {a["href"]}')
            for page in ("work", "."):
                self.assertNotRegex(main_of(read(out, page)), r'href="[^"]*(create|hikite)/"')

    def test_one_switch_takes_every_link_to_a_repo_away(self):
        code = "https://github.com/"
        self.assertTrue(any(code in main_of(t) for t in self.html.values()))
        with tempfile.TemporaryDirectory() as tmp:
            root, out = build_in(tmp, site_edit=lambda t: re.sub(r"(?m)^code = true", "code = false", t))
            for i, before in self.html.items():
                now = read(out, f"work/{i}")
                self.assertNotIn(code, now, i)
                self.assertEqual(re.sub(r'<a href="https://github\.com/[^>]*>.*?</a>', "", main_of(before)), main_of(now), i)   # and nothing else
            self.assertEqual([r for r in coverage.coverage(root, out) if r[2] in ("MISSING", "NO FIELD")], [])

    # ---------------------------------------------------------------- what is on it

    def test_the_screens(self):
        """Each screen of the file is on the page, in its order; it says what it shows, loads late, has its room before it is there, and two sizes."""
        for i, p in PAGES.items():
            images = tags(self.html[i], "img")
            self.assertEqual([x["src"] for x in images], [f"../shots/{s}.jpg" for s in project.shots_of(p)], i)
            for x, s in zip(images, project.shots_of(p)):
                with self.subTest(page=i, screen=s):
                    w, h = build.image_size(SHOTS / f"{s}.jpg")
                    self.assertEqual((x["loading"], x["width"], x["height"]), ("lazy", str(w), str(h)))
                    self.assertEqual(x["srcset"], f"../shots/small/{s}.jpg {project.SMALL}w, ../shots/{s}.jpg {w}w")
                    self.assertTrue(x["alt"].strip() and x["sizes"])
                    for at in ("", "small/"):
                        self.assertEqual((self.out / "work" / "shots" / at / f"{s}.jpg").read_bytes(), (SHOTS / at / f"{s}.jpg").read_bytes())
                    self.assertEqual(build.image_size(SHOTS / "small" / f"{s}.jpg")[0], project.SMALL)

    def test_each_project_has_one_drawing(self):
        """Row PF-38: in How it works, or where a page has no such part, in How it's built. It has two sizes, each with its name and what it shows for a
        reader who hears it, and no id stands twice on a page."""
        self.assertLessEqual(set(drawings.DRAWINGS), set(PAGES))   # a new project has none yet, and its page is whole
        for i, text in self.html.items():
            if i not in drawings.DRAWINGS:
                self.assertNotIn('class="drawing"', text, i)
                continue
            art = drawings.draw(i, PAGES[i]["name"])
            part = re.search(rf'<section class="[^"]*" id="{"works" if "works" in PAGES[i] else "built"}">(.*?)</section>', text, re.S)[1]
            self.assertEqual((text.count('<div class="drawing">'), part.count(art)), (1, 1), i)
            self.assertEqual(re.findall(r'<svg class="dr (\w+)" viewBox="0 0 (\d+) \d+" role="img"', art), [("dn", "362"), ("dw", "1328")], i)
            self.assertEqual(re.findall(r"<title [^>]*>(.*?)</title>", art), [html.escape(PAGES[i]["name"])] * 2)
            ids = re.findall(r'\sid="([^"]+)"', text)
            self.assertEqual(len(ids), len(set(ids)), i)
            for by in re.findall(r'aria-labelledby="([^"]+)"', art):
                self.assertLessEqual(set(by.split()), set(ids), i)
        self.assertEqual(drawings.draw("a-new-one", "A new one"), "")

    def test_the_page_is_whole_without_a_script(self):
        """The one script of the page opens the technical details on a computer; they are a native details that any reader opens, and closed in the file."""
        for i, text in self.html.items():
            main = main_of(text)
            self.assertEqual(re.findall(r"<script[^>]*>(.*?)</script>", main), ["if(innerWidth>767)document.currentScript.previousElementSibling.open=true"], i)
            self.assertRegex(main, r'<details class="tech"><summary>[^<]+</summary><dl>')
            self.assertEqual(main.count("<details"), 1, i)
            self.assertNotRegex(main, r"<[^>]*\shidden[\s>=]")

    def test_the_name_of_hikiteos_is_as_written(self):
        """Pedro, 30 Dec 2026: "exactly as is, lowercase is mandatory"."""
        said = [w for i in PAGES for _, texts in coverage.said(self.html[i]) for t in texts for w in re.findall(r"(?i)hikite\s*os", t)]
        self.assertEqual(set(said), {"hikiteOS"})
        self.assertEqual(PAGES["hikite"]["name"], "hikiteOS")


class Signs(unittest.TestCase):
    def test_the_word_of_a_step_is_read_on_its_colour(self):
        """It is a picture, and the title beside it is in ink; so 3 to one, on every colour of every page. The map lines behind it: tests/test_contrast.py."""
        for i, p in PAGES.items():
            for k, x in enumerate(p["strategy"]["part"]):
                if "glyph" in x:
                    colour = p["colours"][k % len(p["colours"])]
                    ink = re.search(r'fill="([^"]+)" text-anchor', pictures.sign(x["glyph"], x["word"], colour, k))[1]
                    self.assertGreaterEqual(contrast.ratio(ink.replace("#fff", "#ffffff"), colour), 3, f"{i}: {x['word']}")


class Shape(unittest.TestCase):
    """The build stops on a file of another shape and names what is wrong; tools/check.py says the same (tests/fixtures/check, project-*)."""

    def test_each_fault_is_named(self):
        page = {k: v for k, v in PAGES["rlx"].items() if k != "id"}
        self.assertEqual(project.faults(page, SHOTS.parent, PAGES), [])
        part, item = page["strategy"]["part"], page["screens"]["item"]
        for change, said in (({"why": {"title": "A"}}, "why.text is missing"), ({"colour": "x"}, "no key 'colour'"), ({"line": " "}, "line: empty"),
                             ({"colours": ["red"]}, "is no colour"), ({"ink": "blue"}, "ink is dark or light"), ({"ground": "red"}, "ground is"),
                             ({"strategy": {"text": "x", "part": [{**part[0], "glyph": "nope"}]}}, "no glyph 'nope'"),
                             ({"strategy": {"text": "x", "part": [{**part[0], "page": "esc"}]}}, "a glyph and its word, or a page"),
                             ({"screens": {**page["screens"], "item": [{**item[0], "shot": "nope"}]}}, "shots/nope.jpg does not exist"),
                             ({"built": {**page["built"], "plates": [["a", "b"]]}}, "no key 'plates'"),
                             ({"link": [{"text": "x", "to": "http://example.org/"}]}, "is not https"), ({"link": [{"text": "x", "to": "https://a.b/", "code": "c"}]}, "an address `to`, or `code`"),
                             ({"ethos": {"text": "See [this](http://example.org/)."}}, "is not https"), ({"ethos": {"text": "See [this](../nope/)."}}, "no page 'nope'"),
                             ({"next": "nope"}, "no page 'nope'")):
            with self.subTest(said):
                self.assertTrue(any(said in x for x in project.faults({**page, **change}, SHOTS.parent, PAGES)), project.faults({**page, **change}, SHOTS.parent, PAGES))
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(SystemExit, r"content/pages/rlx\.toml: next is missing"):
            shutil.copytree(ROOT / "content" / "pages", pathlib.Path(tmp) / "pages")
            f = pathlib.Path(tmp) / "pages" / "rlx.toml"
            f.write_text(re.sub(r"(?m)^next = .*\n", "", f.read_text(encoding="utf-8")), encoding="utf-8")
            project.load(tmp)


class ReadsAlone(unittest.TestCase):
    """Rows R3 and PF-37: the words of our own send a reader nowhere, and what a text of a page says that a stranger may not know is listed."""

    def test_our_own_words_need_nothing_else(self):
        for word in (*build.UI, *project.UI):
            self.assertIsNone(coverage.POINTERS.search(word), word)
            self.assertIsNone(coverage.CODES.search(word), word)

    def test_the_report_knows_its_words(self):
        """A backlog, packets, the vault, a branch, a pull request, a file, a hash are each reported; docs/BACKLOG.md is one file name, not the word
        backlog inside it. Plain words (A3, MP3, a version v2, Tone.js) pass."""
        text = ("Reads the backlog, stages packets, files the vault, works on a branch, merges a pull request, writes a Notes line, grades should-fix, "
                "see docs/BACKLOG.md, R12, session 4, head 3f9a2c1. A3 and MP3 export, Tone.js in v2.")
        self.assertEqual([(k, w) for k, w, _ in coverage.hits(text)],
                         [("backlog word", w) for w in ("backlog", "packets", "vault", "branch", "pull request", "Notes line", "should-fix")]
                         + [("file name", "docs/BACKLOG.md"), ("code", "R12"), ("code", "session 4"), ("hash", "3f9a2c1")])
        self.assertEqual([w for k, w, _ in coverage.hits("Done, see below.")], ["see below"])

    def test_the_report_names_the_line_and_the_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "content" / "pages"
            d.mkdir(parents=True)
            (d / "x.toml").write_text('name = "X"\ncolours = ["#3f9a2c1"]\n[why]\ntitle = "Good."\ntext = "Two rows, and docs/PLAN.md."\n[here]\ntext = ["Fine.", "In a bundle."]\n', encoding="utf-8")
            got = [(r["id"], r["line"], r["field"], r["kind"], r["words"]) for r in coverage.page_report(tmp)]
        self.assertEqual(got, [("x", 5, "why.text", "backlog word", "rows"), ("x", 5, "why.text", "file name", "docs/PLAN.md"), ("x", 7, "here.text[1]", "backlog word", "bundle")])


# ---------------------------------------------------------------- in Chromium

# A link to a part of a page, followed: its top is under the sticky bar and inside the screen. The page has its fonts and its pictures, as for a
# reader who has scrolled; the fragment is set as a click sets it.
LAND = """async ({frags, strip}) => {
  await document.fonts.ready;
  for (const i of document.images) i.loading = 'eager';
  await Promise.all([...document.images].map(i => i.decode().catch(() => null)));
  if (strip) { const s = document.createElement('style'); s.textContent = 'html { scroll-padding-top: 0 !important; }'; document.head.append(s); }
  const frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))), out = [];
  for (const frag of frags) {
    location.hash = ''; scrollTo(0, 0); await frame();
    location.hash = frag; await frame();
    const r = document.getElementById(decodeURIComponent(frag)).getBoundingClientRect(), bar = document.querySelector('.bar').getBoundingClientRect();
    if (r.top < bar.bottom - .5 || r.top >= innerHeight) out.push(`#${frag}: ${r.top.toFixed(1)}, the bar ends at ${bar.bottom.toFixed(1)}`);
  }
  return out;
}"""
# Every thing that takes the keyboard, one press of Tab after the other: a ring of 2 px or more, that no box cuts off.
FOCUS = """() => { const e = document.activeElement, s = getComputedStyle(e), r = e.getBoundingClientRect(), out = [];
  if (e === document.body) return null;
  const w = s.outlineStyle === 'none' ? 0 : parseFloat(s.outlineWidth), at = w + parseFloat(s.outlineOffset), name = `${e.tagName}.${e.className} "${e.textContent.trim().slice(0, 20)}"`;
  if (s.outlineStyle !== 'solid' || w < 2 || s.outlineColor === 'rgba(0, 0, 0, 0)') out.push(`${name}: no ring (${s.outline})`);
  for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) { const c = getComputedStyle(p), b = p.getBoundingClientRect();
    if (c.overflowX !== 'visible' && at > 0 && (r.left - at < b.left - .5 && r.right + at > b.right + .5)) out.push(`${name}: ${p.className} cuts its ring`); }
  return [name, out]; }"""


class InChromium(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = pathlib.Path(tmp.name) / "site"
        build.build(root=ROOT, out=cls.out)
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
        srv = type("Server", (http.server.ThreadingHTTPServer,), {"handle_error": lambda *a: None})(("127.0.0.1", 0), functools.partial(quiet, directory=str(cls.out)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        cls.addClassCleanup(srv.server_close)
        cls.addClassCleanup(srv.shutdown)
        cls.url = f"http://127.0.0.1:{srv.server_address[1]}/"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=CHROME)
        cls.addClassCleanup(cls.browser.close)

    def tab(self, width, height=900, **how):
        ctx = self.browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce", **how)
        self.addCleanup(ctx.close)
        return ctx.new_page()


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class Browser(InChromium):
    def test_the_technical_details_are_closed_on_a_phone_and_open_on_a_computer(self):
        for width, script, open_ in ((390, True, False), (767, True, False), (768, True, True), (1280, True, True), (390, False, False), (1280, False, False)):
            page = self.tab(width, java_script_enabled=script)
            for i in PAGES:
                page.goto(f"{self.url}work/{i}/")
                with self.subTest(page=i, width=width, script=script):
                    answer = page.locator(".tech dd").first
                    self.assertEqual(answer.is_visible(), open_)
                    page.locator(".tech > summary").click()   # native: with no script too
                    self.assertEqual(answer.is_visible(), not open_)

    def test_each_screen_is_whole_or_cut_at_its_foot_alone(self):
        """Row PF-13, on the new page: a screen in the row and in a pair has the shape of its file, and a hand's width on a phone. In a call the ground
        cuts it at the foot; nothing cuts a side of it. The pages of the smallest and the largest phone, and one width of each layout."""
        probe = """async () => { for (const i of document.images) i.loading = 'eager'; await Promise.all([...document.images].map(i => i.decode()));
          const out = []; for (const i of document.querySelectorAll('main img')) { const r = i.getBoundingClientRect(), g = i.closest('.ground').getBoundingClientRect(), row = !!i.closest('.flow'), name = i.getAttribute('src');
            if (Math.abs(r.height - r.width * i.getAttribute('height') / i.getAttribute('width')) > 4) out.push(`${name} is out of shape: ${r.width} x ${r.height}`);
            if (r.top < g.top - .5 || (!row && (r.left < g.left - .5 || r.right > g.right + .5))) out.push(`${name} is cut at a side`);
            if (!i.closest('.calls') && r.bottom > g.bottom + .5) out.push(`${name} is cut at its foot`);
            if (row && r.width < 180) out.push(`${name} is ${r.width} px wide`); }
          return [document.images.length, out]; }"""
        for width in (320, 390, 768, 1024, 1440):
            page = self.tab(width)
            for i, p in PAGES.items():
                page.goto(f"{self.url}work/{i}/")
                with self.subTest(page=i, width=width):
                    self.assertEqual(page.evaluate(probe), [len(project.shots_of(p)), []])

    def test_a_drawing_has_the_size_of_its_screen_and_moves_only_where_motion_is_wanted(self):
        probe = """() => [[...document.querySelectorAll('.dr')].filter(e => e.checkVisibility()).map(e => e.classList[1]),
          document.getAnimations().filter(a => a.effect.target.closest('.dr')).length, document.documentElement.scrollWidth - innerWidth]"""
        for motion in ("reduce", "no-preference"):
            for width in (320, 767, 1023, 1024, 1440):
                page = self.tab(width)
                page.emulate_media(reduced_motion=motion)
                for i in ("groovebox", "rdr", "esc", "vdo", "ram", "pipeline"):
                    page.goto(f"{self.url}work/{i}/")
                    with self.subTest(page=i, width=width, motion=motion):
                        shown, moving, over = page.evaluate(probe)
                        self.assertEqual((shown, over), (["dw" if width >= 1024 else "dn"], 0))
                        self.assertEqual(moving > 0, motion != "reduce" and i in ("groovebox", "rdr", "esc", "vdo"))

    def test_a_small_screen_loads_the_small_file_and_what_is_far_down_waits(self):
        page, got = self.tab(390, 844, device_scale_factor=1), []
        page.on("request", lambda r: got.append(r.url) if "/shots/" in r.url else None)
        page.goto(f"{self.url}work/hikite/")
        page.wait_for_load_state("networkidle")
        self.assertLess(len(got), len(project.shots_of(PAGES["hikite"])))
        page.evaluate("document.querySelector('.flow').scrollIntoView()")
        page.wait_for_timeout(300)
        self.assertTrue(got)
        self.assertEqual([u for u in got if "/shots/small/" not in u], [])

    def test_every_link_of_work_takes_the_focus(self):
        """Row PF-38: a link with display: contents has no box, so no key reaches it: the large project beside its text had one."""
        for width in (390, 768, 1440):
            page = self.tab(width)
            page.goto(f"{self.url}work/")
            with self.subTest(width=width):
                self.assertEqual(page.evaluate("""() => [...document.querySelectorAll('main a:not([tabindex="-1"])')].filter(a => { a.focus(); return document.activeElement !== a; }).map(a => a.getAttribute('href'))"""), [])

    def test_the_focus_of_the_keyboard_is_seen(self):
        for scheme, width in (("light", 390), ("dark", 390), ("light", 1280), ("dark", 1280)):
            page = self.tab(width, color_scheme=scheme)
            for i in ("hikite", "esc", "pipeline"):   # a gradient, light letters, the drawings
                page.goto(f"{self.url}work/{i}/")
                page.evaluate("document.querySelector('.tech').open = true")
                bad, seen = [], []
                for _ in range(60):
                    page.keyboard.press("Tab")
                    at = page.evaluate(FOCUS)
                    if at is None:
                        break
                    seen.append(at[0])
                    bad += at[1]
                with self.subTest(page=i, scheme=scheme, width=width):
                    self.assertTrue(any(x.startswith("OL.") for x in seen), "the row of the screens scrolls by keyboard")
                    self.assertTrue(any(x.startswith("SUMMARY.") for x in seen))
                    self.assertEqual(sorted(set(bad)), [])


@unittest.skipUnless(sync_playwright and CHROME, "needs Playwright and Chrome")
class Landing(InChromium):
    """R8 review: the bar is sticky, so a link to #anything landed with its target under it; html's scroll-padding-top (--bar-h + --s4) holds
    each target below. Every #fragment that a page of the site links is followed. A run with the padding stripped must fail, so the test can."""

    def targets(self):
        out = {}
        for f in sorted(self.out.rglob("index.html")):
            path = f.parent.relative_to(self.out).as_posix().removeprefix(".")
            if path.startswith("systems"):   # tests/test_switchboard.py
                continue
            for a in tags(f.read_text(encoding="utf-8"), "a"):
                u = urllib.parse.urlsplit(urllib.parse.urljoin(f"http://x/{path}/", a["href"]))
                if u.netloc == "x" and u.fragment and not u.path.startswith("/systems"):
                    out.setdefault(u.path.lstrip("/"), set()).add(u.fragment)
        out["work/hikite/"] = {"why", "strategy", "screens", "works", "built", "shaped", "here", "ethos", "next"}   # an address of a part, as a person may send it
        return out

    def land(self, width, strip=False):
        page, bad = self.tab(width, 800 if width > 800 else 915), []
        for path, frags in self.targets().items():
            page.goto(self.url + path)
            bad += [f"/{path}{x}" for x in page.evaluate(LAND, {"frags": sorted(frags), "strip": strip})]
        return bad

    def test_every_target_lands_below_the_bar(self):
        for w in (320, 412, 1280):
            with self.subTest(width=w):
                self.assertEqual(self.land(w), [])
                self.assertGreater(len(self.land(w, strip=True)), 5)   # the proof that it can fail

    def test_the_padding_clears_the_bar_at_every_width(self):
        for w in WIDTHS:
            page = self.tab(w)
            for path in ("", "method/", "about/", "cv/", "work/", "work/rstr/"):
                page.goto(self.url + path)
                bar, pad = page.evaluate("""async () => { await document.fonts.ready; return [document.querySelector('.bar').getBoundingClientRect().height,
                    parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)]; }""")
                self.assertAlmostEqual(pad, bar + 16, delta=0.5, msg=f"/{path} at {w}: bar {bar}, padding {pad}")


if __name__ == "__main__":
    unittest.main()
