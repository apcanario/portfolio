#!/usr/bin/env python3
"""The one drawing of each project's page (row PF-38): the one thing that a visitor should understand. Standard library only.

  draw(id, name)   both sizes, 362 units wide for a phone and 1328 from 1024 px; theme.css shows one of them (.drawing). "" for a project
                   that has no drawing yet, so a new page asks for no code

Each function below is a project. It gets N, True on a phone, and gives back an S, the sheet that it drew on. All share one hand (theme.css, .dr):
.l is a line of 1.5, .b one of 3, .f ink, .g the ground, .o the one accent; .n is a name and .t what stands beside it. The words of a drawing
stand here alone, and the facts are from the project's own repo: each function names its source. SHELVES, BELT and FROM are copies of such
facts, so they change by hand when the source does (docs/CONTRACT.md, "The page of a project")."""
import functools
import html
import math

from pictures import data

e = functools.partial(html.escape, quote=True)


class S:
    """A sheet of w by h units. Each method draws one thing on it and gives the sheet back; `c` is the class that paints it."""

    def __init__(s, w, h):
        s.w, s.h, s.o = w, h, []

    def p(s, d, c="l"):
        s.o.append(f'<path class="{c}" d="{d}"/>')
        return s

    def line(s, x, y, x2, y2, c="l"):
        return s.p(f"M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}", c)

    def r(s, x, y, w, h, c="g", rx=0):
        s.o.append(f'<rect class="{c}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"' + (f' rx="{rx}"' if rx else "") + "/>")
        return s

    def c(s, x, y, r, c="g"):
        s.o.append(f'<circle class="{c}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>')
        return s

    def t(s, x, y, text, c="n", at=""):
        s.o.append(f'<text class="{c}{" " + at if at else ""}" x="{x:.1f}" y="{y:.1f}">{e(text)}</text>')
        return s

    def lab(s, x, y, name, *says, at=""):
        s.t(x, y, name, "n", at)
        for k, a in enumerate(says):
            s.t(x, y + (17 + 16 * k if s.w < 500 else 25 + 22 * k), a, "t", at)
        return s

    def arrow(s, x, y, x2, y2, c="ol", head="o"):
        a, k = math.atan2(y2 - y, x2 - x), 9 if s.w < 500 else 13
        bx, by = x2 - k * math.cos(a), y2 - k * math.sin(a)
        s.line(x, y, bx, by, c)
        q = [(x2, y2)] + [(bx + j * k * .5 * math.sin(a), by - j * k * .5 * math.cos(a)) for j in (1, -1)]
        return s.p("M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in q) + "Z", head)

    def cross(s, x, y, k=7):
        return s.p(f"M{x-k} {y-k}l{2*k} {2*k}m0 {-2*k}l{-2*k} {2*k}", "ob")

    def open(s, cls):
        s.o.append(f'<g class="{cls}">')
        return s

    def close(s):
        s.o.append("</g>")
        return s


# ---- the sound apps

def groovebox(N):
    """Deep house of the app: styles/deepHouse.ts, its four sections and which layers are on in each; data/beats/houseShuffle.ts, thump.ts."""
    parts = [("Intro", (0, 4)), ("Groove", (0, 1, 2, 3, 4)), ("Break", (2, 3, 4)), ("Outro", (0, 1, 4))]
    names = ["Drums", "Bass", "Synth", "Layer 1", "Layer 2"]
    hits = [(0, 2, 4, 6, 8, 10, 12, 14), (2, 6, 10, 14), (0, 3, 6, 10, 11), (1, 4, 5, 9, 12, 15), tuple(range(16))]

    def step(on, k, i):   # the class of step i of layer k where the layers `on` play
        if k not in on:
            return "d"
        return "q" if i not in hits[k] else "o" if k == 1 else "h" if k == 4 and i % 4 else "f"
    if N:
        s, c, x0, top = S(362, 452), 17, 88, 22
        for q, (part, on) in enumerate(parts):
            y = top + q * 104
            s.t(0, y + 13, part)
            for k in range(5):
                for i in range(16):
                    s.r(x0 + i * c + 1, y + k * c + 1, c - 3, c - 3, step(on, k, i))
            s.t(0, y + 31, ("the beat", "all of it", "no drums", "no synth")[q], "t")
        s.line(x0 + 8 * c - .5, 8, x0 + 8 * c - .5, 420, "ol play")
        return s.t(362, 446, "One bar, 16 steps", "t", "end")
    s, c, x0, gap = S(1328, 330), 17.4, 106, 28
    for k, a in enumerate(names):
        s.t(0, 80 + k * 44, a)
    for q, (part, on) in enumerate(parts):
        x = x0 + q * (16 * c + gap)
        s.t(x, 24, part)
        for k in range(5):
            for i in range(16):
                s.r(x + i * c, 54 + k * 44, c - 4, 36, step(on, k, i))
        if q:
            s.line(x - gap / 2 - 2, 8, x - gap / 2 - 2, 274, "l")
    s.line(x0 + 16 * c + gap + 4 * c - 2, 40, x0 + 16 * c + gap + 4 * c - 2, 282, "ol play")
    s.t(x0 + 16 * c + gap + 4 * c - 2, 312, "The sequencer plays every note", "t")
    return s.t(1328, 312, "Changes land on the bar", "t", "end")


def rdr(N):
    """engine.js: layout({rings: 5, maxDots: 3, seed: 2, spread: .4}); a dot sounds when it hits the line."""
    rings = [[.125], [.25, .8125], [.125, .6875], [.4375, .875], [0, .6]]
    s, cx, cy, k = (S(362, 410), 181, 180, 34) if N else (S(1328, 560), 664, 280, 52)
    for i, dots in enumerate(rings):
        r = k * (i + 1)
        s.o.append(f'<g transform="translate({cx} {cy})">')
        s.open("turn").c(0, 0, r, "l")
        for a in dots:
            hot = i == 4 and a == 0
            s.c(r * math.sin(2 * math.pi * a), -r * math.cos(2 * math.pi * a), (9 if N else 13) if hot else (6 if N else 9), "o" if hot else "f")
        s.close().close()
    s.line(cx, cy, cx, cy - k * 5 - (9 if N else 18), "b").c(cx, cy, 4, "f")
    if N:
        s.lab(0, 382, "Dots on turning rings", "One that hits the line is a note.")
        return s
    y = cy - k * 5
    s.line(cx + 22, y, 960, y).lab(976, y + 6, "The line", "A dot that hits it plays its note")
    s.line(cx + k * 3 * .93 + 14, cy + k * 1.2, 960, cy + k * 1.2).lab(976, cy + k * 1.2 + 6, "Rings", "low in the centre, high outside")
    s.lab(0, y + 6, "Harmony", "A chord only changes which", "notes a ring may play")
    s.line(300, y, 420, y).line(420, y, cx - k * .7, cy - k * .714, "dash")
    return s


CALM = [(0, -1, .85), (3, 4, .47), (6, -1, .45), (8, 2, .6), (10, 3, .55), (14, 4, .5), (16, -1, .78), (19, 3, .66), (22, 0, .57), (24, 4, .7), (26, 6, .58), (28, 0, .6),
        (30, 4, .47), (32, -1, .76), (35, 2, .53), (38, 0, .61), (40, 3, .59), (42, 2, .42), (44, 0, .57), (46, 3, .34)]   # engine/gen.js: one breath of the mood Calm, 48 steps


def esc(N):
    """engine/breath.js: Settle, 4 s in and 6 s out, a straight way up and down; the notes of one breath of Calm on it, the waves that follow it."""
    s, x, w, y0, h = (S(362, 372), 0, 362, 232, 168) if N else (S(1328, 500), 0, 1328, 330, 270)
    size = lambda u: u / .4 if u < .4 else (1 - u) / .6
    for sec in range(11):
        s.line(x + w * sec / 10, y0 + 2, x + w * sec / 10, y0 + (8 if N else 12))
    s.line(x, y0, x + w, y0).line(x + .4 * w, y0, x + .4 * w, y0 - h, "dash")
    s.p(f"M{x} {y0}L{x+.4*w:.1f} {y0-h}L{x+w} {y0}", "ob")
    for step, n, v in CALM:
        u = step / 48
        r = v * (11 if N else 21)
        s.c(x + max(r, min(w - r, u * w)), y0 - h * size(u), r, "g" if n >= 0 else "f")
    mark(s, 250 if N else 1010, 44 if N else 84, 32 if N else 74, "escape")
    s.open("breath").c(x, y0, 6 if N else 10, "o").close()
    for j in range(5):
        d = "M" + "L".join(f"{x+w*i/120:.1f} {y0+(34 if N else 52)+j*(11 if N else 18)-(5 if N else 9)*size(i/120)*math.sin(i*.55+j*1.3):.1f}" for i in range(121))
        s.p(d, "l")
    if N:
        s.lab(0, 40, "In", "4 seconds").lab(362, 40, "Out", "6 seconds", at="end")
        return s.lab(0, 338, "The handpan and the waves", "follow one breath, 10 seconds long.")
    s.lab(0, 62, "In", "4 seconds").lab(1328, 62, "Out", "6 seconds", at="end")
    s.t(1106, 90, "Handpan")
    return s.t(0, 490, "Waves").t(664, 490, "The handpan, the waves and the guide follow one breath, 10 seconds long", "t", "mid").t(1328, 490, "10 s", "t", "end")


# ---- the picture apps

def poster(s, x, y, w, layout=0, colour=0, graphic=0, type_=0):
    """A poster w wide, its four seeds at 0 or at another one."""
    h, u = w * 1.42, w / 100
    paper, ink, extra = ("g", "f", "o") if not colour else ("o", "k", "gf")
    s.r(x, y, w, h, paper)
    gy = y + (12 if layout == 0 else 62) * u
    if graphic == 0:
        s.c(x + 58 * u, gy + 32 * u, 30 * u, extra).p(f"M{x+8*u:.1f} {gy+62*u:.1f}A{24*u:.1f} {24*u:.1f} 0 0 1 {x+56*u:.1f} {gy+62*u:.1f}Z", ink)
    else:
        for i in range(5):
            s.r(x + (8 + 17 * i) * u, gy + (50 - 11 * i) * u, 12 * u, (12 + 11 * i) * u, extra if i == 3 else ink)
    ty = y + (98 if layout == 0 else 24) * u
    fs = f' font-size="{(20 if not type_ else 15.5)*u:.1f}"'
    for i, a in enumerate(("YOUR", "WORDS")):
        s.o.append(f'<text class="{"pn" if not type_ else "pm"}{" onk" if colour else ""}" x="{x+8*u:.1f}" y="{ty+i*19*u:.1f}"{fs}>{a}</text>')
    for i in range(2):
        s.line(x + 8 * u, ty + (27 + 6 * i) * u, x + (70 - 24 * i) * u, ty + (27 + 6 * i) * u, "k1" if colour else "l")


def rstr(N):
    """A design is four seeds: layout, colour, graphic and type. Each poster keeps three of them and draws one again."""
    kinds = [("Layout", dict(layout=1)), ("Colour", dict(colour=1)), ("Graphic", dict(graphic=1)), ("Type", dict(type_=1))]
    if N:
        s = S(362, 640)
        poster(s, 0, 4, 118)
        s.lab(136, 20, "Four seeds, one poster", "Lock three of them, draw", "one again, and it's another", "poster.")
        for i, (a, k) in enumerate(kinds):
            x, y = (0, 194)[i % 2], 196 + i // 2 * 226
            poster(s, x, y, 128, **k)
            s.t(x, y + 203, a)
        return s
    s, w, g = S(1328, 390), 218, 59.5
    for i, (a, k) in enumerate([("Four seeds", {})] + kinds):
        x = i * (w + g)
        poster(s, x, 4, w, **k)
        s.lab(x, 344, a, "one poster" if not i else "drawn again, three locked")
    s.line(w + g / 2, 4, w + g / 2, 370)
    return s


def outline(cs, fx, fy):
    """The path of a letter: its contours as design/pictures.json has them, a start and then lines (2 numbers) and curves (6)."""
    o = ""
    for c in cs:
        o += f"M{fx(c[0]):.1f} {fy(c[1]):.1f}" + "".join(("L" if len(q) == 2 else "C") + " ".join(f"{fx(v) if j % 2 == 0 else fy(v):.1f}" for j, v in enumerate(q)) for q in c[2:]) + "Z"
    return o


def fnt(N):
    """The a of the app at Weight 0, 35 and 100: the same points, each on its own way."""
    A = {int(k): v for k, v in data()["letter"].items()}
    pts = lambda cs: [p for c in cs for p in [(c[0], c[1])] + [tuple(q[-2:]) for q in c[2:]]]
    s, k, y0 = (S(362, 470), .62, 330) if N else (S(1328, 560), .94, 500)
    wide = max(p[0] for p in pts(A[100]))
    x0 = 181 - wide * k / 2 if N else 664 - wide * k / 2
    fx, fy = lambda v: x0 + v * k, lambda v: y0 - v * k
    for v in (0, 500):
        s.line(0 if N else 300, fy(v), 362 if N else 1028, fy(v), "dash")
    s.p(outline(A[100], fx, fy), "l").p(outline(A[0], fx, fy), "f")
    for a, b in zip(pts(A[0]), pts(A[100])):
        if math.dist(a, b) > 12:
            s.line(fx(a[0]), fy(a[1]), fx(b[0]), fy(b[1]), "ol")
        s.r(fx(b[0]) - (3 if N else 5), fy(b[1]) - (3 if N else 5), 6 if N else 10, 6 if N else 10, "g")
    if N:
        s.lab(0, 372, "Weight", "One slider moves every point of the letter.")
        return s.line(0, 440, 362, 440, "b").c(12, 440, 11, "f").c(350, 440, 11, "o")
    s.lab(0, fy(500) + 6, "Weight 0", "how thin it can go").lab(1328, fy(500) + 6, "Weight 100", "how heavy it can go", at="end")
    for w, x, at in ((0, 0, 0), (100, 1328 - wide * .3, 1)):
        s.p(outline(A[w], lambda v: x + v * .3, lambda v: 300 - v * .3), "f")
    s.line(0, 470, 250, 470, "b").c(16, 470, 14, "f").line(1078, 470, 1328, 470, "b").c(1312, 470, 14, "o")
    return s.t(0, 520, "One slider moves", "t").t(0, 542, "every point of the letter", "t").t(1328, 520, "The letters hold together", "t", "end")


def vdo(N):
    """README: circles grow until the screen is one colour, triangles open in it and turn, and so on, without a cut and without an end."""
    s, w, h, cols, gx, gy = (S(362, 568), 170, 96, 2, 22, 36) if N else (S(1328, 500), 311, 175, 4, 28, 50)
    s.open("cut")
    for i in range(8):
        x, y = i % cols * (w + gx), 4 + i // cols * (h + gy)
        s.o.append(f'<g class="frame f{i}"><svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 160 90">')
        s.r(0, 0, 160, 90, ("gf", "gf", "gf", "o", "o", "o", "o", "k")[i])   # the fourth and the last frame: the shape is as large as the screen
        if i < 3:
            s.c(80, 45, (12, 30, 52)[i], "o")
        elif 3 < i < 7:
            a, k = ((0, 12), (20, 27), (45, 48))[i - 4]
            q = [(80 + k * math.sin(math.radians(a + 120 * j)), 45 - k * math.cos(math.radians(a + 120 * j))) for j in range(3)]
            s.p("M" + "L".join(f"{u:.1f} {v:.1f}" for u, v in q) + "Z", "k")
        s.o.append("</svg>")
        s.r(x, y, w, h, "l").close()
        for j in range(16):   # the beat under each frame
            up = (13, 3, 6, 3, 9, 3, 6, 4)[j % 8] * (1 if N else 1.5)
            s.line(x + (j + .5) * w / 16, y + h + (22 if N else 30) - up / 2, x + (j + .5) * w / 16, y + h + (22 if N else 30) + up / 2, "b" if j % 8 == 0 else "l")
    s.close()
    if N:
        return s.lab(0, 548, "No cut and no end", "One shape turns into the next, on the beat.")
    return s.t(0, 494, "No cut and no end").t(1328, 494, "One shape turns into the next, on the beat", "t", "end")


# ---- the tools

# What each format can become: takes and gives of converter/*/tool.json of hikite, 76 pairs, each a page of hikite.org too on 31 December 2026
FROM = [("HEIC", "JPEG PNG WebP TIFF BMP PDF"), ("JPEG", "PNG WebP TIFF BMP PDF"), ("PNG", "JPEG WebP TIFF BMP PDF"), ("WebP", "JPEG PNG TIFF BMP PDF"), ("TIFF", "JPEG PNG WebP BMP PDF"),
        ("BMP", "JPEG PNG WebP TIFF PDF"), ("PSD", "PNG"), ("SVG", "JPEG PNG WebP PDF"), ("PDF", "JPEG PNG WebP Word MD TXT"), ("Word", "PDF HTML MD TXT EPUB"), ("PPTX", "PDF HTML MD TXT"),
        ("EPUB", "PDF HTML MD TXT"), ("MOBI", "PDF HTML MD TXT EPUB"), ("HTML", "PDF Word MD TXT EPUB"), ("MD", "PDF Word HTML TXT EPUB"), ("Excel", "CSV HTML MD"), ("CSV", "Excel HTML MD")]
TO = "JPEG PNG WebP TIFF BMP PDF Word HTML MD TXT EPUB Excel CSV".split()


def converter(N):
    """A dot for each pair. ZIP and 7Z pack files, so they are no pair."""
    if N:
        s, x0, y0, c, d = S(362, 500), 60, 62, 23.2, 24.2
        for j, b in enumerate(TO):
            s.o.append(f'<text class="t{" hot" if b == "JPEG" else ""}" transform="translate({x0+j*c+c/2+4:.1f} {y0-8}) rotate(-90)">{b}</text>')
        for i, (a, gives) in enumerate(FROM):
            y = y0 + i * d + d / 2
            s.t(0, y + 4.5, a, "n" if not i else "t").line(x0, y, 362, y, "q1")
            for j, b in enumerate(TO):
                if b in gives.split():
                    s.c(x0 + j * c + c / 2, y, 8.5 if (i, j) == (0, 0) else 5, "o" if (i, j) == (0, 0) else "f")
        return s.t(0, 492, "What you have, and what it can become", "t")
    s, x0, y0, c, d = S(1328, 500), 120, 58, 71, 32
    s.t(0, 20, "What you have", "t")
    for i, (a, gives) in enumerate(FROM):
        x = x0 + i * c + c / 2
        s.t(x, 48, a, "n" if not i else "t", "mid").line(x, y0 + 6, x, y0 + len(TO) * d, "q1")
        for j, b in enumerate(TO):
            if b in gives.split():
                s.c(x, y0 + j * d + d / 2 + 4, 13 if not i and not j else 7.5, "o" if not i and not j else "f")
    for j, b in enumerate(TO):
        s.t(0, y0 + j * d + d / 2 + 10, b, "n" if not j else "t")
    return s.t(0, 494, "What it can become", "t")


def paper(s, x, y, w, form=True, marks=True):
    """What stands on a sheet of paper w wide: the lines of a form, and what a person writes on it."""
    u = w / 100
    if form:
        s.r(x + 10 * u, y + 12 * u, 46 * u, 5 * u, "f")
        for i, yy in enumerate((34, 50, 66)):
            s.line(x + 10 * u, y + yy * u, x + (90 if i != 1 else 60) * u, y + yy * u)
        for i in range(2):
            s.r(x + 10 * u, y + (78 + 13 * i) * u, 7 * u, 7 * u, "g").line(x + 23 * u, y + (82 + 13 * i) * u, x + (62 - 12 * i) * u, y + (82 + 13 * i) * u, "q1")
        s.line(x + 44 * u, y + 124 * u, x + 90 * u, y + 124 * u)
    if marks:
        for i, (yy, l) in enumerate(((31, 34), (47, 22), (63, 52))):
            s.p(f"M{x+12*u:.1f} {y+yy*u:.1f}" + "".join(f"q{1.3*u:.1f} {-6*u:.1f} {2.6*u:.1f} 0" + f"t{2.6*u:.1f} 0" for _ in range(int(l / 5.2))), "ob")
        s.p(f"M{x+11*u:.1f} {y+81*u:.1f}l{2.5*u:.1f} {3*u:.1f}l{6*u:.1f} {-9*u:.1f}", "ob")
        s.p(f"M{x+48*u:.1f} {y+122*u:.1f}c{4*u:.1f} {-22*u:.1f} {12*u:.1f} {-20*u:.1f} {8*u:.1f} {-4*u:.1f}s{6*u:.1f} {4*u:.1f} {10*u:.1f} {-6*u:.1f}s{3*u:.1f} {8*u:.1f} {8*u:.1f} 0s{8*u:.1f} {-2*u:.1f} {11*u:.1f} {-3*u:.1f}", "ob")


def editor(N):
    """editor/fill-pdf: the original is not changed; what you write goes into a new file, which is opened again."""
    if N:
        s = S(362, 566)
        s.r(0, 6, 150, 212).r(212, 6, 150, 212, "dash")
        paper(s, 0, 6, 150, marks=False)
        paper(s, 212, 6, 150, form=False)
        s.p("M172 112h20m-10-10v20", "b").lab(0, 240, "The original", "is not changed").lab(212, 240, "What you write", "text, ticks, your name")
        s.arrow(181, 266, 181, 296)
        s.r(94, 306, 174, 246, "gb")
        paper(s, 94, 306, 174)
        return s.t(280, 424, "The new").t(280, 442, "file")
    s, w, h, y = S(1328, 510), 296, 420, 6
    for i, x in enumerate((0, 456, 1032)):
        s.r(x, y, w, h, ("g", "dash", "gb")[i])
        paper(s, x, y, w, form=i != 1, marks=i > 0)
    s.p("M352 216h48m-24-24v48", "b").arrow(800, 216, 984, 216)
    s.t(892, 192, "Check", "n", "mid").t(892, 250, "The reader opens", "t", "mid").t(892, 272, "the result", "t", "mid")
    return s.lab(0, 462, "The original", "is not changed").lab(456, 462, "What you write", "text, ticks and a signature").lab(1032, 462, "The new file", "stays on your device")


def mark(s, x, y, k, kind, c="l"):
    """A small sign of each creative app, k its half size."""
    if kind == "fonts":
        s.o.append(f'<text class="pn mid" x="{x:.1f}" y="{y+k*.62:.1f}" font-size="{k*1.9:.1f}">Aa</text>')
    elif kind == "poster":
        s.r(x - k * .7, y - k, k * 1.4, k * 2, "l").c(x + k * .1, y - k * .25, k * .38, "f").line(x - k * .4, y + k * .5, x + k * .4, y + k * .5).line(x - k * .4, y + k * .72, x + k * .1, y + k * .72)
    elif kind == "video":
        s.r(x - k * 1.35, y - k * .8, k * 2.7, k * 1.6, "o").p(f"M{x-k*.6:.1f} {y+k*.4:.1f}A{k*.6:.1f} {k*.6:.1f} 0 0 1 {x+k*.6:.1f} {y+k*.4:.1f}Z", "k")
    elif kind == "groove":
        for i in range(16):
            s.r(x - k + i % 4 * k * .52, y - k + i // 4 * k * .52, k * .4, k * .4, "f" if i in (0, 5, 6, 8, 11, 14) else "l")
    elif kind == "chords":
        for i in (1, 2, 3):
            s.c(x, y, k * i / 3, "l").c(x + k * i / 3 * math.cos(i * 2.1), y + k * i / 3 * math.sin(i * 2.1), k * .13, "f")
    else:
        s.c(x, y, k, "l").c(x, y, k * .3, "l")
        for i in range(7):
            s.c(x + k * .66 * math.cos(i * .898), y + k * .66 * math.sin(i * .898), k * .16, "l")


def create(N):
    """The idea on the page: a font goes into an image, the image becomes an animation, one of the sound apps drives it."""
    if N:
        s = S(362, 500)
        for a, x, says in (("fonts", 60, "a font"), ("poster", 302, "an image")):
            mark(s, x, 52, 36, a)
            s.lab(x, 116, a, says, at="mid")
        s.arrow(112, 52, 254, 52).arrow(302, 144, 230, 204)
        mark(s, 181, 246, 44, "video")
        s.t(181, 310, "video", "n", "mid").t(181, 327, "an animation", "t", "mid")
        for a, x in (("groove", 44), ("chords", 181), ("escape", 318)):
            mark(s, x, 422, 28, a)
            s.t(x, 476, a, "n", "mid").line(x, 384, x, 362)
        s.line(44, 362, 318, 362).arrow(181, 362, 181, 336)
        return s.t(181, 494, "one of the sound apps drives it", "t", "mid")
    s = S(1328, 470)
    for a, x, k, says in (("fonts", 130, 72, "A font goes into an image"), ("poster", 590, 78, "The image becomes an animation"), ("video", 1130, 92, "One of the sound apps drives it")):
        mark(s, x, 100, k, a)
        s.lab(x, 218, a, says, at="mid")
    s.arrow(246, 100, 502, 100).arrow(678, 100, 984, 100)
    for a, x in (("groove", 960), ("chords", 1130), ("escape", 1284)):
        mark(s, x, 382, 42, a)
        s.t(x, 454, a, "n", "mid").line(x, 326, x, 302)
    s.line(960, 302, 1284, 302).arrow(1130, 302, 1130, 256)
    return s.lab(0, 382, "Six apps", "each stands alone, and each has", "something to give to the next")


def hikite(N):
    """The app comes down once; the file goes in, through the three layers and out again, inside one edge."""
    def file(x, y, w, hot=False, a=""):
        h = w * 1.28
        s.p(f"M{x} {y}h{w*.68:.1f}l{w*.32:.1f} {w*.32:.1f}v{h-w*.32:.1f}h{-w}Z", "o" if hot else "g").p(f"M{x+w*.68:.1f} {y}v{w*.32:.1f}h{w*.32:.1f}", "k1" if hot else "l")
        if a:
            s.t(x + w / 2, y + h * .72, a, "t onk" if hot else "t", "mid")
    layers = (("converter", "what it can become"), ("editor", "change it"), ("create", "make something new"))
    if N:
        s = S(362, 540)
        s.lab(110, 18, "hikite.org", "sends the app to you").arrow(90, 6, 90, 88)
        s.line(300, 88, 300, 58, "dash").cross(300, 46).t(284, 72, "No file goes up", "t", "end")
        s.r(2, 90, 358, 400, "bb")
        for y, (a, says) in zip((116, 240, 364), layers):
            s.r(110, y, 226, 78, "g").lab(126, y + 34, a, says)
            if y < 364:
                s.arrow(223, y + 78, 223, y + 122)
        file(24, 128, 48, a="")
        file(24, 376, 48, True)
        s.arrow(74, 158, 108, 158).arrow(110, 406, 76, 406)
        s.t(24, 208, "in", "t").t(24, 456, "saved", "t")
        return s.lab(0, 514, "Your computer", "opens the file, does the work and saves it")
    s = S(1328, 480)
    s.lab(232, 28, "hikite.org", "sends the app to you").arrow(208, 8, 208, 116)
    s.line(1120, 116, 1120, 72, "dash").cross(1120, 52, 11).lab(1150, 46, "No file goes up", "nothing is sent back")
    s.r(2, 118, 1324, 270, "bb")
    file(44, 196, 88, a="in")
    file(1196, 196, 88, True, "saved")
    for x, (a, says) in zip((208, 528, 848), layers):
        s.r(x, 186, 272, 132, "g").lab(x + 24, 246, a, says)
    for x, x2 in ((140, 206), (480, 526), (800, 846), (1120, 1188)):
        s.arrow(x, 252, x2, 252)
    return s.lab(0, 428, "Your computer", "opens the file, does the work and saves it")


def armory(N):
    """ui/fronts/<app>/components.css: the slider of five looks, with its track and its thumb as each theme draws them."""
    s, x0, w, y, d, k = (S(362, 452), 60, 302, 66, 74, .8) if N else (S(1328, 560), 210, 1118, 92, 88, 1.25)
    v = x0 + w * .62
    s.line(v, 34 if N else 44, v, y + 4 * d + (34 if N else 44), "ol")
    s.t(362 if N else v, 22 if N else 28, "The UX is always the same", "n", "end" if N else "mid")
    for i, a in enumerate(("grv", "esc", "rdr", "rlx", "rcl")):
        yy = y + i * d
        s.t(0, yy + 6, a)
        if a == "grv":
            s.r(x0, yy - 5 * k, w, 10 * k, "q", 5 * k).r(x0, yy - 5 * k, v - x0, 10 * k, "f", 5 * k).r(v - 11 * k, yy - 17 * k, 22 * k, 34 * k, "gb", 7 * k).line(v, yy - 8 * k, v, yy + 8 * k, "b")
        elif a == "esc":
            s.r(x0, yy - 18 * k, w, 36 * k, "g", 18 * k).r(x0, yy - 18 * k, v - x0 + 18 * k, 36 * k, "h", 18 * k).c(v, yy, 14 * k, "g").c(v - 4 * k, yy - 4 * k, 4 * k, "f")
        elif a == "rdr":
            s.line(x0, yy, x0 + w, yy).r(v - 8 * k, yy - 8 * k, 16 * k, 16 * k, "f")
        elif a == "rlx":
            b = 10 * k
            for j in range(int(w / b)):
                s.r(x0 + j * b, yy + (0 if j % 2 else b / 2) - b / 2, b * .8, b * .5, "f" if x0 + j * b < v else "q")
            s.p(f"M{v-2*b} {yy-b}h{4*b}v{b/2}h{b/2}v{b}h{-b/2}v{b/2}h{-4*b}v{-b/2}h{-b/2}v{-b}h{b/2}Z", "gb")
        else:
            s.line(x0, yy, x0 + w, yy, "q1").line(x0, yy, v, yy).c(v, yy, 6 * k, "f").c(v, yy, 15 * k, "l")
    if N:
        return s.t(0, 442, "The UI adapts")
    return s.t(0, 546, "The UI adapts").t(1328, 546, "One slider in the looks of five apps. There are 15 themes, in light and dark", "t", "end")


# ---- the days, the games, the school

def ram(N):
    """Up to four slots a day, three items each; what is said no to is parked out of sight."""
    names, items = ("Work", "Personal", "Family", "Sports"), (3, 3, 2, 3)
    if N:
        s = S(362, 474)
        for i, a in enumerate(names):
            y = 6 + i * 70
            s.t(0, y + 32, a).p(f"M76 {y}H362V{y+22}h-8v12h8V{y+52}H76Z", "gb")
            for j in range(3):
                s.r(90 + j * 86, y + 10, 74, 24, "f" if j < items[i] else "dash")
            for j in range(26):
                s.line(84 + j * 10.6, y + 41, 84 + j * 10.6, y + 52)
        s.p("M24 348H200V378", "ol").p("M194 376h12l-6 10Z", "o").line(12, 290, 350, 290, "b")
        s.t(0, 324, "No").t(28, 324, "said into the mic, and it's parked", "t")
        for j in range(3):
            s.r(0 + j * 126, 392, 110, 32, "dash")
        return s.lab(0, 448, "Parked, out of sight", "for the days when they become a yes")
    s = S(1328, 500)
    for i, a in enumerate(names):
        x = i * 196
        s.p(f"M{x+2} 6H{x+150}V150h-14v22h14V390H{x+2}Z", "gb").t(x + 2, 424, a)
        for j in range(3):
            s.r(x + 20, 30 + j * 118, 84, 94, "f" if j < items[i] else "dash")
        for j in range(34):
            if not 138 < 14 + j * 11 < 180:
                s.line(x + 134, 14 + j * 11, x + 150, 14 + j * 11)
    s.line(800, 6, 800, 452, "b")
    s.t(0, 452, "Four slots a day, three items each. When they're full, they're full.", "t")
    s.lab(846, 52, "No", "said into the mic").p("M1010 46H1156V116", "ob").p("M1147 112h18l-9 15Z", "o")
    for j in range(9):
        s.r(846 + j % 3 * 166, 146 + j // 3 * 86, 142, 62, "dash")
    return s.lab(846, 424, "Parked, out of sight", "for the days when they become a yes")


def rlx(N):
    """shared/pixel.js thumbTravel: .28 of the width of the screen moves a paddle from end to end."""
    def phone(x, y, w, h, at, ghost=False):
        u = w / 100
        s.r(x, y, w, h, "gb", 8 * u)
        for r in range(4):
            for j in range(8):
                if (r * 5 + j * 3 + r * j) % 7 != 2:
                    s.r(x + (7 + j * 10.9) * u, y + (14 + r * 7) * u, 9.4 * u, 5 * u, "h" if (r + j) % 3 else "f")
        s.r(x + (6 + 62 * at) * u, y + 104 * u, 26 * u, 5 * u, "f").r(x + (42 + 20 * at) * u, y + (78 - 22 * at) * u, 5 * u, 5 * u, "f")
        for z in (0, 1):
            if ghost and z != at:
                s.r(x + (6 + 62 * z) * u, y + 104 * u, 26 * u, 5 * u, "dash")
        tx, ty = x + (36 + 28 * at) * u, y + 142 * u
        s.line(x + 36 * u, ty, x + 64 * u, ty, "ob").c(tx, ty, 9 * u, "o")
    if N:
        s = S(362, 470)
        phone(2, 6, 232, 390, 1, True)
        s.lab(246, 238, "The paddle", "goes from one", "side to the", "other").lab(246, 332, "The thumb", "moves 28", "percent of it")
        return s.t(0, 426, "One thumb. If you lift your finger,", "t").t(0, 443, "the game pauses.", "t")
    s = S(1328, 500)
    for i, at in enumerate((0, .5, 1)):
        phone(340 + i * 336, 4, 296, 486, at)
    s.t(0, 326, "The paddle").t(0, 350, "goes from one side", "t").t(0, 372, "to the other", "t")
    return s.t(0, 424, "The thumb").t(0, 448, "moves 28 percent", "t").t(0, 470, "of the screen", "t")


# Each area of Academy: the courses that have a unit to read, then those with none yet and the planned ones. catalog.toml of its repo and the count of
# units on the site, read on 31 December 2026
SHELVES = [("History", ["Greece", "Rome", "Egypt", "Persia", "Norse", "Celts"], ["England", "Scotland", "China", "Japan"]), ("Marketing", ["Brand + AI", "Personal brand"], []),
           ("Technology", ["Building with AI"], []), ("User Experience", ["UX"], []), ("Sports", ["Psychology"], ["Career", "Squad"]),
           ("Supply Chain", ["Execution"], ["Planning", "AI", "Automation", "Last mile"])]


def academy(N):
    """catalog.toml of Academy, the areas with their courses and `planned`; the first planned one is what comes next."""
    s, w, tall, gap = (S(362, 548), 27, 108, 5) if N else (S(1328, 560), 52, 168, 8)
    wide, next_one = s.w, SHELVES[0][2][0]
    places = [(0, 6, 0), (5, 6, 1), (3, 236, 1), (1, 6, 2), (2, 118, 2), (4, 236, 2)] if N else [(0, 14, 0), (5, 810, 0), (1, 14, 1), (2, 350, 1), (3, 680, 1), (4, 1010, 1)]
    for r in range(3 if N else 2):   # places: which area, where it starts and on which board
        foot = (120 + r * 162) if N else (190 + r * 254)
        s.line(0, foot, wide, foot, "b")
        s.line(1.5, foot - tall - (12 if N else 18), 1.5, foot, "b").line(wide - 1.5, foot - tall - (12 if N else 18), wide - 1.5, foot, "b")
        for q, x, row in places:
            if row != r:
                continue
            area, have, miss = SHELVES[q]
            s.t(x, foot + (20 if N else 30), area)
            for j, a in enumerate(have + miss):
                h, kind = tall - (0, 10, 4, 14, 7)[(j + q) % 5] * (.7 if N else 1), "f" if a in have else "o" if a == next_one else "dash"
                s.r(x, foot - h, w, h - 1.5, kind)
                if kind == "f":
                    for v in ((4,) if N else (6, 10)):
                        s.r(x, foot - h + v * (1 if N else 1.6), w, 1.5, "gf")
                s.o.append(f'<text class="t{" inv" if kind == "f" else " onk" if kind == "o" else ""}" transform="translate({x+w/2+(4.5 if N else 6):.1f} {foot-(8 if N else 14)}) rotate(-90)">{e(a)}</text>')
                x += w + gap
    y, k = (533, 12) if N else (538, 16)
    for x, c, a in ((0, "f", "Can be read"), (104 if N else 150, "dash", "What I am missing"), (244 if N else 350, "o", "The next one")):
        s.r(x + 1, y, k, k, c).t(x + k + 7, y + k - 1, a, "t")
    return s


# Each grade, its belt and the kata that it is the first to ask for: src/content/both/kata.json of the handbook
BELT = [("9th Kyu", "White", ()), ("8th Kyu", "Yellow", ()), ("7th Kyu", "Orange", ("Pinan Nidan",)), ("6th Kyu", "Green", ("Pinan Shodan", "Pinan Sandan")), ("5th Kyu", "Blue", ("Pinan Yondan",)),
        ("4th Kyu", "Red", ("Pinan Godan",)), ("3rd Kyu", "Brown I", ("Kūshankū",)), ("2nd Kyu", "Brown II", ("Naihanchi",)), ("1st Kyu", "Brown III", ("Seishān", "Chintō")), ("Shodan", "Black", ())]


def wado(N):
    """The stripes on a belt grow in number to the black one, and each grade says the kata that it adds."""
    if N:
        s, h, x0, w = S(362, 566), 52, 0, 54
        for i, (g, colour, kata) in enumerate(BELT):
            y = 4 + i * h
            s.r(x0, y, w, h, "k" if i == 9 else "o" if i == 2 else "w")
            if i < 9 and i != 2:
                for j in range(1, i + (i > 2)):
                    s.line(x0, y + j * h / (i + (i > 2)), x0 + w, y + j * h / (i + (i > 2)), "k1")
            s.t(68, y + 22, g).t(68, y + 39, colour, "t")
            for j, a in enumerate(kata):
                s.t(362, y + 22 + j * 17, a, "t", "end")
            if i < 9:
                s.line(68, y + h, 362, y + h, "q1")
        s.r(x0, 4, w, 10 * h, "bb")
        return s.t(0, 552, "The kata that each grade adds, up to black belt", "t")
    s, w, y, h = S(1328, 352), 132.8, 118, 92
    for i, (g, colour, kata) in enumerate(BELT):
        x = i * w
        s.r(x, y, w, h, "k" if i == 9 else "o" if i == 2 else "w")
        if i < 9 and i != 2:
            k = i * 2 + (i > 2)
            for j in range(1, k):
                s.line(x + j * w / k, y, x + j * w / k, y + h, "k1")
        s.t(x + 2, 70, g).t(x + 2, 96, colour, "t")
        if kata:
            s.line(x + 2, y + h, x + 2, 250 + 24 * len(kata))
        for j, a in enumerate(kata):
            s.t(x + 12, 258 + j * 25, a, "t")
    s.r(1.5, y, 1325, h, "bb")
    return s.t(0, 344, "The kata that each grade adds, up to black belt", "t")


# ---- the second brain and the process

def brain(N):
    """An AI starts at one page; the router sends it to one place, an index to one file. The archive is opened only when it is needed."""
    s = S(362, 500) if N else S(1328, 540)
    rows = [("Projects", 11), ("Notes, log", 19), ("Archive", 34)]
    if N:
        s.r(116, 4, 130, 34, "l", 17).t(181, 26, "Any AI", "n", "mid").arrow(181, 38, 181, 66)
        s.r(96, 68, 170, 46, "gb").t(181, 96, "Start page", "n", "mid").arrow(181, 114, 181, 146).c(181, 162, 14, "o").t(206, 167, "Router", "n")
        ends = [(8 + 11.9 * i, 330 - 34 * math.sin(math.pi * i / 29)) for i in range(30)]
        hubs = [(60, 236, "Projects", 0, 9), (181, 236, "Notes, log", 10, 19), (302, 236, "Archive", 20, 29)]
        for q, (x, y, a, i0, i1) in enumerate(hubs):
            s.line(181, 176, x, y - 8, "ob" if q == 0 else "l" if q == 1 else "dash")
            for i in range(i0, i1 + 1):
                ex, ey = ends[i][0], 330 + (i % 3) * 16
                hot = q == 0 and i == 4
                s.line(x, y, ex, ey, "ob" if hot else "q1").c(ex, ey, 6 if hot else 3.2, "o" if hot else "f" if q < 2 else "l")
            s.c(x, y, 7, "o" if q == 0 else "f" if q == 1 else "g").t(x, 394, a, "n", "mid")
        s.t(60, 411, "each in its", "t", "mid").t(60, 427, "own repo", "t", "mid").t(181, 411, "what happened,", "t", "mid").t(181, 427, "by day", "t", "mid").t(302, 411, "every chat,", "t", "mid").t(302, 427, "when needed", "t", "mid")
        return s.t(0, 466, "It reads one page, one index and one file,", "t").t(0, 483, "and not the rest.", "t")
    s.r(2, 236, 130, 56, "l", 28).t(67, 271, "Any AI", "n", "mid").arrow(132, 264, 186, 264).r(188, 224, 180, 80, "gb").t(278, 271, "Start page", "n", "mid").arrow(368, 264, 430, 264)
    s.c(452, 264, 20, "o").t(452, 322, "Router", "n", "mid")
    for q, (y, a, says, n) in enumerate(((86, "Projects", "each in its own repo", 22), (264, "Notes, log", "what happened, by day", 26), (442, "Archive", "every chat, when needed", 34))):
        s.p(f"M472 264C560 264 560 {y} 660 {y}", "ob" if q == 0 else "l" if q == 1 else "dash")
        s.c(668, y, 10, "o" if q == 0 else "f" if q == 1 else "g").t(690, y - 58, a).t(690, y + 74, says, "t")
        for i in range(n):
            ex, ey = 1328 - 8 - (i % 5) * 62, y - 72 + 144 * i / (n - 1)
            hot = q == 0 and i == 12
            s.line(668, y, ex, ey, "ob" if hot else "q1").c(ex, ey, 9 if hot else 4.5, "o" if hot else "f" if q < 2 else "l")
    return s.t(0, 510, "It reads one page, one index", "t").t(0, 532, "and one file, and not the rest", "t")


def rcl(N):
    """The globe of what is filed, inside the edge of the phone; an answer links to the lines that it came from."""
    s, cx, cy, r, n = (S(362, 556), 181, 226, 134, 210) if N else (S(1328, 560), 664, 270, 226, 420)
    dots = []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a, q = i * 2.399963, math.sqrt(1 - z * z)
        x, y, d = q * math.cos(a), z * .94 + q * math.sin(a) * .34, q * math.sin(a) * .94 - z * .34
        dots.append((cx + r * x, cy + r * y, d))
    s.r(cx - r - (36 if N else 60), 2, 2 * (r + (36 if N else 60)), 470 if N else 556, "l", 30)
    s.c(cx, cy, r, "l")
    for u in (.35, .75):
        s.o.append(f'<ellipse class="q1" cx="{cx}" cy="{cy}" rx="{r*u:.1f}" ry="{r}"/>')
    front = [p for p in dots if p[2] > 0]
    for i, p in enumerate(front):
        for q in sorted(front[:i] + front[i + 1:], key=lambda q: math.dist(p[:2], q[:2]))[:2]:
            s.line(p[0], p[1], q[0], q[1], "q1")
    for x, y, d in dots:
        s.c(x, y, (1 + 2.4 * max(d, 0) ** .7) * (1 if N else 1.5) if d > 0 else 1, "f" if d > 0 else "h")
    near = lambda u, v: min(front, key=lambda p: math.dist(p[:2], (cx + u * r, cy + v * r)))
    hits = [near(.62, -.05), near(.05, -.3), near(-.5, .2)] if N else [near(.45, -.5), near(.62, .05), near(.3, .52)]
    if N:
        by = 22
        s.r(24, by, 314, 46, "gb", 23).t(44, by + 28, "I ask, it finds the lines")
        for i, p in enumerate(hits):
            s.line(p[0], p[1], (290, 181, 72)[i], 424, "ol").c(p[0], p[1], 7, "o")
        for i, a in enumerate(("a note", "a day", "a chat line")):
            s.t((290, 181, 72)[i], 444, a, "t", "mid")
        return s.lab(0, 502, "The index is on the phone", "Searching needs no network.", "Only Ask goes online.")
    s.lab(0, 236, "I ask", "and it finds the lines").arrow(238, 230, 418, 230)
    for p, y, a, says in zip(hits, (112, 282, 432), ("The note", "The day", "The chat line"), ("read it", "open it", "with the chat around it")):
        s.p(f"M{p[0]:.1f} {p[1]:.1f}L980 {y-6}H1050", "ol").c(p[0], p[1], 11, "o").lab(1066, y, a, says)
    return s.t(664, 532, "The index is on the phone", "t", "mid").t(0, 510, "Only Ask goes online", "t")


def pipeline(N):
    """Many projects, the same gates; one with a flag goes back; nothing goes live before the last gate."""
    gates = [("Plan", "I plan the scope"), ("Build", "agents build it"), ("Gate", "the tests that matter"), ("Review", "a fresh perspective"), ("My yes", "before it goes live")]
    if N:
        s = S(362, 560)
        xs = [14 + 23 * i for i in range(8)]
        for i, x in enumerate(xs):
            end = (300, 210, 548, 420, 125, 420, 300, 210)[i]
            s.c(x, 12, 5, "f" if i != 2 else "o").line(x, 17, x, end, "ob" if i == 2 else "l")
            if i != 2:
                s.c(x, end, 5, "g")
        for g, (a, b) in enumerate(gates):
            y = 66 + g * 96
            s.r(0, y, 190, 20, "f" if g < 4 else "o").lab(212, y + 9, a, b)
        s.p("M190 364H198V172", "dash").p("M193 176h10l-5-10Z", "f")
        s.t(212, 326, "A flag sends it back", "t")
        s.p(f"M{xs[2]-6} 540h12l-6 11Z", "o")
        return s.t(212, 548, "Live")
    s = S(1328, 500)
    ys = [70 + 44 * i for i in range(8)]
    ends = (640, 420, 1290, 860, 200, 860, 640, 420)
    for i, y in enumerate(ys):
        s.c(10, y, 8, "f" if i != 2 else "o").line(18, y, ends[i], y, "ob" if i == 2 else "l")
        if i != 2:
            s.c(ends[i], y, 8, "g")
    for g, (a, b) in enumerate(gates):
        x = 100 + g * 222
        s.r(x, 48, 30, 352, "f" if g < 4 else "o").lab(x, 436, a, b)
    s.p("M766 24H352V40", "dash").p("M766 48V24", "dash").p("M345 36h14l-7 12Z", "f").t(560, 16, "A flag sends it back", "t", "mid")
    return s.p("M1286 148v20l18-10Z", "o").t(1328, 134, "Live", "n", "end").t(0, 28, "Idea")


DRAWINGS = {   # the project: its drawing, and what that shows, for a reader who hears it
    "groovebox": (groovebox, "A song is one bar of sixteen steps that fills and empties by layers: the sequencer plays every note, and the person decides which layers are in."),
    "rdr": (rdr, "Five rings turn, and each dot that hits the line plays a note."),
    "esc": (esc, "One breath of ten seconds, four in and six out, carries the notes of the handpan and the waves."),
    "rstr": (rstr, "A poster is four seeds: keep three, draw one again, and it is another poster."),
    "fnt": (fnt, "One slider moves every point of the letter at once, from hairline to black."),
    "vdo": (vdo, "A circle grows until it is the ground, a triangle opens in it and turns, on the beat and without a cut."),
    "converter": (converter, "Every format shows what it can become before a file is picked."),
    "editor": (editor, "What is written goes into a new file, and the original is not changed."),
    "create": (create, "A font goes into an image, the image becomes an animation, and a sound app drives it."),
    "hikite": (hikite, "The app comes to the computer once; the file is opened, changed and saved inside it and never goes up."),
    "armory": (armory, "The slider stands at the same place in every look: how it works is shared, how it looks is not."),
    "ram": (ram, "A day has four slots of three items; what does not fit is said no to and parked out of sight."),
    "rlx": (rlx, "The thumb moves 28 percent of the screen and the paddle goes from one side to the other."),
    "academy": (academy, "A school for one student: the courses that can be read stand on the shelf, the missing ones have their place."),
    "wado-ryu": (wado, "The syllabus is a way from white to black belt, and each grade says which kata it adds."),
    "brain": (brain, "Any AI starts at one page and is sent to the one file that it needs."),
    "rcl": (rcl, "All that is filed is a globe on the phone, and an answer leads back to the lines that it came from."),
    "pipeline": (pipeline, "Every project goes through the same gates, and nothing goes live before my yes."),
}


def svg(i, name, n):
    f, idea = DRAWINGS[i]
    s = f(n)
    key = f"d-{i}-{'n' if n else 'w'}"
    return (f'<svg class="dr {"dn" if n else "dw"}" viewBox="0 0 {s.w} {s.h}" role="img" aria-labelledby="{key}t {key}d">'
            f'<title id="{key}t">{e(name)}</title><desc id="{key}d">{e(idea)}</desc>{"".join(s.o)}</svg>')


def draw(i, name):
    return f'<div class="drawing">{svg(i, name, True)}{svg(i, name, False)}</div>' if i in DRAWINGS else ""
