"""Tests for tools/build.py: the markdown subset, content folders as data, no network.

Standard library only: python3 -m unittest discover -s tests (pytest runs them too).
"""
import pathlib
import re
import shutil
import socket
import sys
import tempfile
import types
import unittest
from html.parser import HTMLParser
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _home  # noqa: E402


def misplaced_summary_root(dest):
    """A copy of the repo (no site/, tests/ or .git) whose content/rlx/case.toml has its top-level `summary` moved
    under [method], the misplacement build.py warns about and coverage.py counts as a data defect."""
    shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns("site", "tests", ".git", "__pycache__", "reference"))
    case = dest / "content" / "rlx" / "case.toml"
    text = case.read_text(encoding="utf-8")
    m = re.search(r'(?m)^summary = .*\n', text)
    assert m and text.index("[method]") > m.start(), "fixture: rlx summary is expected at the top level"
    text = text[:m.start()] + text[m.end():]
    text = text.replace("[method]\n", "[method]\n" + m.group(0), 1)
    case.write_text(text, encoding="utf-8")
    return dest

VOID = {"img", "br", "hr", "meta", "link", "input"}


def well_formed(html):
    """True if every opened element is closed in order."""
    stack, ok = [], [True]

    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag not in VOID:
                stack.append(tag)

        def handle_endtag(self, tag):
            if not stack or stack.pop() != tag:
                ok[0] = False

    P().feed(html)
    return ok[0] and not stack


def without_home_terrain():
    """For a set of projects the terrain cache does not hold: laying it out takes minutes, and the test does not read it."""
    return mock.patch.object(build.hook("topo"), "home_terrain", lambda projects: "")


