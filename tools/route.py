#!/usr/bin/env python3
"""One map cut into sheets: a terrain that goes on from separator to separator down a page, with one route on it
(row METHOD-2, 24 Dec 2026; Pedro: "topo illustrations in the method page as separators"). Standard library and topo.py.

API: sheets(spec=METHOD) -> [html]: one <section class="band terrain-band route-band"> per sheet, in page order, each with two drawings
(topo-n phones, topo-w from 768 px). Another page takes it with a `spec` of its own, of the same shape.

What makes it a map and not a pattern:
- One height field runs through all sheets. A sheet ends on the grid row on which the next one starts, so each contour
  and the route leave one sheet at the x at which they enter the next.
- The heights are true to the field: 0 where the route starts, 100 at its end, the highest point. A contour every
  2.5, every fourth heavier (10, 20, ...), and a number stands on the contour that has that height. A cut idea stops
  under the height at which the route leaves its sheet; the drift goes down before it comes back (tests/test_route.py).
- Each word on it stands in the page's text (tests).

The route (path.thread, orange on a casing, as a road on a map) is drawn whole, over a dashed line that is there from the
start: the plan, then the work. Where motion is welcome theme.css draws the orange line: the first sheet one time when the page opens, the others with the scroll (a CSS view timeline: nothing runs while the
finger is still), with a mark (.walker) at its head. No script."""
import functools
import html
import math
import random

import topo

STEP_LEVEL = 2.5       # height between two contours; every fourth is an index line with its number
GAP = 5                # clear space between two labels, drawing units at the phone scale

# x and y in drawing units; y counts from the top of its own sheet. `edge`: a route's x where it leaves each sheet.
# marks: thread (the route, sheet by sheet), cut (a start, then a stop), track (a path of two lines), drift (ink, with an arrow
# back to the thread), flag, gate, labels (text, x, y of the text's left end).
METHOD = {
    "name": "method",
    "label": "One process manages all of my projects, from idea to release.",
    "plate": "Height: idea 0, release 100.",
    "narrow": {
        "w": 412, "hs": (192, 152, 164, 232), "step": 4, "seed": 5, "hills": 15, "sigma": (24, 40), "amp": (-5, 11),
        "summit": (232, 146, 44, 46), "hollows": ((2, 312, 84, -14, 36),),
        "thread": (((250, 46), (238, 78), (276, 102), (308, 140), (338, 192)),
                   ((338, 0), (300, 34), (214, 74), (140, 112), (98, 152)),
                   ((98, 0), (92, 40), (112, 84), (160, 128), (178, 164)),
                   ((178, 0), (140, 34), (128, 78), (164, 124), (232, 146))),
        "cut": (((70, 48), (82, 78), (68, 112)), ((116, 38), (124, 70), (146, 96), (136, 132)),
                ((162, 50), (176, 84), (166, 104)), ((206, 40), (198, 66), (212, 90)),
                ((316, 42), (336, 66), (332, 100))),
        "track": ((1, ((318, 19), (268, 16), (208, 36), (176, 93))), (1, ((257, 54), (268, 96), (222, 130), (140, 112))),
                  (1, ((412, 100), (366, 88), (322, 100), (268, 96)))),
        "drift": (2, ((92, 40), (170, 30), (262, 42), (312, 84), (262, 122), (160, 128))),
        "flag": (1, 268, 96), "gate": 3,
        "labels": ((0, "Ideas", 58, 24), (1, "A team of agents", 78, 34), (1, "Other agents", 270, 122),
                   (2, "Drift", 322, 80), (2, "For review", 222, 148), (3, "My green light", 152, 74)),
    },
    "wide": {
        "w": 1200, "hs": (248, 208, 224, 320), "step": 8, "seed": 11, "hills": 26, "sigma": (44, 78), "amp": (-5, 11),
        "summit": (760, 186, 44, 76), "hollows": ((2, 900, 104, -17, 56),),
        "thread": (((620, 58), (590, 104), (680, 140), (820, 176), (880, 248)),
                   ((880, 0), (800, 44), (620, 100), (430, 142), (330, 208)),
                   ((330, 0), (318, 56), (400, 116), (560, 176), (620, 224)),
                   ((620, 0), (520, 44), (490, 108), (590, 172), (760, 186))),
        "cut": (((150, 64), (180, 104), (140, 148)), ((270, 46), (300, 96), (370, 128), (350, 172)),
                ((420, 70), (450, 112), (430, 146)), ((520, 48), (500, 84), (530, 124)),
                ((760, 60), (800, 90), (790, 134)), ((930, 44), (960, 92), (1040, 118), (1030, 166)),
                ((1080, 72), (1110, 100), (1100, 130))),
        "track": ((1, ((846, 21), (730, 20), (590, 42), (500, 127))), (1, ((700, 79), (742, 132), (640, 180), (430, 142))),
                  (1, ((1200, 118), (1080, 100), (900, 142), (742, 132)))),
        "drift": (2, ((318, 56), (480, 36), (740, 44), (900, 104), (800, 168), (560, 176))),
        "flag": (1, 742, 132), "gate": 3,
        "labels": ((0, "Ideas", 116, 38), (1, "A team of agents", 384, 46), (1, "Other agents", 800, 122),
                   (2, "Drift", 922, 100), (2, "For review", 740, 204), (3, "My green light", 520, 100)),
    },
}


