"""The pictures of the projects (rows PF-36 and PF-37), on the home, on /work/ and on the page of each project. Standard library only;
every line of them is data or computed here, so a picture never moves between two builds.

  large(pid, name)        the picture of a large project: "armory", a white a on a mosaic of twenty squares, three of them a
                          map; "hikite", its sign on its gradient, over a map
  brand(pid, name, colour)  the picture of any other project in its own logo, letters and colours (BRANDS). A project with no
                          such picture yet has its square()
  square(pid, name, colour)  its name in white over a map, on its colour. A project with no map of its own has one of the others,
                          the same at each build
  sign(glyph, word, colour, n)  one step of a strategy: a glyph and its word on a colour
  ground(colour, pid)     what stands behind the screens and the last word of a page: a colour, or without one the ground of its picture
  shared(body)            the maps that `body` names, once for the page. Each page puts it before its body

design/pictures.json holds the contour lines, the letter, the crane and the icons. theme.css paints the lines and the letters (.pic)."""

import functools
import html
import json
import math
import pathlib
import random
import re
import zlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "design" / "pictures.json"
HALF = '<path fill-rule="evenodd" d="M14 14V7h-1a5 5 0 0 1-10 0H2v7zM13 7a5 5 0 0 0-10 0z"/>'  # the sign of hikiteOS, in a box of 12
SKY = ((0, "#4fcbea"), (0.2, "#a2b3d3"), (0.34, "#e9848f"), (0.48, "#ff6a5c"), (0.72, "#ff9757"), (1, "#ffc04d"))


@functools.lru_cache(maxsize=None)
def data():
    return json.loads(DATA.read_text(encoding="utf-8"))


def contours(name):
    return "".join(f'<path class="i" d="{d[1:]}"/>' if d[0] == "*" else f'<path d="{d}"/>' for d in data()["maps"][name])


B, V, G, P, Y, K, A = '#5b82dd', '#9382d8', '#4aae93', '#ec809f', '#ffcd75', '#3a4078', '#6fcbe3'
FIELDS = {0: "brain", 3: "rdr", 4: "ram"}  # the map of a mosaic square, by its column


def cell(k, x, y, s, a, b):
    o = f'<rect x="{x-1}" y="{y-1}" width="{s+2}" height="{s+2}" fill="{a}"/>'
    h = s / 2
    q = s / 4
    c = lambda cx, cy, r, f=b: f'<circle cx="{x+cx:g}" cy="{y+cy:g}" r="{r:g}" fill="{f}"/>'
    p = lambda d, f=b: f'<path d="{d}" fill="{f}"/>'
    if k == 'dots':
        o += ''.join(c(q * (i + 0.5), q * (j + 0.5), s * 0.075) for i in range(4) for j in range(4))
    if k == 'bars':
        o += ''.join(f'<rect x="{x+s/8*(2*i):g}" y="{y}" width="{s/8:g}" height="{s}" fill="{b}"/>' for i in range(4))
    if k == 'rows':
        o += ''.join(f'<rect x="{x}" y="{y+s/8*(2*i):g}" width="{s}" height="{s/8:g}" fill="{b}"/>' for i in range(4))
    if k == 'quart':
        o += p(f'M{x} {y}h{s}a{s} {s} 0 0 1-{s} {s}z')
    if k == 'quart2':
        o += p(f'M{x+s} {y+s}h-{s}a{s} {s} 0 0 1 {s}-{s}z')
    if k == 'half':
        o += p(f'M{x} {y+h:g}a{h:g} {h:g} 0 0 1 {s} 0z') + p(f'M{x} {y+s}a{h:g} {h:g} 0 0 1 {s} 0z')
    if k == 'check':
        o += ''.join(f'<rect x="{x+q*i:g}" y="{y+q*j:g}" width="{q:g}" height="{q:g}" fill="{b}"/>' for i in range(4) for j in range(4) if (i + j) % 2)
    if k == 'tri':
        o += ''.join(p(f'M{x+h*i:g} {y+h*(j+1):g}h{h:g}v-{h:g}z') for i in range(2) for j in range(2))
    if k == 'ring':
        o += c(h, h, s * 0.44) + c(h, h, s * 0.3, a) + c(h, h, s * 0.16)
    if k == 'arcs':
        o += ''.join(f'<circle cx="{x}" cy="{y+s}" r="{s*r:g}" fill="none" stroke="{b}" stroke-width="{s*.11:g}"/>' for r in (0.28, 0.55, 0.82))
    if k == 'diag':
        o += ''.join(p(f'M{x+q*i:g} {y+s}l{s} -{s}h{q/2:g}l-{s} {s}z') for i in range(-4, 4))
    if k == 'pill':
        o += ''.join(f'<rect x="{x+s*.1:g}" y="{y+s*(.1+.29*j):g}" width="{s*.8:g}" height="{s*.22:g}" rx="{s*.11:g}" fill="{b}"/>' for j in range(3))
    if k == 'map':
        o += f'<g fill="none" stroke="{b}" stroke-width="5" transform="translate({x-30} {y-60}) scale(.42)">{contours(FIELDS[x // 160])}</g>'
    return f'<g clip-path="url(#c{x}-{y})"><clipPath id="c{x}-{y}"><rect x="{x}" y="{y}" width="{s+.8}" height="{s+.8}"/></clipPath>{o}</g>'


