"""The head of each kind of page and the files at the root of the site (row WP-2): the icons, the link pictures, the texts that are
only in the head, the structured data and robots.txt."""
import html
import json
import pathlib
import re
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import project  # noqa: E402

SITE = build.load_toml(ROOT / "site.toml")
CV = build.load_toml(ROOT / "cv.toml")
BASE = SITE["url"]
FILES = ROOT / "design" / "root"
META = re.compile(r'<meta (?:name|property)="([^"]+)" content="([^"]*)">')
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


class Head:
    def __init__(self, path, text):
        self.path, self.text = path, text
        self.head = text.split("</head>")[0]
        self.pairs = [(k, html.unescape(v)) for k, v in META.findall(self.head)]
        self.meta = dict(self.pairs)
        self.title = html.unescape(re.search(r"<title>(.*?)</title>", self.head).group(1))
        self.canonical = re.findall(r'<link rel="canonical" href="([^"]+)">', self.head)
        self.data = [json.loads(x) for x in LD.findall(text)]


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = pathlib.Path(cls.tmp.name) / "s"
        build.build(root=ROOT, out=cls.out)
        cls.all, cls.moved = {}, {}
        for f in sorted(cls.out.rglob("*.html")):
            path = re.sub(r"(^|/)index\.html$", r"\1", f.relative_to(cls.out).as_posix())
            text = f.read_text(encoding="utf-8")
            (cls.moved if 'http-equiv="refresh"' in text else cls.all)[path] = Head(path, text)
        cls.posts = {f'blog/{x["id"]}/': x for x in build.blog_of(ROOT / "content")["posts"]}
        cls.projects = {p["id"]: p for p in build.load_projects(ROOT / "content", SITE)}
        cls.pages = project.load(ROOT / "content")
        cls.looks = [p for p in cls.all if re.fullmatch(r"systems/[^/]+/", p) and "Design systems" in cls.all[p].title]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def case(self, path):
        """(the page of a project, the case of its folder; {} without one, or while tools/gate.py leaves it out)."""
        m = re.fullmatch(r"work/([^/]+)/", path)
        return (self.pages[m[1]], self.projects.get(m[1], {}).get("case", {})) if m else None

    def test_every_kind_of_page_is_read(self):
        for path in ("", "about/", "cv/", "process/", "method/", "stack/", "work/", "blog/", "systems/", "privacy.html"):
            self.assertIn(path, self.all)
        self.assertTrue(self.posts and self.looks and self.moved)
        self.assertTrue(set(self.posts) <= set(self.all))

    def picture(self, path):
        """The link picture of a page. A new project or post may have none yet: it then has the tags of a screen, or of the site."""
        p, post = self.case(path), self.posts.get(path)
        name = f'link-{p[0]["id"] if p else post["id"]}.jpg' if p or post else "link.png"
        return name if (FILES / name).is_file() else None

    def test_the_tags_of_every_page(self):
        for path, h in self.all.items():
            with self.subTest(path):
                self.assertEqual(h.canonical, [BASE + path])
                once = ["description", "tdm-reservation", "og:type", "og:title", "og:description", "og:url"]
                if self.picture(path):
                    once += ["og:image", "og:image:width", "og:image:height", "og:image:alt", "twitter:card"]
                    self.assertEqual(h.meta["twitter:card"], "summary_large_image")
                for key in once:
                    self.assertEqual([k for k, _ in h.pairs].count(key), 1, key)
                self.assertEqual(h.meta["tdm-reservation"], "1")
                self.assertEqual(h.meta["og:title"], h.title)
                self.assertEqual(h.meta["og:description"], h.meta["description"])
                self.assertEqual(h.meta["og:url"], BASE + path)
                self.assertEqual(h.meta["og:type"], "article" if path in self.posts else "website")

    def test_the_picture_of_every_page(self):
        for path, h in self.all.items():
            name = self.picture(path)
            if not name:
                continue
            with self.subTest(path):
                p, post = self.case(path), self.posts.get(path)
                alt = SITE["home"]["main"].replace("*", "")
                if p:
                    alt = f'{p[0]["name"]}: {build.plain(p[1].get("summary") or p[0]["line"])}'
                elif post:
                    alt = f'{post["title"]}: {post["summary"]}'
                self.assertEqual(h.meta["og:image"], BASE + name)
                self.assertEqual(h.meta["og:image:alt"], alt)
                self.assertEqual((h.meta["og:image:width"], h.meta["og:image:height"]), ("1200", "630"))
                self.assertEqual(build.image_size(self.out / name), (1200, 630))

    def test_the_icons_of_every_page_are_files_of_the_site(self):
        for path, h in {**self.all, **self.moved}.items():
            with self.subTest(path):
                here = (self.out / path) if path.endswith("/") or not path else (self.out / path).parent
                links = re.findall(r'<link rel="(icon|apple-touch-icon|manifest)" href="([^"]+)"', h.head)
                self.assertEqual([(rel, href.rsplit("/", 1)[-1]) for rel, href in links],
                                 [("icon", "favicon.ico"), ("icon", "icon.svg"), ("apple-touch-icon", "apple-touch-icon.png"), ("manifest", "manifest.webmanifest")])
                for _, href in links:
                    self.assertEqual((here / href).resolve().parent, self.out.resolve(), href)
                    self.assertTrue((here / href).is_file(), href)

    def test_a_page_that_moved_has_no_picture(self):
        for path, h in self.moved.items():
            self.assertNotIn("og:image", h.meta, path)
            self.assertEqual(h.data, [], path)

    def test_the_files_of_the_root(self):
        for f in FILES.iterdir():
            self.assertEqual((self.out / f.name).read_bytes(), f.read_bytes(), f.name)
        manifest = json.loads((self.out / "manifest.webmanifest").read_text(encoding="utf-8"))
        for icon in manifest["icons"]:
            w, h = map(int, icon["sizes"].split("x"))
            self.assertEqual(build.image_size(self.out / icon["src"]), (w, h), icon["src"])
        self.assertEqual((self.out / "robots.txt").read_text(encoding="utf-8"), f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")

    def test_a_text_of_the_head_alone(self):
        """site.toml [head]: the page itself does not show it as a whole, and its own words stay."""
        for path, own in SITE["head"].items():
            h = self.all[path.lstrip("/")]
            for key, text in own.items():
                self.assertEqual(h.title if key == "title" else h.meta[key], text, path)
        self.assertIn(build.inline(CV["summary"]), self.all["cv/"].text)
        for path in self.looks:
            name = path.split("/")[1]
            self.assertEqual(self.all[path].meta["description"], f"{name}, one of the looks of armory: one list of components, live.")
        self.assertEqual(self.all["systems/"].meta["description"], SITE["switchboard"]["line"])

    def test_the_data_of_home_and_about_is_that_of_the_site(self):
        site, me = self.all[""].data[0]["@graph"]
        about = self.all["about/"].data[0]
        role = next(r for r in CV["role"] if r["to"] == "now")
        self.assertEqual((site["@type"], site["url"], site["name"], site["description"]),
                         ("WebSite", BASE, SITE["title"], self.all[""].meta["description"]))
        self.assertEqual(site["publisher"]["@id"], me["@id"])
        self.assertEqual((about["@type"], about["url"]), ("ProfilePage", BASE + "about/"))
        for who in (me, about["mainEntity"]):
            self.assertEqual((who["@type"], who["@id"], who["name"], who["url"], who["jobTitle"], who["worksFor"]["name"]),
                             ("Person", BASE + "#pedro", SITE["title"], BASE, role["title"], role["company"]))
        who = about["mainEntity"]
        self.assertEqual(who["description"], self.all["about/"].meta["description"])
        self.assertEqual(who["homeLocation"]["name"], SITE["about"]["location"])
        self.assertEqual(who["sameAs"], [SITE["about"]["linkedin"]])
        self.assertIn(who["alumniOf"]["name"], SITE["about"]["education"])

    def test_the_data_of_a_project_and_of_a_post(self):
        seen = {"", "about/"}
        for path, h in self.all.items():
            p, post = self.case(path), self.posts.get(path)
            me = {"@type": "Person", "@id": BASE + "#pedro", "name": SITE["title"]}
            if p:
                want = {"@context": "https://schema.org", "@type": "CreativeWork", "url": BASE + path, "name": p[0]["name"], **({"genre": p[1]["kind"]} if p[1] else {}),
                        "description": h.meta["description"], "image": h.meta["og:image"], "creator": me}
            elif post:
                want = {"@context": "https://schema.org", "@type": "BlogPosting", "url": BASE + path, "headline": post["title"],
                        "description": h.meta["description"], "datePublished": str(post["date"]), "image": h.meta["og:image"], "author": {**me, "url": BASE}}
            else:
                continue
            seen.add(path)
            self.assertEqual(h.data, [want], path)
        self.assertEqual({path for path, h in self.all.items() if h.data}, seen)


class Without(unittest.TestCase):
    """page() alone, with other data than that of the site."""

    def test_a_page_without_a_picture_of_its_own_names_its_first_screen(self):
        pages = project.load(ROOT / "content")
        p = {**pages["rlx"], "id": "new", "name": "New"}
        text = build.project_page(SITE, p, {**pages, "new": p}, None)   # and with no folder: no kind, and its line
        self.assertIn(f'<meta property="og:image" content="{BASE}work/shots/{project.shots_of(p)[0]}.jpg">', text)
        self.assertIn(f"<title>New · {SITE['title']}</title>", text)
        self.assertIn(f'<meta name="description" content="{build.esc(p["line"])}">', text)
        self.assertNotIn("genre", json.loads(LD.search(text).group(1)))
        for tag in ("og:image:width", "og:image:height", "og:image:alt", "twitter:card"):
            self.assertNotIn(tag, text)

    def test_without_the_address_of_the_site_nothing_absolute(self):
        site = {k: v for k, v in SITE.items() if k != "url"}
        text = build.page(site, "A", "B", "./", "", share=build.site_share(site, []), data={"@type": "WebSite"})
        for tag in ("og:image", "og:url", "canonical", "ld+json", "twitter:card"):
            self.assertNotIn(tag, text)

    def test_data_cannot_close_its_script(self):
        text = build.page(SITE, "A", "B", "./", "", data={"name": "</script><b>"})
        self.assertEqual(json.loads(LD.search(text).group(1)), {"name": "</script><b>"})

    def test_a_wrong_key_of_head_stops_the_build(self):
        with self.assertRaises(SystemExit):
            build.page({**SITE, "head": {"/": {"titel": "x"}}}, "A", "B", "./", "")


if __name__ == "__main__":
    unittest.main()