# ---------------------------------------------------------------- the ground

def ground(d):
    """The height field of one drawing over all its sheets: a rise from the first sheet to the last, seeded hills, the
    hollow the drift goes down into and the summit; scaled so the route starts at 0 and ends at 100."""
    rng = random.Random(topo._seed(f"route:{d['seed']}"))
    w, total = d["w"], sum(d["hs"])
    tops = [sum(d["hs"][:k]) for k in range(len(d["hs"]) + 1)]
    sx, sy, sh, ss = d["summit"]
    turn = lambda: (rng.uniform(0, 6.283), rng.uniform(0, 6.283))
    bumps = [(sx, tops[-2] + sy, sh, ss, *turn())] + [(x, tops[k] + y, a, s, *turn()) for k, x, y, a, s in d["hollows"]]
    for k in range(d["hills"]):
        bumps.append((w * rng.uniform(0, 1), total * (k + rng.random()) / d["hills"], rng.uniform(*d["amp"]), rng.uniform(*d["sigma"]), *turn()))
    waves = [(rng.uniform(0, 6.283), rng.uniform(.16, .30) * (4 / d["step"]) / 4) for _ in range(4)]
    summit = (sx, tops[-2] + sy)

    def raw(x, y):
        v = 58 * y / total
        for bx, by, a, s, p1, p2 in bumps:
            q = ((x - bx) ** 2 + (y - by) ** 2) / (s * s)
            if q < 40:
                t = math.atan2(y - by, x - bx)      # land, not targets (topo._field)
                m = 1 + .17 * math.sin(2 * t + p1) + .1 * math.sin(3 * t + p2)
                v += a * math.exp(-q / (2 * m * m))
        (a, fa), (b, fb), (c, fc), (e, fe) = waves
        return v + 1.2 * math.sin(x * fa + a) * math.cos(y * fb + b) + .8 * math.sin((x + y) * fc + c) * math.cos((x - y) * fe + e)

    sx0, sy0 = d["thread"][0][0]
    lo, hi = raw(sx0, sy0), raw(*summit)
    return (lambda x, y: (raw(x, y) - lo) / (hi - lo) * 100), tops


# ---------------------------------------------------------------- the routes

