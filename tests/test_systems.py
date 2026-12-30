"""Row G3: the /systems/ pages, the token files fetch.py keeps, and the pinned token tools.

Standard library only: python3 -m unittest discover -s tests
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import check  # noqa: E402
import fetch  # noqa: E402
import systems  # noqa: E402


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = pathlib.Path(cls.tmp.name) / "repo"
        for d in ("content", "design", "templates"):
            shutil.copytree(ROOT / d, cls.root / d)
        for f in ("site.toml", "sources.toml", "cv.toml"):
            shutil.copy(ROOT / f, cls.root / f)
        # row PF10: these are the pages with the switchboard off, as they were
        top = cls.root / "site.toml"
        text = top.read_text(encoding="utf-8")
        on = "[switchboard]\non = true"
        assert text.count(on) == 1, on
        text = text.replace(on, "[switchboard]\non = false")
        top.write_text(text, encoding="utf-8")
        # a private project and a broken file get no page
        kept = next((cls.root / "content").glob("*/" + systems.FILE))
        shutil.copy(kept, cls.root / "content" / "brain" / systems.FILE)
        cls.broken = cls.root / "content" / "esc" / systems.FILE
        cls.broken.write_text('{"sets": []}', encoding="utf-8")
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=cls.root, out=cls.out)
        kit = systems.toolkit()   # a file that names no font and no size has no page, nor has one the checker refuses
        cls.ids = sorted(p.parent.name for p in (cls.root / "content").glob("*/" + systems.FILE)
                         if p.parent.name not in ("brain", "esc")
                         and not kit.validate(doc := json.loads(p.read_text(encoding="utf-8")))
                         and (f := kit.facts(doc)) and (f["fonts"] or f["sizes"]))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def pages(self):
        return {p.parent.name: p.read_text(encoding="utf-8") for p in (self.out / "systems").glob("*/index.html")}

    def test_one_page_for_each_public_token_file(self):
        self.assertTrue(self.ids)
        self.assertEqual(sorted(self.pages()), self.ids)
        index = (self.out / "systems" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(sorted(re.findall(r'<h3><a href="([\w-]+)/">', index)), self.ids)

    def test_a_system_page_has_no_script_but_the_menu_and_two_stylesheets(self):
        for pid, text in self.pages().items():
            self.assertEqual(re.findall(r"<script.{0,12}", text), ["<script>/* menu */("], pid)   # row PF-36
            self.assertNotRegex(text, r"\sstyle=|<style\b", pid)
            self.assertEqual(re.findall(r'rel="stylesheet" href="([^"]+)"', text), ["../../theme.css", "../systems.css"], pid)

    def test_the_colours_are_the_files_values(self):
        for pid, text in self.pages().items():
            doc = json.loads((self.root / "content" / pid / systems.FILE).read_text(encoding="utf-8"))
            values = {t.get("$extensions", {}).get("com.apcanario.toolkit", {}).get("css")
                      for tree in doc["sets"].values() for tier in tree.values() for t in tier.values()}
            for shown in re.findall(r"<code>(#[0-9a-fA-F]{3,8})</code>", text):
                self.assertIn(shown, values, pid)

    def test_a_page_links_the_token_file_that_it_shows(self):
        """fetch.py kept an older file (`colours_from`): the link goes to that commit, not to the newest file."""
        facts = {"repo": "o/x", "ref": "main"}
        doc = next(p for p in (self.root / "content").glob("*/" + systems.FILE) if p.parent.name in self.ids)
        for more, link in (({}, "main"), ({"colours_from": "abc123"}, "abc123"), ({"colours_from": ""}, None)):
            p = {"id": doc.parent.name, "dir": doc.parent, "facts": facts | more, "case": {}}
            body = systems.load(self.root, {}, [p])[0]["body"]
            self.assertEqual(re.findall(r'href="([^"]+tokens\.json)"', body),
                             [f"https://github.com/o/x/blob/{link}/design/tokens.json"] if link else [])

    def test_the_fonts_of_the_stylesheet_are_there(self):
        css = (self.out / "systems" / "systems.css").read_text(encoding="utf-8")
        urls = re.findall(r'url\("([^"]+)"\)', css)
        self.assertTrue(urls)
        for u in urls:
            self.assertTrue((self.out / "systems" / u.replace("%20", " ")).is_file(), u)

    def test_the_ways_in(self):
        linking = [str(p.relative_to(self.out)) for p in self.out.rglob("*.html")
                   if not {"systems", "blog", "work"} & set(p.relative_to(self.out).parts) and "systems/" in p.read_text(encoding="utf-8")]
        self.assertEqual(sorted(linking), ["index.html", "method/index.html", "process/index.html", "stack/index.html"])   # the text of a post and the links of a case may lead anywhere (row PF-ARMORY: armory); row 113: /method/ ends on the way to Systems; row STACK: /stack/ too; row HUB: /process/ and the band of the home; row PF-36: /about/ has no list of ways any more

    def test_the_built_site_passes_the_denylist(self):
        self.assertEqual(check.check_site(self.out).errors(), [])


class Fetched(unittest.TestCase):
    def repo(self, tmp, make):
        repo = pathlib.Path(tmp)
        (repo / "design").mkdir()
        make(repo / "design" / "tokens.json")
        for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "t",
                                                     "--allow-empty"]):
            subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
        return repo

    def test_kept_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.repo(tmp, lambda p: p.write_text('{"sets": {}}\n', encoding="utf-8"))
            self.assertEqual(fetch.tokens_text("x", repo), '{"sets": {}}\n')

    def test_missing_is_no_error_and_removes_the_old_copy(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as kept:
            repo = self.repo(tmp, lambda p: None)
            self.assertIsNone(fetch.tokens_text("x", repo))
            old = pathlib.Path(kept) / fetch.TOKENS_AS
            old.write_text("{}", encoding="utf-8")
            fetch.keep_tokens(pathlib.Path(kept), None)
            self.assertFalse(old.exists())

    def test_a_symlink_is_left_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.repo(tmp, lambda p: p.symlink_to("/etc/passwd"))
            self.assertIsNone(fetch.tokens_text("x", repo))

    def test_the_same_name_in_both_tools(self):
        self.assertEqual(fetch.TOKENS_AS, systems.FILE)


class Pinned(unittest.TestCase):
    def test_the_token_tools_equal_their_sums_and_leave_the_fact_gate_alone(self):
        systems.toolkit()   # raises when a copy differs from PIN.toml
        self.assertTrue(hasattr(check.fact_gate(), "TOML_META_KEYS"))
        self.assertNotIn(str(systems.VENDOR), sys.path)


if __name__ == "__main__":
    unittest.main()
