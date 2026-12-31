#!/usr/bin/env python3
"""Measure the page of a project in headless Chromium (rows R7 and PF-37): the order of its parts, the first screen, how high one thing of it
is, the blank areas, the size of its reading text, and whether anything makes the page scroll sideways.

    python3 tools/sheet.py [site/] [--widths 412,1024,1280] [--blank-widths 1280] [--json]

For each page (site/work/<id>/index.html, but an address that only leads on), in its own web fonts, light scheme (a scheme changes no metric), at each
width (a screen 915 px tall under 600 px, 800 px from 600), it prints the height of the page and of each part, then every finding of the rules below.
Exit 1 on any finding; 2 when Playwright or its Chromium is not installed. The same rules run in tests/test_sheet.py, on fixtures and on the
built site.

  order     the parts of the page (the sections and the nav in main) are those of ORDER, each once, every one of NEEDED among them, and each
            starts where the one before it ends or below
  fold      at 412 x 915 the name and the line of the project end above the fold, and so does the button to the app
  tall      at 412 no one thing (a step, a screen with its words, a call, a technical detail) is taller than ITEM_MAX: it is seen whole, on
            one screen under the bar
  blank     at the widths of BLANK_WIDTHS no part holds a blank area taller than BLANK_MAX: the tallest stretch of its content box (its
            padding left out) that no line of text, image or drawing covers, at its top, between two of them or under the last
  beside    there, a row of steps or of calls leaves no more than BESIDE_MAX to the right of its last picture or text
  cut       no word of the picture beside the name, the project's logo, leaves the picture
  small     no reading text is under READ_MIN px: a text that is not in capitals. The words of a drawing are the rule pack's (rule small)
  sideways  the page is as wide as the screen, and the row of the screens (.flow > ol) alone scrolls

Standard library plus Playwright.
"""
import argparse
import functools
import http.server
import json
import pathlib
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORDER = ("p-hero", "why", "strategy", "screens", "works", "built", "two", "shaped", "here", "ethos", "pledge", "ends", "next")   # the drawing's
NEEDED = tuple(p for p in ORDER if p not in ("works", "two"))   # docs/CONTRACT.md: a page may have no key for these two
FOLD = 915          # px: the phone's screen at 412 px wide
PHONE = 412
ITEM_MAX = 855      # px: the phone's screen less the bar (60 px)
BLANK_MAX = 160     # px: the tallest blank area a part may hold
BLANK_WIDTHS = (1280,)
BESIDE_MAX = 160    # px: the widest blank beside a row of steps or calls (at BLANK_WIDTHS)
READ_MIN = 14       # px: the least size of the reading text
WIDTHS = (412, 1024, 1280)

