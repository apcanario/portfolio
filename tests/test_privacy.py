"""Row PV-8: /privacy.html says the words that Pedro approved on 27 December 2026, the foot of each page leads to it, and each page
carries the mark of TDMRep; and no page asks another host for anything, which is what the promise says.
Standard library only: python3 -m unittest tests.test_privacy
"""
import contextlib
import html
import io
import pathlib
import re
import sys
import tempfile
import unittest
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import library  # noqa: E402

# Word for word, as he approved them. A change here needs his word.
TITLE, DATE = "Privacy", "27 December 2026"
WORDS = [
    ("What I collect", "Nothing. There is no account, and no ads, analytics or tracking. I will never gather your data. I will never use this site, or anything that you do on it, to train AI or large language models. This holds for everything that I publish."),
    ("What the host sees", "The site is on GitHub. Like any host, GitHub gets the address of your connection when you open a page. I don't get it."),
    ("Changes", "That promise does not change. If another part of this page changes, the new text comes to this address with a new date."),
    ("Copyright", "All rights reserved. You may not use my work, or any part of it, to train, test or improve AI or machine learning models, and you may not mine it for text and data. This reserves my rights under Article 4(3) of Directive (EU) 2019/790. Parts that come with their own licence keep it."),
]
MARK = '<meta name="tdm-reservation" content="1">'
OTHER = r"""["']?((?:https?:)?//[^)"'\s]+)"""


class Privacy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = pathlib.Path(tmp.name) / "site"
        with contextlib.redirect_stderr(io.StringIO()):
            build.build(out=cls.out)
        cls.site = build.load_toml(ROOT / "site.toml")
        cls.base = cls.site["url"]
        if library.conf(cls.site)["public"]:
            library.write(cls.out)
        cls.pages = {p.relative_to(cls.out).as_posix(): p.read_text(encoding="utf-8") for p in sorted(cls.out.rglob("*.html"))}

    def test_the_page_says_the_approved_words_and_no_others(self):
        main = re.search(r"<main>(.*?)</main>", self.pages["privacy.html"], re.S)[1]
        said = [html.unescape(t).strip() for t in re.split(r"<[^>]+>", main) if t.strip()]
        self.assertEqual(said, [DATE, TITLE, *(t for part in WORDS for t in part)])
        self.assertEqual(re.findall(r"<h1[^>]*>(.*?)</h1>", main), [TITLE])
        self.assertEqual(re.findall(r"<h2[^>]*>(.*?)</h2>", main), [head for head, _ in WORDS])

    def test_the_foot_of_each_page_leads_to_it(self):
        framed = f"{library.FOLDER}/try/"   # an example in a frame of another page, whose foot has the link
        for name, text in self.pages.items():
            if name.startswith(framed):
                continue
            with self.subTest(name):
                foot = re.findall(r"<footer\b.*?</footer>", text[text.rfind("</main>"):], re.S)
                self.assertEqual(len(foot), 1)
                links = [urllib.parse.urljoin(self.base + name, to) for to, word in re.findall(r'<a href="([^"]*)">([^<]*)</a>', foot[0]) if word == TITLE]
                self.assertEqual(links, [self.base + "privacy.html"])

    def test_the_way_home_from_it(self):
        home = re.search(r'class="bar-home" href="([^"]*)"', self.pages["privacy.html"])[1]
        self.assertEqual(urllib.parse.urljoin(self.base + "privacy.html", home), self.base)

    def test_each_page_has_the_mark_in_its_head(self):
        for name, text in self.pages.items():
            with self.subTest(name):
                self.assertEqual(text.count(MARK), 1)
                self.assertLess(text.index(MARK), text.index("<body"))

    def test_no_page_asks_another_host(self):
        """A font, a script, a picture, a style, a frame, a form or a fetch: each is of the site itself. A link that a reader follows is no request."""
        for p in sorted(self.out.rglob("*")):
            if p.suffix not in (".html", ".css", ".js", ".svg"):
                continue
            text, name, asked = p.read_text(encoding="utf-8"), p.relative_to(self.out).as_posix(), []
            for tag, more in re.findall(r"<(script|link|img|iframe|source|video|audio|object|embed|form|image|use)\b([^>]*)>", text):
                if 'rel="canonical"' not in more:
                    asked += re.findall(r"""\b(?:src|srcset|href|action|data|poster)=""" + OTHER, more)
            if p.suffix == ".html":   # what runs or paints; "from https://..." in a sentence asks nothing
                text = " ".join(re.findall(r"<(?:script|style)\b[^>]*>(.*?)</(?:script|style)>", text, re.S) + re.findall(r'\sstyle="([^"]*)"', text))
            asked += re.findall(r"(?:url\(|@import\s+|\bimport\s+|\bfrom\s+|fetch\(\s*|sendBeacon\(\s*|WebSocket\(\s*)" + OTHER, text)
            with self.subTest(name):
                self.assertEqual(asked, [])


if __name__ == "__main__":
    unittest.main()