class TempDir(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def make_root(self, url=True, old=False):
        """A copy of what the build reads: site.toml, content/, templates/, design/. `old`: with the home as it was
        before row PF9 (tests/fixtures/home/off.toml)."""
        root = self.tmp / "repo"
        root.mkdir()
        text = (ROOT / "site.toml").read_text(encoding="utf-8")
        if not url:
            text = re.sub(r"(?m)^url\s*=.*\n", "", text)
        (root / "site.toml").write_text(_home.off_site(text) if old else text, encoding="utf-8")
        for d in ("content", "templates", "design"):
            shutil.copytree(ROOT / d, root / d)
        return root


# ---------------------------------------------------------------- markdown subset

class Markdown(unittest.TestCase):
    def test_headings_and_paragraphs(self):
        html = build.render("## Problem\n\nOne line\nand its continuation.\n\n### A card\n\nNext.")
        self.assertIn('<h2 id="problem">Problem</h2>', html)
        self.assertIn('<h3 id="a-card">A card</h3>', html)
        self.assertIn("<p>One line and its continuation.</p>", html)
        self.assertIn("<p>Next.</p>", html)

    def test_lists(self):
        html = build.render("- one\n- **two**\n\n1. first\n2. second")
        self.assertIn("<ul><li>one</li><li><strong>two</strong></li></ul>", html)
        self.assertIn("<ol><li>first</li><li>second</li></ol>", html)

    def test_table(self):
        html = build.render("| A | B |\n|---|---|\n| 1 | *x* |\n| 2 | `y` |")
        self.assertIn("<thead><tr><th>A</th><th>B</th></tr></thead>", html)
        self.assertIn('<tr><td data-label="1">1</td><td data-label="B">2</td></tr>'.replace("1\">1", "A\">1")
                      .replace("2</td></tr>", "<em>x</em></td></tr>"), html)
        self.assertIn('<tr><td data-label="A">2</td><td data-label="B"><code>y</code></td></tr>', html)

    def test_table_cells_name_their_column(self):
        """Every body cell carries its header's plain text as data-label (theme.css stacks rows on a phone under it),
        escaped; the head stays a real <thead>."""
        html = build.render('| **What** changed | Why "now" |\n|---|---|\n| a | b |')
        self.assertIn('<td data-label="What changed">a</td><td data-label="Why &quot;now&quot;">b</td>', html)
        self.assertIn("<thead><tr><th><strong>What</strong> changed</th>", html)

    def test_quote_with_attribution(self):
        html = build.render('> "Just do it."\n> -- me, 4 Nov')
        self.assertIn("<blockquote><p>&quot;Just do it.&quot;</p><footer>me, 4 Nov</footer></blockquote>", html)
        self.assertEqual(build.render("> No one said it."), "<blockquote><p>No one said it.</p></blockquote>")

    def test_inline_marks_and_links(self):
        html = build.render("A **bold** and *italic* word, `a<b>` and [a link](https://example.org/x?a=1&b=2).")
        self.assertIn("<strong>bold</strong>", html)
        self.assertIn("<em>italic</em>", html)
        self.assertIn("<code>a&lt;b&gt;</code>", html)
        self.assertIn('<a href="https://example.org/x?a=1&amp;b=2">a link</a>', html)

    def test_no_html_passes(self):
        html = build.render('<script>alert(1)</script> and [x](javascript:alert(1))')
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn('href="javascript', html)

    def test_consecutive_images_make_one_gallery(self):
        md = ('![Hub](shots/hub.png "Hub | Two cards. No text.")\n'
              '![Teaser](shots/t.png "Teaser | It said \\"whispering\\".")\n'
              "\n![Alone](shots/a.png)")
        html = build.render(md)
        self.assertEqual(html.count('<div class="gallery" role="group" aria-label="Gallery" tabindex="0">'), 2)
        # each strip has its cue before it (theme.css shows it only where the strip is wider than the screen)
        self.assertEqual(html.count('<p class="gallery-cue" aria-hidden="true">Scroll</p><div class="gallery"'), 2)
        self.assertIn("Scroll", build.UI)
        first = html.split("</div>")[0]
        self.assertEqual(first.count("<figure>"), 2)
        self.assertIn('<img src="shots/hub.png" alt="Hub" loading="lazy">', first)
        self.assertIn('<span class="label">Hub</span> <span class="caption">Two cards. No text.</span>', first)
        self.assertIn("It said &quot;whispering&quot;.", first)
        self.assertIn('<img src="shots/a.png" alt="Alone" loading="lazy"></figure>', html)

    def test_a_fence_is_code_and_never_read(self):
        self.assertEqual(build.render("Before.\n\n```\n**a** <b>\n```\n\nAfter."), "<p>Before.</p>\n<pre><code>**a** &lt;b&gt;</code></pre>\n<p>After.</p>")

    # review findings, F1

    def test_star_in_url_survives_emphasis(self):
        html = build.inline("see [a](https://e.org/*x*/y) and [b](https://e.org/**z**)")
        self.assertIn('<a href="https://e.org/*x*/y">a</a>', html)
        self.assertIn('<a href="https://e.org/**z**">b</a>', html)
        self.assertNotIn("<em>", html)
        self.assertNotIn("<strong>", html)

    def test_star_in_code_survives_emphasis(self):
        self.assertEqual(build.inline("`a*b*c` and *d*"), "<code>a*b*c</code> and <em>d</em>")

    def test_url_with_balanced_parentheses(self):
        html = build.inline("[Foo](https://en.wikipedia.org/wiki/Foo_(bar)) after")
        self.assertIn('<a href="https://en.wikipedia.org/wiki/Foo_(bar)">Foo</a> after', html)

    def test_emphasis_never_crosses_a_link(self):
        for text in ("*a [b* c](https://e.org) d*", "**a [b** c](https://e.org)", "[x *y](https://e.org) z*",
                     "**a *b** c*", "*a **b* c**", "*a `b* c` d*"):
            html = build.inline(text)
            self.assertTrue(well_formed(html), f"{text!r} -> {html!r}")

    def test_emphasis_inside_link_text_and_around_a_link(self):
        self.assertEqual(build.inline("[*x*](https://e.org)"), '<a href="https://e.org"><em>x</em></a>')
        self.assertEqual(build.inline("**see [x](https://e.org)**"),
                         '<strong>see <a href="https://e.org">x</a></strong>')

    def test_a_literal_placeholder_does_not_crash(self):
        for text in ("a \x000\x00 b", "`c` \x005\x00", "\x00"):
            html = build.inline(text)
            self.assertNotIn("\x00", html)
        self.assertNotIn("\x00", build.render("x \x000\x00\n\n```\n\x00\n```"))

    def test_an_unclosed_fence_stops_with_file_and_line(self):
        md = "## A\n\ntext\n\n```diagram\nia\n"
        for stop in (build.render, build.check_fences):
            with self.assertRaises(ValueError) as e:
                stop(md, source="content/x/case.md")
            self.assertIn("content/x/case.md:5", str(e.exception))
        build.check_fences("```\na\n```\n\n```diagram\nloop\n```\n")

    def test_an_indented_h2_is_not_a_heading(self):
        md = "## Real\n\n  ## indented\n\ntext"
        self.assertNotIn('<h2 id="indented">', build.render(md))
        self.assertIn("<p>## indented</p>", build.render(md))


# ---------------------------------------------------------------- content is data

class ContentIsData(TempDir):
    def test_copying_a_folder_and_a_page_adds_a_page_and_a_home_row(self):
        root = self.make_root(old=True)
        with without_home_terrain():
            before = build.build(root=root, out=self.tmp / "a")
        shutil.copytree(root / "content" / "rlx", root / "content" / "rlx-copy")
        shutil.copyfile(root / "content" / "pages" / "rlx.toml", root / "content" / "pages" / "rlx-copy.toml")
        facts = root / "content" / "rlx-copy" / "facts.json"   # begun before the home's Pace window, whose count is Pedro's text
        facts.write_text(re.sub(r'("first_commit": ")\d{4}', r"\g<1>2020", facts.read_text(encoding="utf-8")), encoding="utf-8")
        with without_home_terrain():
            after = build.build(root=root, out=self.tmp / "b")
        self.assertEqual(len(after), len(before) + 2)   # its page, and the address that leads to it (row PF-37)
        self.assertTrue((self.tmp / "b" / "work" / "rlx-copy" / "index.html").exists())
        self.assertTrue((self.tmp / "b" / "work" / "rlx-copy" / "deep" / "index.html").exists())
        self.assertTrue((self.tmp / "b" / "work" / "rlx-copy" / "shots" / "hub.png").exists())
        home = (self.tmp / "b" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="work/rlx-copy/"', home)
        # not in site.toml's featured: it sits in the shorter list below
        more = home.split('<ul class="projects follow">', 1)[1]   # row S4: the following projects' own list
        self.assertIn('id="p-rlx-copy"', more)

    def test_a_project_without_a_page_stands_on_the_older_homes_with_no_link(self):
        root = self.make_root(old=True)
        shutil.copytree(root / "content" / "rlx", root / "content" / "rlx-copy")
        with without_home_terrain(), mock.patch.object(build, "pace_band", lambda *a: ""):
            build.build(root=root, out=self.tmp / "s")
        row = re.search(r'<li class="[^"]*pending" id="p-rlx-copy">.*?</li>', (self.tmp / "s" / "index.html").read_text(encoding="utf-8"), re.S).group(0)
        self.assertNotIn("work/", row)
        self.assertFalse((self.tmp / "s" / "work" / "rlx-copy" / "index.html").exists())

    def test_home_and_work_follow_the_order_of_the_table(self):
        root = self.make_root()
        build.build(root=root, out=self.tmp / "s")
        site = build.load_toml(root / "site.toml")
        large = [x["id"] for x in site["work"]["large"]]
        self.assertGreater(len(large), 1)
        there = [i for i in large if (root / "content" / i / "case.toml").exists()]
        banner = site["work"]["family"]["id"]   # /work/ has it first, in a section of its own (row PF-38)
        for path, want in (("index.html", there), ("work/index.html", [i for i in there if i != banner])):
            page = (self.tmp / "s" / path).read_text(encoding="utf-8")
            rest = page[page.index('<div class="duo">'):]
            self.assertEqual(re.findall(r'<article id="p-([\w-]+)">', rest)[:len(want)], want, path)

    def test_a_folder_without_case_toml_makes_no_page(self):
        root = self.make_root()
        (root / "content" / "facts-only").mkdir()
        (root / "content" / "facts-only" / "facts.json").write_text('{"commits": 3}', encoding="utf-8")
        with without_home_terrain():
            build.build(root=root, out=self.tmp / "s")
        self.assertFalse((self.tmp / "s" / "work" / "facts-only").exists())

    def test_an_unclosed_fence_stops_the_build(self):
        """In the texts that a page is made of: the case of /method/ and a post. Another folder is tools/check.py's to hold (md.*)."""
        for rel in ("pipeline/case.md", "blog/three-days-in-december.md"):
            f = (self.tmp / "repo" if (self.tmp / "repo").exists() else self.make_root()) / "content" / rel
            text = f.read_text(encoding="utf-8")
            f.write_text(text + "\n```\nnever closed\n", encoding="utf-8")
            with self.subTest(rel), self.assertRaises(ValueError) as e:
                build.build(root=self.tmp / "repo", out=self.tmp / "s")
            self.assertIn(f"{rel}:{text.count(chr(10)) + 2}", str(e.exception).replace("\\", "/"))
            f.write_text(text, encoding="utf-8")

    def test_hooks_are_used_when_present(self):
        topo = types.SimpleNamespace(
            home_terrain=lambda projects: "<svg id=home>" + ",".join(p["id"] for p in projects) + "</svg>",
            case_terrain=lambda pid: f"<svg id=case-{pid}></svg>")
        viz = types.SimpleNamespace(render=lambda name, data, mode="full": f"<svg id=viz-{name}>{data['kind']}</svg>")
        real = {name: build.hook(name) for name in ("process", "pictures", "project")}   # rows HUB, PF-36 and PF-37: drawn as they are
        with mock.patch.object(build, "hook", lambda name: {"topo": topo, "viz": viz, "route": None, "ridge": None, **real}[name]):
            build.build(root=ROOT, out=self.tmp / "s")
            site = build.load_toml(ROOT / "site.toml")   # row PF-36: the terrain of all projects is on the home of layout "lead"
            site["home"]["layout"] = "lead"
            home = build.home(site, build.load_projects(ROOT / "content", site), topo)
        self.assertIn("<svg id=home>", home)
        self.assertIn("rlx", home.split("<svg id=home>")[1].split("</svg>")[0])
        self.assertIn("<svg id=viz-loop>loop</svg>", (self.tmp / "s" / "method" / "index.html").read_text(encoding="utf-8"))
        self.assertIn("<svg id=case-page:about></svg>", (self.tmp / "s" / "about" / "index.html").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- share tags

class ShareTags(TempDir):
    def test_og_image_and_url_are_absolute(self):
        root = self.make_root()
        base = build.load_toml(root / "site.toml")["url"]
        self.assertTrue(base.startswith("https://"))
        build.build(root=root, out=self.tmp / "s")
        for rel, path in (("index.html", ""), ("work/rlx/index.html", "work/rlx/"), ("work/vdo/index.html", "work/vdo/")):   # vdo has no link picture: its first screen
            page = (self.tmp / "s" / rel).read_text(encoding="utf-8")
            images = re.findall(r'<meta property="og:image" content="([^"]+)"', page)
            self.assertEqual(len(images), 1, rel)
            self.assertTrue(images[0].startswith(base), images[0])
            target = self.tmp / "s" / images[0][len(base):]
            self.assertTrue(target.exists(), target)
            self.assertIn(f'<meta property="og:url" content="{base}{path}">', page)

    def test_no_url_means_no_og_image(self):
        root = self.make_root(url=False)
        build.build(root=root, out=self.tmp / "s")
        for rel in ("index.html", "work/rlx/index.html", "work/vdo/index.html"):
            page = (self.tmp / "s" / rel).read_text(encoding="utf-8")
            self.assertNotIn("og:image", page)
            self.assertNotIn("og:url", page)


# ---------------------------------------------------------------- no network

class NoNetwork(TempDir):
    def test_build_makes_no_network_request(self):
        calls = []

        def refuse(*args, **kwargs):
            calls.append(args)
            raise AssertionError("the build tried to reach the network")

        with mock.patch.object(socket.socket, "connect", refuse), \
                mock.patch.object(socket.socket, "connect_ex", refuse), \
                mock.patch.object(socket, "create_connection", refuse), \
                mock.patch.object(socket, "getaddrinfo", refuse):
            written = build.build(root=ROOT, out=self.tmp / "site")
        self.assertTrue(written)
        self.assertEqual(calls, [])


# ---------------------------------------------------------------- row C1 fixes

def headings(page):
    return [int(n) for n in re.findall(r"<h([1-6])\b", page)]


class C1Fixes(TempDir):
    def test_http_link_or_evidence_stops_the_build(self):
        """In the case of /method/. A page of a project: tests/test_project.py, Shape; any other folder: tools/check.py, link.https."""
        root = self.make_root()
        f = root / "content" / "pipeline" / "case.toml"
        text = f.read_text(encoding="utf-8")
        for old, new, key in (('toolkit = "https://', 'toolkit = "http://', "links.toolkit"),
                              ("[links]\n", '[[evidence]]\nlabel = "Plan"\nurl = "http://example.org"\n\n[links]\n', "evidence[0].url")):
            self.assertIn(old, text)
            f.write_text(text.replace(old, new, 1), encoding="utf-8")
            with self.assertRaises(ValueError) as e:
                build.build(root=root, out=self.tmp / "s")
            self.assertIn(key, str(e.exception))
            self.assertIn("case.toml", str(e.exception))

    def test_one_h1_then_h2s_on_every_page(self):
        build.build(root=ROOT, out=self.tmp / "s")
        for page in sorted((self.tmp / "s").rglob("index.html")):
            # row PF10: a <template> is the grid of a look, whose tiles come between the captions, which are the h2s
            levels = headings(re.sub(r"<template.*?</template>", "", page.read_text(encoding="utf-8"), flags=re.S))
            self.assertEqual(levels[0], 1, page)
            self.assertEqual(levels.count(1), 1, page)
            for a, b in zip(levels, levels[1:]):
                self.assertLessEqual(b, a + 1, f"{page}: h{a} then h{b}")

    def test_misplaced_summary_warns_with_file_and_key(self):
        # a fixture: a copy of the repo whose rlx case.toml has `summary` written under [method] (the real one no
        # longer does, since F3's X3 fix)
        import contextlib
        import io
        root = misplaced_summary_root(self.tmp / "root")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            build.build(root=root, out=self.tmp / "s")
        text = err.getvalue().replace("\\", "/")
        self.assertIn("warning:", text)
        self.assertIn("content/rlx/case.toml", text)
        self.assertIn("`summary` is under [method]", text)

    def test_codes_follow_the_display_order(self):
        site = build.load_toml(ROOT / "site.toml")
        projects = build.load_projects(ROOT / "content", site)
        ids = [p["id"] for p in projects]
        featured = [x for x in site["featured"] if x in ids]
        self.assertEqual(ids[:len(featured)], featured)
        self.assertEqual([p["number"] for p in projects], list(range(1, len(projects) + 1)))
        site["home"]["layout"] = "lead"   # row PF-36: /work/ shows no number, the home of this layout has one for each project
        codes = [int(n) for n in re.findall(r'<li class="project[^"]*" id="p-[^"]+">.*?<span class="code">(\d+)', build.home(site, projects, None))]
        self.assertEqual(codes, [p["number"] for p in projects])
        p = {"number": 2, "total": 9}
        self.assertEqual([build.number(p), build.number({**p, "total": 0})], ["02 / 09", "02"])   # `counts` (row PF9)

    def test_thesis_marked_with_stars(self):
        # a one-letter word is held to the next by a no-break space (row R2: no line ends on "I")
        self.assertEqual(build.thesis_html("I build the *tools* I can't find."),
                         "I\u00a0build the <em>tools</em> I\u00a0can&#x27;t find.")
        self.assertEqual(build.thesis_html("I build the tools I can't find."),
                         "I\u00a0build the tools I\u00a0can&#x27;t <em>find.</em>")
        self.assertEqual(build.keep_short("a b cd e"), "a\u00a0b\u00a0cd e")
        root = self.make_root(old=True)
        f = root / "site.toml"
        f.write_text(f.read_text(encoding="utf-8").replace("the tools I", "the *tools* I", 1), encoding="utf-8")
        with without_home_terrain():
            build.build(root=root, out=self.tmp / "s")
        home = (self.tmp / "s" / "index.html").read_text(encoding="utf-8")
        self.assertIn("I\u00a0build the <em>tools</em> I\u00a0can&#x27;t find.</h1>", home)
        self.assertIn('<meta name="description" content="I build the tools I can&#x27;t find.">', home)

    def test_description_strips_markdown(self):
        self.assertEqual(build.plain("A **bold** [link](https://x.org) and *it* `code`."), "A bold link and it code.")
        build.build(root=ROOT, out=self.tmp / "s")
        for page in (self.tmp / "s").rglob("index.html"):
            desc = re.search(r'<meta name="description" content="([^"]*)">', page.read_text(encoding="utf-8")).group(1)
            self.assertNotRegex(desc, r"\*|`|\]\(", page)

    def test_share_image_skips_mockups_and_v1(self):
        p = {"id": "x", "md": "![a](shots/m-first.jpg)\n![b](shots/v1-hub.png)\n![c](shots/bricks.png)"}
        self.assertEqual(build.share_shot(p), "work/x/shots/bricks.png")
        p["md"] = "![a](shots/m-first.jpg)\n![b](shots/v1-hub.png)"
        self.assertEqual(build.share_shot(p), "work/x/shots/m-first.jpg")
        self.assertEqual(build.share_shot({"id": "x", "md": ""}), "")

    def test_the_name_in_the_menu_is_the_title_of_the_site(self):
        root = self.make_root()
        f = root / "site.toml"
        f.write_text(f.read_text(encoding="utf-8").replace('title = "Pedro Canário"', 'title = "Ana Maria Silva"', 1),
                     encoding="utf-8")
        build.build(root=root, out=self.tmp / "s")
        for path, up in (("index.html", "./"), ("about/index.html", "../")):
            bar = re.search(r'<header class="bar">.*?</header>', (self.tmp / "s" / path).read_text(encoding="utf-8"), re.S).group(0)
            self.assertIn(f'<a class="bar-home" href="{up}">Ana Maria Silva</a>', bar)
            self.assertNotIn("Pedro", bar)

    def test_ui_comment_names_a_real_test(self):
        src = (ROOT / "tools" / "build.py").read_text(encoding="utf-8")
        cited = set(re.findall(r"tests/(test_\w+\.py)", src))
        self.assertTrue(cited)
        for name in cited:
            self.assertTrue((ROOT / "tests" / name).exists(), name)
        self.assertIn("class Provenance", (ROOT / "tests" / "test_coverage.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


class SuiteBand(unittest.TestCase):
    """Row W1: the home's Suite band comes from site.toml [suite] alone; no table, no band."""

    def test_band_from_table(self):
        out = build.suite_band({"suite": {"title": "Suite", "text": ["One.", "Two."]}})
        self.assertIn('id="suite"', out)
        self.assertEqual(out.count("<p>"), 2)

    def test_no_table_no_band(self):
        self.assertEqual(build.suite_band({}), "")

    def test_empty_paragraph_stops_the_build(self):
        with self.assertRaises(SystemExit):
            build.suite_band({"suite": {"title": "Suite", "text": [""]}})
