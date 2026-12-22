#!/usr/bin/env python3
"""Proof of restructure step G4: computed styles of the built site, one text file per page, width and theme.

    python3 2026-12-22-G4-dumps.py <built site> <empty out folder> [--only <substring of a file name>]
    diff -r <out before> <out after>          # empty = equal

Every element (and its ::before, ::after, ::marker) gives one line per property: colour, background, font, spacing,
borders, box size, and every custom property. Then, for the first visible element of each main control, its subtree
under mouse hover and under keyboard focus. Served from memory at one fixed origin, so no URL differs between runs.
"""
import mimetypes
import pathlib
import sys

from playwright.sync_api import sync_playwright

PAGES = ["", "work/groovebox/", "work/groovebox/deep/", "work/brain/", "method/", "about/", "cv/", "systems/",
         "systems/rdr/", "beliefs/"]
ORIGIN = "http://site.test/"
THEMES = ["light", "dark"]
MAIN = [(390, t) for t in THEMES] + [(1280, t) for t in THEMES]
# Beyond the step: the other width bands of the token sets, print, and the theme set by the switch's attribute.
EXTRA = [(w, "light") for w in (500, 600, 800, 1100, 1440, 1920)] + [(1280, "print"), (1280, "attr-dark"),
                                                                   (1280, "attr-light")]
CONTROLS = [".theme-switch", ".bar a", ".tabs a", ".pager a", ".links a", ".project > a", ".project .repo",
            ".deep-link a", ".more-link a", "summary", ".gallery", ".strip", ".frame[tabindex]", ".topo a.pk",
            "main a", ".sheet a", "footer a"]
PROPS = """color background-color background-image background-position background-size background-repeat
font-family font-size font-weight font-style font-stretch font-variant-ligatures line-height letter-spacing
text-transform text-decoration-line text-decoration-style text-decoration-color text-decoration-thickness text-underline-offset
padding-top padding-right padding-bottom padding-left margin-top margin-right margin-bottom margin-left
row-gap column-gap top right bottom left width height max-width min-width min-height grid-template-columns
border-top-width border-right-width border-bottom-width border-left-width border-top-color border-right-color
border-bottom-color border-left-color border-top-style border-bottom-style outline-width outline-style
outline-color outline-offset fill stroke stroke-width opacity scale display visibility color-scheme
animation-name animation-duration""".split()
DUMP = """([props, root]) => {
  const top = root ? document.querySelector('[data-g4]') : document.documentElement;
  const out = [];
  [top, ...top.querySelectorAll('*')].forEach((el, i) => {
    const name = el.tagName.toLowerCase() + (el.getAttribute('class') ? '.' + el.getAttribute('class').split(/\\s+/).join('.') : '');
    for (const pseudo of [null, '::before', '::after', '::marker']) {
      const s = getComputedStyle(el, pseudo);
      if ((pseudo === '::before' || pseudo === '::after') && ['none', 'normal'].includes(s.content)) continue;
      const tag = `${i} ${name}${pseudo || ''}`;
      for (const p of props) out.push(`${tag} | ${p}: ${s.getPropertyValue(p)}`);
      if (!pseudo) for (const p of [...s].filter((n) => n.startsWith('--')).sort()) out.push(`${tag} | ${p}: ${s.getPropertyValue(p).trim()}`);
    }
  });
  return out.join('\\n') + '\\n';
}"""


def main(argv):
    site, out = pathlib.Path(argv[1]).resolve(), pathlib.Path(argv[2])
    only = argv[argv.index("--only") + 1] if "--only" in argv else ""
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        sys.exit(f"{out} is not empty")

    def serve(route):
        rel = route.request.url.split(ORIGIN, 1)[1].split("#")[0].split("?")[0]
        f = site / (rel + "index.html" if rel == "" or rel.endswith("/") else rel)
        if not f.is_file():
            return route.fulfill(status=404, body="")
        route.fulfill(body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, theme in MAIN + EXTRA:
            main_run = (width, theme) in MAIN
            ctx = browser.new_context(viewport={"width": width, "height": 900},
                                      color_scheme="dark" if theme in ("dark", "attr-light") else "light")
            ctx.route(ORIGIN + "**", serve)
            for path in PAGES:
                name = f"{path.strip('/').replace('/', '-') or 'home'}-{width}-{theme}"
                if only not in name:
                    continue
                page = ctx.new_page()
                response = page.goto(ORIGIN + path, wait_until="load")
                if response.status != 200:
                    sys.exit(f"{path}: {response.status}")
                if theme == "print":
                    page.emulate_media(media="print")
                if theme.startswith("attr-"):
                    page.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme[5:])
                # no transition or running animation: a value must not depend on the moment it is read
                page.add_style_tag(content="*, *::before, *::after { transition: none !important; "
                                           "animation-play-state: paused !important; animation-delay: 0s !important; }")
                page.evaluate("() => document.fonts.ready.then(() => 1)")
                text = [f"== {name}: at rest", page.evaluate(DUMP, [PROPS, False])]
                if main_run:
                    for sel in CONTROLS:
                        found = page.locator(f"{sel} >> visible=true")
                        if not found.count():
                            continue
                        el = found.first
                        el.evaluate("e => e.setAttribute('data-g4', '')")
                        el.scroll_into_view_if_needed()
                        el.hover(force=True)
                        text += [f"== {sel}: hover", page.evaluate(DUMP, [PROPS, True])]
                        page.mouse.move(0, 0)
                        page.keyboard.press("Shift")   # keyboard modality, so focus() is :focus-visible
                        el.focus()
                        ring = el.evaluate("e => e.matches(':focus-visible')")
                        text += [f"== {sel}: focus (focus-visible {ring})", page.evaluate(DUMP, [PROPS, True])]
                        el.evaluate("e => { e.blur(); e.removeAttribute('data-g4'); }")
                (out / f"{name}.txt").write_text("\n".join(text), encoding="utf-8")
                page.close()
            ctx.close()
        browser.close()
    files = list(out.iterdir())
    print(f"{len(files)} files, {sum(f.read_text(encoding='utf-8').count(chr(10)) for f in files)} lines")


if __name__ == "__main__":
    main(sys.argv)
