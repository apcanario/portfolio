"""Row HUB: /process/ is the way to Method, Stack and Systems. Its texts are site.toml's and the opening is a text of the case
that [method] names, word for word and on no other page; the three pages have one switch at the top; the bar marks Process on
each page under it; the drawing is true to its data; no address or anchor of before is gone.

Standard library only: python3 -m unittest discover -s tests
"""
import pathlib
import re
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build  # noqa: E402
import process  # noqa: E402
import switchboard  # noqa: E402
from test_pages import build_in, read  # noqa: E402

SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
STAGES = tomllib.loads((ROOT / "content" / "stack" / "page.toml").read_text(encoding="utf-8"))["part"][0]["stages"]
IDS = [w["id"] for w in SITE["process"]["way"]]
BAR = re.compile(r'<nav class="bar-nav".*?</nav>')
SWITCH = re.compile(r'<nav class="band trio".*?</nav>')


class Process(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)
        cls.html = read(cls.out, "process/")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_opening_is_the_cases_word_for_word_and_said_once(self):
        p = build.method_case(SITE, build.load_projects(ROOT / "content", SITE))
        text = build.md_paragraphs(p)[int(SITE["process"]["opening"].split()[1]) - 1]
        self.assertIn(f'<p class="argument">{build.inline(text)}</p>', self.html)
        for path in ("", *(f"{i}/" for i in IDS)):
            self.assertNotIn(build.inline(text), read(self.out, path), path)
        said = re.search(r'<meta name="description" content="([^"]+)">', self.html).group(1)
        cut = SITE["head"]["/process/"]["description"]   # row WP-2: sentences of the opening, one left out, for the head alone
        self.assertEqual(said, build.esc(cut))
        for sentence in build.sentences(cut):
            self.assertIn(sentence, build.sentences(build.plain(text)),
                          "the opening changed: its cut in site.toml [head] needs Pedro's yes again")
        self.assertIn(f"<title>Process · {SITE['title']}</title>", self.html)

    def test_a_row_for_each_page_here_and_on_the_home(self):
        band = re.search(r'<section class="band chap" id="process">.*?</section>', read(self.out), re.S).group(0)
        self.assertIn('<a class="chap-to" href="process/"><h3>Process</h3></a>', band)
        for text, up, key in ((self.html, "../", "says"), (band, "", "caption")):
            rows = re.findall(r'<li(?: id="\w+")?><a href="([^"]+)"><h\d>(.*?)</h\d><p>(.*?)</p>', text)
            want = [(f'{up}{w["id"]}/', build.esc(w["name"]), build.esc(w.get(key) or SITE["switchboard"]["line"])) for w in SITE["process"]["way"]]
            self.assertEqual(rows, want)
            self.assertEqual(text.count('<ol class="six"'), len(rows))
        for w in SITE["process"]["way"]:   # what a row says, its page does not say again
            said = build.esc(w.get("says") or SITE["switchboard"]["line"])
            self.assertNotIn(said, re.search(r"<main>.*?</main>", read(self.out, f'{w["id"]}/'), re.S).group(0))

    def test_the_switch_is_on_the_three_pages_and_marks_the_one_you_are_on(self):
        for i in IDS:
            nav = SWITCH.search(read(self.out, f"{i}/")).group(0)
            self.assertEqual(re.findall(r'href="([^"]+)"', nav), [f"../{x}/" for x in IDS])
            self.assertEqual(re.findall(r'href="([^"]+)" aria-current="page"', nav), [f"../{i}/"])
        for path in ("", "process/", "about/", "cv/", "systems/esc/"):
            self.assertIsNone(SWITCH.search(read(self.out, path)), path)

    def test_the_bar_marks_process_on_each_page_under_it(self):
        for path, mark in (("", ""), ("process/", "page"), ("about/", ""), ("work/rlx/", ""), ("systems/esc/", "true"), *((f"{i}/", "true") for i in IDS)):
            link = re.search(r'<a href="[^"]*process/"([^>]*)>Process</a>', BAR.search(read(self.out, path)).group(0))
            self.assertEqual(link.group(1), f' aria-current="{mark}"' if mark else "", path)

    def test_the_addresses_and_anchors_of_before_are_there(self):
        for path, ids in (("", ("systems", "leading", "more", "suite", "about")), ("method/", ("with-ai", "pipeline", "early")), ("systems/", ("library", "grid", "under")),
                          ("stack/", ("line", "taken-apart", "lean", "websites", "apps", "desktop", *(f'stage-{s["id"]}' for s in STAGES)))):
            for i in ids:
                self.assertIn(f'id="{i}"', read(self.out, path), path)

    def test_the_stages_have_one_set_of_names(self):
        self.assertEqual([s["title"] for s in STAGES], SITE["process"]["words"])

    def test_a_fault_in_the_table_stops_the_build(self):
        rec = build.stack_record(ROOT / "content")
        base = SITE["process"]
        for bad, said in (({**base, "words": base["words"][:5]}, "six"), ({**base, "way": [{"id": "blog"}]}, "not 'blog'"),
                          ({**base, "way": [{"id": "stack", "name": "Stack", "says": "x"}]}, "no caption")):
            with self.assertRaisesRegex(SystemExit, said):
                build.process_of({**SITE, "process": bad}, True, rec)
        self.assertEqual([w["id"] for w in build.process_of(SITE, False, None)["ways"]], ["method"])


class Drawing(unittest.TestCase):
    def test_a_layer_for_each_tool(self):
        counts = build.process_of(SITE, True, build.stack_record(ROOT / "content"))["counts"]
        self.assertEqual(counts, [len(s["tools"]) for s in STAGES])
        self.assertEqual(process.stack_sign(counts).count('class="slab"'), 2 * sum(counts))   # its top and its sides
        for most in (max(counts), 12):   # no pile leaves its drawing
            tops = [float(y) for y in re.findall(r'class="slab" d="M[\d.]+ -?[\d.]+L[\d.]+ (-?[\d.]+)', process.stack_sign([most] * 6))]
            self.assertGreaterEqual(min(tops), 0)

    def test_the_colours_of_the_button_are_in_the_tokens_of_its_apps(self):
        looks = dict(switchboard.strips())
        for app, colours in process.BUTTON.items():
            self.assertLessEqual(set(colours), set(looks[app]), app)

    def test_no_word_in_a_drawing(self):
        for svg in (process.method_sign(), process.stack_sign([1] * 6), process.systems_sign()):
            self.assertNotIn("<text", svg)


if __name__ == "__main__":
    unittest.main()
