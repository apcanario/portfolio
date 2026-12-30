"""The pictures of the projects (row PF-36), on the home and on /work/. Standard library only; every line of them is data or
computed here, so a picture never moves between two builds.

  large(pid, name)        the picture of a large project: "armory", a white a on a mosaic of twenty squares, three of them a
                          map; "hikite", its sign on its gradient, over a map
  square(pid, name, colour)  the square of any other project: its name in white over a map, on its colour. A project with no
                          map of its own yet has one of the others, the same at each build

design/pictures.json holds the contour lines and the letter. theme.css paints the lines and the letters (.pic)."""

import functools
import html
import json
import pathlib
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


def mosaic():
    return "".join(cell(k, 160 * i, 160 * j, 160, a, b) for j, row in enumerate(GRID) for i, (k, a, b) in enumerate(row))


def frame(cls, x, inner):
    return f'<svg class="pic {cls}" viewBox="{x} 0 800 640" aria-hidden="true">{inner}</svg>'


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
        stops = "".join(f'<stop offset="{at}" stop-color="{c}"/>' for at, c in SKY)
        return frame(
            "hikite",
            840,
            f'<defs><linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="860" y1="640" x2="1620" y2="0">{stops}</linearGradient></defs>'
            f'<rect x="840" width="800" height="640" fill="url(#sky)"/><g class="map">{contours("hikite")}</g>'
            f'<svg class="lg" x="1090" y="170" width="300" height="300" viewBox="2 2 12 12">{HALF}</svg>',
        )
    return square(pid, name, B)


def square(pid, name, colour):
    """A short name is one large word; a longer one stands on a line for each word."""
    maps = [k for k in data()["maps"] if k != "hikite"]
    field = pid if pid in maps else maps[zlib.crc32(pid.encode()) % len(maps)]
    rows, size = name.split(), 190 if len(name) < 6 else 118
    text = "".join(f'<text x="48" y="{592 - (len(rows) - 1 - i) * size * .92:.0f}" font-size="{size}">{html.escape(w)}</text>' for i, w in enumerate(rows))
    return frame("t", 0, f'<rect width="800" height="640" fill="{html.escape(colour, quote=True)}"/><g class="map">{contours(field)}</g><g class="nm">{text}</g>')
