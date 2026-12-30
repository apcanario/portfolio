"""Tests for row PF-11: the grid of every page, measured on the screen.

What the reading of the whole site found by eye and a browser can see again: two rules with nothing between them, a rule in
two halves that do not meet, a text on a rule, words and pictures outside the page's margins, a rule of two weights in one
grid, the words of three drawings on three heights, a word under the plate of its neighbour. No figure here moves with the content.
The old addresses of armory's documentation (systems/library/) lead away and are left out, as in verify.spec.ts.

DESIGN_SITE=<folder> measures a site that is already built.
python3 -m unittest discover -s tests   (BROWSER_TESTS=1)
"""
import functools
import http.server
import io
import os
import pathlib
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
from _browser import CHROME  # noqa: E402
from test_drawings import pages  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

WIDTHS = (360, 390, 768, 1024, 1280, 1440)   # the row's three, and the first width of each layout between and after them

# [what is wrong]. The board of the looks under systems/ is a page of the library's parts: of it only the row of the names is read (below).
PROBE = r"""() => {
  const out = [], W = document.documentElement.clientWidth, seen = e => e.checkVisibility({visibilityProperty: true});
  const ruler = document.createElement('div');
  ruler.style.cssText = 'position: absolute; visibility: hidden; width: var(--edge)';
  document.body.append(ruler);
  const edge = ruler.getBoundingClientRect().width;
  ruler.remove();
  const scrolls = e => { for (; e && e !== document.body; e = e.parentElement) if (/auto|scroll/.test(getComputedStyle(e).overflowX)) return true; return false; };
  const name = e => e.tagName.toLowerCase() + (e.getAttribute('class') ? '.' + e.getAttribute('class').trim().split(/\s+/)[0] : '');

  // the texts (their ink: a capital's height round the middle of the line) and the pictures
  const things = [], walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const n = walk.currentNode, e = n.parentElement;
    if (!n.data.trim() || e.closest('script, style, noscript, svg') || !seen(e)) continue;
    const range = document.createRange(), px = parseFloat(getComputedStyle(e).fontSize);
    range.selectNodeContents(n);
    for (const b of range.getClientRects()) {
      const mid = (b.top + b.bottom) / 2;
      things.push({e, text: true, l: b.left, r: b.right, t: mid - px * .36, b: mid + px * .36, said: n.data.trim().slice(0, 30)});
    }
  }
  for (const e of document.querySelectorAll('img, svg, input')) if (seen(e)) {
    const b = e.getBoundingClientRect();
    if (b.width) things.push({e, l: b.left, r: b.right, t: b.top, b: b.bottom, said: name(e)});
  }

  // the rules: every border over or under a box at least a finger wide
  const rules = [];
  for (const e of document.querySelectorAll('main *, main, body > header, body > nav')) {
    if (e.closest('svg') || !seen(e) || scrolls(e.parentElement)) continue;
    const s = getComputedStyle(e), b = e.getBoundingClientRect();
    if (b.width < 100 || s.display === 'inline' || parseFloat(s.borderLeftWidth) && parseFloat(s.borderRightWidth)) continue;   // a frame is no rule
    for (const [side, y] of [['Top', b.top], ['Bottom', b.bottom]])
      if (parseFloat(s[`border${side}Width`]) && s[`border${side}Color`] !== 'rgba(0, 0, 0, 0)' && s[`border${side}Style`] !== 'none') rules.push({e, y, l: b.left, r: b.right});
  }
  rules.sort((a, b) => a.y - b.y);
  const meet = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l);
  for (let i = 0; i < rules.length; i++) for (let j = i + 1; j < rules.length && rules[j].y - rules[i].y < 60; j++) {
    const a = rules[i], b = rules[j];
    if (b.y - a.y < 4 || meet(a, b) < 100 || a.e.matches('details')) continue;   // the last rule of a list of folds closes it
    if (!things.some(x => x.b > a.y - 1 && x.t < b.y + 1)) out.push(`two rules with nothing between them: ${name(a.e)} "${a.e.textContent.trim().slice(0, 20)}" and ${name(b.e)}, ${Math.round(b.y - a.y)} px`);
  }
  for (const x of things) if (x.text && !x.e.closest('a, summary, button')) for (const a of rules)
    if (meet(x, a) > 0 && a.y >= x.b - 2 && a.y - x.b < 8) out.push(`"${x.said}" stands on the rule of ${name(a.e)}, ${(a.y - x.b).toFixed(1)} px`);

  // a term and its words: one rule over both, one line for both
  for (const t of document.querySelectorAll('dt')) {
    const d = t.nextElementSibling, a = t.getBoundingClientRect(), b = d.getBoundingClientRect();
    if (!seen(t) || b.left < a.right - 1) continue;
    if (parseFloat(getComputedStyle(t).borderTopWidth) && Math.abs(a.top - b.top) > .5) out.push(`the rule over "${t.textContent}" is in two halves, ${Math.abs(a.top - b.top).toFixed(1)} px apart`);
  }

  // the margins of the page. The plate of a figure's number and of the terrain hangs out of them by design
  for (const x of things) {
    if (x.e.closest('.fig-n, .fig, svg, .looks, nav.trio, .bar') || scrolls(x.e) || x.e.matches('svg')) continue;
    if (x.l < edge - 1.5 || x.r > W - edge + 1.5) out.push(`"${x.said}" leaves the margin of ${edge} px: ${x.l.toFixed(1)} to ${(W - x.r).toFixed(1)}`);
  }
  // the box that an arrow (::after) is placed in
  const frame = a => (getComputedStyle(a).position === 'static' ? a.offsetParent : a).getBoundingClientRect();
  for (const a of document.querySelectorAll('.project > a:not(.live), .chap-to')) {   // the arrow of a row
    const s = getComputedStyle(a, '::after'), r = frame(a).right - parseFloat(s.right);
    if (s.position === 'absolute' && seen(a) && r > W - edge + 1.5) out.push(`the arrow of "${a.querySelector('h3, .name')?.textContent}" leaves the margin of ${edge} px: ${(W - r).toFixed(1)}`);
  }
  // a project's two ways in stand on one line
  for (const a of document.querySelectorAll('.project > a.live:not(.home2)')) {
    const to = a.parentElement.querySelector('a:not(.live)'), top = frame(to).top + parseFloat(getComputedStyle(to, '::after').top);
    if (seen(a) && Math.abs(a.getBoundingClientRect().top - top) > 1) out.push(`the live link of "${to.querySelector('h3').textContent}" stands ${(top - a.getBoundingClientRect().top).toFixed(1)} px over the arrow`);
  }
  // the second home of an app (row PF-34) stands close under its live link, on the same right edge
  for (const a of document.querySelectorAll('.project > a.home2')) {
    const b = a.getBoundingClientRect(), up = a.previousElementSibling.getBoundingClientRect();
    if (seen(a) && (b.top < up.bottom || b.top > up.bottom + 8 || Math.abs(b.right - up.right) > 1)) out.push(`the second home of "${a.parentElement.querySelector('h3').textContent}" stands ${(b.top - up.bottom).toFixed(1)} px under the live link`);
  }
  // and the plate of the live link stands clear of the name under it
  for (const a of document.querySelectorAll('.project > a.live')) for (const x of things) {
    const b = a.getBoundingClientRect();
    if (seen(a) && x.text && !a.contains(x.e) && x.l < b.right && x.r > b.left && x.t < b.bottom + 3 && x.b > b.top) out.push(`the live link stands on "${x.said}", ${(x.t - b.bottom).toFixed(1)} px`);
  }
  // the same words over drawings that stand side by side
  for (const ul of document.querySelectorAll('.three')) {
    const at = [...ul.querySelectorAll('.six')].filter(seen).map(o => o.getBoundingClientRect());
    if (at.length > 1 && at[1].left > at[0].right && Math.max(...at.map(b => b.top)) - Math.min(...at.map(b => b.top)) > 1)
      out.push(`the words over the drawings stand at ${at.map(b => b.top.toFixed(1))}`);
    for (const o of ul.querySelectorAll('.six')) if (seen(o)) {   // each word whole, on one line, and clear of the next one
      const words = [...o.children].map(li => { const q = document.createRange(); q.selectNodeContents(li); return [...q.getClientRects()].filter(b => b.width); });
      words.forEach((b, i) => {
        const said = o.children[i].textContent;
        if (b.length > 1) out.push(`"${said}" breaks in the middle`);
        else if (i && b[0].left - words[i - 1].at(-1).right < 2) out.push(`"${said}" touches the word before it`);
      });
    }
  }
  return [...new Set(out)];
}"""