def curve(pts):
    """A smooth way through points (Catmull-Rom), as (path data, points along it)."""
    p = [pts[0], *pts, pts[-1]]
    n = lambda v: topo._n(v).removesuffix(".0")
    out, along = [f"M{n(pts[0][0])} {n(pts[0][1])}"], [pts[0]]
    for a, b, c, e in zip(p, p[1:], p[2:], p[3:]):
        c1 = (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)
        c2 = (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6)
        out.append("C" + " ".join(f"{n(x)} {n(y)}" for x, y in (c1, c2, c)))
        for k in range(1, 13):
            t = k / 12
            u = 1 - t
            along.append(tuple(u ** 3 * b[i] + 3 * u * u * t * c1[i] + 3 * u * t * t * c2[i] + t ** 3 * c[i] for i in (0, 1)))
    return "".join(out), along


def _label(text, x, y, k, cls=""):
    """A word on its knockout, its left end at x, y: drawn at the size theme.css gives a peak's label (.lab)."""
    w = topo._text_w(text, topo.TRACK)
    n = topo._c
    box = (x - topo.KNOCK * k, y - (topo.CAP + topo.KNOCK) * k, x + (w + topo.KNOCK) * k, y + topo.KNOCK * k)
    svg = (f'<g transform="translate({n(x)} {n(y)})"><g class="lab"><rect class="kb" x="{-topo.KNOCK}" y="{n(-topo.CAP - topo.KNOCK)}" '
           f'width="{n(w + 2 * topo.KNOCK)}" height="{n(topo.CAP + 2 * topo.KNOCK)}"/><text{cls} x="0" y="0">{html.escape(text)}</text></g></g>')
    return box, svg


def _plate(text, x, y, k):
    """A height of the route itself, on the orange plate of a peak's count (topo.py)."""
    pad = topo.PLATE_PAD
    w = topo._text_w(text, 0)
    n = topo._c
    box = (x - pad * k, y - (topo.CAP + pad) * k, x + (w + pad) * k, y + pad * k)
    return box, (f'<g transform="translate({n(x)} {n(y)})"><g class="lab"><rect class="vb" x="{-pad}" y="{n(-topo.CAP - pad)}" '
                 f'width="{n(w + 2 * pad)}" height="{n(topo.CAP + 2 * pad)}"/><text class="v" x="0" y="0">{text}</text></g></g>')


def _ticks(ring, every, size, free):
    """Short strokes on the inner side of a closed line, `every` units apart, where the place is free: a map's sign for a hollow."""
    out, gone = [], every / 2
    for (ax, ay), (bx, by) in zip(ring, ring[1:]):
        u = math.hypot(bx - ax, by - ay)
        gone += u
        if gone < every or not u:
            continue
        gone = 0
        nx, ny = -(by - ay) / u * size, (bx - ax) / u * size
        if not topo._inside(bx + nx, by + ny, ring):
            nx, ny = -nx, -ny
        if free(bx, by):
            out.append(f"M{topo._c(bx)} {topo._c(by)}l{topo._c(nx)} {topo._c(ny)}")
    return out


