#!/usr/bin/env python3
"""Check the built site in headless Chromium (PLAN §4, row R2): every page at five widths (WIDTHS, 320 to 1440 px), light and dark.

    python3 tools/verify.py [site/] [--widths 360,412] [--themes light,dark] [--workers N] [--json]

site/ is served on 127.0.0.1 by http.server. Each page is opened once per width and theme with the colour scheme
emulated; when the page has a theme switch (.theme-switch), it is opened a second time in the other scheme and the
switch is pressed until <html data-theme> is the theme, so both the @media path and the switch path are measured.
The rules, by id:

  overflow   no sideways overflow: the page is no wider than the screen, and no element runs past its right edge
             unless an element between it and the page clips or scrolls it; and nothing scrolls sideways inside the
             page (a table in a box that scrolls included) unless it is a declared scroll frame: a diagram's
             figure.diagram .frame, or a selector the site's theme.css names in a comment line `@scroll <selector>`
  clipped    no clipped text: no text runs out of an ancestor that clips it (overflow hidden or clip, an ellipsis,
             a line clamp), and no SVG <text> runs out of its <svg>. Row R10: a line clamp (-webkit-line-clamp, which
             ends the last line it shows in an ellipsis) on an element the site's theme.css names in a comment line
             `@clamp <selector>` is cut by design, its whole text in the page: the text inside it is not measured
             against it (nor against its own overflow, which the clamp needs), only against the ancestors above it
  images     every <img> loads (lazy ones are made eager and decoded) and no image request fails
  contrast   text on its ground at least 4.5:1, measured from the computed colours: the text colour at the
             element's opacity over the stack of its ancestors' background colours, in tools/contrast.py's WCAG 2
             arithmetic. Text over a background image is listed as not measured. SVG text is measured by
             tools/contrast.py from the theme's rules, not here.
  diagram    every figure.diagram's drawing sits inside its .frame, and the frame inside the screen; a drawing
             wider than the frame is fine only when the frame scrolls sideways (overflow-x auto or scroll). Row R6:
             the brief's chain (svg.viz-chain) is at most CHAIN_MAX_H units tall (its viewBox, tools/viz.py), and
             every label of a chain, a verdict bar (svg.viz-verdicts) or a timeline (svg.viz-timeline) is drawn at
             MIN_PX (11 px) or more on screen (its size times the drawing's scale); the rule small measures every
             SVG text too, so a label under 11 px fails both
  motion     the page, loaded in a fresh context that prefers reduced motion from the start (not switched after
             the load, so a script that reads the preference once at load is measured as a reader meets it), is
             still: no running animation (CSS or Web Animations), no element or pseudo-element with an animation
             or a transition that takes time, no SMIL animation that is not paused, and two screenshots taken
             STILL_MS apart are identical (a requestAnimationFrame loop on a canvas, a ticking script, an animated
             image fail)
  measure    reading text keeps a readable line: no line of a paragraph of reading text (p, li, dd, blockquote,
             figcaption, td, summary set in a proportional face, not uppercase) holds more than MEASURE (80) characters,
             counted word by word from where each word is drawn, its spaces collapsed to one, in the page's own web
             fonts (a face that did not load fails: a fallback face differs from host to host)
  small      no text under MIN_PX (11 px) on screen: each element's own text at its computed size, an SVG text at its
             size times the drawing's scale (getScreenCTM), unless the site's theme.css names a minimum for it in a
             comment line `@min <px>px <selector>` (then that minimum holds for the elements the selector matches).
             Row X30: a terrain's peak label (svg.topo text) also sits on its knockout, the rect drawn just before it:
             opaque, covering the label's ink (the face's ascent and descent, the text's advance), and for the code
             (all but the count on its orange plate, text.v) in the page's ground colour, so no contour runs through it
  shots      every image is drawn at a readable size: at least the smallest of its own width, the width of the
             column it sits in (its section's content box) and SHOT_MIN (200 px wide for a portrait image,
             960 px for a landscape one, whose screen is wider than the phone's)
  cover      no tag set on a shot covers it (row X29): the box of a .mock-tag (the word MOCKUP a mockup's shot
             carries) and the box of any image of the page do not intersect, by any area at all; every image drawn
             is counted as examined, so a page with images and no tag passes, and a site with no image fails it as
             it fails images
  words      a headline (h1 to h4) breaks between words, never inside one: no word (the letters between spaces,
             hyphens and slashes) is drawn on two lines
  collide    the lines of a headline that wraps (h1 to h4, .display, .headline) keep clear of each other: no glyph of
             one line (its ink box: the font's own ascent and descent for that glyph, an accent included, from the
             canvas's measureText at the element's font) overlaps a glyph of the next line by more than 0 px
  rhythm     no two text blocks touch (row R4): inside each box the site's theme.css names in a comment line
             `@rhythm <selector>` (the whole <body> when it names none), every two lines of text of two different
             blocks, one above the other (their boxes overlap sideways), are at least RHYTHM_MIN (16 px) apart, or
             a rule between them (a border-top or border-bottom of an element that is not framed on its sides) has
             at least RHYTHM_MIN on either side. A text block is the nearest ancestor of a text that is not inline
             (a float that runs in, a dt set beside its dd, belongs to the block after it); a block inside another
             is part of it (a stat's label under its number); a line is the drawn box of its text (the font's
             ascent and descent), or the whole box of an inline-block that is framed or filled (a verdict tag)
  hosts      no request to any host but the local server (each is blocked and listed); and, read from the files
             without a browser, no other host in a resource that the page would load: src, srcset, poster, data,
             action and formaction attributes, href on anything but <a> and <area> (and on <link> only when its
             rel is stylesheet, preconnect, dns-prefetch, prefetch, preload, modulepreload, prerender, icon or
             manifest), and url() or @import in <style>, style attributes and every .css file. A plain
             <a href="https://other"> that is only followed when clicked is allowed, as are <link rel=canonical>
             and <meta> content.

Row R8: what folds is measured open too. After the rules above have run on the page as it loads (every <details>
closed), every <details> is opened (a folded figure, a decision of the deep page's ledger) and the layout rules
(overflow to rhythm) and contrast run again on the page as it then stands, so a drawing, a line or a label inside a
fold is held to the same rules; such a finding ends "(details open)". In the first pass what a closed <details>
hides (all but its summary) is not drawn, so every rule passes over it, as over anything else hidden.

No rule passes vacuously: each counts what it examined (elements, text nodes, images, diagrams, requests), the
counts are printed (and in --json under "examined"), and a run in which a rule examined nothing fails that rule,
unless --allow-empty names it (a site with no image at all, say).

Pages and widths run in parallel (--workers, default 4: each worker its own Chromium), so the widths in both
themes stay within a few minutes. Exit 1 on any failure; 2 when Playwright or its Chromium is not installed.
Standard library plus Playwright.
"""
import argparse
import concurrent.futures
import functools
import html.parser
import http.server
import json
import pathlib
import re
import sys
import threading
import urllib.parse

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import contrast  # noqa: E402
import viz  # noqa: E402