MEASURE = r"""() => {
  const R = e => e.getBoundingClientRect(), Y = scrollY, main = document.querySelector('main');
  if (!main || !main.querySelector('.p-hero')) return null;
  // the content of an element: each drawn line of its text, each image and each drawing (an svg's own box, not its
  // insides), as [top, bottom] on the page's y axis. The ground behind a part (.back) is no content
  const shown = e => { const cs = getComputedStyle(e); return cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const content = el => {
    const out = [];
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      if (!n.data.trim()) continue;
      const p = n.parentElement;
      if (p.closest('svg') || !shown(p)) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const r of rg.getClientRects()) if (r.height > 0 && r.width > 0) out.push([r.top, r.bottom]);
    }
    for (const m of [el, ...el.querySelectorAll('img, svg:not(.back)')]) {
      if (!['img', 'svg'].includes(m.tagName.toLowerCase())) continue;
      if (m.tagName.toLowerCase() === 'svg' && m.parentElement.closest('svg')) continue;
      const r = R(m); if (r.height > 0 && r.width > 0) out.push([r.top, r.bottom]);
    }
    return out;
  };
  // the tallest stretch of [top, bottom] that no piece of content covers: above the first, between two, under the last
  const gap = (spans, top, bottom) => {
    if (bottom - top <= 0) return 0;
    const s = spans.map(([a, b]) => [Math.max(a, top), Math.min(b, bottom)]).filter(([a, b]) => b > a)
      .sort((p, q) => p[0] - q[0]);
    let at = top, most = 0;
    for (const [a, b] of s) { most = Math.max(most, a - at); at = Math.max(at, b); }
    return Math.max(most, bottom - at);
  };
  const inner = el => {
    const r = R(el), cs = getComputedStyle(el);
    return [r.top + parseFloat(cs.paddingTop) + parseFloat(cs.borderTopWidth),
            r.bottom - parseFloat(cs.paddingBottom) - parseFloat(cs.borderBottomWidth)];
  };
  const name = e => e.id || ['p-hero', 'pledge', 'ends'].find(c => e.classList.contains(c)) || e.tagName.toLowerCase();
  const parts = [...main.children].filter(e => ['SECTION', 'NAV'].includes(e.tagName)).map(e => {
    const r = R(e), [t, b] = inner(e);
    return {name: name(e), top: r.top + Y, bottom: r.bottom + Y, height: r.height, blank: Math.max(0, gap(content(e), t, b))};
  });
  const items = [...main.querySelectorAll('.steps > li, .flow li, .calls > article, .tech > dl > div')].map(e => ({what: name(e.closest('section')) + ' "' +
    (e.querySelector('h3, p, dt') || e).textContent.trim().slice(0, 24) + '"', height: e.checkVisibility({contentVisibilityAuto: true}) ? R(e).height : 0}));   // in a closed details: nothing to see
  const beside = [...main.querySelectorAll('.steps, .calls')].map(e => {   // the row is as wide as its last thing reaches
    const cs = getComputedStyle(e), kids = [...e.children].map(R), rows = [...new Set(kids.map(k => Math.round(k.top)))];
    return {what: name(e.closest('section')), room: Math.max(...rows.map(t => R(e).right - parseFloat(cs.paddingRight) - Math.max(...kids.filter(k => Math.round(k.top) === t).map(k => k.right))))};
  });
  const first = Object.fromEntries(['h1', '.line', '.go'].map(q => [q, main.querySelector('.p-hero ' + q)]).filter(([, e]) => e).map(([q, e]) => [q, R(e).bottom + Y]));
  const pic = main.querySelector('.p-hero > .pic'), box = pic && R(pic);
  const cut = [...(pic ? pic.querySelectorAll('text') : [])].map(t => [t.textContent, R(t)]).map(([word, b]) => ({word, by: Math.max(box.left - b.left, b.right - box.right, box.top - b.top, b.bottom - box.bottom)}));
  const small = [], w = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    const p = n.parentElement, cs = getComputedStyle(p), fs = parseFloat(cs.fontSize);
    if (!n.data.trim() || p.closest('svg, script') || cs.textTransform === 'uppercase' || !shown(p)) continue;
    if (fs < %READ_MIN% - 0.01) small.push({text: n.data.trim().slice(0, 40), fs, where: p.tagName.toLowerCase() + '.' + p.className});
  }
  const doc = document.documentElement;
  const sideways = [...document.querySelectorAll('main *')].filter(e => /auto|scroll/.test(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 1 && !e.matches('.flow > ol'))
    .map(e => e.tagName.toLowerCase() + '.' + e.className);
  return {height: doc.scrollHeight, over: doc.scrollWidth - innerWidth, sideways, parts, items, beside, first, cut, small};
}""".replace("%READ_MIN%", str(READ_MIN))


def findings(m, width, viewport_h, blank_widths=BLANK_WIDTHS):
    """Each rule's findings for one measured page at one width: [(rule, detail)]."""
    if m is None:
        return [("order", "no page of a project")]
    out, parts = [], m["parts"]
    names = [p["name"] for p in parts]
    if names != [n for n in ORDER if n in names] or not set(NEEDED) <= set(names):
        out.append(("order", f"the parts are {names}, not in the order of {list(ORDER)} with each of {list(NEEDED)}"))
    for a, b in zip(parts, parts[1:]):
        if b["top"] < a["bottom"] - 0.5:
            out.append(("order", f"{b['name']} starts at {b['top']:.0f}, over the end of {a['name']} at {a['bottom']:.0f}"))
    if width == PHONE and viewport_h == FOLD:
        out += [("fold", f"{q} ends at {y:.0f} px, under the fold at {FOLD}") for q, y in m["first"].items() if y > FOLD + 0.5]
    if width == PHONE:
        out += [("tall", f"{x['what']} is {x['height']:.0f} px tall, over {ITEM_MAX}") for x in m["items"] if x["height"] > ITEM_MAX + 0.5]
    if width in blank_widths:
        out += [("blank", f"{p['name']} holds a blank area {p['blank']:.0f} px tall, over {BLANK_MAX}") for p in parts if p["blank"] > BLANK_MAX + 0.5]
        out += [("beside", f"{x['what']} leaves a blank {x['room']:.0f} px wide beside a row, over {BESIDE_MAX}") for x in m["beside"] if x["room"] > BESIDE_MAX + 0.5]
    out += [("cut", f"{x['word']!r} leaves its picture by {x['by']:.0f} px") for x in m["cut"] if x["by"] > 0.5]
    out += [("small", f"{x['where']} {x['text']!r} is {x['fs']} px, under {READ_MIN}") for x in m["small"]]
    if m["over"] > 0:
        out.append(("sideways", f"the page is {m['over']} px wider than the screen"))
    return out + [("sideways", f"{e} scrolls") for e in m["sideways"]]


