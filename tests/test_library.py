"""Row DOCS-HOST: the documentation of the component library in the built site. Row PF-10: site.toml [library] says whether it is public;
class Hidden is the site with it off, no folder and an address that nothing names, and class Public with it on. Both hold, whatever the site has today.

    python3 -m unittest tests.test_library
"""
import contextlib
import functools
import http.server
import io
import pathlib
import re
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import build  # noqa: E402
import check  # noqa: E402
from _browser import CHROME  # noqa: E402
import library  # noqa: E402


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def site_with(public, folder):
    """What the build reads, in `folder`/root, with [library].public as given, whatever the site has today."""
    root = pathlib.Path(folder) / "root"
    root.mkdir()
    for d in ("content", "templates", "design", "cv.toml", "sources.toml"):
        (root / d).symlink_to(ROOT / d)
    text, n = re.subn(r"(?m)^public = (?:true|false)\b", f"public = {str(public).lower()}", (ROOT / "site.toml").read_text(encoding="utf-8"))
    assert n == 1
    (root / "site.toml").write_text(text, encoding="utf-8")
    return root


class Hidden(unittest.TestCase):
    """The switch off: there is no folder, and nothing names its address."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        root = site_with(False, cls.tmp.name)
        with contextlib.redirect_stderr(io.StringIO()):
            build.build(root=root, out=cls.out)

    def rules(self):
        rep = check.Report()
        check.check_library(self.out, rep, public=False)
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

    def test_no_page_names_it(self):
        self.assertEqual(self.rules(), [])
        rep = check.Report()
        with self.put("systems/index.html", '<a href="library/">x</a>'):
            check.check_library(self.out, rep, public=True)   # a page leads to it, and there is no folder
        self.assertEqual([i["rule"] for i in rep.errors()], ["site.library"])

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

    def test_the_script_writes_it_and_only_with_the_switchboard_on(self):
        for on in (True, False):
            with mock.patch.object(build, "build", return_value=[]), mock.patch.object(library, "write", return_value=ROOT / "site") as write, \
                    mock.patch.object(build, "load_toml", return_value={"switchboard": {"on": on}, "library": build.load_toml(ROOT / "site.toml")["library"] | {"public": True}}), \
                    mock.patch.object(build, "sitemap", return_value=None), contextlib.redirect_stdout(io.StringIO()):
                build.main()
            self.assertEqual(write.called, on)

    def test_the_rule_pack_leaves_out_the_same_folder(self):
        self.assertEqual(re.findall(r"NOT_OURS = '([^']+)'", (ROOT / "verify.spec.ts").read_text(encoding="utf-8")), [library.FOLDER])


class Public(unittest.TestCase):
    """Row PF-10: the site with the documentation public."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.out = pathlib.Path(cls.tmp.name) / "site"
        cls.root = site_with(True, cls.tmp.name)
        cls.site = build.load_toml(cls.root / "site.toml")
        with contextlib.redirect_stderr(io.StringIO()):
            build.build(root=cls.root, out=cls.out)
        cls.folder = library.write(cls.out)
        cls.map = build.sitemap(cls.out, cls.site["url"], leave=(f"{library.FOLDER}/try",)).read_text(encoding="utf-8")

    def rules(self, **how):
        rep = check.Report()
        check.check_library(self.out, rep, **how)
        return [i["rule"] for i in rep.errors()]

    def test_it_is_public_and_whole(self):
        self.assertTrue(library.is_public(self.root / "site.toml"))
        self.assertEqual(self.rules(public=True), [])
        for p in self.folder.rglob("*.html"):
            self.assertNotIn("noindex", p.read_text(encoding="utf-8").split("<body")[0], p.name)

    def test_systems_and_the_case_lead_to_it(self):
        c = self.site["library"]
        named = {p.relative_to(self.out).parts[0] for p, _ in library.named(self.out)}
        self.assertEqual(named, {"systems", "work", "sitemap.xml"})   # /systems/ and the case of armory; every other page leads to the case
        for path, up in (("systems", "../"), ("systems/esc", "../../")):
            text = (self.out / path / "index.html").read_text(encoding="utf-8")
            band = re.search(r'<section class="band" id="library".*?</section>', text, re.S)[0]
            self.assertLess(text.index(band), text.index('id="grid"'), "before the parts")
            self.assertEqual(re.findall(r'href="([^"]+)"', band),
                             [f"{up}work/armory/", c["releases"], f"{up}{library.FOLDER}/make-your-kit.html", f"{up}{library.FOLDER}/", c["repo"]], path)
            self.assertIn(f'Version {c["version"]}</a>', band)
        self.assertTrue((self.folder / "make-your-kit.html").is_file())

    def test_the_pages_that_lead_to_the_case_of_armory(self):
        """Row PF-ARMORY: the home, /work/, /about/, /stack/, /method/, the suite, the post and each case of [library].apps; no app that takes no part of it."""
        leads = {p.relative_to(self.out).parent.as_posix() for p in self.out.rglob("index.html") if "work/armory/" in p.read_text(encoding="utf-8")}
        self.assertLessEqual({".", "work", "about", "stack", "method", "systems", "work/suite", "blog/three-days-in-december"}, leads)
        for p in build.load_projects(self.root / "content", self.site):
            page = self.out / "work" / p["id"] / "deep" / "index.html"
            if page.is_file():
                self.assertEqual("<dt>Built with</dt>" in page.read_text(encoding="utf-8"), p["id"] in self.site["library"]["apps"], p["id"])
        with mock.patch.object(build, "HAS_LIBRARY", False):
            self.assertEqual(build.library_link(self.site, ""), "")

    def test_the_sitemap_has_each_page_and_no_example_and_no_address_that_moved(self):
        found = [u.removeprefix(self.site["url"]) for u in re.findall(r"<loc>([^<]+)</loc>", self.map)]
        self.assertEqual(len(found), len(set(found)))
        self.assertLessEqual({"", "about/", "systems/", f"{library.FOLDER}/", f"{library.FOLDER}/which.html"}, set(found))
        for address in found:
            page = self.out / address
            self.assertTrue((page / "index.html" if address.endswith("/") or not address else page).is_file(), address)
        self.assertFalse([a for a in found if "/try/" in a or a in ("beliefs/", "work/pipeline/")])

    def test_no_file_of_the_site_names_the_address_of_before(self):
        """Row DM-1: the site stands at site.toml's `url`. The pages of the pin say the address that the toolkit knows, and write() puts ours in its place."""
        before = "apcanario.github.io/portfolio"
        self.assertNotIn(before, self.site["url"])
        self.assertEqual([p.relative_to(self.out).as_posix() for p in sorted(self.out.rglob("*"))
                          if p.suffix.lower() in library.TEXTS and before in p.read_text(encoding="utf-8")], [])
        ours = f'Read {self.site["url"]}{library.FOLDER}/llms.txt and use armory'
        for name in ("index.html", "build-with-ai.html"):
            self.assertIn(ours, (self.folder / name).read_text(encoding="utf-8"), name)
        self.assertTrue((self.folder / "llms.txt").is_file())

    def test_a_folder_of_the_other_kind_is_a_finding(self):
        self.assertIn("site.hidden", self.rules(public=False))
        self.assertIn("site.library", self.rules(public=False))   # not public, and the folder is there
        real = library.named(self.out)
        only_the_map = [(p, n) for p, n in real if p.name == "sitemap.xml"]
        self.assertTrue(only_the_map)
        for names in ([], only_the_map):   # nothing that a person can follow leads to it
            with mock.patch.object(library, "named", return_value=names):
                self.assertEqual(self.rules(public=True), ["site.library"])

    def test_the_repo_the_releases_and_the_version_are_those_of_the_pages(self):
        c = library.conf(self.site)
        self.assertEqual(library.faults(self.out, c=c), [])
        for wrong in ({"repo": "https://github.com/other/armory"}, {"releases": "https://github.com/apcanario/armory"}, {"version": "9.9.9"}):
            with self.subTest(wrong=wrong):
                self.assertNotEqual(library.faults(self.out, c={**c, **wrong}), [])

    def test_the_table_is_checked(self):
        on = {"switchboard": {"on": True}}
        whole = {**on, "library": self.site["library"]}
        self.assertTrue(library.conf(whole)["public"])
        self.assertFalse(library.conf({"library": self.site["library"]})["public"], "no switchboard, no folder")
        self.assertFalse(library.conf(on)["public"])
        for bad in ({"colour": "red"}, {"apps": "esc"}, {"public": "yes"}, {"line": ""}, {"repo": "http://example.org"}, {"version": 1}):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                library.conf({**on, "library": {**self.site["library"], **bad}})

    def test_each_part_of_the_pinned_library_has_its_page_with_its_guide(self):
        lib = library.switchboard.VENDOR / "lib"
        parts = [p.name.removesuffix(".guide.json") for p in lib.rglob("*.guide.json")]
        self.assertGreater(len(parts), 0)
        for name in parts:
            self.assertRegex((self.folder / "parts" / f"{name}.html").read_text(encoding="utf-8"), r"<h[23][^>]*>Use it when</h[23]>", name)

    def test_an_anchor_of_before_leads_to_its_text(self):
        for pages, ways in library.MOVED.items():
            found = list(self.folder.glob(pages))
            self.assertTrue(found, pages)
            for path in found:
                text = path.read_text(encoding="utf-8")
                for old, new in ways.items():
                    self.assertEqual(text.count(f'id="{old}"'), 1, f"{path.name} #{old}")
                    self.assertRegex(text, rf'<span id="{old}"></span><[^>]*\sid="{new}"', path.name)

    @unittest.skipUnless(CHROME, "no Chromium, or BROWSER_TESTS is not 1")
    def test_an_example_that_keeps_a_theme_leaves_the_theme_of_the_site(self):
        from playwright.sync_api import sync_playwright
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=self.out))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=CHROME)
            page = browser.new_page(color_scheme="light")
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/{library.FOLDER}/try/theme.kept.html")
            page.click("#mode")
            self.assertEqual(page.get_attribute("html", "data-theme"), "dark")
            page.reload()
            self.assertEqual(page.get_attribute("html", "data-theme"), "dark")   # the example still remembers
            self.assertEqual(page.evaluate("Object.keys(localStorage)"), ["example: theme"])
            page.goto(f"http://127.0.0.1:{server.server_address[1]}/index.html")
            self.assertNotEqual(page.get_attribute("html", "data-theme"), "dark")
            browser.close()

    def test_what_the_pages_run_has_no_comment_lines_and_what_a_person_copies_keeps_them(self):
        lines = lambda folder: [f.name for f in folder.glob("*.js") if re.search(r"^// ", f.read_text(encoding="utf-8"), re.M)]
        self.assertEqual(lines(self.folder / "js"), [])
        self.assertIn("core.js", lines(self.folder / "try" / "lib"))

    def test_a_fault_in_the_folder_is_a_finding(self):
        page = self.folder / "which.html"
        kept = page.read_bytes()
        page.unlink()
        try:
            self.assertIn("site.library", self.rules(public=True))
        finally:
            page.write_bytes(kept)

    def test_a_folder_that_is_there_already_is_not_emptied(self):
        with self.assertRaisesRegex(SystemExit, "is a page of the site already"):
            library.write(self.out)


if __name__ == "__main__":
    unittest.main()