# Lean (Pedro, 6 Dec 2026): five widths, one per layout the theme has, not twelve: the narrowest phone, a phone, the
# tablet grid of three, the narrowest desktop of five, a wide desktop. The rest are in between and add time, not cases.
WIDTHS = (320, 412, 820, 1024, 1440)
THEMES = ("light", "dark")
HEIGHT = 800
MIN = 4.5
MEASURE = 80      # characters on a line of reading text, at most
MIN_PX = 11       # the smallest text on screen, unless theme.css names a minimum (@min)
WORKERS = 4
SHOT_MIN = {"portrait": 200, "landscape": 960}   # px: the least an image is drawn at (shots), the column allowing
RULES = ("overflow", "clipped", "images", "contrast", "diagram", "measure", "small", "shots", "cover", "words",
         "collide", "rhythm", "motion", "hosts")
RHYTHM_MIN = 16   # px between two text blocks, or on either side of a rule between them (row R4)
CHAIN_MAX_H = viz.CHAIN_MAX_H   # units: the brief's chain at most this tall at viz.BRIEF_W wide (row R6)
STILL_MS = 600  # between the two screenshots of the motion rule


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(site):
    handler = functools.partial(Quiet, directory=str(site))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def pages_of(site):
    out = []
    for p in sorted(pathlib.Path(site).rglob("*.html")):
        rel = p.relative_to(site).as_posix()
        out.append("/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel))
    return out


# the page's web fonts are waited for one by one (fonts.ready alone can settle before a face starts loading on a slow
# host); a face that failed is returned, so a line is never counted in whatever fallback face the host has installed
PREP = """async () => {
  await document.fonts.ready;
  await Promise.all([...document.fonts].filter(f => f.status === 'loading').map(f => f.loaded.catch(() => null)));
  await document.fonts.ready;
  const imgs = [...document.images];
  for (const i of imgs) { i.loading = 'eager'; }
  await Promise.all(imgs.map(i => i.decode().catch(() => null)));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  return [...new Set([...document.fonts].filter(f => f.status === 'error').map(f => f.family.replace(/["']/g, '')))];
}"""

COMMON = r"""
const vw = document.documentElement.clientWidth;
function sel(e) {
  if (!e || e.nodeType !== 1) return '?';
  let s = e.tagName.toLowerCase();
  if (e.id) return s + '#' + e.id;
  if (e.classList && e.classList.length) s += '.' + [...e.classList].slice(0, 2).join('.');
  const p = e.parentElement;
  return (p && p !== document.body && p !== document.documentElement ? sel(p) + ' > ' : '') + s;
}
function folded(e) {
  // inside a closed <details> and not in its own summary (row R8): not drawn until it is opened. The search starts
  // at the parent: a closed <details> is itself drawn (its box and its summary), so it is measured like any box
  const up = (n) => n.parentElement && n.parentElement.closest('details:not([open])');
  for (let d = up(e); d; d = up(d)) {
    const s = d.querySelector(':scope > summary');
    if (!(s && s.contains(e))) return true;
  }
  return false;
}
function hiddenish(e) {
  if (e && e.nodeType === 1 && folded(e)) return true;
  for (let a = e; a && a.nodeType === 1; a = a.parentElement) {
    const cs = getComputedStyle(a);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse') return true;
    if (parseFloat(cs.opacity) === 0) return true;
    if (cs.clip && cs.clip !== 'auto' && cs.position === 'absolute') return true;
    if (cs.clipPath && /inset\(\s*50%/.test(cs.clipPath)) return true;
    const r = a.getBoundingClientRect();
    if (cs.position === 'absolute' && r.width <= 1 && r.height <= 1) return true;
  }
  return false;
}
function clipsX(cs) { return ['hidden', 'clip', 'auto', 'scroll'].includes(cs.overflowX); }
function clipsY(cs) { return ['hidden', 'clip', 'auto', 'scroll'].includes(cs.overflowY); }
function textNodes(root) {
  const out = [], w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) if (n.nodeValue.trim()) out.push(n);
  return out;
}
"""

LAYOUT = "(arg) => {" + COMMON + r"""
const out = {overflow: [], clipped: [], images: [], diagram: [], measure: [], small: [], shots: [], cover: [], words: [], collide: [], rhythm: []};
const de = document.documentElement;
out.n = {overflow: document.body.querySelectorAll('*').length + 1, clipped: textNodes(document.body).length +
         document.querySelectorAll('svg text').length, images: document.images.length,
         diagram: document.querySelectorAll('figure.diagram').length, measure: 0, small: 0, shots: 0, cover: 0, words: 0,
         collide: 0, rhythm: 0};
if (de.scrollWidth > de.clientWidth + 1) out.overflow.push(`the page is ${de.scrollWidth} px wide on a ${de.clientWidth} px screen`);
// a box that scrolls sideways inside the page (a table in its .table, say): only a declared scroll frame may
const frames = ['figure.diagram .frame', ...arg.scroll];
for (const e of document.body.querySelectorAll('*')) {
  if (e.closest('svg') || hiddenish(e)) continue;
  const cs = getComputedStyle(e);
  if (!['auto', 'scroll'].includes(cs.overflowX) || e.scrollWidth <= e.clientWidth + 1) continue;
  if (frames.some(s => { try { return e.matches(s); } catch (x) { return false; } })) continue;
  out.overflow.push(`${sel(e)} scrolls sideways (${e.scrollWidth} px of content in ${e.clientWidth} px) and is not a declared scroll frame`);
}
for (const e of document.body.querySelectorAll('*')) {
  if (e.closest('svg') && e.tagName.toLowerCase() !== 'svg') continue;
  const r = e.getBoundingClientRect();
  if (!r.width || r.right <= vw + 1) continue;
  let held = false;
  for (let a = e.parentElement; a && a !== document.body && a !== de; a = a.parentElement) {
    if (clipsX(getComputedStyle(a))) { held = true; break; }
  }
  if (held || hiddenish(e)) continue;
  const cs = getComputedStyle(e);
  if (cs.position === 'fixed' && r.left >= vw) continue;
  out.overflow.push(`${sel(e)} runs to ${Math.round(r.right)} px on a ${vw} px screen`);
}
// clipped text: each text node against every ancestor that clips it
for (const n of textNodes(document.body)) {
  const el = n.parentElement;
  if (!el || el.closest('svg') || hiddenish(el)) continue;
  const rg = document.createRange(); rg.selectNodeContents(n);
  const rects = [...rg.getClientRects()].filter(r => r.width > 0 && r.height > 0);
  if (!rects.length) continue;
  for (let a = el; a && a !== de; a = a.parentElement) {
    const cs = getComputedStyle(a);
    const hx = ['hidden', 'clip'].includes(cs.overflowX), hy = ['hidden', 'clip'].includes(cs.overflowY);
    const declared = parseInt(cs.webkitLineClamp) > 0 && arg.clamp.some(s => { try { return a.matches(s); } catch (x) { return false; } });
    if (declared) continue;
    if (cs.textOverflow === 'ellipsis' && a.scrollWidth > a.clientWidth + 1 && hx) {
      out.clipped.push(`${sel(a)}: "${a.textContent.trim().slice(0, 40)}" is cut with an ellipsis`); break; }
    if (parseInt(cs.webkitLineClamp) > 0 && a.scrollHeight > a.clientHeight + 1) {
      out.clipped.push(`${sel(a)}: "${a.textContent.trim().slice(0, 40)}" is cut by a line clamp`); break; }
    if (!hx && !hy) continue;
    const b = a.getBoundingClientRect();
    const L = b.left + a.clientLeft, T = b.top + a.clientTop, R = L + a.clientWidth, B = T + a.clientHeight;
    const bad = rects.some(r => (hx && (r.left < L - 1 || r.right > R + 1)) || (hy && (r.top < T - 1 || r.bottom > B + 1)));
    if (bad) { out.clipped.push(`${sel(el)}: "${n.nodeValue.trim().slice(0, 40)}" runs out of ${sel(a)}, which clips it`); break; }
  }
}
for (const t of document.querySelectorAll('svg text')) {
  const s = t.ownerSVGElement; if (!s || hiddenish(s)) continue;
  while (s.ownerSVGElement) break;
  const sv = s.getBoundingClientRect(), r = t.getBoundingClientRect();
  if (!r.width || !sv.width) continue;
  if (getComputedStyle(s).overflow === 'visible') continue;
  if (r.left < sv.left - 1 || r.right > sv.right + 1 || r.top < sv.top - 1 || r.bottom > sv.bottom + 1)
    out.clipped.push(`${sel(s)}: the label "${t.textContent.trim().slice(0, 40)}" runs out of its drawing`);
}
for (const i of document.images) {
  if (!i.complete || !i.naturalWidth) out.images.push(`${i.getAttribute('src')} did not load`);
}
for (const f of document.querySelectorAll('figure.diagram')) {
  if (hiddenish(f)) continue;
  const fr = f.querySelector('.frame');
  if (!fr) { out.diagram.push(`${sel(f)} has no .frame`); continue; }
  const b = fr.getBoundingClientRect(), cs = getComputedStyle(fr);
  const scrolls = ['auto', 'scroll'].includes(cs.overflowX);
  if (b.right > vw + 1 || b.left < -1) out.diagram.push(`${sel(f)}: its frame runs past the screen (${Math.round(b.left)} to ${Math.round(b.right)} px of ${vw})`);
  for (const s of fr.querySelectorAll(':scope svg')) {
    if (s.ownerSVGElement || hiddenish(s)) continue;
    const r = s.getBoundingClientRect(); if (!r.width) continue;
    const L = b.left + fr.clientLeft, R = L + fr.clientWidth, T = b.top + fr.clientTop, B = T + fr.clientHeight;
    if (!scrolls && (r.left < L - 1 || r.right > R + 1))
      out.diagram.push(`${sel(f)}: the drawing is ${Math.round(r.width)} px wide in a ${fr.clientWidth} px frame that does not scroll`);
    if (!['auto', 'scroll'].includes(cs.overflowY) && (r.top < T - 1 || r.bottom > B + 1))
      out.diagram.push(`${sel(f)}: the drawing runs out of the bottom or top of its frame`);
    // row R6: the chain's height, and the labels of the three drawings read from case.toml or drawn for the brief
    if (s.classList.contains('viz-chain') && s.viewBox.baseVal && s.viewBox.baseVal.height > arg.chainMax + 0.05)
      out.diagram.push(`${sel(f)}: the chain is ${s.viewBox.baseVal.height} units tall, over ${arg.chainMax}`);
    if (['viz-chain', 'viz-verdicts', 'viz-timeline'].some(c => s.classList.contains(c))) {
      for (const t of s.querySelectorAll('text')) {
        const m = t.getScreenCTM(), px = parseFloat(getComputedStyle(t).fontSize) * (m ? Math.hypot(m.a, m.b) : 1);
        if (px < arg.minPx - 0.05)
          out.diagram.push(`${sel(f)}: the label "${t.textContent.slice(0, 30)}" is ${px.toFixed(1)} px, under ${arg.minPx}`);
      }
    }
  }
}
// measure: the longest line of each paragraph of reading text, counted word by word from where each word is drawn
for (const el of document.body.querySelectorAll('p, li, dd, blockquote, figcaption, td, summary')) {
  if (el.closest('svg') || hiddenish(el) || !el.textContent.trim()) continue;
  const cs = getComputedStyle(el);
  if (/mono/i.test(cs.fontFamily.split(',')[0]) || cs.textTransform === 'uppercase') continue;
  out.n.measure++;
  const fs = parseFloat(cs.fontSize);
  if (el.getBoundingClientRect().width < arg.measure * fs * 0.3) continue;   // cannot hold that many characters
  // a line is the drawn rects whose vertical middles fall within one another's box (not a rounded y, which can split
  // or join a line on a sub-pixel shift between hosts); a word counts its characters with its spaces collapsed to one
  const lines = [];
  const add = (r, c) => {
    const mid = (r.top + r.bottom) / 2;
    const l = lines.find(l => mid >= l.top && mid <= l.bottom);
    if (l) { l.c += c; l.top = Math.min(l.top, r.top); l.bottom = Math.max(l.bottom, r.bottom); }
    else lines.push({top: r.top, bottom: r.bottom, c});
  };
  for (const n of textNodes(el)) {
    // only the element's own lines: text in a block of its own inside it (a p in an li, a grid cell) is not
    // on them, and is measured as that block if it is reading text
    let blk = n.parentElement;
    while (blk !== el && getComputedStyle(blk).display.startsWith('inline')) blk = blk.parentElement;
    if (blk !== el) continue;
    const re = /\S+\s*/g; let m;
    while ((m = re.exec(n.nodeValue))) {
      const word = m[0].trimEnd().length, chars = word + (word < m[0].length ? 1 : 0);
      const rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + word);
      const rs = [...rg.getClientRects()].filter(r => r.width > 0);
      const total = rs.reduce((s, r) => s + r.width, 0);
      for (const r of rs) add(r, chars * r.width / total);   // a word broken at its hyphen: its share on each line
    }
  }
  const most = Math.round(Math.max(0, ...lines.map(l => l.c - 1)));
  if (most > arg.measure)
    out.measure.push(`${sel(el)}: a line of ${most} characters ("${el.textContent.trim().slice(0, 40)}"), more than ${arg.measure}`);
}
// small: each element's own text at its size on screen (an SVG text times its drawing's scale)
for (const el of document.body.querySelectorAll('*')) {
  if (!['script', 'style', 'noscript', 'template'].includes(el.tagName.toLowerCase()) &&
      [...el.childNodes].some(c => c.nodeType === 3 && c.nodeValue.trim())) {
    if (!el.getClientRects().length || hiddenish(el)) continue;
    out.n.small++;
    let px = parseFloat(getComputedStyle(el).fontSize);
    if (el instanceof SVGElement && el.getScreenCTM) { const m = el.getScreenCTM(); if (m) px *= Math.hypot(m.a, m.b); }
    let floor = arg.minPx;
    for (const [min, s] of arg.named) { try { if (el.matches(s)) floor = Math.min(floor, min); } catch (e) {} }
    if (px < floor - 0.05)
      out.small.push(`${sel(el)}: "${el.textContent.trim().slice(0, 30)}" is ${px.toFixed(1)} px, under ${floor} px`);
  }
}
// small, row X30: a terrain's peak label (svg.topo text) sits on its knockout, the rect drawn just before it: opaque,
// covering the label's ink (the face's own ascent and descent from the canvas, its advance from the drawing), and, for
// the code (every label but the count on its plate, text.v), in the page's ground colour
{
  const ink = document.createElement('canvas').getContext('2d');
  const ground = getComputedStyle(document.body).backgroundColor;
  for (const t of document.querySelectorAll('svg.topo text')) {
    if (!t.getClientRects().length || hiddenish(t)) continue;
    const what = `${sel(t.ownerSVGElement)}: the peak label "${t.textContent.trim().slice(0, 20)}"`;
    const r = t.previousElementSibling;
    if (!r || r.tagName.toLowerCase() !== 'rect') { out.small.push(`${what} has no knockout (a rect drawn just under it)`); continue; }
    const cs = getComputedStyle(t), rc = getComputedStyle(r);
    const op = parseFloat(rc.fillOpacity) * parseFloat(rc.opacity);
    if (!/^rgb\(/.test(rc.fill) || op < 1) { out.small.push(`${what}: its knockout is not opaque (${rc.fill} at ${op})`); continue; }
    if (!t.classList.contains('v') && rc.fill !== ground) {
      out.small.push(`${what}: its knockout is ${rc.fill}, not the ground ${ground}`); continue; }
    ink.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const m = ink.measureText(t.textContent), x = t.x.baseVal[0].value, y = t.y.baseVal[0].value, b = r.getBBox();
    const box = [x - m.actualBoundingBoxLeft, y - m.actualBoundingBoxAscent, x + t.getComputedTextLength(), y + m.actualBoundingBoxDescent];
    if (box[0] < b.x - .05 || box[1] < b.y - .05 || box[2] > b.x + b.width + .05 || box[3] > b.y + b.height + .05)
      out.small.push(`${what} runs out of its knockout (ink ${box.map(v => v.toFixed(1)).join(' ')}; knockout ${[b.x, b.y, b.x + b.width, b.y + b.height].map(v => v.toFixed(1)).join(' ')})`);
  }
}
// shots: each image drawn at least min(its own width, its column, SHOT_MIN for its shape)
for (const i of document.images) {
  if (hiddenish(i) || !i.naturalWidth) continue;
  out.n.shots++;
  const col = i.closest('section, article, main') || document.body;
  const cc = getComputedStyle(col);
  const colW = col.clientWidth - parseFloat(cc.paddingLeft) - parseFloat(cc.paddingRight);
  const shape = i.naturalWidth > i.naturalHeight ? 'landscape' : 'portrait';
  const need = Math.min(i.naturalWidth, colW, arg.shotMin[shape]);
  const w = i.getBoundingClientRect().width;
  if (w < need - 1)
    out.shots.push(`${i.getAttribute('src')}: a ${shape} image ${i.naturalWidth} px wide drawn at ${Math.round(w)} px; ` +
                   `at least ${Math.round(need)} px reads`);
}
// cover (row X29): no .mock-tag lies over an image: the tag's boxes (one per line it is drawn on) and the image's
// box share no area
{
  const tags = [...document.querySelectorAll('.mock-tag')].filter(t => !hiddenish(t));
  for (const i of document.images) {
    if (hiddenish(i)) continue;
    const a = i.getBoundingClientRect();
    if (!a.width || !a.height) continue;
    out.n.cover++;
    for (const t of tags) for (const b of t.getClientRects()) {
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (w > 0 && h > 0)
        out.cover.push(`${sel(t)} "${t.textContent.trim()}" covers ${w.toFixed(0)} x ${h.toFixed(0)} px of the image ${i.getAttribute('src')}`);
    }
  }
}
// words: no word of a headline drawn on two lines
for (const h of document.body.querySelectorAll('h1, h2, h3, h4')) {
  if (h.closest('svg') || hiddenish(h) || !h.textContent.trim()) continue;
  out.n.words++;
  for (const n of textNodes(h)) {
    const re = /[^\s\-\u2010-\u2014\/]+/g; let m;
    while ((m = re.exec(n.nodeValue))) {
      const rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
      const tops = new Set([...rg.getClientRects()].filter(r => r.width > 0.5).map(r => Math.round((r.top + r.bottom) / 2 / 4)));
      if (tops.size > 1) { out.words.push(`${sel(h)}: the word "${m[0]}" breaks across two lines`); break; }
    }
  }
}
// collide: the glyph ink boxes of one line of a wrapped headline against those of the next line
const cv = document.createElement('canvas').getContext('2d');
for (const h of document.body.querySelectorAll('h1, h2, h3, h4, .display, .headline')) {
  if (h.closest('svg') || hiddenish(h) || !h.textContent.trim()) continue;
  out.n.collide++;
  const glyphs = [];
  for (const n of textNodes(h)) {
    const cs = getComputedStyle(n.parentElement);
    cv.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    const up = cs.textTransform === 'uppercase', low = cs.textTransform === 'lowercase';
    const fm = cv.measureText('H');
    for (const m of n.nodeValue.matchAll(/\S/gu)) {
      const rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
      const r = [...rg.getClientRects()].find(q => q.width > 0); if (!r) continue;
      const ch = up ? m[0].toUpperCase() : low ? m[0].toLowerCase() : m[0];
      const t = cv.measureText(ch);
      const sx = t.width ? (r.width - parseFloat(cs.letterSpacing || 0) || r.width) / t.width : 1;   // the face's width axis
      const base = r.top + fm.fontBoundingBoxAscent * (r.height / (fm.fontBoundingBoxAscent + fm.fontBoundingBoxDescent));
      glyphs.push({ch, mid: (r.top + r.bottom) / 2, l: r.left - t.actualBoundingBoxLeft * sx, rt: r.left + t.actualBoundingBoxRight * sx,
                   t: base - t.actualBoundingBoxAscent, b: base + t.actualBoundingBoxDescent});
    }
  }
  const lines = [];
  for (const g of glyphs) {
    const L = lines.find(x => Math.abs(x.mid - g.mid) < 2); if (L) L.g.push(g); else lines.push({mid: g.mid, g: [g]});
  }
  lines.sort((a, b) => a.mid - b.mid);
  let hit = null;
  for (let i = 0; i + 1 < lines.length && !hit; i++)
    for (const a of lines[i].g) { for (const b of lines[i + 1].g)
      if (a.l < b.rt && b.l < a.rt && a.b > b.t) { hit = [a, b, a.b - b.t]; break; } if (hit) break; }
  if (hit) out.collide.push(`${sel(h)}: "${hit[1].ch}" of one line meets "${hit[0].ch}" of the line above by ${hit[2].toFixed(1)} px`);
}
// rhythm: no two text blocks touch, inside each declared box (the body when none is declared)
const clear = c => { const m = (c || '').match(/rgba?\(([^)]+)\)/); if (!m) return true;
  const p = m[1].split(/[ ,\/]+/).filter(Boolean); return p.length > 3 && parseFloat(p[3]) === 0; };
const ruled = (cs, side) => parseFloat(cs['border' + side + 'Width']) > 0 && cs['border' + side + 'Style'] !== 'none' &&
  !clear(cs['border' + side + 'Color']);
const framed = cs => (ruled(cs, 'Left') && ruled(cs, 'Right') && ruled(cs, 'Top') && ruled(cs, 'Bottom')) || !clear(cs.backgroundColor);
let boxes = [];
for (const s of (arg.rhythm.length ? arg.rhythm : ['body'])) { try { boxes.push(...document.querySelectorAll(s)); } catch (e) {} }
boxes = [...new Set(boxes)].filter(b => !boxes.some(o => o !== b && o.contains(b)) && !hiddenish(b));
for (const box of boxes) {
  const blocks = new Map();
  for (const n of textNodes(box)) {
    const el = n.parentElement;
    if (!el || el.closest('svg') || hiddenish(el) || ['SCRIPT', 'STYLE'].includes(el.tagName)) continue;
    let blk = el, frame = null;
    while (blk !== box && getComputedStyle(blk).display.startsWith('inline')) {
      const cs = getComputedStyle(blk);
      if (cs.display === 'inline-block' && framed(cs)) frame = blk;
      blk = blk.parentElement;
    }
    if (blk !== box && getComputedStyle(blk).float !== 'none' && blk.nextElementSibling) blk = blk.nextElementSibling;
    let rects;
    if (frame) rects = [frame.getBoundingClientRect()];
    else if (blk !== box && el === blk && framed(getComputedStyle(blk)) && blk.getBoundingClientRect().width < box.getBoundingClientRect().width / 2)
      rects = [blk.getBoundingClientRect()];   // a small framed block of its own (a tag set as a grid cell)
    else { const rg = document.createRange(); rg.selectNodeContents(n); rects = [...rg.getClientRects()]; }
    rects = rects.filter(r => r.width > 0.5 && r.height > 0.5);
    if (!rects.length) continue;
    if (!blocks.has(blk)) blocks.set(blk, []);
    blocks.get(blk).push(...rects);
  }
  out.n.rhythm += blocks.size;
  // the rules inside the box: a border-top or border-bottom of an element not framed on its sides
  const lines = [];
  for (const e of [box, ...box.querySelectorAll('*')]) {
    if (e.closest('svg') || hiddenish(e)) continue;
    const cs = getComputedStyle(e);
    if (ruled(cs, 'Left') && ruled(cs, 'Right')) continue;
    const r = e.getBoundingClientRect(); if (!r.width) continue;
    if (ruled(cs, 'Top')) lines.push({t: r.top, b: r.top + parseFloat(cs.borderTopWidth), l: r.left, r: r.right});
    if (ruled(cs, 'Bottom')) lines.push({t: r.bottom - parseFloat(cs.borderBottomWidth), b: r.bottom, l: r.left, r: r.right});
  }
  const list = [...blocks.entries()];
  const seen = new Set();
  for (const [A, ra] of list) for (const [B, rb] of list) {
    if (A === B || A.contains(B) || B.contains(A)) continue;
    let worst = null;
    for (const a of ra) for (const b of rb) {
      const l = Math.max(a.left, b.left), r = Math.min(a.right, b.right);
      if (r - l <= 1 || b.top < a.top - 0.5) continue;
      if (b.top < a.top + 0.5 && A.compareDocumentPosition(B) & Node.DOCUMENT_POSITION_PRECEDING) continue;  // one order
      const gap = b.top - a.bottom;
      if (gap >= arg.rhythmMin - 0.5) continue;
      const between = lines.filter(x => x.r - Math.max(x.l, l) > 1 && Math.min(x.r, r) - x.l > 1 && x.t >= a.bottom - 0.5 && x.b <= b.top + 0.5)
        .sort((p, q) => p.t - q.t);
      let ok = between.length > 0, at = a.bottom, least = Infinity;
      for (const x of between) { least = Math.min(least, x.t - at); at = Math.max(at, x.b); }
      least = Math.min(least, b.top - at);
      if (ok && least >= arg.rhythmMin - 0.5) continue;
      const why = between.length ? `a rule ${Math.max(0, least).toFixed(1)} px from a line of text` : `${gap.toFixed(1)} px apart`;
      if (!worst || (between.length ? least : gap) < worst.v) worst = {v: between.length ? least : gap, why};
    }
    const key = [A, B].map(sel).join(' / ');
    if (worst && !seen.has(key)) {
      seen.add(key);
      out.rhythm.push(`${sel(A)} "${A.textContent.trim().slice(0, 24)}" and ${sel(B)} "${B.textContent.trim().slice(0, 24)}": ` +
                      `${worst.why}, under ${arg.rhythmMin} px`);
    }
  }
}
return out;
}"""

STILL = "() => {" + COMMON + r"""
const out = [];
const secs = v => v.split(',').map(s => s.trim().endsWith('ms') ? parseFloat(s) / 1000 : parseFloat(s) || 0);
const moving = cs => {
  const why = [];
  if (cs.animationName && cs.animationName !== 'none' && Math.max(...secs(cs.animationDuration)) > 0 && cs.animationPlayState !== 'paused')
    why.push(`animation ${cs.animationName} ${cs.animationDuration}`);
  if (cs.transitionProperty !== 'none' && Math.max(...secs(cs.transitionDuration)) + Math.max(...secs(cs.transitionDelay)) > 0)
    why.push(`transition ${cs.transitionProperty} ${cs.transitionDuration}`);
  return why;
};
for (const e of [document.documentElement, ...document.documentElement.querySelectorAll('*')]) {
  for (const pseudo of [null, '::before', '::after']) {
    const cs = getComputedStyle(e, pseudo);
    if (pseudo && cs.content === 'none') continue;
    for (const w of moving(cs)) out.push(`${sel(e)}${pseudo || ''}: ${w}`);
  }
  if (out.length > 20) break;
}
for (const a of document.getAnimations()) {
  if (a.playState === 'running') out.push(`${sel(a.effect && a.effect.target)}: a running ${a.constructor.name}`);
}
for (const s of document.querySelectorAll('svg')) {
  if (s.querySelector('animate, animateTransform, animateMotion, set') && !s.animationsPaused())
    out.push(`${sel(s)}: an SMIL animation runs`);
}
return {why: [...new Set(out)], n: document.documentElement.querySelectorAll('*').length + 1};
}"""

SETTLE = """() => { for (const a of document.getAnimations()) { try { a.finish(); } catch (e) { a.cancel(); } } }"""

COLOURS = "() => {" + COMMON + r"""
const out = [];
const seen = new Set();
for (const n of textNodes(document.body)) {
  const el = n.parentElement;
  if (!el || seen.has(el) || el.closest('svg') || hiddenish(el)) continue;
  if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName)) continue;
  seen.add(el);
  const cs = getComputedStyle(el);
  let opacity = 1, image = false;
  const grounds = [];
  for (let a = el; a; a = a.parentElement) {
    const c = getComputedStyle(a);
    opacity *= parseFloat(c.opacity);
    grounds.push(c.backgroundColor);
    if (c.backgroundImage && c.backgroundImage !== 'none') { image = true; }
    const m = c.backgroundColor.match(/rgba?\(([^)]+)\)/);
    if (m) { const p = m[1].split(/[ ,\/]+/).filter(Boolean); if (p.length < 4 || parseFloat(p[3]) >= 1) break; }
    if (image) break;
  }
  out.push({sel: sel(el), text: n.nodeValue.trim().slice(0, 40), fg: cs.color, opacity, grounds, image,
            scheme: getComputedStyle(document.documentElement).colorScheme});
}
return out;
}"""


def rgba(s):
    """'rgb(1, 2, 3)' / 'rgba(1, 2, 3, 0.5)' / 'rgb(1 2 3 / 50%)' -> (r, g, b, a), or None."""
    import re
    m = re.fullmatch(r"\s*rgba?\(([^)]*)\)\s*", s or "")
    if not m:
        return None
    parts = [p for p in re.split(r"[\s,/]+", m.group(1)) if p]
    if len(parts) < 3:
        return None
    vals = [float(p) for p in parts[:3]]
    a = 1.0
    if len(parts) > 3:
        a = float(parts[3][:-1]) / 100 if parts[3].endswith("%") else float(parts[3])
    return (*vals, a)


def over(top, bottom):
    r, g, b, a = top
    return tuple(r * a + bb * (1 - a) for r, bb in zip((r, g, b), bottom[:3])) + (1.0,)


def hexof(c):
    return "#" + "".join(f"{max(0, min(255, round(v))):02X}" for v in c[:3])


def measure(items):
    """[(failure text)] for text under MIN, plus [(not measured text)]."""
    bad, skipped = [], []
    for it in items:
        if it["image"]:
            skipped.append(f"{it['sel']}: text over a background image")
            continue
        fg = rgba(it["fg"])
        gs = [rgba(g) for g in it["grounds"]]
        if fg is None or any(g is None for g in gs):
            bad.append(f"{it['sel']}: cannot read the colours ({it['fg']} on {it['grounds']})")
            continue
        canvas = (18, 18, 18, 1.0) if "dark" in (it.get("scheme") or "") and "light" not in it["scheme"] else (255, 255, 255, 1.0)
        ground = canvas
        for g in reversed(gs):
            ground = over(g, ground)
        text = over((*fg[:3], fg[3] * it["opacity"]), ground)
        r = contrast.ratio(hexof(text), hexof(ground))
        if r < MIN - 0.005:
            bad.append(f"{it['sel']}: \"{it['text']}\" is {hexof(text)} on {hexof(ground)}, {r:.2f}:1 (needs {MIN})")
    return bad, skipped


NAMED_SCROLL = re.compile(r"@scroll\s+([^*\n]+?)\s*(?:\*/|$)", re.M)


def scroll_frames(site):
    """[selector]: the boxes the site's theme.css declares may scroll sideways (overflow rule), in comment lines
    `@scroll <selector>`."""
    css = pathlib.Path(site) / "theme.css"
    return [s.strip() for s in NAMED_SCROLL.findall(css.read_text(encoding="utf-8"))] if css.exists() else []


NAMED_CLAMP = re.compile(r"@clamp\s+([^*\n]+?)\s*(?:\*/|$)", re.M)


def clamp_boxes(site):
    """[selector]: the elements whose line clamp cuts their text by design (clipped rule, row R10), in theme.css comment
    lines `@clamp <selector>`."""
    css = pathlib.Path(site) / "theme.css"
    return [s.strip() for s in NAMED_CLAMP.findall(css.read_text(encoding="utf-8"))] if css.exists() else []


NAMED_RHYTHM = re.compile(r"@rhythm\s+([^*\n]+?)\s*(?:\*/|$)", re.M)


def rhythm_boxes(site):
    """[selector]: the boxes inside which no two text blocks may touch (rhythm rule), in theme.css comment lines
    `@rhythm <selector>`; none named: the whole body."""
    css = pathlib.Path(site) / "theme.css"
    return [s.strip() for s in NAMED_RHYTHM.findall(css.read_text(encoding="utf-8"))] if css.exists() else []


NAMED_MIN = re.compile(r"@min\s+([\d.]+)px\s+([^*\n]+?)\s*(?:\*/|$)", re.M)


def named_minimums(site):
    """[(px, selector)]: the minimums the site's theme.css names for the small rule, in comment lines
    `@min <px>px <selector>`."""
    css = pathlib.Path(site) / "theme.css"
    if not css.exists():
        return []
    return [(float(px), s.strip()) for px, s in NAMED_MIN.findall(css.read_text(encoding="utf-8"))]


def check_page(browser, base, path, width, theme, switch, named=()):
    """{rule: [details]} for one page at one width in one theme. switch: reach the theme with the page's switch.
    found["_n"]: {rule: how many things it examined}. Motion is check_motion's, in a context of its own."""
    host = urllib.parse.urlsplit(base).netloc
    found = {r: [] for r in RULES}
    n = found["_n"] = {r: 0 for r in RULES}
    scheme = theme if not switch else ("dark" if theme == "light" else "light")
    ctx = browser.new_context(viewport={"width": width, "height": HEIGHT}, color_scheme=scheme,
                              reduced_motion="no-preference", service_workers="block")

    def route(r):
        u = urllib.parse.urlsplit(r.request.url)
        n["hosts"] += 1
        if u.scheme in ("data", "blob", "about") or u.netloc == host:
            return r.continue_()
        found["hosts"].append(f"{r.request.resource_type} request to {u.scheme}://{u.netloc}{u.path} (blocked)")
        return r.abort()
    ctx.route("**/*", route)
    page = ctx.new_page()

    def response(resp):
        if resp.status >= 400 and resp.request.resource_type == "image":
            found["images"].append(f"{resp.url[len(base):]} answered {resp.status}")
    page.on("response", response)
    page.on("requestfailed", lambda req: found["images"].append(f"{req.url[len(base):]} failed")
            if req.resource_type == "image" and urllib.parse.urlsplit(req.url).netloc == host else None)
    try:
        page.goto(base + path, wait_until="load")
        if switch:
            b = page.query_selector(".theme-switch")
            for _ in range(3):
                if page.evaluate("() => document.documentElement.getAttribute('data-theme')") == theme:
                    break
                b.click()
            if page.evaluate("() => document.documentElement.getAttribute('data-theme')") != theme:
                found["contrast"].append(f"the theme switch did not reach {theme}")
        for fam in page.evaluate(PREP):
            # a face from another host is the hosts rule's failure (its request is blocked); one of the site's own failed
            if not any(h.startswith("font request") for h in found["hosts"]):
                found["measure"].append(f"the web font {fam} did not load: lines would be counted in a fallback face")
        mins, scroll = (named["min"], named["scroll"]) if isinstance(named, dict) else (named, [])
        rhythm = named.get("rhythm", []) if isinstance(named, dict) else []
        clamp = named.get("clamp", []) if isinstance(named, dict) else []
        args = {"measure": MEASURE, "minPx": MIN_PX, "named": [list(x) for x in mins], "scroll": scroll, "clamp": clamp,
                "shotMin": SHOT_MIN, "rhythm": rhythm, "rhythmMin": RHYTHM_MIN, "chainMax": CHAIN_MAX_H}
        lay = page.evaluate(LAYOUT, args)
        for k, v in lay.pop("n").items():
            n[k] += v
        for k, v in lay.items():
            found[k] += v
        # colours are measured at rest: whatever still moves (check_motion reports it) is ended first
        page.evaluate(SETTLE)
        items = page.evaluate(COLOURS)
        bad, skipped = measure(items)
        n["contrast"] += len(items) - len(skipped)
        found["contrast"] += bad
        found["_skipped"] = skipped
        # row R8: what folds (a <details>: a folded figure, a decision of the ledger) is measured opened too. Every
        # <details> is opened and the layout rules (diagram, overflow, clipped, small, measure, rhythm ...) and the
        # contrast run again on the page as it then stands; a finding there says so
        if page.evaluate("() => { const d = [...document.querySelectorAll('details')]; d.forEach(x => x.open = true);"
                         " return d.length; }"):
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            lay = page.evaluate(LAYOUT, args)
            for k, v in lay.pop("n").items():
                n[k] += v
            for k, v in lay.items():
                found[k] += [f"{d} (details open)" for d in v]
            items = page.evaluate(COLOURS)
            bad, skipped = measure(items)
            n["contrast"] += len(items) - len(skipped)
            found["contrast"] += [f"{d} (details open)" for d in bad]
            found["_skipped"] += [x for x in skipped if x not in found["_skipped"]]
    finally:
        ctx.close()
    return found


def check_motion(browser, base, path, width, theme):
    """([details], examined) for the motion rule: a fresh context that prefers reduced motion before the page loads;
    the computed styles and animations, then two screenshots STILL_MS apart, which must be identical."""
    host = urllib.parse.urlsplit(base).netloc
    ctx = browser.new_context(viewport={"width": width, "height": HEIGHT}, color_scheme=theme,
                              reduced_motion="reduce", service_workers="block")
    ctx.route("**/*", lambda r: r.continue_() if urllib.parse.urlsplit(r.request.url).scheme in ("data", "blob", "about")
              or urllib.parse.urlsplit(r.request.url).netloc == host else r.abort())  # hosts: check_page's
    try:
        page = ctx.new_page()
        page.goto(base + path, wait_until="load")
        page.evaluate(PREP)
        still = page.evaluate(STILL)
        why = list(still["why"])
        a = page.screenshot()
        page.wait_for_timeout(STILL_MS)
        b = page.screenshot()
        if a != b:
            why.append(f"the screen changed between two screenshots {STILL_MS} ms apart under reduced motion "
                       "(a script, a canvas or an animated image still moves)")
        return why, still["n"] + 1
    finally:
        ctx.close()


# ---------------------------------------------------------------- hosts, read from the files

LOAD_ATTRS = ("src", "srcset", "poster", "data", "action", "formaction", "background")
LINK_RELS = {"stylesheet", "preconnect", "dns-prefetch", "prefetch", "preload", "modulepreload", "prerender", "icon",
             "shortcut", "apple-touch-icon", "mask-icon", "manifest"}
CSS_URL = re.compile(r"""url\(\s*(['"]?)([^'")\s]+)\1\s*\)|@import\s+(['"])([^'"]+)\3""", re.I)


def other_host(url):
    """The scheme://host of an absolute URL to a network host, or None (relative, data:, mailto: and the like)."""
    u = (url or "").strip()
    if u.startswith("//"):
        return "//" + urllib.parse.urlsplit("http:" + u).netloc
    m = re.match(r"(?i)^(https?|wss?|ftp):", u)
    if not m:
        return None
    return f"{m.group(1).lower()}://{urllib.parse.urlsplit(u).netloc}"


def css_hosts(text):
    out = []
    for m in CSS_URL.finditer(text or ""):
        url = m.group(2) or m.group(4)
        if other_host(url):
            out.append(url)
    return out


class _Loads(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hits, self.n, self.style = [], 0, False

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        rel = set(a.get("rel", "").lower().split())
        for k, v in a.items():
            urls = []
            if k in LOAD_ATTRS:
                urls = [c.strip().split()[0] for c in v.split(",") if c.strip()] if k == "srcset" else [v]
            elif k in ("href", "xlink:href") and tag not in ("a", "area") and (tag != "link" or rel & LINK_RELS):
                urls = [v]
            elif k == "style":
                self.hits += [(tag, "style url()", u) for u in css_hosts(v)]
                self.n += 1
                continue
            else:
                continue
            self.n += len(urls)
            for u in urls:
                if other_host(u):
                    what = f"<link rel={' '.join(sorted(rel))}>" if tag == "link" else f"<{tag} {k}>"
                    self.hits.append((tag, what, u))
        self.style = tag == "style"

    def handle_endtag(self, tag):
        self.style = False

    def handle_data(self, data):
        if self.style:
            self.n += 1
            self.hits += [("style", "<style> url()", u) for u in css_hosts(data)]


def static_hosts(site):
    """([(page, detail)], examined) for every HTML and CSS file of the site."""
    site = pathlib.Path(site)
    out, n = [], 0
    for p in sorted(site.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".html", ".htm", ".css", ".svg"):
            continue
        rel = p.relative_to(site).as_posix()
        page = "/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)
        text = p.read_text(encoding="utf-8", errors="replace")
        if p.suffix.lower() == ".css":
            n += 1
            out += [(page, f"url() or @import loads {u} (in the file, static)") for u in css_hosts(text)]
            continue
        parser = _Loads()
        parser.feed(text)
        n += parser.n + 1
        out += [(page, f"{what} loads {u} (in the file, static)") for _, what, u in parser.hits]
    return out, n


def has_switch(browser, base, path):
    ctx = browser.new_context()
    ctx.route("**/*", lambda r: r.continue_() if urllib.parse.urlsplit(r.request.url).netloc in
              (urllib.parse.urlsplit(base).netloc, "") else r.abort())
    try:
        page = ctx.new_page()
        page.goto(base + path, wait_until="load")
        b = page.query_selector(".theme-switch")
        return bool(b and b.is_visible())
    finally:
        ctx.close()


EMPTY = {"overflow": "element", "clipped": "text", "images": "<img>", "contrast": "text measured",
         "diagram": "figure.diagram", "measure": "paragraph of reading text", "small": "element with text",
         "shots": "image drawn", "cover": "image drawn", "words": "headline", "collide": "headline", "rhythm": "text block",
         "motion": "element", "hosts": "request or resource attribute"}


def _one(browser, base, path, width, themes, vias, named):
    """Every check of one page at one width: [(theme, via, found)] with found["motion"] filled on the scheme pass."""
    out = []
    for theme in themes:
        for via in vias:
            found = check_page(browser, base, path, width, theme, via, named)
            if not via:
                found["motion"], found["_n"]["motion"] = check_motion(browser, base, path, width, theme)
            out.append((theme, via, found))
    return out


def _worker(base, jobs, themes, named):
    """A worker of its own (its own Playwright and Chromium): runs [(path, width, vias)]."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            return [(path, width, _one(browser, base, path, width, themes, vias, named)) for path, width, vias in jobs]
        finally:
            browser.close()


def run(site, widths=WIDTHS, themes=THEMES, browser=None, pages=None, allow_empty=(), examined=None, workers=WORKERS):
    """[{page, width, theme, via, rule, detail}] for every failure, and the notes of what was not measured.
    examined: a dict to fill with {rule: how many things it examined in the whole run}. A rule that examined nothing
    fails, unless allow_empty names it."""
    site = pathlib.Path(site)
    srv, base = serve(site)
    fails, notes = [], set()
    counts = examined if examined is not None else {}
    counts.update({r: 0 for r in RULES})
    static, counts["hosts"] = static_hosts(site)
    for page, d in static:
        if pages is None or page in pages:
            fails.append({"page": page, "width": None, "theme": None, "via": "static", "rule": "hosts", "detail": d})
    named = {"min": named_minimums(site), "scroll": scroll_frames(site), "rhythm": rhythm_boxes(site),
             "clamp": clamp_boxes(site)}
    own = None
    try:
        if browser is None:
            from playwright.sync_api import sync_playwright
            own = sync_playwright().start()
            browser = own.chromium.launch()
        jobs = []
        for path in pages or pages_of(site):
            vias = [False] + ([True] if has_switch(browser, base, path) else [])
            jobs += [(path, width, vias) for width in widths]
        if own and workers > 1 and len(jobs) > 1:
            # each worker its own Chromium (Playwright's sync API is not shared between threads); jobs dealt round robin
            parts = [jobs[k::workers] for k in range(workers)]
            with concurrent.futures.ThreadPoolExecutor(workers) as ex:
                done = [r for part in ex.map(lambda j: _worker(base, j, themes, named), [p for p in parts if p]) for r in part]
            order = {(p, w): k for k, (p, w, _) in enumerate(jobs)}
            done.sort(key=lambda r: order[(r[0], r[1])])
        else:
            done = [(path, width, _one(browser, base, path, width, themes, vias, named)) for path, width, vias in jobs]
        for path, width, results in done:
            for theme, via, found in results:
                notes.update(f"{path}: {s}" for s in found.pop("_skipped", []))
                for rule, k in found.pop("_n").items():
                    counts[rule] += k
                for rule in RULES:
                    for d in dict.fromkeys(found[rule]):
                        fails.append({"page": path, "width": width, "theme": theme,
                                      "via": "switch" if via else "scheme", "rule": rule, "detail": d})
        for rule in RULES:
            if not counts[rule] and rule not in allow_empty:
                fails.append({"page": "*", "width": None, "theme": None, "via": "run", "rule": rule,
                              "detail": f"examined nothing in the whole run (no {EMPTY[rule]}): the rule cannot "
                                        "pass on nothing; --allow-empty names a rule that has nothing to examine"})
    finally:
        srv.shutdown()
        srv.server_close()
        if own:
            browser.close()
            own.stop()
    return fails, sorted(notes)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("site", nargs="?", default=str(ROOT / "site"))
    ap.add_argument("--widths", default=",".join(map(str, WIDTHS)))
    ap.add_argument("--themes", default=",".join(THEMES))
    ap.add_argument("--workers", type=int, default=WORKERS, help="parallel Chromium workers (1: one after another)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--allow-empty", default="", help="rules that may examine nothing, comma-separated (images,...)")
    args = ap.parse_args(argv)
    site = pathlib.Path(args.site)
    if not (site / "index.html").exists() and not list(site.rglob("*.html")):
        print(f"verify: no pages in {site}; run tools/build.py first", file=sys.stderr)
        return 1
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        print("verify: Playwright is not installed (pip install playwright; python3 -m playwright install "
              "--with-deps chromium)", file=sys.stderr)
        return 2
    widths = [int(w) for w in args.widths.split(",")]
    themes = args.themes.split(",")
    try:
        examined = {}
        fails, notes = run(site, widths, themes, allow_empty={r for r in args.allow_empty.split(",") if r},
                           examined=examined, workers=args.workers)
    except Exception as e:  # Chromium missing or failing to start
        if "Executable doesn't exist" in str(e) or "playwright install" in str(e):
            print(f"verify: Chromium for Playwright is not installed: python3 -m playwright install --with-deps "
                  f"chromium ({str(e).splitlines()[0]})", file=sys.stderr)
            return 2
        raise
    pages = pages_of(site)
    if args.json:
        print(json.dumps({"ok": not fails, "pages": pages, "widths": widths, "themes": themes, "failures": fails,
                          "not_measured": notes, "examined": examined}, indent=2))
    else:
        grouped = {}
        for f in fails:
            grouped.setdefault((f["page"], f["rule"], f["detail"]), []).append(
                f["via"] if f["width"] is None else
                f"{f['width']} {f['theme']}{' (switch)' if f['via'] == 'switch' else ''}")
        for (page, rule, detail), where in grouped.items():
            print(f"FAIL {page} {rule}: {detail} [at {', '.join(where)}]")
        for n in notes:
            print(f"not measured: {n}")
        print("examined: " + ", ".join(f"{r} {examined.get(r, 0)}" for r in RULES))
        print(f"{'ok  ' if not fails else 'FAIL'} {len(pages)} page(s) x {len(widths)} widths x {len(themes)} themes: "
              f"{len(grouped)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
