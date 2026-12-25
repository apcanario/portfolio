"""Row DOCS-HOST: the documentation of the component library in the built site, at an address that nothing names.

    python3 -m unittest tests.test_library
"""
import contextlib
import io
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import check  # noqa: E402
import library  # noqa: E402


class Library(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        with contextlib.redirect_stderr(io.StringIO()):
            build.build(root=ROOT, out=cls.out)
        cls.folder = library.write(cls.out)

    def rules(self):
        rep = check.Report()
        check.check_library(self.out, rep)
        return [(i["rule"], pathlib.Path(i["file"]).name) for i in rep.errors()]

    @contextlib.contextmanager
    def put(self, name, text):
        """A file of the site with more text at its end, or a new file; as before after it."""
        path = self.out / name
        old = path.read_bytes() if path.exists() else None
        path.write_text((old or b"").decode() + text, encoding="utf-8")
        try:
            yield
        finally:
            path.write_bytes(old) if old is not None else path.unlink()

    def test_the_folder_is_whole_and_no_other_page_names_it(self):
        self.assertEqual(self.rules(), [])

    def test_each_page_of_it_says_noindex_nofollow(self):
        pages = list(self.folder.rglob("*.html"))
        self.assertGreater(len(pages), 0)
        for p in pages:
            self.assertIn('<meta name="robots" content="noindex, nofollow">', p.read_text(encoding="utf-8"), p.name)

    def test_each_part_of_the_pinned_library_has_its_page_with_its_guide(self):
        lib = library.switchboard.VENDOR / "lib"
        parts = [p.name.removesuffix(".guide.json") for p in lib.rglob("*.guide.json")]
        self.assertGreater(len(parts), 0)
        for name in parts:
            self.assertIn("Use it when</h2>", (self.folder / "parts" / f"{name}.html").read_text(encoding="utf-8"), name)

    def test_what_the_pages_run_has_no_comment_lines_and_what_a_person_copies_keeps_them(self):
        lines = lambda folder: [f.name for f in folder.glob("*.js") if re.search(r"^// ", f.read_text(encoding="utf-8"), re.M)]
        self.assertEqual(lines(self.folder / "js"), [])
        self.assertIn("core.js", lines(self.folder / "try" / "lib"))

    def test_each_way_to_name_it_is_found(self):
        for name, text in (("index.html", '<a href="systems/library/">x</a>'), ("about/index.html", '<a href="../systems/library">x</a>'),
                           ("systems/index.html", '<a href="library">x</a>'), ("systems/index.html", "<a href='./library/index.html#parts'>x</a>"),
                           ("systems/esc/index.html", '<a href="../library/?q=1">x</a>'), ("cv/index.html", '<meta name="description" content="see systems/library">'),
                           ("systems/board.js", "fetch('library/parts.json')\n"), ("robots.txt", "Disallow: /portfolio/systems/library/\n"),
                           ("sitemap.xml", "<loc>https://example.com/portfolio/systems/library/</loc>"), ("feed.json", '{"url":"/systems/library/which.html"}')):
            with self.subTest(name=name, text=text), self.put(name, text):
                self.assertEqual([p.relative_to(self.out).as_posix() for p, _ in library.named(self.out)], [name])

        with self.put("index.html", '<a href="systems/library/">x</a>'):
            self.assertEqual(self.rules(), [("site.hidden", "index.html")])

    def test_the_text_about_the_library_on_systems_is_no_way_to_it(self):
        with self.put("systems/index.html", '<a href="#library">Library</a><section id="library"></section>'):
            self.assertEqual(library.named(self.out), [])

    def test_a_fault_in_the_folder_is_a_finding(self):
        page = self.folder / "which.html"
        kept = page.read_bytes()
        page.unlink()
        try:
            self.assertIn(("site.library", "library"), self.rules())
        finally:
            page.write_bytes(kept)

    def test_a_folder_that_is_there_already_is_not_emptied(self):
        with self.assertRaisesRegex(SystemExit, "is a page of the site already"):
            library.write(self.out)

    def test_the_script_writes_it_and_only_with_the_switchboard_on(self):
        for on in (True, False):
            with mock.patch.object(build, "build", return_value=[]), mock.patch.object(library, "write", return_value=ROOT / "site") as write, \
                    mock.patch.object(build, "load_toml", return_value={"switchboard": {"on": on}}), contextlib.redirect_stdout(io.StringIO()):
                build.main()
            self.assertEqual(write.called, on)

    def test_the_rule_pack_leaves_out_the_same_folder(self):
        self.assertEqual(re.findall(r"NOT_OURS = '([^']+)'", (ROOT / "verify.spec.ts").read_text(encoding="utf-8")), [library.FOLDER])


if __name__ == "__main__":
    unittest.main()
