"""Row AM-12: the documentation of armory stands at site.toml [library].site. Each address of before, under /systems/library/, still leads there or still
gives its file, and nothing on the site names it. Row PF-10: [library].public says whether the site leads to the documentation; class Hidden is the site
with it off, class Public with it on. Both hold, whatever the site has today.

    python3 -m unittest tests.test_library
"""
import contextlib
import functools
import http.server
import io
import json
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

SITE = build.load_toml(ROOT / "site.toml")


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
            check.check_library(self.out, rep, public=True)   # the address of before, on a site that is public
        self.assertEqual([(i["level"], i["rule"]) for i in rep.items], [("warning", "site.hidden")])
        rep = check.Report()
        with self.put("systems/index.html", f'<a href="{SITE["library"]["site"]}">x</a>'):
            check.check_library(self.out, rep, public=True)   # a page leads to the new site, and the addresses of before are not there
        self.assertEqual([i["rule"] for i in rep.errors()], ["site.library"])

    def test_nothing_leads_to_the_new_site(self):
        self.assertEqual(library.leads(self.out, SITE["library"]["site"]), [])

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
        cls.folder = library.write(cls.out, build)
        cls.map = build.sitemap(cls.out, cls.site["url"]).read_text(encoding="utf-8")

    def rules(self, **how):
        rep = check.Report()
        check.check_library(self.out, rep, **how)
        return [i["rule"] for i in rep.errors()]

    def test_it_is_public_and_whole(self):
        self.assertTrue(library.is_public(self.root / "site.toml"))
        self.assertEqual(self.rules(public=True), [])

    def test_systems_and_the_case_lead_to_the_new_site_and_nothing_to_the_old_place(self):
        c = self.site["library"]
        self.assertEqual(library.named(self.out), [])
        self.assertEqual({p.relative_to(self.out).parts[0] for p in library.leads(self.out, c["site"])}, {"systems", "work"})   # /systems/ and the case of armory; every other page leads to the case
        for path, up in (("systems", "../"), ("systems/esc", "../../")):
            text = (self.out / path / "index.html").read_text(encoding="utf-8")
            band = re.search(r'<section class="band" id="library".*?</section>', text, re.S)[0]
            self.assertLess(text.index(band), text.index('id="grid"'), "before the parts")
            self.assertEqual(re.findall(r'href="([^"]+)"', band),
                             [f"{up}work/armory/", c["releases"], f'{c["site"]}make-your-kit.html', c["site"], c["repo"]], path)
            self.assertIn(f'Version {c["version"]}</a>', band)

    def test_each_address_of_before_is_there(self):
        """The addresses that the site gave on 30 December 2026: 495 pages and 4165 files. Neither list gets shorter."""
        pages, files = library.old_pages(), library.old_files()
        self.assertEqual((len(pages), len(files)), (495, 4165))
        there = {p.relative_to(self.folder).as_posix() for p in self.folder.rglob("*") if p.is_file()}
        self.assertEqual(there, {*pages, *files})
        for name in ("index.html", "which.html", "changes.html", "make-your-kit.html", "parts/alert.html", "try/button.bad-link.html"):
            self.assertIn(name, pages)
        for name in ("llms.txt", "SKILL.md", "parts.json", "parts/alert.json", "parts/alert.md", "ready/LICENSE"):
            self.assertIn(name, files)

    def test_an_old_page_leads_to_the_same_page(self):
        new = self.site["library"]["site"]
        for name in library.old_pages():
            text, to = (self.folder / name).read_text(encoding="utf-8"), new + re.sub(r"(^|/)index\.html$", r"\1", name)
            with self.subTest(name):
                self.assertIn(f'<link rel="canonical" href="{to}">', text)
                self.assertIn(f'<noscript><meta http-equiv="refresh" content="0; url={to}"></noscript>', text)
                self.assertIn(f'<h1 class="display"><a href="{to}">armory</a></h1>', text)
                self.assertLess(text.index(f'location.replace("{to}"+'), text.index('rel="stylesheet"'), "it leads on before anything is loaded")
                self.assertNotIn("noindex", text)
                self.assertIn(f'<meta name="description" content="{build.esc(self.site["library"]["line"])}">', text)

    def test_an_old_file_is_as_it_was_and_a_text_names_the_new_address(self):
        new, said = self.site["library"]["site"], 0
        for name, was in library.old_files().items():
            now = (self.folder / name).read_bytes()
            if name == "llms.txt" or name.endswith(".md"):
                line = library.MOVED_TEXT.format(to=new + name).encode()
                self.assertIn(line, now.split(b"\n")[:9], name)
                self.assertEqual(now.replace(line + b"\n\n", b"", 1), was, name)
                said += 1
            else:
                self.assertEqual(now, was, name)
        self.assertEqual(said, 170)
        self.assertTrue((self.folder / "SKILL.md").read_text(encoding="utf-8").startswith("---\nname: "), "a skill begins with its own head")
        for name in ("parts.json", "search.json", "parts/alert.json"):
            json.loads((self.folder / name).read_text(encoding="utf-8"))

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

    def test_the_sitemap_has_each_page_and_no_address_that_moved(self):
        found = [u.removeprefix(self.site["url"]) for u in re.findall(r"<loc>([^<]+)</loc>", self.map)]
        self.assertEqual(len(found), len(set(found)))
        self.assertLessEqual({"", "about/", "systems/"}, set(found))
        for address in found:
            page = self.out / address
            self.assertTrue((page / "index.html" if address.endswith("/") or not address else page).is_file(), address)
        self.assertFalse([a for a in found if a.startswith(library.FOLDER) or a in ("beliefs/", "work/pipeline/")])

    def test_no_file_of_the_site_names_the_address_of_before(self):
        """Row DM-1: the site stands at site.toml's `url`."""
        before = "apcanario.github.io/portfolio"
        self.assertNotIn(before, self.site["url"])
        self.assertEqual([p.relative_to(self.out).as_posix() for p in sorted(self.out.rglob("*"))
                          if p.suffix.lower() in library.TEXTS and before in p.read_text(encoding="utf-8")], [])

    def test_a_folder_of_the_other_kind_is_a_finding(self):
        self.assertIn("site.library", self.rules(public=False))   # not public, and the folder is there
        with mock.patch.object(library, "leads", return_value=[]):   # nothing that a person can follow leads to the new site
            self.assertEqual(self.rules(public=True), ["site.library"])

    def test_the_repo_the_releases_and_the_version_are_those_of_the_pin(self):
        c = library.conf(self.site)
        self.assertEqual(library.faults(self.out, c=c), [])
        for wrong in ({"repo": "https://github.com/other/armory"}, {"releases": "https://github.com/apcanario/armory"}, {"version": "9.9.9"}):
            with self.subTest(wrong=wrong):
                self.assertEqual(len(library.faults(self.out, c={**c, **wrong})), 1)

    def test_the_table_is_checked(self):
        on = {"switchboard": {"on": True}}
        whole = {**on, "library": self.site["library"]}
        self.assertTrue(library.conf(whole)["public"])
        self.assertFalse(library.conf({"library": self.site["library"]})["public"], "no switchboard, no folder")
        self.assertFalse(library.conf(on)["public"])
        for bad in ({"colour": "red"}, {"apps": "esc"}, {"public": "yes"}, {"line": ""}, {"site": ""}, {"site": "https://example.org"}, {"repo": "http://example.org"}, {"version": 1}):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                library.conf({**on, "library": {**self.site["library"], **bad}})

    @unittest.skipUnless(CHROME, "no Chromium, or BROWSER_TESTS is not 1")
    def test_the_part_after_the_mark_goes_along(self):
        """With a script: the same place of the page, also by a name of before (library.MOVED). With no script: the page."""
        from playwright.sync_api import sync_playwright
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=self.out))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        old, new = f"http://127.0.0.1:{server.server_address[1]}/{library.FOLDER}/", self.site["library"]["site"]
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=CHROME)
            for script, ways in ((True, {"": "", "index.html": "", "#parts": "#parts", "parts/tabs.html#contract": "parts/tabs.html#contract", "parts/tabs.html?theme=esc#take-it": "parts/tabs.html?theme=esc#install",
                                         "parts/alert.html#examples": "parts/alert.html#the-part", "which.html#native-progress": "which.html#progress", "try/theme.kept.html": "try/theme.kept.html"}),
                                 (False, {"parts/tabs.html": "parts/tabs.html"})):
                page = browser.new_context(java_script_enabled=script).new_page()
                page.route(f"{new}**", lambda route: route.fulfill(body="there", content_type="text/html"))
                for a, b in ways.items():
                    with self.subTest(a, script=script):
                        page.goto("about:blank")
                        with contextlib.suppress(Exception):   # the first page is left before it is loaded
                            page.goto(old + a)
                        page.wait_for_url(new + b, timeout=5000)
            browser.close()

    def test_a_fault_in_the_folder_is_a_finding(self):
        for name, spoil in (("which.html", None), ("parts/alert.html", b"<p>x</p>"), ("parts.json", b"{}"), ("llms.txt", None)):
            path = self.folder / name
            kept = path.read_bytes()
            path.unlink() if spoil is None else path.write_bytes(spoil)
            try:
                with self.subTest(name):
                    self.assertEqual(self.rules(public=True), ["site.library"])
            finally:
                path.write_bytes(kept)

    def test_a_folder_that_is_there_already_is_not_emptied(self):
        with self.assertRaisesRegex(SystemExit, "is a page of the site already"):
            library.write(self.out, build)


if __name__ == "__main__":
    unittest.main()