GRID = [
    [('dots', B, A), ('quart', P, Y), ('bars', V, K), ('ring', G, Y), ('map', P, '#fff')],
    [('map', G, '#fff'), ('diag', V, B), ('half', B, V), ('check', P, V), ('arcs', V, Y)],
    [('arcs', P, Y), ('pill', B, K), ('quart2', G, B), ('rows', V, B), ('dots', K, P)],
    [('check', Y, B), ('tri', V, P), ('ring', B, A), ('map', V, '#fff'), ('half', G, Y)],
]


def stops():
    return "".join(f'<stop offset="{at}" stop-color="{c}"/>' for at, c in SKY)


def mosaic():
    return "".join(cell(k, 160 * i, 160 * j, 160, a, b) for j, row in enumerate(GRID) for i, (k, a, b) in enumerate(row))


def frame(cls, x, inner):
    # cut, not shrunk: on a page its frame is as high as the text beside it, in a list a square
    return f'<svg class="pic {cls}" viewBox="{x} 0 800 640" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{inner}</svg>'


def large(pid, name):
    """A large project with no picture of its own yet has its name on the blue of the mosaic, so a new one asks for no code."""
    if pid == "armory":
        return frame(
            "armory",
            0,
            f'<rect width="800" height="640" fill="{B}"/>{mosaic()}'
            f'<svg class="lg" x="235" y="125" width="330" height="390" viewBox="112 86 288 340"><path d="{data()["armory"]}"/></svg>',
        )
    if pid == "hikite":
        return frame(
            "hikite",
            840,
            f'<defs><linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="860" y1="640" x2="1620" y2="0">{stops()}</linearGradient></defs>'
            f'<rect x="840" width="800" height="640" fill="url(#sky)"/><g class="map">{contours("hikite")}</g>'
            f'<svg class="lg" x="1090" y="170" width="300" height="300" viewBox="2 2 12 12">{HALF}</svg>',
        )
    return brand(pid, name) if pid in BRANDS else square(pid, name, B)


# ---------------------------------------------------------------- the pictures in the brand of each project (row PF-37)

FIELDS_OF = ("wide", "wide", "brain", "pipeline", "rcl", "groovebox", "rstr", "esc", "vdo", "rdr", "fnt", "academy", "wado-ryu", "ram", "rlx", "suite")
SANS, LOGO, DARK = "'DM Sans',sans-serif", "Archivo,sans-serif", "#161614"


def field(n, opacity):
    """A map by its place in FIELDS_OF, named here and drawn once for the page (shared())."""
    return f'<g class="lines" opacity="{opacity}"><use href="#m-{FIELDS_OF[n % len(FIELDS_OF)]}"/></g>'


def shared(body):
    names = [n for n in dict.fromkeys(re.findall(r'<use href="#m-([\w-]+)"', body))]
    sky = f'<linearGradient id="sky-wide" x1="0" y1="1" x2="1" y2="0">{stops()}</linearGradient>' if "url(#sky-wide)" in body else ""
    if not names and not sky:
        return body
    lines = lambda n: "".join(f'<path d="{d.lstrip("*")}"/>' for d in (data()["wide"] if n == "wide" else data()["maps"][n]))
    return ('<svg class="shared" width="0" height="0" aria-hidden="true"><defs>' + "".join(f'<g id="m-{n}">{lines(n)}</g>' for n in names)
            + f"{sky}</defs></svg>\n{body}")


def text(s, x, y, size, family=SANS, weight=700, fill="#fff", more="", off=""):
    """`off`: the colour of the ground. The map lines stop before the word, as they do at a name on a map."""
    keep = f' stroke="{off}" stroke-width="26" stroke-linejoin="round" paint-order="stroke"' if off else ""
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="middle"{keep}{more}>{html.escape(s)}</text>'


