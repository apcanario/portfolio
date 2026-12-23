#!/usr/bin/env python3
"""Measure the brief's sheet in headless Chromium (row R7, PLAN §7): the order of its cells, the first screen, the
height of each cell, the blank areas a grid leaves in its cells, and the size of its reading text; and the blank
areas of the method page's bands (row X31).

    python3 tools/sheet.py [site/] [--widths 412,1024,1280] [--blank-widths 1280] [--json]

For each brief (site/work/<id>/index.html), in the page's own web fonts, light scheme (a scheme changes no metric),
at each width (a screen 915 px tall at 412 and under 600 px, 800 px from 600), it prints the page's height and each
cell's top, height and blank area (and where it is: the cell or a column), then every finding of the rules below.
Exit 1 on any finding; 2 when Playwright or its Chromium is not installed. The same rules run in tests/test_sheet.py, on fixtures and on the built site.

  order   the cells (.sheet > .cell) are those of ORDER, each once, every one of NEEDED among them (a lead figure
          and What I took from it are there when the case has them), in ORDER's order in the page and on the screen:
          each starts below the one before it, or on the same line and to its right
  fold    at 412 x 915 the four stats end above the fold and the shots begin above it: the bottom of .c-stats and
          the top of the strip's first image are at most FOLD (915) px from the top of the page
  tall    at 412 no cell is taller than CELL_MAX (640) px; the lead figure's (.c-lead) at most LEAD_MAX
  blank   at the widths of BLANK_WIDTHS (1280) no cell, and no call of the key calls' row, holds a blank
          area taller than BLANK_MAX (160) px: the tallest stretch of its content box (its padding left out) that no
          line of text, image or drawing covers, at its top, between two of them or under the last (an empty box is
          all blank); and inside it, each column: a block set beside a sibling block (a grid's or a flex row's items,
          a block beside a float) holds the room of the row they share, from the top of the highest to the foot of
          the lowest (its own padding left out), and the tallest stretch of that row its own content leaves uncovered
          is blank too, so a short column beside a tall one fails though the cell's lowest line is at its foot.
          Measured on the y axis (a blank to the side of a block is not); `--blank-widths` reports it at other widths
  beside  at the widths of BLANK_WIDTHS (1280) no cell leaves a blank wider than BESIDE_MAX (160) px beside its
          images and drawings: from the right edge of the rightmost of them (or of a line of text level with them,
          if it runs further) to the right of the cell's content box (row T2b: the three shots left the
          right third of their row empty at 1280, which blank, measured on the y axis only, did not see)
  small   no reading text of the sheet is under READ_MIN (14) px: a text set in the proportional face and not in
          capitals (the labels, the tags and the drawings' labels are Space Mono or capitals, and keep their 11 px)

Row X31, the bands of the pages of BAND_PAGES (/method/), at the widths of BAND_WIDTHS (1024 to 2560), light and dark:

  band    no content band (main > .band; not the page's head, .hero, its title in one line of display type) holds
          a blank area taller than BLANK_MAX (160) px and at least BAND_SHARE (a quarter) of its content box wide: a
          rectangle of its content box (its padding left out) that no line of text, image or drawing covers (a
          drawing is its svg's own box). Measured in two dimensions on a raster of BAND_STEP (4) px: the room beside
          a figure narrower than its band, under a short column, or in the empty cell of a grid's last row is blank;
          a band's rules and grounds are not content and cover nothing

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
# the brief's cells in order; c-lead only in a case with `lead_figure` (row P3)
ORDER = ("c-head", "c-summary", "c-stats", "c-shots", "c-lead", "c-key", "c-learned", "deep-link")
NOTES_ORDER = ("c-head", "c-summary", "c-lead", "c-stats", "c-key", "c-learned", "c-early", "deep-link")   # row PF9: a case
#              with four texts in place of the stats and no shots: the lead figure stands between the opening and the texts
NEEDED = ("c-head", "c-summary", "c-stats", "c-shots", "c-key", "deep-link")   # the cells every brief has
FOLD = 915          # px: the phone's screen at 412 px wide
PHONE = 412
CELL_MAX = 640      # px: no cell of the brief taller at 412
LEAD_MAX = 900      # px: the lead figure cell at 412 (row P3: one drawing and its caption)
BLANK_MAX = 160     # px: the tallest blank area a cell may hold
BLANK_WIDTHS = (1280,)
BESIDE_MAX = 160    # px: row T2b, the widest blank a cell may leave beside its images and drawings (at BLANK_WIDTHS)
READ_MIN = 14       # px: the least size of the brief's reading text
WIDTHS = (412, 1024, 1280)
BAND_PAGES = ("method/",)                    # row X31: the pages whose bands the rule band measures
BAND_WIDTHS = (1024, 1280, 1440, 1920, 2560)
BAND_SHARE = 0.25   # a blank area of a band counts when it is at least this share of the band's content box wide
BAND_STEP = 4       # px: the raster the bands' blank areas are measured on

MEASURE = r"""() => {
  const R = e => e.getBoundingClientRect(), Y = scrollY;
  const sheet = document.querySelector('.sheet');
  if (!sheet) return null;
  // the content of an element: each drawn line of its text, each image and each drawing (an svg's own box, not its
  // insides), as [top, bottom] on the page's y axis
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
    for (const m of [el, ...el.querySelectorAll('img, svg')]) {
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
  const block = e => !getComputedStyle(e).display.startsWith('inline') && shown(e) && R(e).width > 0;
  // the blank of an element: the tallest stretch of its content box that no line, image or drawing covers (an empty
  // box is all blank); then, inside it, every column: a block whose sibling block sits beside it (a grid's or a flex
  // row's items, a float beside a block) holds the room of the row they share, from the top of the highest to the
  // foot of the lowest, and its blank is the tallest stretch of that row its own content leaves uncovered. The most
  // of all of these, and where it is.
  const blank = el => {
    const [t, b] = inner(el);
    let most = gap(content(el), t, b), where = 'the cell';
    for (const d of [el, ...el.querySelectorAll('*')]) {
      if (d.closest('svg') || !block(d)) continue;
      const kids = [...d.children].filter(block);
      for (const c of kids) {
        const rc = R(c);
        const beside = kids.filter(o => o !== c && (R(o).left >= rc.right - 1 || R(o).right <= rc.left + 1) &&
                                        Math.min(R(o).bottom, rc.bottom) - Math.max(R(o).top, rc.top) > 1);
        if (!beside.length) continue;
        const [ct, cb] = inner(c);
        let top = Math.min(rc.top, ...beside.map(o => R(o).top)), bot = Math.max(rc.bottom, ...beside.map(o => R(o).bottom));
        // its own padding is not blank: the row is cut to its content box where the box reaches the row's edge
        if (rc.top <= top + 0.5) top = ct;
        if (rc.bottom >= bot - 0.5) bot = cb;
        top = Math.max(top, t); bot = Math.min(bot, b);
        const g = gap(content(c), top, bot);
        if (g > most) { most = g; where = `the column ${c.tagName.toLowerCase()}${c.className && typeof c.className === 'string' ? '.' + c.className.trim().split(/\s+/).join('.') : ''}`; }
      }
    }
    return {blank: Math.max(0, most), where};
  };
  // row T2b: the blank beside a cell's images and drawings: from the right edge of the rightmost of them (or of a
  // line of text level with them, further right) to the right of the cell's content box, over the rows they span
  const beside = el => {
    const r = R(el), cs = getComputedStyle(el);
    const right = r.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth);
    const media = [...el.querySelectorAll('img, svg')].filter(m => !m.parentElement.closest('svg') && shown(m))
      .map(R).filter(q => q.width > 0 && q.height > 0);
    if (!media.length) return 0;
    const top = Math.min(...media.map(q => q.top)), bot = Math.max(...media.map(q => q.bottom));
    let edge = Math.max(...media.map(q => q.right));
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      if (!n.data.trim() || n.parentElement.closest('svg') || !shown(n.parentElement)) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const q of rg.getClientRects()) if (q.width > 0 && Math.min(q.bottom, bot) - Math.max(q.top, top) > 1) edge = Math.max(edge, q.right);
    }
    return Math.max(0, right - edge);
  };
  const cells = [...sheet.children].filter(c => c.classList.contains('cell')).map(c => {
    const r = R(c);
    return {cls: [...c.classList].filter(k => k !== 'cell' && k !== 'block').join(' '), top: r.top + Y, left: r.left,
            bottom: r.bottom + Y, height: r.height, beside: beside(c), ...blank(c)};
  });
  const decisions = [...sheet.querySelectorAll('.c-key .decision')].map((d, i) => ({n: i + 1, ...blank(d), height: R(d).height}));
  const first = sheet.querySelector('.c-shots .strip img');
  const small = [];
  const w = document.createTreeWalker(sheet, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    if (!n.data.trim()) continue;
    const p = n.parentElement;
    if (p.closest('svg')) continue;
    const cs = getComputedStyle(p);
    const mono = /mono/i.test(cs.fontFamily.split(',')[0]);
    if (mono || cs.textTransform === 'uppercase') continue;
    const fs = parseFloat(cs.fontSize);
    if (fs < %READ_MIN% - 0.01) small.push({text: n.data.trim().slice(0, 40), fs, where: p.tagName.toLowerCase() + '.' + p.className});
  }
  return {height: document.documentElement.scrollHeight, cells, decisions,
          firstShot: first ? R(first).top + Y : null, small};
}""".replace("%READ_MIN%", str(READ_MIN))


BANDS = r"""(arg) => {
  // row X31: each band's content box, rastered at arg.step px; a cell is covered when a line of text, an image or a
  // drawing (an svg's own box) meets it. The tallest uncovered rectangle at least arg.share of the box wide.
  const R = e => e.getBoundingClientRect(), Y = scrollY;
  const shown = e => { for (let a = e; a; a = a.parentElement) { const cs = getComputedStyle(a);
    if (cs.display === 'none' || cs.visibility === 'hidden') return false; } return true; };
  const out = [];
  for (const band of document.querySelectorAll('main > .band:not(.hero)')) {
    const r = R(band), cs = getComputedStyle(band);
    const left = r.left + parseFloat(cs.paddingLeft) + parseFloat(cs.borderLeftWidth);
    const right = r.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth);
    const top = r.top + parseFloat(cs.paddingTop) + parseFloat(cs.borderTopWidth);
    const bottom = r.bottom - parseFloat(cs.paddingBottom) - parseFloat(cs.borderBottomWidth);
    const W = right - left, H = bottom - top;
    if (W <= 0 || H <= 0) continue;
    const s = arg.step, nc = Math.ceil(W / s), nr = Math.ceil(H / s);
    const grid = new Uint8Array(nc * nr);
    const cover = (a, b, t, u) => {
      const c0 = Math.max(0, Math.floor((a - left) / s)), c1 = Math.min(nc, Math.ceil((b - left) / s));
      const r0 = Math.max(0, Math.floor((t - top) / s)), r1 = Math.min(nr, Math.ceil((u - top) / s));
      for (let y = r0; y < r1; y++) grid.fill(1, y * nc + c0, y * nc + Math.max(c0, c1));
    };
    const w = document.createTreeWalker(band, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      if (!n.data.trim() || n.parentElement.closest('svg') || !shown(n.parentElement)) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      for (const q of rg.getClientRects()) if (q.width > 0 && q.height > 0) cover(q.left, q.right, q.top, q.bottom);
    }
    for (const m of band.querySelectorAll('img, svg')) {
      if (m.parentElement.closest('svg') || !shown(m)) continue;
      const q = R(m); if (q.width > 0 && q.height > 0) cover(q.left, q.right, q.top, q.bottom);
    }
    // the tallest empty rectangle at least k cells wide: per row, how many empty cells run up from it in each column,
    // and the least of those over every run of k columns (a sliding minimum)
    const k = Math.max(1, Math.ceil(W * arg.share / s));
    const up = new Int32Array(nc);
    let most = 0, at = null;
    for (let y = 0; y < nr; y++) {
      for (let x = 0; x < nc; x++) up[x] = grid[y * nc + x] ? 0 : up[x] + 1;
      if (k > nc) continue;
      const dq = [];
      for (let x = 0; x < nc; x++) {
        while (dq.length && up[dq[dq.length - 1]] >= up[x]) dq.pop();
        dq.push(x);
        if (dq[0] <= x - k) dq.shift();
        if (x >= k - 1 && up[dq[0]] > most) {
          most = up[dq[0]];
          // how wide the blank of that height runs, from the window to either side
          let a = x - k + 1, b = x;
          while (a > 0 && up[a - 1] >= most) a--;
          while (b < nc - 1 && up[b + 1] >= most) b++;
          at = {x: Math.round(left + a * s), y: Math.round(top + (y - most + 1) * s + Y), w: (b - a + 1) * s};
        }
      }
    }
    out.push({id: band.id || [...band.classList].join('.'), width: Math.round(W), height: Math.round(H),
              blank: most * s, at});
  }
  return out;
}"""


def band_findings(bands, width):
    """The rule band's findings for one page's bands (what BANDS returns) at one width: [("band", detail)]."""
    out = []
    if width not in BAND_WIDTHS:
        return out
    if not bands:
        return [("band", "no content band (main > .band:not(.hero)) on the page")]
    for b in bands:
        if b["blank"] > BLANK_MAX + 0.5:
            a = b["at"]
            out.append(("band", f"#{b['id']} holds a blank area {b['blank']} px tall and {a['w']} px wide at "
                                f"({a['x']}, {a['y']}), over {BLANK_MAX} px tall and at least {BAND_SHARE:.0%} of "
                                f"its {b['width']} px"))
    return out


def measure_bands(site, paths=BAND_PAGES, widths=BAND_WIDTHS, schemes=("light", "dark"), browser=None):
    """{(path, width, scheme): what BANDS returns} for each page path (under site/, ending in /)."""
    from playwright.sync_api import sync_playwright
    srv, base = serve(site)
    out = {}
    try:
        with (sync_playwright() if browser is None else _Nothing()) as p:
            b = browser or p.chromium.launch()
            try:
                for scheme in schemes:
                    for width in widths:
                        ctx = b.new_context(viewport={"width": width, "height": viewport(width)}, color_scheme=scheme)
                        page = ctx.new_page()
                        for path in paths:
                            page.goto(f"{base}/{path}")
                            page.evaluate(LOAD)
                            out[path, width, scheme] = page.evaluate(BANDS, {"step": BAND_STEP, "share": BAND_SHARE})
                        ctx.close()
            finally:
                if browser is None:
                    b.close()
    finally:
        srv.shutdown()
        srv.server_close()
    return out


def findings(m, width, viewport_h, blank_widths=BLANK_WIDTHS):
    """Each rule's findings for one measured brief at one width: [(rule, detail)]."""
    out = []
    if m is None:
        return [("order", "no .sheet on the page")]
    cells = m["cells"]
    names = [c["cls"].split()[0] if c["cls"] else "" for c in cells]
    notes = "c-early" in names or ("c-shots" not in names and names.index("c-lead") < names.index("c-stats")
                                   if {"c-lead", "c-stats"} <= set(names) else False)
    order, needed = (NOTES_ORDER, tuple(n for n in NEEDED if n != "c-shots")) if notes else (ORDER, NEEDED)
    if (names != sorted(names, key=lambda n: order.index(n) if n in order else -1) or len(set(names)) != len(names)
            or not set(needed) <= set(names) <= set(order)):
        out.append(("order", f"cells {names}, not in the order of {list(order)} with each of {list(needed)}"))
    for a, b in zip(cells, cells[1:]):
        if not (b["top"] > a["top"] + 0.5 or (abs(b["top"] - a["top"]) <= 0.5 and b["left"] > a["left"] + 0.5)):
            out.append(("order", f"{b['cls']} (top {b['top']:.0f}, left {b['left']:.0f}) is not below or right of "
                                 f"{a['cls']} (top {a['top']:.0f}, left {a['left']:.0f})"))
    by = {c["cls"].split()[0]: c for c in cells if c["cls"]}
    if width == PHONE and viewport_h == FOLD and not notes:
        stats = by.get("c-stats")
        if not stats or stats["bottom"] > FOLD + 0.5:
            out.append(("fold", f"the stats end at {stats['bottom']:.0f} px, under the fold at {FOLD}" if stats
                        else "no stats"))
        if m["firstShot"] is None or m["firstShot"] >= FOLD:
            out.append(("fold", f"the first shot begins at {m['firstShot']} px, not above the fold at {FOLD}"))
    if width == PHONE:
        for c in cells:
            if c["cls"].split()[:1] == ["c-lead"]:   # row P3: the lead figure's cell holds one drawing
                if c["height"] > LEAD_MAX + 0.5:
                    out.append(("tall", f"c-lead is {c['height']:.0f} px tall, over {LEAD_MAX}"))
                continue
            if c["height"] > CELL_MAX + 0.5:
                out.append(("tall", f"{c['cls']} is {c['height']:.0f} px tall, over {CELL_MAX}"))
    if width in blank_widths:
        for c in cells:
            if c["blank"] > BLANK_MAX + 0.5:
                out.append(("blank", f"{c['cls']} holds a blank area {c['blank']:.0f} px tall in {c['where']}, over "
                                     f"{BLANK_MAX}"))
        for c in cells:
            if c.get("beside", 0) > BESIDE_MAX + 0.5:
                out.append(("beside", f"{c['cls']} leaves a blank {c['beside']:.0f} px wide beside its images and "
                                      f"drawings, over {BESIDE_MAX}"))
        for d in m["decisions"]:
            if d["blank"] > BLANK_MAX + 0.5:
                out.append(("blank", f"key decision {d['n']} holds a blank area {d['blank']:.0f} px tall, over "
                                     f"{BLANK_MAX}"))
    for s in m["small"]:
        out.append(("small", f"{s['where']} {s['text']!r} is {s['fs']} px, under {READ_MIN}"))
    return out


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