def viewport(width):
    return FOLD if width < 600 else 800


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(site):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


LOAD = """async () => { await document.fonts.ready;
  await Promise.all([...document.fonts].filter(f => f.status === 'loading').map(f => f.loaded.catch(() => null)));
  for (const i of document.images) i.loading = 'eager';
  await Promise.all([...document.images].map(i => i.decode().catch(() => null)));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }"""


def measure(site, paths, widths=WIDTHS, browser=None):
    """{(path, width): what MEASURE returns} for each page path (under site/, ending in /) at each width."""
    from playwright.sync_api import sync_playwright
    srv, base = serve(site)
    out = {}
    try:
        with (sync_playwright() if browser is None else _Nothing()) as p:
            b = browser or p.chromium.launch()
            try:
                for width in widths:
                    ctx = b.new_context(viewport={"width": width, "height": viewport(width)}, color_scheme="light")
                    page = ctx.new_page()
                    for path in paths:
                        page.goto(f"{base}/{path}")
                        page.evaluate(LOAD)
                        out[path, width] = page.evaluate(MEASURE)
                    ctx.close()
            finally:
                if browser is None:
                    b.close()
    finally:
        srv.shutdown()
        srv.server_close()
    return out


class _Nothing:
    def __enter__(self):
        return None

    def __exit__(self, *a):
        return False


def pages(site):
    """The pages of the projects; an address that only leads on is none."""
    return [f"work/{d.name}/" for d in sorted((pathlib.Path(site) / "work").iterdir())
            if (d / "index.html").exists() and 'http-equiv="refresh"' not in (d / "index.html").read_text(encoding="utf-8")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("site", nargs="?", default=str(ROOT / "site"))
    ap.add_argument("--widths", default=",".join(map(str, WIDTHS)))
    ap.add_argument("--blank-widths", default=",".join(map(str, BLANK_WIDTHS)),
                    help="the widths the rule blank holds at (a report: the rule is BLANK_WIDTHS)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("Playwright is not installed", file=sys.stderr)
        return 2
    widths = [int(w) for w in a.widths.split(",")]
    blank_widths = tuple(int(w) for w in a.blank_widths.split(",") if w)
    got = measure(pathlib.Path(a.site), pages(a.site), widths)
    bad = []
    rows = []
    for (path, width), m in sorted(got.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        f = findings(m, width, viewport(width), blank_widths)
        bad += [(path, width, r, d) for r, d in f]
        rows.append({"page": path, "width": width, "height": m and m["height"],
                     "parts": m and [{"name": x["name"], "height": round(x["height"]), "blank": round(x["blank"])} for x in m["parts"]]})
    if a.json:
        print(json.dumps({"pages": rows, "findings": [dict(zip(("page", "width", "rule", "detail"), x)) for x in bad]},
                         indent=1))
    else:
        for r in rows:
            print(f"{r['width']:5} {r['page']:22} {r['height']:5} px  " +
                  "  ".join(f"{x['name']} {x['height']}" + (f" (blank {x['blank']})" if x["blank"] > 0 else "") for x in r["parts"] or []))
        for path, width, rule, detail in bad:
            print(f"FAIL {rule:8} {path} {width} px: {detail}")
        print(f"{len(rows)} pages measured, {len(bad)} finding{'' if len(bad) == 1 else 's'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