NAMES = r"""() => {
  const word = document.querySelector('#playground'), next = document.querySelector('.looks + .looks .switch');
  const range = document.createRange();
  range.selectNodeContents(word);
  const words = [...range.getClientRects()].filter(b => b.width), n = next.getBoundingClientRect();
  return {beside: words.some(b => b.top < n.bottom && b.bottom > n.top), room: n.left - Math.max(...words.map(b => b.right))};
}"""

# Row PF-31: the strips of a case (.gallery on the deep page, .strip on the brief). In a row of a strip all shots have one height;
# on the deep page and on a phone each is whole: in the shape of its file and not wider than the column, and the strip is as
# large as it may be (its narrowest shot has --shot, or its widest the column). At 390 px no portrait one is under 200 px, so that
# it can be read, and on a phone a landscape one has a row of its own. No figure is wider than its shot. Each shot opens its file.
STRIPS = r"""async () => {
  await document.fonts.ready;
  for (const i of document.images) i.loading = 'eager';
  await Promise.all([...document.images].map(i => i.decode()));
  const out = [];
  for (const strip of document.querySelectorAll('.gallery, .strip')) {
    const deep = strip.matches('.gallery'), s = getComputedStyle(strip), shots = [...strip.querySelectorAll('img')], box = shots.map(i => i.getBoundingClientRect());
    const column = strip.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight) + parseFloat(s.borderRightWidth);
    const ruler = document.createElement('div');
    ruler.style.cssText = 'position: absolute; visibility: hidden; width: var(--shot)';
    document.body.append(ruler);
    const least = ruler.getBoundingClientRect().width;
    ruler.remove();
    box.forEach((b, n) => {
      const i = shots[n], t = getComputedStyle(i), name = i.getAttribute('src'), w = b.width - 2 * parseFloat(t.borderLeftWidth), h = b.height - 2 * parseFloat(t.borderTopWidth);
      if (n && Math.abs(b.top - box[n - 1].top) < 1 && Math.abs(b.height - box[n - 1].height) > 1.5) out.push(`two heights in one strip: ${name} ${b.height.toFixed(1)}, the one before it ${box[n - 1].height.toFixed(1)}`);
      if ((deep || innerWidth < 560) && Math.abs(w - h * i.naturalWidth / i.naturalHeight) > 1.5) out.push(`${name} is cut or out of shape: ${w} x ${h}`);
      if (b.width > column + 1.5) out.push(`${name} is wider than the column: ${b.width.toFixed(1)} in ${column}`);
      const f = i.closest('.gallery > *'), cap = f?.querySelector('figcaption'), was = f?.getBoundingClientRect().width;
      if (cap) cap.style.width = 'min-content';   // a long word may be wider than a small shot
      const word = cap ? cap.getBoundingClientRect().width : 0;
      if (cap) cap.style.width = '';
      if (was > Math.max(b.width, word) + 1.5) out.push(`a hole beside ${name}: ${b.width.toFixed(1)} in ${was.toFixed(1)}`);
      if (i.closest('a')?.href !== i.src) out.push(`${name} does not open its file`);
    });
    // on a phone a landscape shot stands apart from the portrait ones, under them and as wide as the column
    const lies = shots.map(i => i.naturalWidth > i.naturalHeight), foot = Math.max(...box.filter((b, n) => !lies[n]).map(b => b.bottom));
    if (deep && innerWidth < 560) box.forEach((b, n) => {
      if (lies[n] && (b.top < foot || b.width < column - 1.5)) out.push(`the landscape ${shots[n].getAttribute('src')} has no row of its own: ${b.width.toFixed(1)} in ${column}`);
    });
    if (deep && innerWidth < 560) for (const at of [0, 1e6]) {   // and stays on the margin, whole, when the others scroll
      const margin = strip.getBoundingClientRect().left + parseFloat(s.paddingLeft);
      strip.scrollTo({left: at, behavior: 'instant'});
      shots.forEach((i, n) => { const b = i.getBoundingClientRect(); if (lies[n] && shots.some((x, m) => !lies[m]) && Math.abs(b.left - margin) > 1) out.push(`the landscape ${i.getAttribute('src')} leaves the margin: ${b.left.toFixed(1)}, not ${margin}`); });
      strip.scrollTo({left: 0, behavior: 'instant'});
    }
    const wide = box.filter((b, n) => innerWidth >= 560 || !lies[n]).map(b => b.width);
    if (deep && innerWidth === 390 && Math.min(...wide) < 200) out.push(`too small to read on a phone: ${wide.map(Math.round)}`);
    if (deep && Math.min(...wide) < least - 2 && Math.max(...wide) < column - 4) out.push(`the strip is smaller than it may be: ${wide.map(Math.round)} in ${column}`);
  }
  return out;
}"""


