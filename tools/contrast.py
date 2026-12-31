#!/usr/bin/env python3
"""Measure contrast from the site's theme (design/tokens.css + design/theme.css), in both themes (PLAN §6).

Two passes.
1. Declared pairs: the theme's own `@pairs` comment line (`--fg/--bg ...`); a ground of `transparent` means the
   text sits on --ground. Each must reach 4.5:1.
2. Real uses (USES below): for each element the site draws, the colour its rule gives it and the colour of what
   it actually sits on, both read from the theme's rules (selector + property), so a rule that changes is measured
   as it is. Text needs 4.5:1, a mark (the peak cross) 3:1, either against the ground or, when its edge is drawn
   under it, mark on edge and edge on ground. A ground that is transparent falls through to the next ground in the
   use's list. Lines are drawn at their opacity over the ground and measured as that blend.
   CANNOT_OCCUR lists the pairs that no page can produce, each measured and printed with the reason and the guard.

Light is :root; dark is the `:root[data-theme="dark"]` block over it, and the copy inside
@media (prefers-color-scheme: dark) must agree with it. Rules inside any other @media are not read, so a colour set
there stops the check. WCAG 2 relative luminance. Exit 1 if anything fails. Standard library only.

    python3 tools/contrast.py [path/to/a/built/theme.css]
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MIN = 4.5


def theme_css(root=ROOT, lead=False):
    """The site's one stylesheet: the custom-property blocks built from design/tokens.json (design/tokens.css,
    `npm run tokens`), then the rules of design/theme.css. tools/build.py writes it as site/theme.css. `lead`: and the
    rules of design/lead.css, which only the new home and the new method figure use (row PF4)."""
    design = pathlib.Path(root) / "design"
    files = ("tokens.css", "theme.css") + (("lead.css",) if lead else ())
    return "".join((design / f).read_text(encoding="utf-8") for f in files)


def _decls(block):
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", block))


def _block(css, selector_re):
    m = re.search(selector_re + r"\s*\{([^{}]*)\}", css)
    return _decls(m.group(1)) if m else None


def themes(css):
    """{'light': tokens, 'dark': tokens}, each fully resolved to values."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    light = _block(css, r"(?m)^:root")
    dark_over = _block(css, r':root\[data-theme="dark"\]')
    media = re.search(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root:not\(\[data-theme=\"light\"\]\)\s*\{([^{}]*)\}", css)
    if light is None or dark_over is None or media is None:
        raise ValueError("theme.css: expected :root, :root[data-theme=\"dark\"] and the prefers-color-scheme dark block")
    if _decls(media.group(1)) != dark_over:
        raise ValueError("theme.css: the dark tokens in @media (prefers-color-scheme: dark) and [data-theme=\"dark\"] differ")
    return {"light": light, "dark": {**light, **dark_over}}


def pairs(css):
    m = re.search(r"@pairs\s+([^\n*]+)", css)
    if not m:
        raise ValueError("theme.css: no @pairs line")
    return [tuple(p.split("/")) for p in m.group(1).split()]


def resolve(tokens, name, seen=()):
    v = tokens.get(name)
    if v is None:
        raise KeyError(name)
    v = v.strip()
    m = re.fullmatch(r"var\((--[\w-]+)\)", v)
    if m:
        if m.group(1) in seen:
            raise ValueError(f"var() cycle at {name}")
        return resolve(tokens, m.group(1), seen + (name,))
    return v


def luminance(hexcolor):
    h = hexcolor.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def measure(css):
    """[(theme, fg, bg, fg value, bg value, ratio)]"""
    out = []
    for theme, tokens in themes(css).items():
        for fg, bg in pairs(css):
            fv, bv = resolve(tokens, fg), resolve(tokens, bg)
            if bv == "transparent":
                bg, bv = bg + "->--ground", resolve(tokens, "--ground")
            if not re.fullmatch(r"#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?", fv) or not re.fullmatch(r"#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?", bv):
                raise ValueError(f"{theme}: {fg}={fv} on {bg}={bv}: only hex colours are measured")
            out.append((theme, fg, bg, fv, bv, ratio(fv, bv)))
    return out


# ---------------------------------------------------------------- real uses

GROUND = ("body", "background")
# a use: (what, fg, [grounds, first opaque one wins], minimum). fg and grounds are (selector, property) as written
# in theme.css; ("blend", line, opacity) is a contour line at its opacity over the body ground.
USES = [
    ("body text", ("body", "color"), [GROUND], 4.5),
    ("quiet labels (.kind .source .stat-label)", (".kind, .source, .stat-label", "color"), [GROUND], 4.5),
    ("home row fact label (.project .fact .stat-label)", (".project .fact .stat-label", "color"), [GROUND], 4.5),
    ("method tile code (.tiles .code)", (".tiles .code", "color"), [GROUND], 4.5),
    ("the orange word or number (.hi)", (".hi, h1 em, .display em", "color"),
     [(".hi, h1 em, .display em", "background"), GROUND], 4.5),
    (".value", (".value", "color"), [(".value", "background"), GROUND], 4.5),
    ("home row number (.project .fact .value, row R10)", (".project .fact .value", "color"),
     [(".project .fact .value", "background"), GROUND], 4.5),
    ("project code", (".project .code", "color"), [(".project .code", "background"), GROUND], 4.5),
    ("project arrow", (".project > a::after", "color"), [(".project > a::after", "background"), GROUND], 4.5),
    ("orange band text (.block)", (".block", "color"), [(".block", "background")], 4.5),
    (".hi / .value inside .block", (".block .hi, .block .value, .block .fig-n, .block h1 em, .block .display em", "color"),
     [(".block .hi, .block .value, .block .fig-n, .block h1 em, .block .display em", "background"), (".block", "background")], 4.5),
    ("figure number (.fig-n) on the .fig plate", (".fig-n", "color"),
     [(".fig-n", "background"), (".band > .fig, .fig", "background")], 4.5),
    (".fig caption on its plate", (".band > .fig, .fig", "color", "body"), [(".band > .fig, .fig", "background")], 4.5),
    ("peak label (.topo text) on its ground halo", (".topo text", "fill"), [(".topo text", "stroke")], 4.5),
    ("peak label (.topo text) on its knockout (rect.kb, row X30)", (".topo text", "fill"), [(".topo .kb", "fill")], 4.5),
    ("commit count (.topo text.v) on its plate (rect.vb)", (".topo text.v", "fill"), [(".topo .vb", "fill")], 4.5),
    ("theme switch", (".theme-switch", "color"), [(".theme-switch", "background")], 4.5),
    ("the page you are on, in the open menu of a phone (row PF-36)", (".menu-open .bar-nav a[aria-current]::first-line", "color"),
     [(".menu-open .bar-nav a[aria-current]::first-line", "background"), (".menu-open .menu", "background")], 4.5),
    ("the arrow of a way on (.ar, row PF-36)", (".ar", "color"), [(".ar", "background")], 4.5),
    ("the way to all projects (.onto, row PF-36)", (".onto", "color"), [(".onto", "background")], 4.5),
    ("its arrow (.onto .ar)", (".onto .ar", "color"), [(".onto .ar", "background")], 4.5),
    ("the button to the app (.go, row PF-37)", (".go", "color"), [(".go", "background")], 4.5),
    ("its arrow (.go .ar)", (".go .ar", "color"), [(".go .ar", "background")], 4.5),
    ("the words of a drawing among the screens (.card)", (".card", "color"), [(".card", "background")], 4.5),
    # the drawing of a project (row PF-38, tools/drawings.py)
    ("a name in the drawing of a project (.dr text)", (".dr text", "fill"), [GROUND], 4.5),
    ("what stands beside it (.dr .t)", (".dr .t", "fill"), [GROUND], 4.5),
    ("a word on ink in it (.dr .t.inv on .dr .f)", (".dr .t.inv", "fill"), [(".dr .f", "fill")], 4.5),
    ("a word on orange in it (.onk on .dr .o)", (".dr :is(.t, .pn, .pm).onk", "fill"), [(".dr .o", "fill")], 4.5),
    # diagrams (row C2, tools/viz.py): every text role on the box or plate it sits in
    ("diagram label in a box (.viz text on .viz .node)", (".viz text", "fill"), [(".viz .node", "fill"), GROUND], 4.5),
    ("diagram label on a connector plate (.viz .plate)", (".viz text", "fill"), [(".viz .plate", "fill")], 4.5),
    ("diagram note (.viz .t-note)", (".viz .t-note", "fill"), [(".viz .node", "fill"), GROUND], 4.5),
    ("diagram cut page label (.viz .cut ~ text)", (".viz .cut ~ text", "fill"), [(".viz .node", "fill"), GROUND], 4.5),
    ("diagram number on its plate (.viz .t-num on .viz .num-bg)", (".viz .t-num", "fill"),
     [(".viz .num-bg", "fill"), GROUND], 4.5),
    ("timeline time on the ground (.viz .t-num; X28: in light its plate is a bar under it)", (".viz .t-num", "fill"),
     [GROUND], 4.5),
    ("diagram outcome on its solid box (.viz .t-on)", (".viz .t-on", "fill"), [(".viz .solid", "fill")], 4.5),
    ("diagram outcome note (.viz .t-onnote)", (".viz .t-onnote", "fill"), [(".viz .solid", "fill")], 4.5),
    ("diagram first role on its orange block (.viz .t-lead on .viz .lead)", (".viz .t-lead", "fill"),
     [(".viz .lead", "fill")], 4.5),
    ("diagram answer tag on a solid box (.viz .t-ontag)", (".viz .t-ontag", "fill"), [(".viz .solid", "fill")], 4.5),
]
# marks (non-text, 3:1): (what, mark, edge or None)
MARKS = [
    ("peak cross (.topo .x)", (".topo .x", "stroke"), (".topo .xo", "stroke")),
    ("diagram arrowhead (.viz .head)", (".viz .head", "fill"), (".viz .head", "stroke")),
    ("diagram wire (.viz .wire)", (".viz .wire", "stroke"), None),
    ("diagram box edge (.viz .node)", (".viz .node", "stroke"), None),
    ("diagram lane rule (.viz .lane)", (".viz .lane", "stroke"), None),
    ("diagram bar (.viz .bar)", (".viz .bar", "fill"), None),
    ("diagram peak bar (.viz .bar.peak)", (".viz .bar.peak", "fill"), (".viz .bar.peak", "stroke")),
    ("diagram orange block (.viz .lead)", (".viz .lead", "fill"), (".viz .lead", "stroke")),
]
# pairs no page can produce: (what, fg, ground, why it cannot occur, its guard[, the only theme it applies to])
CANNOT_OCCUR = [
    ("text on a contour line without its halo", ("body", "color"), ("blend", (".topo .c.idx", "stroke", ".topo .c"), (".topo .c.idx", "opacity")),
     "no text sits on a terrain: the hero is its own band; peak labels carry a ground halo; .fig is a solid plate",
     "test_theme.Uses.test_no_text_on_a_terrain"),
    ("text on a thin contour line without its halo", ("body", "color"), ("blend", (".topo .c", "stroke"), (".topo .c", "opacity")),
     "as above", "test_theme.Uses.test_no_text_on_a_terrain"),
    ("orange .hi on the orange band", (".hi, h1 em, .display em", "color"), (".block", "background"),
     "inside .block the .block .hi rule turns it into an off-black plate with orange text",
     "test_theme.Uses.test_no_orange_on_orange"),
    ("orange text on the light ground", ("--orange",), GROUND,
     "--hi-fg is off-black in light; orange is a block there", "@pairs --hi-fg/--hi-bg", "light"),
]


def _strip(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def rules(css):
    """{selector: {property: value}} from the rules outside every @media block (later rules win). A colour set
    inside an @media block other than the token blocks stops the check: it would not be measured."""
    css = _strip(css)
    media = re.findall(r"@media[^{]*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", css)
    for body in media:
        for sel, decls in re.findall(r"([^{}]+)\{([^{}]*)\}", body):
            for prop, _ in re.findall(r"(?:^|;)\s*([a-z-]+)\s*:\s*([^;]+)", decls):
                if prop in ("color", "background", "background-color", "fill", "stroke"):
                    raise ValueError(f"theme.css: {prop} set inside @media ({sel.strip()}): contrast.py cannot measure it")
    flat = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*\s*\}", "", css)
    flat = re.sub(r"@(?:font-face|keyframes)[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", flat)
    out = {}
    for sel, decls in re.findall(r"([^{}]+)\{([^{}]*)\}", flat):
        key = " ".join(sel.split())
        d = out.setdefault(key, {})
        for prop, val in re.findall(r"(?:^|;)\s*([a-z-]+)\s*:\s*([^;]+)", decls):
            d[prop] = val.strip()
    return out


def _prop(rs, tokens, ref):
    """The resolved value of (selector, property[, fallback selector]) in one theme; None if unset."""
    if len(ref) == 1:
        return resolve(tokens, ref[0])
    sel, prop = ref[0], ref[1]
    val = rs.get(sel, {}).get(prop)
    if val is None and prop == "background":
        val = rs.get(sel, {}).get("background-color")
    if val is None and len(ref) > 2:
        val = rs.get(ref[2], {}).get(prop)
    if val is None:
        raise KeyError(f"theme.css: no {prop} in the rule {sel!r}")
    m = re.fullmatch(r"var\((--[\w-]+)\)", val)
    return resolve(tokens, m.group(1)) if m else val


def _hex(v):
    return bool(re.fullmatch(r"#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?", v or ""))


def _rgb(h):
    h = h.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def blend(fg, alpha, bg):
    """fg at opacity alpha over bg, as a hex colour."""
    a = float(alpha)
    return "#" + "".join(f"{round(f * a + b * (1 - a)):02X}" for f, b in zip(_rgb(fg), _rgb(bg)))


def _ground(rs, tokens, grounds):
    for g in grounds:
        if g[0] == "blend":
            line, alpha = _prop(rs, tokens, g[1]), _prop(rs, tokens, g[2])
            return blend(line, alpha, _prop(rs, tokens, GROUND)), f"{g[1][0]} at {alpha}"
        v = _prop(rs, tokens, g)
        if v in ("transparent", "none"):
            continue
        return v, f"{g[0]} {g[1]}"
    raise ValueError(f"no opaque ground in {grounds}")


def measure_uses(css):
    """[(theme, what, fg value, ground value, ratio, minimum, ok)] for USES and MARKS, plus
    [(theme, what, ratio, why, guard)] for CANNOT_OCCUR."""
    rs = rules(css)
    out, never = [], []
    for theme, tokens in themes(css).items():
        for what, fg, grounds, need in USES:
            fv = _prop(rs, tokens, fg)
            bv, _ = _ground(rs, tokens, grounds)
            if not (_hex(fv) and _hex(bv)):
                raise ValueError(f"{theme} {what}: {fv} on {bv}: only hex colours are measured")
            r = ratio(fv, bv)
            out.append((theme, what, fv, bv, r, need, r >= need))
        g = _prop(rs, tokens, GROUND)
        for what, mark, edge in MARKS:
            mv = _prop(rs, tokens, mark)
            r = ratio(mv, g)
            ok, shown = r >= 3, (g, r)
            if not ok and edge:
                ev = _prop(rs, tokens, edge)
                r1, r2 = ratio(mv, ev), ratio(ev, g)
                ok, shown = r1 >= 3 and r2 >= 3, (f"edge {ev} ({r2:.2f}:1 on ground)", r1)
            out.append((theme, what, mv, shown[0], shown[1], 3.0, ok))
        for what, fg, ground, why, guard, *only in CANNOT_OCCUR:
            if only and theme not in only:
                continue
            fv = _prop(rs, tokens, fg)
            bv, _ = _ground(rs, tokens, [ground])
            never.append((theme, what, ratio(fv, bv), why, guard))
    return out, never


def main(argv):
    css = pathlib.Path(argv[1]).read_text(encoding="utf-8") if len(argv) > 1 else theme_css()
    bad = 0
    print("declared pairs (@pairs), 4.5:1")
    for theme, fg, bg, fv, bv, r in measure(css):
        ok = r >= MIN
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {theme:5} {fg} {fv} on {bg} {bv}: {r:.2f}:1")
    uses, never = measure_uses(css)
    print("real uses (text 4.5:1, marks 3:1)")
    for theme, what, fv, bv, r, need, ok in uses:
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {theme:5} {what}: {fv} on {bv}: {r:.2f}:1 (needs {need:g})")
    print("cannot occur (measured, not counted)")
    for theme, what, r, why, guard in never:
        print(f"n/a  {theme:5} {what}: {r:.2f}:1. {why}. Guard: {guard}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