def briefs(site):
    return [f"work/{d.name}/" for d in sorted((pathlib.Path(site) / "work").iterdir())
            if (d / "index.html").exists()]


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
    got = measure(pathlib.Path(a.site), briefs(a.site), widths)
    bands = measure_bands(pathlib.Path(a.site), [p for p in BAND_PAGES if (pathlib.Path(a.site) / p / "index.html").exists()])
    bad = []
    rows = []
    band_rows = []
    for (path, width, scheme), m in sorted(bands.items(), key=lambda kv: (kv[0][1], kv[0][2])):
        bad += [(f"{path} {scheme}", width, r, d) for r, d in band_findings(m, width)]
        band_rows.append({"page": path, "width": width, "scheme": scheme, "bands": m})
    for (path, width), m in sorted(got.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        f = findings(m, width, viewport(width), blank_widths)
        bad += [(path, width, r, d) for r, d in f]
        rows.append({"page": path, "width": width, "height": m and m["height"],
                     "cells": m and [{k: round(c[k]) if isinstance(c[k], float) else c[k]
                                      for k in ("cls", "top", "height", "blank", "where")} for c in m["cells"]]})
    if a.json:
        print(json.dumps({"briefs": rows, "bands": band_rows, "findings": [dict(zip(("page", "width", "rule", "detail"), x)) for x in bad]},
                         indent=1))
    else:
        for r in rows:
            print(f"{r['width']:5} {r['page']:22} {r['height']:5} px  " +
                  "  ".join(f"{c['cls']} {c['height']}" + (f" (blank {c['blank']})" if c['blank'] > 0 else "")
                            for c in r["cells"] or []))
        for r in band_rows:
            print(f"{r['width']:5} {r['page']:22} {r['scheme']:5}  " +
                  "  ".join(f"#{b['id']} {b['height']} (blank {b['blank']})" for b in r["bands"]))
        for path, width, rule, detail in bad:
            print(f"FAIL {rule:6} {path} {width} px: {detail}")
        print(f"{len(rows)} briefs and {len(band_rows)} band pages measured, {len(bad)} finding{'' if len(bad) == 1 else 's'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