@unittest.skipIf(sync_playwright is None or not CHROME, "needs Playwright and Chrome")
class PageDesign(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.environ.get("DESIGN_SITE"):
            cls.site = pathlib.Path(os.environ["DESIGN_SITE"]).resolve()
        else:
            tmp = tempfile.TemporaryDirectory()
            cls.addClassCleanup(tmp.cleanup)
            cls.site = pathlib.Path(tmp.name) / "site"
            build.build(root=ROOT, out=cls.site)
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=str(cls.site)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        cls.addClassCleanup(srv.server_close)
        cls.addClassCleanup(srv.shutdown)
        cls.url = f"http://127.0.0.1:{srv.server_address[1]}/"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=CHROME)
        cls.addClassCleanup(cls.browser.close)

    def tab(self, width, scale=1):
        ctx = self.browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=scale, reduced_motion="reduce")
        self.addCleanup(ctx.close)
        return ctx.new_page()

    def open(self, page, path):
        page.goto(self.url + path)
        page.evaluate("document.fonts.ready.then(() => true)")

    def test_every_page_keeps_the_grid(self):
        read = [p for p in pages(self.site) if not p.startswith("systems/")]
        self.assertTrue(read)
        for width in WIDTHS:
            page = self.tab(width)
            for path in read:
                self.open(page, path)
                with self.subTest(page=path, width=width):
                    self.assertEqual(page.evaluate(PROBE), [])

    def test_the_name_hikiteos_is_as_written_and_on_one_line(self):
        """Pedro, 30 Dec 2026: "exactly as is, lowercase is mandatory", and never in two lines. On each page that has the name, from 280 to 2560 px:
        no letter in another case, one line, and the names in the large type inside their box."""
        probe = """() => { const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n, seen = 0;
          while ((n = w.nextNode())) { const e = n.parentElement; if (e.closest('script, style, title, desc')) continue;
            for (const m of n.data.matchAll(/hikite\\s*OS/gi)) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); seen++;
              const said = `${e.tagName} "${n.data.trim().slice(0, 40)}"`, box = r.getBoundingClientRect(), head = e.closest('h1, h2, h3');
              if (m[0] !== 'hikiteOS' || (!e.closest('svg') && getComputedStyle(e).textTransform !== 'none')) out.push(`${said}: not as written`);
              if (r.getClientRects().length > 1) out.push(`${said}: in two lines`);
              if (head && (box.right > head.getBoundingClientRect().right + 1 || box.right > innerWidth)) out.push(`${said}: out of its box`); } }
          return [seen, out]; }"""
        read = [p for p in pages(self.site) if not p.startswith("systems/") and "hikiteOS" in (self.site / p).read_text(encoding="utf-8")]
        self.assertLessEqual({"index.html", "work/index.html", "work/hikite/index.html", "work/hikite/deep/index.html", "work/esc/index.html"}, set(read))
        page = self.tab(280)
        for path in read:
            self.open(page, path)
            for width in (280, 320, 360, 390, 412, 600, 767, 768, 1023, 1024, 1280, 1440, 1920, 2560):
                page.set_viewport_size({"width": width, "height": 900})
                with self.subTest(page=path, width=width):
                    seen, bad = page.evaluate(probe)
                    self.assertGreater(seen, 0)
                    self.assertEqual(bad, [])
        self.open(page, "work/index.html")   # the proof that it can fail
        page.set_viewport_size({"width": 320, "height": 900})
        page.add_style_tag(content=".as-is { text-transform: uppercase !important; white-space: normal !important; } .duo h2 > span { max-width: 60px; } .duo .as-is { overflow-wrap: anywhere; }")
        self.assertTrue({"not as written", "in two lines"} <= {x.rsplit(": ", 1)[1] for x in page.evaluate(probe)[1]})

    def test_the_shots_of_a_strip_have_one_height(self):
        cases = [p for p in pages(self.site) if p.startswith("work/") and p != "work/index.html"]
        self.assertTrue(cases)
        for width in (320, *WIDTHS):
            page = self.tab(width)
            for path in cases:
                self.open(page, path)
                with self.subTest(page=path, width=width):
                    self.assertEqual(page.evaluate(STRIPS), [])

    def test_a_tap_opens_the_smallest_shot_large(self):
        """On a phone: of all strips the smallest shot, tapped for real, one on a brief and one on a deep page."""
        ctx = self.browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        self.addCleanup(ctx.close)
        page = ctx.new_page()
        for kind, end in ((".strip", ""), (".gallery", "deep/")):
            small = []
            for path in (p for p in pages(self.site) if p.startswith("work/") and p.endswith("/deep/index.html")):
                path = path.removesuffix("deep/index.html") + end
                self.open(page, path)
                small += [(w, path, n) for n, w in enumerate(page.locator(f"{kind} img").evaluate_all("all => all.map(i => i.getBoundingClientRect().width)"))]
            _, path, n = min(small)
            self.open(page, path)
            shot = page.locator(f"{kind} img").nth(n)
            src = shot.evaluate("i => i.src")
            with self.subTest(page=path, shot=src):
                shot.tap()
                page.wait_for_url(src, timeout=5000)
                self.assertGreater(page.locator("img").bounding_box()["width"], .85 * 390)

    def test_the_photo_stands_whole_beside_the_bio(self):
        """Row PF-35: /about/, today's photo and a wide one in its place. Never cut; from 1024 px in the left column, its top
        with the text, as high as the bio with its table and links or as wide as the column; on a phone over the bio, as wide."""
        from PIL import Image
        wide = io.BytesIO()
        Image.new("L", (1280, 800)).save(wide, "JPEG")
        for width, other in ((w, o) for w in (320, 390, 820, 1024, 1440) for o in (False, True)):
            page = self.tab(width)
            if other:
                page.route("**/about/pedro*.jpg", lambda route: route.fulfill(body=wide.getvalue(), content_type="image/jpeg"))
            self.open(page, "about/")
            p, s, text, last, ratio = page.evaluate("""() => { const at = q => { const b = document.querySelector(q).getBoundingClientRect(); return {x: b.left, y: b.top, w: b.width, h: b.height, end: b.bottom}; },
                i = document.querySelector('.portrait img'); return [at('.portrait img'), at('#bio > h2'), at('#bio > .bio-text'), at('#bio > .links'), i.naturalWidth / i.naturalHeight]; }""")
            with self.subTest(width=width, wide=other):
                self.assertEqual(ratio > 1, other)
                if width < 1024:
                    self.assertAlmostEqual(p["w"] / p["h"], ratio, delta=.01)
                    self.assertAlmostEqual(p["w"], text["w"] * (1 if width < 600 else .5), delta=1)
                    self.assertLess(p["end"], text["y"])
                    continue
                self.assertEqual(page.evaluate("getComputedStyle(document.querySelector('.portrait img')).objectFit"), "contain")
                self.assertAlmostEqual(p["y"], text["y"], delta=1)
                self.assertAlmostEqual(p["end"], last["end"], delta=1)
                self.assertLess(p["x"] + p["w"], text["x"])
                self.assertAlmostEqual(p["x"], s["x"], delta=60)   # the head runs over the margin

    def test_the_menu_of_a_phone(self):
        """Row PF-36: behind one button, as large as the screen; Escape, a link and a wider window close it; the focus stays in it and the page
        behind stands still. On a page of the board too, which keeps its own switch of the mode, and on the page of a token file."""
        for path in ("", "cv/", "systems/", "systems/groovebox/", "work/rlx/deep/"):
            page = self.tab(390)
            self.open(page, path)
            button, menu, state = page.locator(".burger"), page.locator("#menu"), lambda: page.locator(".burger").get_attribute("aria-expanded")
            with self.subTest(page=path):
                self.assertEqual((button.get_attribute("aria-label"), state(), menu.is_visible()), ("Menu", "false", False))
                page.evaluate("scrollTo(0, 60)")
                at = page.evaluate("scrollY")
                button.focus()
                page.keyboard.press("Enter")
                self.assertEqual((state(), menu.is_visible()), ("true", True))
                box = menu.bounding_box()
                self.assertEqual((box["x"], box["width"], round(box["y"] + box["height"])), (0, 390, 900))
                self.assertEqual(menu.locator("a").all_inner_texts()[-2:], ["LinkedIn", "Email"])
                small = page.locator(".bar :is(a, button)").evaluate_all("all => all.map(x => x.getBoundingClientRect()).filter(r => r.width && (r.height < 44 || r.width < 44)).length")
                self.assertEqual(small, 0)
                page.mouse.move(200, 500)
                page.mouse.wheel(0, 400)
                page.wait_for_timeout(100)
                self.assertEqual(page.evaluate("scrollY"), at)
                count = page.locator(".bar :is(a, button):visible").count()
                for key in ("Tab", "Shift+Tab"):
                    for _ in range(count + 1):
                        page.keyboard.press(key)
                        self.assertTrue(page.evaluate("!!document.activeElement.closest('.bar')"))
                page.keyboard.press("Escape")
                self.assertEqual((state(), menu.is_visible(), page.evaluate("document.activeElement.className")), ("false", False, "burger"))
                self.assertFalse(page.evaluate("!!document.querySelector('[inert]')"))
                button.click()
                page.set_viewport_size({"width": 1024, "height": 900})
                page.wait_for_function("document.querySelector('.burger').getAttribute('aria-expanded') === 'false'")
                self.assertFalse(page.evaluate("!!document.querySelector('body > [inert]')"))
                self.assertFalse(button.is_visible())
                self.assertTrue(page.locator(".bar-nav a").first.is_visible())

    def test_the_switch_and_the_links_of_the_menu(self):
        page = self.tab(390)
        self.open(page, "about/")
        page.locator(".burger").click()
        before = page.evaluate("getComputedStyle(document.body).backgroundColor")
        page.locator(".theme-switch").click()
        self.assertNotEqual(page.evaluate("getComputedStyle(document.body).backgroundColor"), before)
        self.assertRegex(page.locator(".theme-switch").get_attribute("aria-label"), r"^Theme: dark\. Switch to light$")
        page.locator(".bar-nav a", has_text="Work").click()
        page.wait_for_url("**/work/")
        self.assertFalse(page.locator("#menu").is_visible())

    def test_without_script_the_links_are_there(self):
        for width in (320, 390, 1024):
            ctx = self.browser.new_context(viewport={"width": width, "height": 900}, java_script_enabled=False)
            self.addCleanup(ctx.close)
            page = ctx.new_page()
            page.goto(self.url + "work/")
            with self.subTest(width=width):
                links = page.locator(".bar-nav a")
                self.assertEqual(links.count(), 5)
                for n in range(5):
                    box = links.nth(n).bounding_box()
                    self.assertTrue(links.nth(n).is_visible() and box["x"] + box["width"] <= width and box["height"] >= 44)
                self.assertFalse(page.locator(".burger").is_visible())

    def test_the_words_of_the_three_squares_are_eleven_px_or_more(self):
        """Row PF-36: the squares have words now, and stand beside each other only where a third of the width has room for them."""
        for width in (320, 375, 390, 767, 768, 1024, 1279, 1280, 1440):
            page = self.tab(width)
            for path in ("", "process/"):
                self.open(page, path)
                got = page.locator(".sign").evaluate_all("""all => all.map(s => { const k = s.getScreenCTM().a, w = document.documentElement.clientWidth;
                    return [Math.min(...[...s.querySelectorAll('text')].map(t => k * parseFloat(getComputedStyle(t).fontSize))), Math.max(...[...s.querySelectorAll('text')].map(t => t.getBoundingClientRect().right)) <= w]; })""")
                with self.subTest(width=width, page=path):
                    self.assertEqual(len(got), 3)
                    self.assertGreaterEqual(min(x for x, _ in got), 10.99)
                    self.assertTrue(all(ok for _, ok in got))

    def test_the_name_of_the_second_group_is_clear_of_the_first_look(self):
        """Under systems/: "Playground systems" stands beside "minimal", and the plate of a look that is on covers no letter of it."""
        for width in (360, 390, 768, 1000, 1024, 1279, 1280, 1366, 1440):
            page = self.tab(width)
            self.open(page, "systems/minimal/")
            got = page.evaluate(NAMES)
            with self.subTest(width=width):
                self.assertTrue(not got["beside"] or got["room"] >= 4, got)

    def test_the_rules_between_the_parts_have_one_weight(self):
        """The contents of a deep page: a rule of 1.5 px drawn as a box is 1 or 2 px by where it falls, as a border it has one weight."""
        from PIL import Image
        path = next(p for p in pages(self.site) if p.endswith("/deep/index.html"))
        for width, scale in ((390, 1), (390, 2), (768, 1), (1280, 1), (1280, 2), (1440, 1)):
            page = self.tab(width, scale)
            self.open(page, path)
            shot = Image.open(io.BytesIO(page.locator(".parts").screenshot())).convert("L")
            y, ink = 5 * scale, []   # over the words
            for x in range(1, shot.width):
                if shot.getpixel((x, y)) < 128:
                    ink[-1:] = [ink[-1] + 1] if shot.getpixel((x - 1, y)) < 128 and ink else ink[-1:] + [1]
            with self.subTest(width=width, scale=scale):
                self.assertTrue(ink)
                self.assertEqual(len(set(ink)), 1, ink)

    def test_the_probe_sees_each_fault(self):
        """Its own proof: a page without a fault, and one for each."""
        head = ("<style>:root { --edge: 40px; } body { margin: 0; font: 16px/1.4 monospace; } main { padding: 0 40px; } "
                "dl { display: grid; grid-template-columns: 100px 200px; } dt, dd, hr { margin: 0; border: 0; border-top: 1px solid; } p, h3 { margin: 20px 0; } "
                ".project { position: relative; } .project > a:not(.live)::after { content: '>'; position: absolute; top: 5px; right: 0; } .live { position: absolute; top: 5px; right: 40px; } "
                ".three { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; } .six { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); overflow-wrap: break-word; }</style><main>")
        row = "<div class='project' style='{}'><a><h3 style='{}'>a name that is long enough to stand under the link that is at the right of it</h3></a><a class='live' style='{}'>live</a></div>"
        words = "<div class='three'><div class='six' style='{}'><i>idea</i><i>release</i></div><div class='six'><i>idea</i><i>release</i></div></div>"
        page = self.tab(800)
        for html, fault in (("<p>words</p>", None),
                            ("<div style='border-top: 1px solid; height: 20px; border-bottom: 1px solid'></div>", "nothing between"),
                            ("<p style='margin: 0; border-bottom: 1px solid; line-height: 1'>words</p>", "stands on the rule"),
                            ("<dl><dt style='position: relative; top: 5px'>term</dt><dd>words</dd></dl>", "in two halves"),
                            ("<p style='margin-left: -6px'>words</p>", "leaves the margin"),
                            (row.format("", "padding-top: 30px", ""), None),
                            (row.format("margin-right: -9px", "padding: 30px 60px 0 0", "right: 60px"), "the arrow of"),
                            (row.format("", "padding-top: 30px", "top: 0"), "over the arrow"),
                            (row.format("", "margin: 0; padding-top: 20px", ""), "the live link stands on"),
                            (words.format(""), None),
                            (words.format("margin-top: 5px"), "the words over the drawings"),
                            (words.format("width: 80px"), "breaks in the middle"),
                            (words.format("width: 80px; white-space: nowrap"), "touches the word before")):
            page.set_content(head + html)
            got = page.evaluate(PROBE)
            with self.subTest(fault=fault):
                self.assertEqual(got, []) if fault is None else self.assertIn(fault, " ".join(got))
        svg = "data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20width=%22{}%22%20height=%22200%22/%3E"

        def strip(*shots, to=""):   # (the width of the file, 200 high; width and height on the page)
            return "<div class='gallery'>" + "".join(f'<a href="{to or svg.format(of)}"><img src="{svg.format(of)}" style="width:{w}px;height:{h}px"></a>' for of, w, h in shots) + "</div>"
        for html, fault in ((strip((100, 100, 200), (300, 300, 200)), None),
                            (strip((100, 100, 200), (300, 150, 100)), "two heights"),
                            (strip((100, 100, 200), (300, 200, 200)), "out of shape"),
                            (strip((100, 200, 400), (300, 600, 400)), "wider than the column"),
                            (strip((100, 50, 100), (300, 150, 100)), "smaller than it may be"),
                            (strip((100, 100, 200)).replace('<a ', '<a style="width:150px" '), "a hole beside"),
                            (strip((100, 100, 200), to="#"), "does not open")):
            page.set_content("<style>:root { --shot: 100px; } .gallery { display: flex; width: 500px; } a { flex: none; } img { display: block; }</style>" + html)
            got = page.evaluate(STRIPS)
            with self.subTest(fault=fault):
                self.assertEqual(got, []) if fault is None else self.assertIn(fault, " ".join(got))
        page.set_viewport_size({"width": 390, "height": 900})
        for html, fault in ((strip((100, 200, 400), (300, 360, 240)), None),
                            (strip((100, 200, 400), (300, 150, 100)), "no row of its own"),
                            (strip((100, 200, 400), (300, 360, 240)).replace("width:360px", "margin-left:20px;width:360px"), "leaves the margin"),
                            (strip((100, 100, 200), (300, 360, 240)), "too small to read")):
            page.set_content("<style>:root { --shot: 100px; } body { margin: 0; } .gallery { display: flex; flex-wrap: wrap; width: 360px; } a { flex: none; } img { display: block; }</style>" + html)
            got = page.evaluate(STRIPS)
            with self.subTest(fault=fault):
                self.assertEqual(got, []) if fault is None else self.assertIn(fault, " ".join(got))


if __name__ == "__main__":
    unittest.main()
