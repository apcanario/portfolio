#!/usr/bin/env python3
"""Check the built site in headless Chromium (PLAN §4): every page at 360, 412, 768, 1280 and 1440 px, light and dark.

    python3 tools/verify.py [site/] [--widths 360,412] [--themes light,dark] [--json]

site/ is served on 127.0.0.1 by http.server. Each page is opened once per width and theme with the colour scheme
emulated; when the page has a theme switch (.theme-switch), it is opened a second time in the other scheme and the
switch is pressed until <html data-theme> is the theme, so both the @media path and the switch path are measured.
The rules, by id:

  overflow   no sideways overflow: the page is no wider than the screen, and no element runs past its right edge
             unless an element between it and the page clips or scrolls it (a diagram frame that scrolls is fine)
  clipped    no clipped text: no text runs out of an ancestor that clips it (overflow hidden or clip, an ellipsis,
             a line clamp), and no SVG <text> runs out of its <svg>
  images     every <img> loads (lazy ones are made eager and decoded) and no image request fails
  contrast   text on its ground at least 4.5:1, measured from the computed colours: the text colour at the
             element's opacity over the stack of its ancestors' background colours, in tools/contrast.py's WCAG 2
             arithmetic. Text over a background image is listed as not measured. SVG text is measured by
             tools/contrast.py from the theme's rules, not here.
  diagram    every figure.diagram's drawing sits inside its .frame, and the frame inside the screen; a drawing
             wider than the frame is fine only when the frame scrolls sideways (overflow-x auto or scroll)
  motion     the page, loaded in a fresh context that prefers reduced motion from the start (not switched after
             the load, so a script that reads the preference once at load is measured as a reader meets it), is
             still: no running animation (CSS or Web Animations), no element or pseudo-element with an animation
             or a transition that takes time, no SMIL animation that is not paused, and two screenshots taken
             STILL_MS apart are identical (a requestAnimationFrame loop on a canvas, a ticking script, an animated
             image fail)
  hosts      no request to any host but the local server (each is blocked and listed); and, read from the files
             without a browser, no other host in a resource that the page would load: src, srcset, poster, data,
             action and formaction attributes, href on anything but <a> and <area> (and on <link> only when its
             rel is stylesheet, preconnect, dns-prefetch, prefetch, preload, modulepreload, prerender, icon or
             manifest), and url() or @import in <style>, style attributes and every .css file. A plain
             <a href="https://other"> that is only followed when clicked is allowed, as are <link rel=canonical>
             and <meta> content.

No rule passes vacuously: each counts what it examined (elements, text nodes, images, diagrams, requests), the
counts are printed (and in --json under "examined"), and a run in which a rule examined nothing fails that rule,
unless --allow-empty names it (a site with no image at all, say).

Exit 1 on any failure; 2 when Playwright or its Chromium is not installed. Standard library plus Playwright.
"""
import argparse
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

WIDTHS = (360, 412, 768, 1280, 1440)
THEMES = ("light", "dark")
HEIGHT = 800
MIN = 4.5
RULES = ("overflow", "clipped", "images", "contrast", "diagram", "motion", "hosts")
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


PREP = """async () => {
  await document.fonts.ready;
  const imgs = [...document.images];
  for (const i of imgs) { i.loading = 'eager'; }
  await Promise.all(imgs.map(i => i.decode().catch(() => null)));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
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
function hiddenish(e) {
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

LAYOUT = "() => {" + COMMON + r"""
const out = {overflow: [], clipped: [], images: [], diagram: []};
const de = document.documentElement;
out.n = {overflow: document.body.querySelectorAll('*').length + 1, clipped: textNodes(document.body).length +
         document.querySelectorAll('svg text').length, images: document.images.length,
         diagram: document.querySelectorAll('figure.diagram').length};
if (de.scrollWidth > de.clientWidth + 1) out.overflow.push(`the page is ${de.scrollWidth} px wide on a ${de.clientWidth} px screen`);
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


def check_page(browser, base, path, width, theme, switch):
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
        page.evaluate(PREP)
        lay = page.evaluate(LAYOUT)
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
         "diagram": "figure.diagram", "motion": "element", "hosts": "request or resource attribute"}


def run(site, widths=WIDTHS, themes=THEMES, browser=None, pages=None, allow_empty=(), examined=None):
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
    own = None
    try:
        if browser is None:
            from playwright.sync_api import sync_playwright
            own = sync_playwright().start()
            browser = own.chromium.launch()
        for path in pages or pages_of(site):
            vias = [False] + ([True] if has_switch(browser, base, path) else [])
            for width in widths:
                for theme in themes:
                    for via in vias:
                        found = check_page(browser, base, path, width, theme, via)
                        notes.update(f"{path}: {s}" for s in found.pop("_skipped", []))
                        for rule, k in found.pop("_n").items():
                            counts[rule] += k
                        if not via:
                            found["motion"], k = check_motion(browser, base, path, width, theme)
                            counts["motion"] += k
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
                           examined=examined)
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
