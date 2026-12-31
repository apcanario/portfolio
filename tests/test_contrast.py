"""Row PF-38: every word on the pages of the projects and on /work/ can be read where its ground is weakest, map lines included. Chromium draws a
page with its words and without them; where the two differ there are letters, and the page without words has what is behind each of them.

A word of a picture and a large text (24 px, or 18.66 px bold) need 3 to 1, any other text 4.5. Two runs hold both layouts and both themes: a phone
in light and a computer in dark. The pictures have the same colours in both. The parts with text on the plain ground alone are left out: tools/contrast.py
and the rule pack have them.

python3 -m unittest discover -s tests   (BROWSER_TESTS=1; about 45 seconds)
"""
import functools
import io
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import contrast  # noqa: E402
from _browser import CHROME  # noqa: E402
from test_project import PAGES, InChromium, sync_playwright  # noqa: E402

try:
    from PIL import Image, ImageChops
except ImportError:   # pragma: no cover
    Image = None

LAYOUTS = ((390, "light"), (1440, "dark"))
PART = 60       # of 255: how much a word must change a pixel for the pixel to be a letter, not its soft edge
FEW = 0.02      # the share of the letters' pixels that may be under the least: the corner of one letter on a crossing of two lines

# The parts whose words stand on something drawn; a screen is a photograph of an app, so it is taken out. Then every word with its colour, its size
# and its place: a word of a drawing by its <text>, any other by the lines that it fills.
WORDS = """() => {
  document.head.insertAdjacentHTML('beforeend', `<style>#why, #two, #shaped, #here, #ethos { display: none !important; } .screen, .bar { visibility: hidden !important; } *, ::before, ::after { animation: none !important; transition: none !important; }
    .no-words :is(h1, h2, h3, p, a, span, li, dt, dd, summary) { color: transparent !important; } .no-words text { fill: transparent !important; }</style>`);
  const out = [], at = (r, e, words, colour) => { const cs = getComputedStyle(e), k = e.ownerSVGElement ? e.getScreenCTM().a : 1, size = parseFloat(cs.fontSize) * k;
    if (r.width > 1 && r.height > 1) out.push({words: words.trim().slice(0, 30), colour, size, bold: +cs.fontWeight >= 700, picture: !!e.closest('.pic'), box: [r.left + scrollX, r.top + scrollY, r.right + scrollX, r.bottom + scrollY]}); };
  const seen = e => e.checkVisibility({visibilityProperty: true}) && !e.closest('.sr, .shared, .tech');
  for (const part of document.querySelectorAll('main > section, main > nav')) {
    const walk = document.createTreeWalker(part, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) { const e = n.parentElement;
      if (!n.data.trim() || !seen(e) || e.closest('title, desc, script, style')) continue;
      if (e.closest('svg')) { const t = e.closest('text'), c = t.closest('.pic') || document.documentElement, p = c.getBoundingClientRect(), r = t.getBoundingClientRect();
        const cut = c === document.documentElement ? r : new DOMRect(Math.max(r.left, p.left), Math.max(r.top, p.top), Math.min(r.right, p.right) - Math.max(r.left, p.left), Math.min(r.bottom, p.bottom) - Math.max(r.top, p.top));
        at(cut, t, n.data, getComputedStyle(t).fill); continue; }
      const range = document.createRange(); range.selectNodeContents(n);
      for (const r of range.getClientRects()) if (r.right > 0 && r.left < innerWidth) at(r, e, n.data, getComputedStyle(e).color);
    } }
  return out; }"""


ratio = functools.lru_cache(maxsize=None)(contrast.ratio)


def hexed(colour):
    """rgb(1, 2, 3) as #010203."""
    return "#" + "".join(f"{round(float(x)):02x}" for x in colour[colour.index("(") + 1:-1].split(",")[:3])


def weakest(words, behind, w):
    """The contrast of a word with what is behind its letters, at the weakest point: None where no letter is on the picture (a row that goes on)."""
    x0, y0, x1, y1 = (max(0, round(v)) for v in w["box"])
    box = (x0, y0, min(x1, words.width), min(y1, words.height))
    if box[2] <= box[0] or box[3] <= box[1]:
        return None
    a, b = words.crop(box), behind.crop(box)
    bands = ImageChops.difference(a, b).split()
    mask = ImageChops.lighter(ImageChops.lighter(bands[0], bands[1]), bands[2]).point(lambda v: 255 if v > PART else 0)
    letters = Image.new("RGBA", b.size)
    letters.paste(b, mask=mask)   # what is no letter stays clear
    count = {c[:3]: n for n, c in letters.getcolors(b.width * b.height) if c[3]}
    if not count:
        return 1.0   # a word that changes no pixel is not seen at all
    left, ink = sum(count.values()) * FEW, hexed(w["colour"])
    for r, n in sorted((ratio(ink, "#%02x%02x%02x" % c), n) for c, n in count.items()):
        left -= n
        if left < 0:
            return r


def least(w):
    return 3 if w["picture"] or w["size"] >= 24 or w["bold"] and w["size"] >= 18.66 else 4.5


@unittest.skipUnless(sync_playwright and CHROME and Image, "needs Playwright, Chrome and Pillow")
class Words(InChromium):
    def faults(self, page, path, spoil=""):
        """(how many words were read, the ones that are too weak) of one page."""
        page.goto(self.url + path)
        page.evaluate("document.fonts.ready")
        words = page.evaluate(WORDS)
        if spoil:
            page.add_style_tag(content=spoil)
        shots = []
        for off in (False, True):
            page.evaluate("off => document.documentElement.classList.toggle('no-words', off)", off)
            shots.append(Image.open(io.BytesIO(page.screenshot(full_page=True))).convert("RGB"))
        got = [(w, weakest(*shots, w)) for w in words]
        return len(got), [f"/{path} {w['words']!r} {w['size']:.0f} px: {r:.2f}, at least {least(w)}" for w, r in got if r is not None and r < least(w)]

    def test_every_word_is_read_at_its_weakest_point(self):
        for width, scheme in LAYOUTS:
            page = self.tab(width, color_scheme=scheme)
            for path in ("work/", *(f"work/{i}/" for i in PAGES)):
                with self.subTest(page=path, width=width, scheme=scheme):
                    n, bad = self.faults(page, path)
                    self.assertGreater(n, 15)
                    self.assertEqual(bad, [])

    def test_a_line_of_the_map_through_a_word_is_caught(self):
        """The proof that it can fail: the maps at full strength, as white lines through white letters."""
        page = self.tab(390)
        for path in ("work/academy/", "work/esc/"):
            self.assertTrue(self.faults(page, path, ".lines { opacity: 1; } .pic text { stroke: none; }")[1], path)


if __name__ == "__main__":
    unittest.main()
