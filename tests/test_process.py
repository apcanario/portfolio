"""Row HUB: /process/ is the way to Method, Stack and Systems. Its texts are site.toml's and the opening is a text of the case
that [method] names, word for word and on no other page; the three pages have one switch at the top; the bar marks Process on
each page under it; the drawings and the pictures of the projects are the same at each build; no address or anchor of before is gone.

Standard library only: python3 -m unittest discover -s tests
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build  # noqa: E402
import pictures  # noqa: E402
import process  # noqa: E402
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

    def test_a_square_for_each_page_here_and_on_the_home(self):
        """Row PF-36: the same three squares on both pages, with the same words, those in the drawings too."""
        band = re.search(r'<section class="band sec" id="process">.*?</section>', read(self.out), re.S).group(0)
        self.assertIn(f'<p class="lede">{build.inline(SITE["home"]["process_text"])}</p>', band)
        for text, up in ((self.html, "../"), (band, "")):
            rows = re.findall(r'<li(?: id="\w+")?><a href="([^"]+)"><h\d>(.*?)</h\d><p>(.*?)</p>(<svg.*?</svg>)', text)
            self.assertEqual([r[:3] for r in rows], [(f'{up}{w["id"]}/', build.esc(w["name"]), build.esc(w["says"])) for w in SITE["process"]["way"]])
            for (*_, svg), w in zip(rows, SITE["process"]["way"]):
                shown = list(zip(re.findall(r'class="n">(.*?)</text>', svg), re.findall(r'class="s">(.*?)</text>', svg)))
                self.assertEqual(shown, [tuple(map(build.esc, x)) for x in w["labels"]], w["id"])
        self.assertIn('<a class="onward" href="work/brain/">', band)
        for w in SITE["process"]["way"]:   # what a square says, its page does not say again
            self.assertNotIn(build.esc(w["says"]), re.search(r"<main>.*?</main>", read(self.out, f'{w["id"]}/'), re.S).group(0))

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
        """The hill of Method goes to the release; the last stage, the upkeep, is after it."""
        labels = {w["id"]: [a for a, _ in w["labels"]] for w in SITE["process"]["way"]}
        self.assertEqual([s["title"] for s in STAGES][:5], labels["method"])

    def test_a_fault_in_the_table_stops_the_build(self):
        rec = build.stack_record(ROOT / "content")
        base = SITE["process"]
        for bad, said in (({**base, "way": [{**base["way"][0], "labels": base["way"][0]["labels"][:4]}]}, "5 pairs"), ({**base, "way": [{"id": "blog"}]}, "not 'blog'"),
                          ({**base, "way": [{"id": "stack", "name": "Stack"}]}, "no says")):
            with self.assertRaisesRegex(SystemExit, said):
                build.process_of({**SITE, "process": bad}, True, rec)
        self.assertEqual([w["id"] for w in build.process_of(SITE, False, None)["ways"]], ["method"])


class Drawing(unittest.TestCase):
    def test_a_drawing_never_moves_between_two_builds(self):
        """In two processes with two hash seeds: the three drawings, and each picture of a project (row PF-36)."""
        code = ("import sys, hashlib; sys.path.insert(0, 'tools'); import pictures, process; x = ('a', 'b'); "
                "all = [process.method_sign([x] * 5), process.stack_sign([x] * 5), process.systems_sign([x] * 3), pictures.large('armory', 'armory'), pictures.large('hikite', 'hikiteOS'), "
                "pictures.square('rlx', 'rlx', '#ec84a0'), pictures.square('a-new-one', 'New one', '#ec84a0')]; print(hashlib.sha256(''.join(all).encode()).hexdigest())")
        said = {subprocess.run([sys.executable, "-c", code], cwd=ROOT, env={**os.environ, "PYTHONHASHSEED": seed}, capture_output=True, text=True, check=True).stdout for seed in ("1", "2")}
        self.assertEqual(len(said), 1)

    def test_one_orange_plate_in_the_stack(self):
        svg = process.stack_sign([("a", "b")] * 5)
        self.assertEqual((svg.count('class="p"'), svg.count('class="p hot"')), (2 * 4, 2))   # each plate: its foot and its top

    def test_a_square_has_its_name_and_its_colour(self):
        svg = pictures.square("wado-ryu", "Wado-Ryū Handbook", "#d14a62")
        self.assertEqual(re.findall(r"<text[^>]*>([^<]+)</text>", svg), ["Wado-Ryū", "Handbook"])
        self.assertIn('fill="#d14a62"', svg)
        self.assertEqual(pictures.large("rlx", "rlx"), pictures.brand("rlx", "rlx"))   # a large project shows its brand
        self.assertEqual(pictures.large("new", "new"), pictures.square("new", "new", pictures.B))   # and a new one its name


if __name__ == "__main__":
    unittest.main()