def box(x, y, w, h, fill, more=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{more}/>'


def glow(name, places):
    return "<defs>" + "".join(
        f'<radialGradient id="{name}-{k}" cx="{cx}" cy="{cy}" r="{r}">{inner}</radialGradient>' for k, (cx, cy, r, inner) in zip("ab", places)) + "</defs>"


def fade(c):
    return f'<stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/>'


# Each gives (ground, what stands on it, the opacity of its map; 0: no map, the place of its map). `ns` keeps an id of two pictures of a page apart.
def esc(ns):
    pan = "".join(f'<circle cx="{400+205*math.cos(a):.0f}" cy="{320+205*math.sin(a):.0f}" r="52"/>' for a in (math.pi / 8 + k * math.pi / 4 for k in range(8)))
    return (glow(ns, ((0.85, 0, 0.9, fade("#2468b4")), (0.75, 1, 0.85, fade("#188262")))) + box(0, 0, 800, 640, "#147783") + box(0, 0, 800, 640, f"url(#{ns}-a)") + box(0, 0, 800, 640, f"url(#{ns}-b)"),
            f'<g fill="none" stroke="#fff" stroke-width="2.5" opacity=".3"><circle cx="400" cy="320" r="292"/>{pan}</g>' + text("esc", 400, 400, 270, "'Instrument Serif',serif", 400, more=' font-style="italic"'), 0.18, 1)


def groovebox(ns):
    rnd, colours, o = random.Random(4), ("#f7c9a4", "#5fae94", "#7ba6d8", "#a48fd6", "#eab65a"), ""
    for r, (y, often) in enumerate(zip((34, 150, 266, 382, 498), (0.45, 0.4, 0.5, 0.35, 0.6))):
        for x in range(16):
            on = rnd.random() < often
            o += box(28 + x * 47, y, 38, 106, colours[r] if on else "#c9632d", f' rx="5" opacity="{.95 if on else .5}"')
    return box(0, 0, 800, 640, "#de7438"), o + box(150, 190, 500, 260, "#3a3a37", ' rx="22"') + text("grv", 400, 372, 210), 0, 2


def rstr(ns):
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{max(1,17*(y-300)/300):.1f}" fill="#efe9dc"/>' for y in range(320, 660, 34) for x in range(12 + (y // 34 % 2) * 17, 800, 34))
    bars = "".join(f'<path d="M{x} 0l-170 170h40l170-170z" fill="#efe9dc"/>' for x in range(560, 1000, 80))
    return (box(0, 0, 800, 640, "#5b49b8") + box(0, 0, 390, 170, "#e65a4c") + bars + box(0, 170, 800, 8, "#efe9dc"),
            dots + box(110, 212, 580, 236, "#efe9dc") + text("rstr", 400, 392, 220, fill="#1a1720"), 0, 3)


def rdr(ns):
    rings = "".join(f'<circle cx="400" cy="320" r="{r}" fill="none" stroke="#fff" stroke-width="2.5" opacity="{.75 if r > 150 else .4}"/>' for r in (150, 215, 280, 345, 410))
    dots = ((215, -0.6, "#ffd36b"), (280, 0.5, "#2fbf9b"), (280, 3.5, "#ffd36b"), (345, 2.5, "#fff"), (345, -0.35, "#7cc4f5"), (410, 0.25, "#2fbf9b"), (410, 3.0, "#7cc4f5"), (215, 2.2, "#fff"), (280, -1.9, "#fff"))
    return (box(0, 0, 800, 640, "#ec6a69"), rings + "".join(f'<circle cx="{400+r*math.cos(a):.0f}" cy="{320+r*math.sin(a):.0f}" r="13" fill="{c}"/>' for r, a, c in dots)
            + '<circle cx="400" cy="320" r="150" fill="#ec6a69"/>' + text("rdr", 400, 358, 140, "'Space Mono',monospace"), 0.16, 4)


def fnt(ns):
    lines = "".join(f'<path d="M0 {y}H800" stroke="{DARK}" stroke-width="2" opacity=".5"/>' for y in (168, 262, 452, 520)) + "".join(f'<path d="M{x} 0V640" stroke="{DARK}" stroke-width="2" opacity=".22"/>' for x in (150, 281, 470, 650))
    nodes = "".join(box(x - 9, y - 9, 18, 18, "#f2c14e", f' stroke="{DARK}" stroke-width="3"') for x, y in ((281, 262), (470, 262), (281, 452), (470, 452), (650, 452), (150, 452)))
    return box(0, 0, 800, 640, "#f2c14e"), lines + text("fnt", 400, 452, 360, weight=600, fill=DARK) + nodes, 0, 5


def vdo(ns):
    return (box(0, 0, 800, 640, "#4d95db"), '<path d="M400 60a165 165 0 0 0 0 330zM400 250a165 165 0 0 1 0 330z" fill="#fff" transform="rotate(14 400 320) translate(-190 0)"/><circle cx="322" cy="112" r="40" fill="#f0503c"/>'
            + text("vdo", 560, 380, 190, "Inter,system-ui,sans-serif", 500, off="#4d95db"), 0.3, 6)


def academy(ns):
    return box(0, 0, 800, 640, "#147d68"), text("Academy", 400, 362, 138, off="#147d68"), 0.42, 7


def wado(ns):
    crane = "".join(f'<path fill-rule="evenodd" d="{d}"/>' for d in data()["crane"])
    return (glow(ns, ((0.5, 0.4, 0.75, '<stop offset="0" stop-color="#d2324c"/><stop offset="1" stop-color="#a51f3d"/>'),)) + box(0, 0, 800, 640, f"url(#{ns}-a)"),
            f'<g fill="#fff" transform="translate(215 34) scale(.46)">{crane}</g>' + text("WADO-RYŪ", 400, 512, 88, weight=800, more=' letter-spacing="7"') + text("HANDBOOK", 400, 586, 57, weight=800, more=' letter-spacing="9"'), 0.18, 8)


def ram(ns):
    slots = "".join(box(400 * (k % 2), 320 * (k // 2), 400, 320, c) for k, c in enumerate(("#b5d63d", "#ff8f82", "#62acee", "#efe6d0")))
    return slots + '<path d="M400 0V640M0 320H800" stroke="#111" stroke-width="7"/>', box(196, 186, 408, 268, "#111") + text("ram", 400, 416, 250, "Anton,sans-serif", 400, "#efe6d0"), 0, 9


def rlx(ns):
    bands, u, s = ("#ffe3c4", "#ffd3bb", "#ffc2b4", "#ffb1ab", "#fb9fa4", "#f28d9d"), 16, 36
    sea = box(0, 432, 800, 208, "#6cb4d6") + box(0, 480, 800, 24, "#8cc8e2") + box(0, 560, 800, 16, "#8cc8e2")
    sun = "".join(box(400 - w * u, 432 - (k + 1) * u, 2 * w * u, u, "#fff0c9") for k, w in enumerate((13, 13, 13, 12, 12, 11, 10, 9, 8, 6, 4)))
    letters = (("....", "X.XX", "XX..", "X...", "X...", "X..."), ("X",) * 6, (".....", "X...X", ".X.X.", "..X..", ".X.X.", "X...X"))
    at, x = [], 0
    for letter in letters:
        at += [(172 + (x + i) * s, 196 + j * s) for j, row in enumerate(letter) for i, c in enumerate(row) if c == "X"]
        x += len(letter[0]) + 1
    word = lambda fill, by: "".join(box(x + by, y + by, s + 0.5, s + 0.5, fill) for x, y in at)
    return "".join(box(0, k * 72, 800, 73, c) for k, c in enumerate(bands[::-1])) + sea + sun, word("#fff", 9) + word("#8a2347", 0), 0, 10


def globe(seed, n, links=False, colours=("#fff",)):
    rnd, at = random.Random(seed), []
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        a, r = k * 2.39996 + rnd.random() * 0.5, math.sqrt(1 - z * z)
        at.append((400 + 262 * r * math.cos(a), 320 + 262 * z, r * math.sin(a)))
    o = '<circle cx="400" cy="320" r="285" fill="none" stroke="#fff" stroke-width="2.5" opacity=".6"/>'
    for p in at if links else []:
        for q in sorted(at, key=lambda q: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + 9e4 * (p[2] - q[2]) ** 2)[1:4]:
            o += f'<path d="M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}" stroke="#fff" stroke-width="2" opacity="{.28+.16*(p[2]+1):.2f}"/>'
    return o + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3+3.2*(z+1):.1f}" fill="{rnd.choice(colours)}" opacity="{.5+.25*(z+1):.2f}"/>' for x, y, z in at)


def rcl(ns):
    return (box(0, 0, 800, 640, "#7a66c9"), globe(3, 230, colours=("#fff", "#fff", "#ffb3a8", "#ffd98a", "#a5e6d6"))
            + '<ellipse cx="400" cy="330" rx="185" ry="98" fill="#7a66c9"/>' + text("rcl", 400, 382, 190, LOGO, 500), 0.12, 11)


def brain(ns):
    return box(0, 0, 800, 640, "#4f74d2"), globe(8, 64, True) + box(118, 250, 564, 140, "#4f74d2") + text("second brain", 400, 346, 86, LOGO, 500), 0.2, 12


def pipeline(ns):
    """The hill of /method/, without its words, on green."""
    from process import method_sign
    hill = re.search(r"<svg[^>]*>(.*)</svg>", method_sign([("", "")] * 5), re.S).group(1)
    hill = re.sub(r'<text.*?</text>|<path class="lead".*?/>', "", hill)
    return box(0, 0, 800, 640, "#3c9f85"), f'<svg class="sign inv" x="120" y="20" width="560" height="450" viewBox="0 40 208 160">{hill}</svg>' + text("product pipeline", 400, 562, 76, LOGO, 500, off="#3c9f85"), 0.3, 13


def luminance(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def part(name, colour):
    """A part of hikiteOS: its icon over its name."""
    ink = "#fff" if 1.05 / (luminance(colour) + 0.05) > 3 else DARK
    return lambda ns: (box(0, 0, 800, 640, colour), f'<svg x="270" y="110" width="260" height="260" viewBox="0 0 24 24" fill="none" stroke="{ink}" stroke-width="2" color="{ink}">{data()["icons"][name]}</svg>'
                       + text(name, 400, 500, 96, weight=400, fill=ink, off=colour), 0.34, 14)


BRANDS = {"esc": esc, "groovebox": groovebox, "rstr": rstr, "rdr": rdr, "fnt": fnt, "vdo": vdo, "academy": academy, "wado-ryu": wado, "ram": ram, "rlx": rlx,
          "rcl": rcl, "brain": brain, "pipeline": pipeline, "converter": part("converter", "#ee655a"), "editor": part("editor", "#2d9cc1"), "create": part("create", "#eeae4c")}


def brand(pid, name, colour=B, ns="b"):
    if pid in ("armory", "hikite"):
        return large(pid, name)
    if pid not in BRANDS:
        return square(pid, name, colour)
    back, front, opacity, n = BRANDS[pid](f"{ns}-{pid}")
    return frame("t", 0, back + (field(n, opacity) if opacity else "") + front)


GLYPHS = {   # in a box of 24
    "ask": '<path d="M8 9a4 4 0 1 1 5.5 3.7c-1 .5-1.5 1.2-1.5 2.3"/><circle cx="12" cy="19" r="1.5" fill="currentColor" stroke="none"/>',
    "book": '<path d="M12 6c-3-2-6-2-9-1v14c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1zM12 6v14"/>',
    "chat": '<path d="M3 4h18v12h-9l-5 5v-5H3z"/>',
    "check": '<path d="M4 12l5 6L20 5"/>',
    "coin": '<circle cx="12" cy="12" r="9"/><path d="M12 7v10M9 9.5h6M9 14.5h6"/>',
    "cut": '<path d="M5 12h14"/>',
    "dice": '<path d="M4 4h16v16H4z"/><circle cx="8.5" cy="8.5" r="1.5" fill="currentColor" stroke="none"/><circle cx="15.5" cy="15.5" r="1.5" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.5" fill="currentColor" stroke="none"/>',
    "drop": '<path d="M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z"/>',
    "eye": '<path d="M2 12c5-8 15-8 20 0-5 8-15 8-20 0z"/><circle cx="12" cy="12" r="3" fill="currentColor" stroke="none"/>',
    "fence": '<path d="M4 4v16M20 4v16M8 12h8M8 12l3-3M8 12l3 3M16 12l-3-3M16 12l-3 3"/>',
    "folder": '<path d="M3 5h7l2 3h9v12H3z"/>',
    "four": '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c-5 5-5 13 0 18M12 3c5 5 5 13 0 18"/>',
    "grid": '<path d="M3 3h18v18H3zM3 9h18M3 15h18M9 3v18M15 3v18"/>',
    "hand": '<path d="M12 21V4M8 8l4-4 4 4M5 21h14"/>',
    "knob": '<circle cx="12" cy="12" r="8"/><path d="M12 12V4"/>',
    "layers": '<path d="M12 4l9 4-9 4-9-4zM3 12l9 4 9-4M3 16l9 4 9-4"/>',
    "link": '<circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="5" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="M7.5 11l9-5M7.5 13l9 5"/>',
    "loop": '<path d="M20 12a8 8 0 1 1-3-6.2M17 2v4.5h-4.5"/>',
    "mic": '<path d="M9 3h6v10H9zM5 11a7 7 0 0 0 14 0M12 18v3"/>',
    "one": '<path d="M4 4h16v16H4zM4 9h16M9 9v11"/>',
    "open": '<path d="M5 11h14v10H5zM8 11V7a4 4 0 0 1 8-1"/>',
    "out": '<path d="M12 3v12M7 10l5 5 5-5M4 20h16"/>',
    "page": '<path d="M5 3h14v18H5zM9 8h6M9 12h6M9 16h4"/>',
    "phone": '<path d="M7 2h10v20H7zM11 18.5h2"/>',
    "play": '<path d="M7 4v16l13-8z"/>',
    "ring": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/><circle cx="18" cy="6" r="2" fill="currentColor" stroke="none"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "shapes": '<path d="M3 11h10v10H3z"/><circle cx="16.5" cy="7.5" r="5" fill="currentColor" stroke="none"/>',
    "slider": '<path d="M3 7h18M3 17h18"/><circle cx="9" cy="7" r="3" fill="currentColor" stroke="none"/><circle cx="16" cy="17" r="3" fill="currentColor" stroke="none"/>',
    "stage": '<path d="M3 4h18v12H3zM8 21h8M12 16v5"/>',
    "swap": '<path d="M4 8h15M15 4l4 4-4 4M20 16H5M9 12l-4 4 4 4"/>',
    "thumb": '<circle cx="12" cy="12" r="3" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="8"/>',
    "today": '<path d="M4 5h16v15H4zM4 10h16M8 2v5M16 2v5"/>',
    "two": '<path d="M3 5h7v14H3zM14 5h7v14h-7z"/>',
    "wave": '<path d="M2 12c3-9 5-9 7 0s4 9 6 0 4-9 7 0"/>',
}


def sign(glyph, word, colour, n):
    """White on the colour, or dark where white has less than 3 to one."""
    ink = "#fff" if 1.05 / (luminance(colour) + 0.05) > 3 else DARK
    return frame("t", 0, box(0, 0, 800, 640, colour) + field(n + 3, 0.34)
                 + f'<svg x="270" y="110" width="260" height="260" viewBox="0 0 24 24" fill="none" stroke="{ink}" color="{ink}" stroke-width="2">{GLYPHS[glyph]}</svg>' + text(word, 400, 500, 96, weight=400, fill=ink, off=colour))


def back(pid, ns="g"):
    """The ground of the picture of a project: its colour or its gradient, without what stands on it."""
    return f"<defs>{stops()}</defs>" if pid == "hikite" else BRANDS[pid](ns)[0]


def sign_of():
    """The sign of hikiteOS alone, for the banner of /work/."""
    return f'<svg class="mark" viewBox="2 2 12 12" fill="#fff" aria-hidden="true">{HALF}</svg>'


def ground(colour="", pid="", ns="g", lines=0.34):
    if colour:
        behind = f'<rect width="100%" height="100%" fill="{html.escape(colour, quote=True)}"/>'
    elif pid == "hikite":
        behind = '<rect width="100%" height="100%" fill="url(#sky-wide)"/>'
    else:
        behind = f'<svg viewBox="0 0 800 640" preserveAspectRatio="none">{back(pid, ns)}</svg>'
    return f'<svg class="back" aria-hidden="true">{behind}<svg viewBox="0 0 1640 640" preserveAspectRatio="xMidYMid slice">{field(0, lines)}</svg></svg>'


def square(pid, name, colour):
    """A short name is one large word; a longer one stands on a line for each word."""
    maps = [k for k in data()["maps"] if k != "hikite"]
    field = pid if pid in maps else maps[zlib.crc32(pid.encode()) % len(maps)]
    rows, size = name.split(), 190 if len(name) < 6 else 118
    text = "".join(f'<text x="48" y="{592 - (len(rows) - 1 - i) * size * .92:.0f}" font-size="{size}">{html.escape(w)}</text>' for i, w in enumerate(rows))
    return frame("t", 0, f'<rect width="800" height="640" fill="{html.escape(colour, quote=True)}"/><g class="map">{contours(field)}</g><g class="nm">{text}</g>')
