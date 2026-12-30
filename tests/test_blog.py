"""Row PF-BLOG: /blog/ is the posts of content/blog/, the newest first; each post is its text and nothing else, held to its ledger; without
the folder nothing of it is left. And the tiles of /work/ for what is live and has no case.

Standard library only: python3 -m unittest discover -s tests
"""
import pathlib
import re
import shutil
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import build  # noqa: E402
import check  # noqa: E402
import coverage  # noqa: E402
import topo  # noqa: E402
from test_pages import build_in, read  # noqa: E402

FOLDER = ROOT / "content" / "blog"
BLOG = tomllib.loads((FOLDER / "blog.toml").read_text(encoding="utf-8"))
SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
BAR = re.compile(r'<nav class="bar-nav".*?</nav>')


def seen(html):
    return coverage.norm(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|title)\b.*?</\1>", " ", html, flags=re.S)))


class Blog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root, cls.out = build_in(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_list_has_every_post_the_newest_first(self):
        html = read(self.out, "blog/")
        want = [x["id"] for x in sorted(BLOG["post"], key=lambda x: x["date"], reverse=True)]
        self.assertEqual(re.findall(r'<li class="project[^"]*" id="post-([\w-]+)"><a href="\1/">', html), want)
        for x in BLOG["post"]:
            for said in (build.day(x["date"]), build.esc(x["title"]), build.inline(x["summary"])):
                self.assertIn(said, html)

    def test_a_post_is_its_text(self):
        for x in BLOG["post"]:
            md = (FOLDER / f'{x["id"]}.md').read_text(encoding="utf-8")
            html = read(self.out, f'blog/{x["id"]}/')
            text = seen(html)
            for line in filter(None, (s.strip() for s in md.split("\n"))):
                if not line.startswith("!["):
                    self.assertIn(seen(build.inline(line.removeprefix("## "))), text)
            self.assertEqual(html.count('class="band story part"'), len(re.findall(r"(?m)^## ", md)))
            self.assertEqual(html.count("<h1"), 1)
            for src in re.findall(r'<img src="([^"]+)"', html):
                self.assertTrue((self.out / "blog" / x["id"] / src).is_file(), src)

    def test_the_bar_leads_to_it_and_marks_it(self):
        self.assertIn('<a href="./blog/">Blog</a>', BAR.search(read(self.out)).group(0))
        self.assertIn('<a href="../blog/" aria-current="page">Blog</a>', BAR.search(read(self.out, "blog/")).group(0))
        self.assertIn('aria-current="true">Blog</a>', BAR.search(read(self.out, f'blog/{BLOG["post"][0]["id"]}/')).group(0))

    def test_without_the_folder_nothing_is_left_of_it(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(topo, "home_terrain", lambda projects: ""):
            _, out = build_in(tmp, content_edit=lambda c: shutil.rmtree(c / "blog"))
            self.assertFalse((out / "blog").exists())
            self.assertNotIn("blog/", read(out))


class Record(unittest.TestCase):
    """tools/check.py on a copy of the folder: as it is, it passes; each planted fault is found."""

    def rules(self, edit=None, drop=None):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "blog"
            shutil.copytree(FOLDER, folder)
            if drop:
                (folder / drop).unlink()
            if edit:
                f = folder / edit[0]
                text = f.read_text(encoding="utf-8")
                self.assertIn(edit[1], text)
                f.write_text(text.replace(edit[1], edit[2], 1), encoding="utf-8")
            return {i["rule"] for i in check.check_folder(folder).errors()}

    def test_the_folder_passes(self):
        self.assertEqual(self.rules(), set())

    def test_each_fault_is_found(self):
        post = BLOG["post"][-1]["id"]
        for edit, rule in ((("blog.toml", f'id = "{post}"', 'id = "Another One"'), "blog.shape"), (("blog.toml", "date = ", "day = "), "blog.shape"),
                           (("blog.toml", "summary = ", "about = "), "blog.shape"), (("blog.toml", "title = ", "title "), "toml.parse"),
                           ((f"{post}.md", "289 pull", "290 pull"), "ledger.fact"), ((f"{post}.md", "(https://apcanario", "(http://apcanario"), "link.https"),
                           ((f"{post}.md", "shots/vdo.jpg", "shots/nope.jpg"), "shots.missing")):
            with self.subTest(edit[1]):
                self.assertIn(rule, self.rules(edit))
        self.assertIn("ledger.missing", self.rules(drop="ledger.jsonl"))
        self.assertIn("blog.shape", self.rules(drop=f"{post}.md"))


class Live(unittest.TestCase):
    ROW = {"name": "vdo", "colour": "#4d9ad6", "line": "A line.", "live": "https://example.org/"}

    def tile(self, row):
        site = build.load_toml(ROOT / "site.toml")
        return build.work_page({**site, "work": {"lede": "A line.", "tile": [row]}}, [])

    def test_the_whole_tile_leads_to_the_address(self):
        tile = re.search(r'<article id="live-vdo">.*?</article>', self.tile(self.ROW), re.S).group(0)
        self.assertEqual(re.findall(r'href="([^"]+)"', tile), ["https://example.org/"])

    def test_a_wrong_entry_stops_the_build(self):
        for bad in ({**self.ROW, "line": ""}, {**self.ROW, "live": "http://example.org/"}, {k: v for k, v in self.ROW.items() if k != "line"}, {**self.ROW, "colour": "red"}, {**self.ROW, "kind": "Video"}):
            with self.assertRaises(SystemExit):
                self.tile(bad)


if __name__ == "__main__":
    unittest.main()