def draw(d, cls, label):
    """The sheets of one drawing, as [svg]."""
    f, tops = ground(d)
    w, g = d["w"], d["step"]
    k = topo.LABEL_K[cls]
    s = g / topo.STEP
    out = []
    for i, h in enumerate(d["hs"]):
        nx, ny = w // g + 1, h // g + 1
        F = [[f(x * g, tops[i] + y * g) for x in range(nx)] for y in range(ny)]
        lines, index = [], []
        lo, hi = min(map(min, F)), max(map(max, F))
        level = math.ceil(lo / STEP_LEVEL) * STEP_LEVEL
        while level < hi:
            heavy = abs(level / 10 - round(level / 10)) < 1e-9
            for pts, closed in topo._march(F, nx, ny, level, g):
                span = max(max(p[0] for p in pts) - min(p[0] for p in pts), max(p[1] for p in pts) - min(p[1] for p in pts))
                if closed and span < 4 * g:      # a speck reads as noise, not land (topo._lines); an open line goes on in the next sheet
                    continue
                lines.append((level, heavy, pts, closed, span))
            level += STEP_LEVEL
        thread, along = curve(d["thread"][i])
        busy, halo, ink, boxes, words = list(along), [], [], [], []
        for pts in d["cut"] if i == 0 else ():
            path, more = curve(pts)
            busy += more
            (ax, ay), (bx, by), r = pts[0], pts[-1], 3.4 * k / 1.25
            n = topo._c
            halo.append(f'<path class="halo" d="{path}"/>')
            ink.append(f'<path class="way" d="{path}"/><circle class="start" cx="{ax}" cy="{ay}" r="{n(r * .8)}"/>'
                       f'<path class="stop" d="M{n(bx - r)} {n(by - r)}l{n(2 * r)} {n(2 * r)}m0 {n(-2 * r)}l{n(-2 * r)} {n(2 * r)}"/>')
        for at, pts in d["track"]:
            if at == i:
                path, more = curve(pts)
                busy += more
                halo.append(f'<path class="way track" d="{path}"/>')      # a path on a map: two lines, open where paths meet
                ink.insert(0, f'<path class="bed" d="{path}"/>')
        if d["drift"][0] == i:
            path, more = curve(d["drift"][1])
            busy += more
            (ax, ay), (bx, by), q = more[-6], more[-1], 9 * k / 1.25       # the arrow, on the edge of the route it comes back to
            u = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / u, (by - ay) / u
            tx, ty = bx - ux * 3.5 * k, by - uy * 3.5 * k
            n = topo._c
            halo.append(f'<path class="halo" d="{path}"/>')
            ink.append(f'<path class="way" d="{path}"/><path class="arrow" d="M{n(tx)} {n(ty)}'
                       f'L{n(tx - ux * q - uy * q / 2)} {n(ty - uy * q + ux * q / 2)}L{n(tx - ux * q + uy * q / 2)} {n(ty - uy * q - ux * q / 2)}z"/>')
        if d["flag"][0] == i:
            _, x, y = d["flag"]
            q = k / 1.25
            busy += [(x, y - 22 * q), (x + 14 * q, y - 18 * q)]
            ink.append(f'<path class="flag" d="M{x} {y}v{topo._c(-24 * q)}l{topo._c(16 * q)} {topo._c(6 * q)}l{topo._c(-16 * q)} {topo._c(6 * q)}"/>')
        over = []
        if d["gate"] == i:
            x, y = min(along)          # two posts, open, where the route runs straight down: it goes on between them
            q, r = 9 * k / 1.25, 7 * k / 1.25
            busy += [(x - q, y), (x + q, y)]
            n = topo._c
            over.append(f'<path class="gate" d="M{n(x - q)} {n(y - r)}v{n(2 * r)}M{n(x + q)} {n(y - r)}v{n(2 * r)}"/>')
        for at, text, x, y in d["labels"]:
            if at == i:
                box, svg = _label(text.upper(), x, y, k)
                boxes.append(box)
                words.append(svg)
        if i == 0:
            x, y = d["thread"][0][0]
            box, svg = _plate("0", x + 9 * k, y + 3 * k, k)
            boxes.append(box)
            words.append(svg)
            over.append(f'<circle class="start hot" cx="{x}" cy="{y}" r="{topo._c(3.4 * k / 1.25)}"/>')
        if i == len(d["hs"]) - 1:
            x, y = d["thread"][i][-1]
            for box, svg in (_label("RELEASE", x + topo.LABEL_X * k, y + topo.CODE_BASE * k, k), _plate("100", x + (topo.LABEL_X + 1.5) * k, y + 7.5 * k, k)):
                boxes.append(box)
                words.append(svg)
            over.append(f'<g transform="translate({x} {y})"><g class="lab">{topo._cross(0, 0, 5)}</g></g>')
        # the contours: a small ring that a way or a word runs into is left out, as on a printed map; the rim of the
        # hollow (its index line, or else its longest ring) has the ticks of a hollow, on its low side
        low = [(x, y) for at, x, y, _, _ in d["hollows"] if at == i]
        tops_ = low + ([d["thread"][i][-1]] if i == len(d["hs"]) - 1 else [])
        paths = []
        rims = [(heavy, span, pts) for _, heavy, pts, closed, span in lines if closed and any(topo._inside(*c, pts) for c in low)]
        for level, heavy, pts, closed, span in lines:
            holds = closed and any(topo._inside(*c, pts) for c in tops_)
            if closed and not holds and span < 14 * g and (any(math.hypot(x - a, y - b) < 7 * s for x, y in pts for a, b in busy)
                                                           or any(topo._hits(topo._at(b, (0, 0), 3), (x, y, x, y)) for x, y in pts for b in boxes)):
                continue
            path, _ = topo._path_d(pts, closed, topo.EPS * s)
            if not path:
                continue
            paths.append(f'<path class="c{" idx" if heavy else ""}" d="{path}"/>')
            if heavy and level >= 10:
                index.append((round(level), pts))
        # the heights: one number a level, on its own line, clear of the ways, the words and the plate in the corner
        side = 60 * s if cls == "topo-n" else 40
        plate = (0, h - (44 if i == 0 else 34) * (1 if cls == "topo-n" else 1.7), (290 if i == 0 else 110) if cls == "topo-n" else (560 if i == 0 else 180), h)
        for lev in sorted({v for v, _ in index}):
            best = None
            for v, pts in index:
                if v != lev:
                    continue
                for x, y in pts[::2]:
                    tw = topo._text_w(str(lev), topo.TRACK) * k
                    box, svg = _label(str(lev), x - tw / 2, y + topo.CAP * k / 2, k, ' class="m"')
                    if box[0] < side or box[2] > w - side or box[1] < 5 or box[3] > h - 5 or topo._hits(topo._at(box, (0, 0), GAP), plate):
                        continue
                    if any(topo._hits(topo._at(box, (0, 0), GAP * k), b) for b in boxes):
                        continue
                    room = min(max(box[0] - px, px - box[2], box[1] - py, py - box[3]) for px, py in busy)
                    if room >= 4 * k and (best is None or room > best[0]):
                        best = (room, box, svg)
            if best:
                boxes.append(best[1])
                words.append(best[2])
        if rims:
            free = lambda x, y: not any(topo._hits(topo._at(b, (0, 0), 7 * s), (x - .1, y - .1, x + .1, y + .1)) for b in boxes)
            paths.append(f'<path class="c idx" d="{"".join(_ticks(max(rims, key=lambda r: r[:2])[2], 13 * s, 4.5 * s, free))}"/>')
        route = (f'<path class="halo" d="{thread}"/><path class="way plan" d="{thread}"/><path class="case" pathLength="1" d="{thread}"/><path class="thread" pathLength="1" d="{thread}"/>')
        walker = f'<path class="walker rim" pathLength="1" d="{thread}"/><path class="walker" pathLength="1" d="{thread}"/>'
        body = (f'<g class="lines">{"".join(paths)}</g><g class="ink">{"".join(halo + ink)}</g>{route}{"".join(over)}{"".join(words)}{walker}')
        out.append(topo._svg(f"topo-route {cls}", w, h, body, label if i == 0 else "", role="img"))
    return out


@functools.lru_cache(maxsize=None)
def _sheets(name):
    spec = SPECS[name]
    a, b = draw(spec["narrow"], "topo-n", spec["label"]), draw(spec["wide"], "topo-w", spec["label"])
    of = len(a)
    out = []
    for i, (n, w) in enumerate(zip(a, b)):
        cap = f' {html.escape(spec["plate"])}' if i == 0 else ""
        out.append(f'<section class="band terrain-band route-band{" first-sheet" if i == 0 else " last-sheet" if i == of - 1 else ""}">'
                   f'<div class="terrain">{n}{w}</div><p class="fig"><span class="fig-n">{i + 1}/{of}</span>{cap}</p></section>')
    return tuple(out)


SPECS = {"method": METHOD}


def sheets(name="method"):
    return list(_sheets(name))
