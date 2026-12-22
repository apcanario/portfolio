#!/usr/bin/env python3
"""Topographic lines: a seeded height field and its contour lines, drawn as inline SVG (PLAN §6).

Started from docs/reference/style/make-example.py (the approved drawing) and Academy's kit/viz.py
`contours` (marching squares joined into whole lines, the swell about a core). Standard library only.

API (the build.py hooks):
  home_terrain(projects, base="") -> svg string
      projects: list of dicts with id, code (the label; the id upper-cased when absent) and commits
      (int or None). One peak per project: an orange cross, its code and its commit count; height
      from the commit count on a log scale (log c / log c_max). Every fourth contour is heavier.
      Each peak links to base + "work/<id>/", except a project whose `page` is False (no case study yet).
  case_terrain(id) -> svg string: the project's own peak, centred, seeded by its id: two drawings (topo-n,
      topo-w) for the band under the brief, each in a frame of its own proportion, so none is cropped. No text on it.

The home returns two drawings, `topo-n` (narrow, phones) and `topo-w` (wide); theme.css shows one. Its labels
are drawing units, so one drawing cropped to both frames would set them at two sizes and cut peaks off the phone.
A project with no commit count is labelled with an en dash; no peak goes without its number. Every peak mark and
label is placed inside the part of its drawing that every frame shows (visible: 320 px phones up).
Row X30: the code sits on a ground-coloured knockout (rect.kb) and the count on its orange plate with PLATE_PAD round its
figures, so no contour runs through a label; of the seeded layouts, one where every peak stands inside a closed contour
that every frame shows whole (ringed) and no two label boxes meet is taken first. Heights keep the log scale.
Row R10: in the wide drawing (from 1024 px) no label box meets the orange stance square in the top left corner
(stance_box, the union of its place at every frame it is shown in) or the Fig. 01 plate: a layout that leaves either
covered does not fit.

Weight: each contour is simplified (Ramer-Douglas-Peucker, EPS drawing units at the phone scale), rounded to
tenths and written as relative steps; a page carries at most 40 KB of terrain (tests).

Repeatable: the seed is a CRC-32 of text (never hash(), which PYTHONHASHSEED changes), the random
source is random.Random(seed), and every coordinate is written with fixed decimals, so the same
input gives byte-identical SVG in any process.

Motion (CSS only, theme.css), PLAN §6: lines are grouped by core, g.sw with transform-origin at the core (the
peak that dominates the line; a case page has one core, its project's peak). theme.css scales each group from
1 to 1 + --topo-grow and back, slowly, so each point moves away from the core in proportion to its distance from
it; the core, the crosses and the labels never move. Each core group carries a class gNN, its swell: the largest
step at which its lines cross no neighbour's half way, at full swell or a little past (safe_grow, at build time;
tests). Under
prefers-reduced-motion nothing moves.
"""
import html
import math
import random
import zlib

NARROW = (412, 300)    # home, phone: the reference drawing's frame
WIDE = (1200, 560)     # home, from 768 px (row R10: 1200 x 420 before, when the frame was 35vw tall)
CASE_N = (412, 180)    # case band, phone: theme.css gives the band this proportion, so nothing is cropped
CASE_W = (1200, 300)   # case band, from 768 px: the same
# The home frames as theme.css sizes them at the extremes they are served at (css px, width x height): the phone
# frame is max(300px, 100vw x 300/412) tall, so at 320 px the drawing is cropped left and right. Row R10: the wide
# frame is 100vw / 2.4 tall from 768 to 1023 px; from 1024 px it takes the rest of the first screen, held between
# 100vw / RATIO_MAX and 100vw / RATIO_MIN tall, so its proportion (width over height) is never outside RATIO_MIN to
# RATIO_MAX: a frame of RATIO_MIN crops the drawing left and right, one of RATIO_MAX top and bottom. Only the
# proportion of a frame counts here (visible). No peak mark or label is placed in a crop.
RATIO_MIN, RATIO_MAX = 1.8, 2.6
NARROW_FRAMES = ((320, 300),)
WIDE_FRAMES = ((RATIO_MIN * 1000, 1000), (RATIO_MAX * 1000, 1000))
# Row R10: from 1024 px an orange square (the count and the stance) sits in the wide frame's top left corner, one
# column of the five-column grid of project squares under it wide: left at the page's gutter (--gut: (100vw - --wrap)
# / 2, at least 0), its side (100vw - 2 x --gut) / 5. No peak, label or count plate is placed under
# it at any frame it is shown in: STANCE_WIDTHS (the ends of each --wrap step of theme.css, as (from, to, wrap)) at
# RATIO_MIN, the drawing's own proportion and RATIO_MAX (the square's place in drawing units is monotone in the
# proportion on each side of the drawing's own, and in the width inside each --wrap step, so the ends bound it).
STANCE_WIDTHS = ((1024, 1919.99, 1440), (1920, 2560, 1680))
# A drawing scales with the width of the screen, so its labels would shrink with it (a 1200-unit drawing on a 768 px
# screen sets 9-unit text at 6.4 px). Each peak's label group (cross, code, count) is scaled about its cross by
# theme.css (`.topo .lab { scale: var(--lab) }`, a step per width band) so the text is never under 11 px. Its label box
# is placed at the largest step theme.css gives that drawing, so no step meets the plate or the frame's edge.
LABEL_K = {"topo-n": 1.25, "topo-w": 1.95}
EDGE = 6               # clear space between a label box and the visible edge, drawing units
# The swell steps a core group can take (theme.css .topo .gNN sets --topo-grow to NN thousandths); safe_grow picks
# each group's at build time from the drawing's own lines.
GROWS = (.02, .025, .03, .035, .04, .045, .05, .055, .06)
STEP = 4               # grid spacing at the phone scale, drawing units (scaled with the frame)
EPS = 0.2              # path simplification tolerance at the phone scale, drawing units
NO_COUNT = "\u2013"    # the label of a peak whose project has no commit count
LEVELS = [0.06 + 0.072 * k for k in range(13)]   # even heights, as the reference
MONO_ADVANCE = 0.62    # Space Mono's advance width, in em (612/1000)
LABEL_SIZE = 9
# Row X30: a peak's label, drawing units at LABEL_SIZE (theme.css scales the group so 9 units are 11 px or more). The code
# sits on a ground-coloured knockout, KNOCK clear of its ink; the count on its orange plate, PLATE_PAD clear of its ink
# on every side (3.5 units: 4.3 px or more on screen, X5's padding). CAP: Space Mono Bold's cap and figure height
# (.722 em, measured in Chromium), TRACK its letter-spacing in theme.css (.06 em).
CAP = 6.5
TRACK = 0.06
KNOCK = 2
PLATE_PAD = 3.5
LABEL_X = 10                  # the label's left edge, right of the cross (its arm 4, its edge about 2)
CODE_BASE = -6                # the code's baseline, from the cross
PLATE_TOP = -2.5              # the count plate's top, from the cross
PLATE_HT = 2 * PLATE_PAD + CAP + 0.5
LABEL_GAP = 4                 # clear space between two peaks' label boxes, drawing units
LAYOUTS_MAX = 384             # seeded layouts tried at most per home drawing, until one fits (home_terrain). 64 until row P2 (12 Dec 2026): with eight projects and brain first, no layout of the first 128 reached the swell floor in the wide drawing; one past them does. The search stops at the first that fits, so the cost is paid only then (about a minute, once; the drawing is cached)


def _n(v, places=1):
    """Fixed-decimal number; never '-0.0'."""
    s = f"{v:.{places}f}"
    return "0" + s[2:] if s.startswith("-0") and float(s) == 0 else s


def _seed(text):
    return zlib.crc32(text.encode("utf-8"))


# ---------------------------------------------------------------- the field

def _field(peaks, w, h, rng, step):
    """peaks: [(x, y, height, sigma, phase1, phase2)]. A sum of Gaussian rises whose outlines are pushed
    in and out by two angular harmonics (land, not targets), plus a low seeded ripple."""
    a, b, c = rng.uniform(0, 6.283), rng.uniform(0, 6.283), rng.uniform(0, 6.283)
    fx, fy = rng.uniform(19, 27), rng.uniform(16, 22)

    def f(x, y):
        v = 0.0
        for px, py, ph, sg, p1, p2 in peaks:
            dx, dy = (x - px) / sg, (y - py) / sg
            q = dx * dx + dy * dy
            if q > 50:
                continue
            t = math.atan2(dy, dx)
            m = 1 + 0.14 * math.sin(2 * t + p1) + 0.08 * math.sin(3 * t + p2)
            v += ph * math.exp(-q / (2 * m * m))
        v += 0.035 * math.sin(x / fx + a) * math.cos(y / fy + b) + 0.02 * math.sin((x + y) / 11.0 + c)
        return v

    nx, ny = int(w // step) + 1, int(h // step) + 1
    return [[f(i * step, j * step) for i in range(nx)] for j in range(ny)], nx, ny


def _march(F, nx, ny, level, g):
    """Marching squares at `level` over F[j][i] (the point (i*g, j*g)). Returns whole lines
    [(points, closed)]: crossings interpolated on grid edges, saddles resolved by the cell mean, and the
    segments joined through the grid edge they share."""

    def ip(ax, ay, bx, by, va, vb):
        t = (level - va) / (vb - va) if vb != va else 0.5
        return (ax + (bx - ax) * t, ay + (by - ay) * t)

    # corners: bit 0 top left, 1 top right, 2 bottom right, 3 bottom left; edges t r b l
    pairs = {1: (("l", "t"),), 2: (("t", "r"),), 3: (("l", "r"),), 4: (("r", "b"),), 6: (("t", "b"),),
             7: (("l", "b"),), 8: (("b", "l"),), 9: (("b", "t"),), 11: (("b", "r"),), 12: (("r", "l"),),
             13: (("r", "t"),), 14: (("t", "l"),)}
    adj, pts, order = {}, {}, []
    for j in range(ny - 1):
        r0, r1 = F[j], F[j + 1]
        for i in range(nx - 1):
            v0, v1, v2, v3 = r0[i], r0[i + 1], r1[i + 1], r1[i]
            code = (v0 > level) | (v1 > level) << 1 | (v2 > level) << 2 | (v3 > level) << 3
            if code in (0, 15):
                continue
            x0, y0, x1, y1 = i * g, j * g, (i + 1) * g, (j + 1) * g

            def edge(k):
                if k == "t":
                    key, p = ("h", i, j), (x0, y0, x1, y0, v0, v1)
                elif k == "r":
                    key, p = ("v", i + 1, j), (x1, y0, x1, y1, v1, v2)
                elif k == "b":
                    key, p = ("h", i, j + 1), (x0, y1, x1, y1, v3, v2)
                else:
                    key, p = ("v", i, j), (x0, y0, x0, y1, v0, v3)
                if key not in pts:
                    pts[key] = ip(*p)
                    order.append(key)
                return key

            if code in (5, 10):
                mid = (v0 + v1 + v2 + v3) / 4 > level
                if code == 5:
                    pr = (("l", "b"), ("r", "t")) if mid else (("l", "t"), ("r", "b"))
                else:
                    pr = (("t", "l"), ("b", "r")) if mid else (("t", "r"), ("b", "l"))
            else:
                pr = pairs[code]
            for ea, eb in pr:
                ka, kb = edge(ea), edge(eb)
                adj.setdefault(ka, []).append(kb)
                adj.setdefault(kb, []).append(ka)

    seen, lines = set(), []

    def walk(start):
        line, cur, prev = [start], start, None
        seen.add(start)
        while True:
            nxt = [k for k in adj[cur] if k != prev and k not in seen]
            if not nxt:
                return line
            prev, cur = cur, nxt[0]
            seen.add(cur)
            line.append(cur)

    for k in order:                       # open lines first, from an end (they meet the frame)
        if len(adj[k]) == 1 and k not in seen:
            lines.append(([pts[x] for x in walk(k)], False))
    for k in order:
        if k not in seen:
            lines.append(([pts[x] for x in walk(k)], True))
    return lines


def _rdp(points, eps):
    """Ramer-Douglas-Peucker, iterative: keep a point only where dropping it would move the line more
    than eps (drawing units). Ends are kept."""
    n = len(points)
    if n < 3:
        return list(points)
    keep = [False] * n
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = points[a]
        bx, by = points[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        best, k = -1.0, -1
        for i in range(a + 1, b):
            px, py = points[i]
            d = abs(dy * (px - ax) - dx * (py - ay)) / L if L else math.hypot(px - ax, py - ay)
            if d > best:
                best, k = d, i
        if k > 0 and best > eps:
            keep[k] = True
            stack.append((a, k))
            stack.append((k, b))
    return [p for p, f in zip(points, keep) if f]


def _simplify(points, closed, eps):
    if not closed:
        return _rdp(points, eps)
    # a ring: split at its first point and the point farthest from it, simplify both halves
    x0, y0 = points[0]
    far = max(range(len(points)), key=lambda i: (points[i][0] - x0) ** 2 + (points[i][1] - y0) ** 2)
    a = _rdp(points[:far + 1], eps)
    b = _rdp(points[far:] + [points[0]], eps)
    return a + b[1:-1]


def _c(v):
    """Compact fixed-decimal number: one decimal at most, no trailing zero, no leading zero, never '-0'."""
    s = _n(v)
    if s.endswith(".0"):
        s = s[:-2]
    if s.startswith("0."):
        s = s[1:]
    elif s.startswith("-0."):
        s = "-" + s[2:]
    return s


def _nums(vals):
    out = ""
    for v in vals:
        t = _c(v)
        out += t if (not out or t.startswith("-")) else " " + t
    return out


def _path_d(points, closed, eps):
    """Absolute points, simplified, rounded to tenths, then written as relative steps (the deltas of the
    rounded points, so the error never accumulates)."""
    q = [(round(x * 10), round(y * 10)) for x, y in _simplify(points, closed, eps)]
    r = [q[0]] + [b for a, b in zip(q, q[1:]) if b != a]
    if closed and len(r) > 1 and r[-1] == r[0]:
        r.pop()
    if len(r) < 2 or (closed and len(r) < 3):
        return "", []
    steps = []
    for (ax, ay), (bx, by) in zip(r, r[1:]):
        steps += [(bx - ax) / 10, (by - ay) / 10]
    pts = [(x / 10, y / 10) for x, y in r] + ([(r[0][0] / 10, r[0][1] / 10)] if closed else [])
    return "M" + _nums([r[0][0] / 10, r[0][1] / 10]) + "l" + _nums(steps) + ("z" if closed else ""), pts


def _lines(peaks, w, h, rng, step, eps, cores=None, floor=False):
    """The contour paths of a field, grouped by core: one <g class="sw" transform-origin="core"> per core,
    one <path> per line inside it. A line's core is the peak that dominates its centre, or, with `cores`
    given, the nearest of those points (a case page has one core: its project's peak).
    Each group carries a class gNN, the swell it can take without crossing a neighbour's lines (safe_grow).
    With `floor`, groups that cannot swell SWELL_FLOOR are joined to a neighbour (_join_low).
    Returns (grows, rings, svg): rings are the closed lines drawn, as the points written (row X30: ringed)."""
    F, nx, ny = _field(peaks, w, h, rng, step)
    groups, geo, rings = {}, {}, []
    for n, level in enumerate(LEVELS):
        for points, closed in _march(F, nx, ny, level, step):
            if len(points) < 3:
                continue
            if closed and max(max(q[0] for q in points) - min(q[0] for q in points),
                              max(q[1] for q in points) - min(q[1] for q in points)) < 3 * step:
                continue          # a speck: a ripple ring under three grid steps reads as noise, not land
            d, pts = _path_d(points, closed, eps)
            if not d:
                continue
            cx = sum(p[0] for p in points) / len(points)
            cy = sum(p[1] for p in points) / len(points)
            if cores:
                core = min(cores, key=lambda c: (c[0] - cx) ** 2 + (c[1] - cy) ** 2)
            else:
                core = max(peaks, key=lambda pk: pk[2] * math.exp(-((cx - pk[0]) ** 2 + (cy - pk[1]) ** 2)
                                                                     / (2 * pk[3] * pk[3])))[:2]
            key = (_n(core[0]), _n(core[1]))
            groups.setdefault(key, []).append(f'<path class="c{" idx" if n % 4 == 0 else ""}" d="{d}"/>')
            geo.setdefault(key, []).append(pts)
            if closed:
                rings.append(pts)
    grows = _join_low(geo, groups) if floor else safe_grow(geo)
    return grows, rings, "".join(f'<g class="sw {grow_class(g)}" transform-origin="{x} {y}">{"".join(ps)}</g>'
                   for ((x, y), ps), g in zip(groups.items(), grows))


def _hits_at(geo, grows, t, pairs=None):
    """The core groups (indices) whose lines cross another group's lines with group n scaled about its core by
    1 + t x grows[n] (lines of one group scale together, so they cannot cross each other). Proper segment
    intersections, bucketed on a 20-unit grid. With `pairs` (a set), every crossing pair (i, j), i < j, is added."""
    segs = []
    for n, ((ox, oy), lines) in enumerate(geo.items()):
        ox, oy, k = float(ox), float(oy), 1 + t * grows[n]
        for pl in lines:
            q = [(ox + (x - ox) * k, oy + (y - oy) * k) for x, y in pl]
            segs += [(n, a, b) for a, b in zip(q, q[1:])]
    grid = {}
    for i, (_, a, b) in enumerate(segs):
        for gx in range(int(min(a[0], b[0]) // 20), int(max(a[0], b[0]) // 20) + 1):
            for gy in range(int(min(a[1], b[1]) // 20), int(max(a[1], b[1]) // 20) + 1):
                grid.setdefault((gx, gy), []).append(i)

    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    out = set()
    for ks in grid.values():
        for x in range(len(ks)):
            n1, a, b = segs[ks[x]]
            for y in range(x + 1, len(ks)):
                n2, c, d = segs[ks[y]]
                if n1 == n2 or (n1 in out and n2 in out and (pairs is None or (min(n1, n2), max(n1, n2)) in pairs)):
                    continue
                if side(c, d, a) * side(c, d, b) < 0 and side(a, b, c) * side(a, b, d) < 0:
                    out |= {n1, n2}
                    if pairs is not None:
                        pairs.add((min(n1, n2), max(n1, n2)))
    return out


# The swell is checked half way, at full swell and a little past it (headroom, so lines never touch at full swell).
SWELL_CHECKS = (0.5, 1.0, 1.15)


def safe_grow(geo):
    """The swell of each core group: every group starts at the largest step of GROWS; while lines of two groups
    cross at any of SWELL_CHECKS, each group in a crossing steps down one (below the smallest: still, 0).
    Deterministic: the drawing's own rounded geometry. Returns one grow per group, in geo's order."""
    grows = [GROWS[-1]] * len(geo)
    if len(geo) < 2:
        return grows
    while True:
        hit = set()
        for t in SWELL_CHECKS:
            hit |= _hits_at(geo, grows, t)
        if not hit:
            return grows
        for n in hit:
            k = GROWS.index(grows[n]) if grows[n] else -1
            grows[n] = GROWS[k - 1] if k > 0 else 0.0


def _join_low(geo, groups):
    """safe_grow with a floor that holds for any terrain. While a group's swell is under SWELL_FLOOR, every such
    group is tried at the floor. No crossing at SWELL_CHECKS: that is the answer. Else the first pair that crosses
    becomes one group about the core of the one with more lines (lines that scale together cannot cross each
    other), and the swell is found again. Each pass ends or leaves one group fewer, and one group alone swells at
    the largest step, so the result is never under the floor. Changes geo and groups in place; returns the grows."""
    while True:
        grows = safe_grow(geo)
        if min(grows) >= SWELL_FLOOR:
            return grows
        trial = [max(g, SWELL_FLOOR) for g in grows]
        pairs = set()
        for t in SWELL_CHECKS:
            _hits_at(geo, trial, t, pairs)
        if not pairs:
            return trial
        keys = list(geo)
        a, b = (keys[n] for n in min(pairs))
        keep, gone = (a, b) if len(geo[a]) >= len(geo[b]) else (b, a)
        geo[keep] += geo.pop(gone)
        groups[keep] += groups.pop(gone)


def grow_class(g):
    """theme.css .topo .gNN sets --topo-grow to NN thousandths."""
    return f"g{round(g * 1000)}"


def _cross(x, y, r):
    """The peak mark: an orange cross over an edge of the same shape (theme.css: .xo ink in light, so the
    orange mark keeps 3:1 against the light ground; ground in dark, where orange passes on its own)."""
    d = f'M{_c(x - r)} {_c(y)}h{_c(2 * r)}M{_c(x)} {_c(y - r)}v{_c(2 * r)}'
    return f'<path class="xo" d="{d}"/><path class="x" d="{d}"/>'


def _svg(cls, w, h, body, label="", role="img"):
    """With a label, a named `role` (the home: a group, its peaks the links in it); without, decorative."""
    aria = f' role="{role}" aria-label="{html.escape(label, quote=True)}"' if label else ' aria-hidden="true"'
    return (f'<svg class="topo {cls}" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice"'
            f' focusable="false"{aria}>{body}</svg>')


# ---------------------------------------------------------------- home

def _hits(box, rect):
    return box[0] < rect[2] and box[2] > rect[0] and box[1] < rect[3] and box[3] > rect[1]


def _place(n, w, h, rng, margin, boxes=None, keep_out=None, safe=None):
    """n peak positions spread over the frame: best-candidate sampling (each new peak the farthest of 40
    seeded candidates from those already placed), inside the margins. With `keep_out` (a list of rects) and `boxes`
    (each peak's label box relative to its cross), a candidate whose label box meets a rect is never picked. With
    `safe` (a rect) and `boxes`, every label box lies inside it: the part of the drawing every frame shows."""
    left, top, right, bottom = margin
    placed = []
    for i in range(n):
        best, pick, fallback = -1.0, None, None
        x0, x1, y0, y1 = left, w - right, top, h - bottom
        if safe and boxes:
            b = boxes[i]
            x0, x1 = max(x0, safe[0] - b[0]), min(x1, safe[2] - b[2])
            y0, y1 = max(y0, safe[1] - b[1]), min(y1, safe[3] - b[3])
            if x1 < x0:
                x0 = x1 = (safe[0] - b[0] + safe[2] - b[2]) / 2
        for _ in range(40):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            dmin = min((math.hypot((x - a) / w, (y - b) / h) for a, b in placed), default=1.0)
            hit = [r for r in (keep_out or ()) if boxes and _hits(
                (x + boxes[i][0], y + boxes[i][1], x + boxes[i][2], y + boxes[i][3]), r)]
            if hit:
                fallback = fallback or (x, min(y, hit[0][1] - boxes[i][3]))
                continue
            if dmin > best:
                best, pick = dmin, (x, y)
        placed.append(pick or fallback)
    return placed


def _text_w(text, track):
    """The drawn width of a label in Space Mono at LABEL_SIZE, drawing units: its advances and the tracking between
    its letters (MONO_ADVANCE is a little over the face's .612 em, so the width is never short)."""
    n = len(text)
    return n * LABEL_SIZE * MONO_ADVANCE + max(n - 1, 0) * track * LABEL_SIZE


def label_box(p, k=1.0):
    """A peak's label box relative to its cross, drawing units: the cross and its edge, the code's knockout above, the
    count plate below; k: the scale theme.css sets the label group to (LABEL_K, its largest step for the drawing)."""
    commits = p.get("commits")
    txt = str(commits) if isinstance(commits, int) and not isinstance(commits, bool) else NO_COUNT
    code = str(p.get("code") or p["id"]).upper()
    right = LABEL_X + max(_text_w(code, TRACK) + KNOCK, _text_w(txt, 0) + PLATE_PAD)
    return (-6 * k, (CODE_BASE - CAP - KNOCK) * k, right * k, (PLATE_TOP + PLATE_HT) * k)


def _at(box, peak, gap):
    """A label box placed at its peak's cross, grown by gap on each side."""
    x, y = peak[0], peak[1]
    return (x + box[0] - gap, y + box[1] - gap, x + box[2] + gap, y + box[3] + gap)


def _inside(px, py, ring):
    """Point in polygon (even-odd), ring: [(x, y)], closed or not."""
    hit = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def ringed(x, y, rings, rect):
    """Row X30: a closed contour drawn round (x, y) that lies whole inside rect (the part of the drawing every frame
    shows), so the peak reads as a summit at every width."""
    for ring in rings:
        xs, ys = [q[0] for q in ring], [q[1] for q in ring]
        if min(xs) >= rect[0] and max(xs) <= rect[2] and min(ys) >= rect[1] and max(ys) <= rect[3] and _inside(x, y, ring):
            return True
    return False


# The Fig. 01 caption plate (theme.css .fig) sits on the terrain's bottom left: up to 74% of the frame wide and, on
# a phone, two lines tall. No peak label is placed under it: a fraction of the width, a height in phone units.
PLATE_W, PLATE_H = 0.8, 56


def _grow(rect, gap):
    return (rect[0] - gap, rect[1] - gap, rect[2] + gap, rect[3] + gap)


def stance_box(w, h):
    """Row R10: the part of a w x h wide home drawing the orange stance square can cover, drawing units: the union of its
    place at every frame it is shown in (STANCE_WIDTHS at RATIO_MIN, w / h and RATIO_MAX; preserveAspectRatio xMidYMid
    slice). No peak's label box meets it (home_terrain's fit, with LABEL_GAP round it)."""
    box = None
    for lo, hi, wrap in STANCE_WIDTHS:
        for fw in (lo, hi):
            gut = max(0.0, (fw - wrap) / 2)
            side = (fw - 2 * gut) / 5
            for r in (RATIO_MIN, w / h, RATIO_MAX):
                fh = fw / r
                k = max(fw / w, fh / h)
                cx, cy = (w - fw / k) / 2, (h - fh / k) / 2
                one = (cx + gut / k, cy, cx + (gut + side) / k, cy + side / k)
                box = one if box is None else (min(box[0], one[0]), min(box[1], one[1]),
                                               max(box[2], one[2]), max(box[3], one[3]))
    return box


def _heights(projects):
    """Peak height from the commit count on a log scale: log c / log c_max. No count: the lowest rise."""
    counts = [p.get("commits") for p in projects]
    known = [c for c in counts if isinstance(c, int) and not isinstance(c, bool) and c > 0]
    top = math.log(max(known + [2])) if known else 1.0
    out = []
    for c in counts:
        if isinstance(c, int) and not isinstance(c, bool) and c > 0:
            out.append(max(0.3, math.log(max(c, 2)) / top))
        else:
            out.append(0.3)
    return out


def _peak_name(p):
    """A peak's accessible name: the project's name and its commit count."""
    name = str(p.get("name") or p.get("code") or p["id"])
    commits = p.get("commits")
    count = f"{commits} commits" if isinstance(commits, int) and not isinstance(commits, bool) else "no commit count"
    return html.escape(f"{name}, {count}", quote=True)


def visible(w, h, frames):
    """The part of a w x h drawing (preserveAspectRatio xMidYMid slice) that every one of `frames` (css w, h) shows,
    less EDGE: the rect a peak's label box must stay in."""
    cx = cy = 0.0
    for fw, fh in frames:
        k = max(fw / w, fh / h)
        cx, cy = max(cx, (w - fw / k) / 2), max(cy, (h - fh / k) / 2)
    return (cx + EDGE, cy + EDGE, w - cx - EDGE, h - cy - EDGE)


FILL_GAP = 1.9         # a point of the wide home drawing this many of its nearest rise's sigmas from it is empty
FILL_MAX = 14          # lesser rises at most, per wide drawing
EPS_W = 0.45            # the wide home drawing's simplification tolerance (more land, same page weight)


def _fill(peaks, w, h, rng, s):
    """Lesser rises for the wide home drawing: each at the grid point farthest (in sigmas) from every rise so far,
    jittered by the seeded source, until no point of the drawing is more than FILL_GAP sigmas from a rise. Lower than
    any project's peak (a few rings each), so the peaks still read as the summits. Deterministic: the grid, the
    order and the source are fixed."""
    out, all_ = [], list(peaks)
    g = 12 * s
    grid = [(i * g, j * g) for j in range(int(h // g) + 1) for i in range(int(w // g) + 1)]
    for _ in range(FILL_MAX):
        far, at = 0.0, None
        for x, y in grid:
            d = min(math.hypot(x - px, y - py) / sg for px, py, _, sg, *_ in all_)
            if d > far + 1e-9:
                far, at = d, (x, y)
        if far < FILL_GAP:
            break
        x = min(max(at[0] + rng.uniform(-8, 8) * s, 0), w)
        y = min(max(at[1] + rng.uniform(-8, 8) * s, 0), h)
        r = (x, y, rng.uniform(0.2, 0.34), rng.uniform(24, 34) * s, rng.uniform(0, 6.283), rng.uniform(0, 6.283))
        out.append(r)
        all_.append(r)
    return out


def _home_one(projects, w, h, base, cls, seed, label, frames, floor=False):
    rng = random.Random(seed)
    k = LABEL_K[cls.split()[-1]]
    s = h / NARROW[1]
    hs = _heights(projects)
    plate = (0, h - PLATE_H * s, PLATE_W * w, h)
    keep_out = [plate] + ([_grow(stance_box(w, h), LABEL_GAP)] if cls.endswith("topo-w") else [])
    pos = _place(len(projects), w, h, rng, (36 * s, 46 * s, 36 * s, 64 * s), [label_box(p, k) for p in projects], keep_out,
                 visible(w, h, frames))
    peaks = [(x, y, hh, (20 + hh * 30) * s, rng.uniform(0, 6.283), rng.uniform(0, 6.283))
             for (x, y), hh in zip(pos, hs)]
    eps = EPS * s
    if cls.endswith("topo-w"):
        # the wide frame is land edge to edge, not islands on empty ground: lesser rises (no cross, no label) fill
        # the emptiest ground, seeded, so every part of every frame from 768 to 2560 px carries lines
        peaks += _fill(peaks, w, h, rng, s)
        eps = EPS_W * s
    grows, rings, lines = _lines(peaks, w, h, rng, STEP * s, eps, floor=floor)
    vis = visible(w, h, frames)
    boxes = [label_box(p, k) for p in projects]
    # row X30: every peak inside a closed contour that every frame shows whole, and no two label boxes (at the largest
    # step theme.css scales them to, so at every step: each box holds its cross, and a smaller step is inside it) meet
    fit = (all(ringed(x, y, rings, vis) for x, y, *_ in peaks[:len(projects)])
           and not any(_hits(_at(boxes[i], peaks[i], 0), r) for i in range(len(projects)) for r in keep_out)
           and not any(_hits(_at(boxes[i], peaks[i], LABEL_GAP), _at(boxes[j], peaks[j], 0))
                       for i in range(len(projects)) for j in range(i + 1, len(projects))))
    marks = []
    for p, (x, y, *_ ) in zip(projects, peaks):
        code = str(p.get("code") or p["id"]).upper()
        href = f'{base}work/{p["id"]}/'
        commits = p.get("commits")
        tx, ty = x + LABEL_X, y + CODE_BASE
        # every peak carries its number; a project with no count says so with an en dash, never a bare peak
        txt = str(commits) if isinstance(commits, int) and not isinstance(commits, bool) else NO_COUNT
        bw = _text_w(txt, 0) + 2 * PLATE_PAD
        value = (f'<rect class="vb" x="{_c(tx - PLATE_PAD)}" y="{_c(y + PLATE_TOP)}" width="{_c(bw)}" height="{_c(PLATE_HT)}"/>'
                 f'<text class="v" x="{_c(tx)}" y="{_c(y + PLATE_TOP + PLATE_PAD + CAP)}">{txt}</text>')
        # the code's knockout: a ground-coloured rect under the code's ink with KNOCK clear round it, so no line runs
        # through the text (theme.css .topo .kb)
        knock = (f'<rect class="kb" x="{_c(tx - KNOCK)}" y="{_c(ty - CAP - KNOCK)}" width="{_c(_text_w(code, TRACK) + 2 * KNOCK)}"'
                 f' height="{_c(CAP + 2 * KNOCK)}"/>')
        name = html.escape(code)
        # the label group, scaled about the cross by theme.css: moved to the cross, scaled there, moved back
        inner = (f'<g transform="translate({_c(x)} {_c(y)})"><g class="lab" transform="translate({_c(-x)} {_c(-y)})">'
                 f'{_cross(x, y, 4)}{knock}<text x="{_c(tx)}" y="{_c(ty)}">{name}</text>{value}</g></g>')
        aria = f' aria-label="{_peak_name(p)}"'
        if p.get("page", True):
            marks.append(f'<a class="pk" href="{html.escape(href, quote=True)}"{aria}>{inner}</a>')
        else:   # no case study yet: the peak, its code and its count, linking nowhere
            marks.append(f'<g class="pk" role="img"{aria}>{inner}</g>')
    return (fit, min(grows), sum(grows) / len(grows)), _svg(
        cls, w, h, f'<g class="lines" aria-hidden="true">{lines}</g><g class="peaks">{"".join(marks)}</g>', label,
        role="group")


SWELL_FLOOR = .03   # the least swell a core group may have in a drawn terrain (tests/test_theme.py); a layout below it is kept only if no later one reaches it
LAYOUTS = 8   # seeded layouts tried per home drawing (home_terrain)
HOME_LABEL = "Terrain. One peak per project. Height from commits, log scale."   # build.UI, the Fig. 01 caption


def home_terrain(projects, base=""):
    """One terrain, one peak per project (see module docstring). Two drawings, narrow and wide: the
    labels are drawing units, so one drawing cropped to both frames would set them at two sizes and cut
    peaks off the phone. Each is a labelled group whose peak links are named (project name, commit count);
    theme.css sets the one not shown to display: none, so only the visible drawing's links are focusable."""
    projects = list(projects)
    seed = _seed("home:" + ",".join(str(p["id"]) for p in projects))
    out = ""
    for (w, h), cls, frames in ((NARROW, "topo-home topo-n", NARROW_FRAMES), (WIDE, "topo-home topo-w", WIDE_FRAMES)):
        # LAYOUTS seeded candidates; one that fits (every peak ringed, no two labels meeting: row X30; no label under
        # the stance square or the plate: row R10) first, then the
        # one whose lines can swell most (its slowest core first, then the mean). Past LAYOUTS, more are tried, in
        # seed order, until one fits with every core swelling at least SWELL_FLOOR, or LAYOUTS_MAX (a count that
        # drifts with the daily fetch can leave the first eight under the floor)
        best = None
        for k in range(LAYOUTS_MAX):
            if k >= LAYOUTS and best[0][0] and best[0][1] >= SWELL_FLOOR:
                break
            score, svg = _home_one(projects, w, h, base, cls, (seed + k) & 0xFFFFFFFF, HOME_LABEL, frames)
            if best is None or score > best[0]:
                best = (score, svg, k)
        if best[0][1] < SWELL_FLOOR:
            # no layout reaches the floor with one group per core: the best one is drawn again, the same lines, with
            # each group under the floor joined to the neighbour it would cross (_join_low)
            best = _home_one(projects, w, h, base, cls, (seed + best[2]) & 0xFFFFFFFF, HOME_LABEL, frames, floor=True)
        out += best[1]
    return out


# ---------------------------------------------------------------- case

def _case_one(pid, w, h, cls):
    rng = random.Random(_seed("case:" + str(pid)))
    s = h / 260
    x = w / 2                                   # the project's own peak, centred
    y = h * rng.uniform(0.44, 0.56)
    peaks = [(x, y, 1.0, 62 * s, rng.uniform(0, 6.283), rng.uniform(0, 6.283))]
    for k in range(round(1.3 * w / h)):         # lesser rises across the width, so the band reads as land
        lo, hi = k / round(1.3 * w / h), (k + 1) / round(1.3 * w / h)
        peaks.append((w * rng.uniform(lo, hi), h * rng.uniform(0.1, 0.9), rng.uniform(0.25, 0.45),
                      rng.uniform(24, 36) * s, rng.uniform(0, 6.283), rng.uniform(0, 6.283)))
    _, _, lines = _lines(peaks, w, h, rng, STEP * s, EPS * s, cores=[(x, y)])
    return _svg(f"topo-case {cls}", w, h,
                f'<g class="lines">{lines}</g><g class="peaks"><g class="pk">{_cross(x, y, 7)}</g></g>')


def case_terrain(pid):
    """The project's own peak, centred and seeded by its id, in its own band under the brief (never under text).
    Two drawings, `topo-n` (phones) and `topo-w` (from 768 px); theme.css gives the band each one's proportion, so
    the whole terrain shows edge to edge, uncropped. One core: the peak."""
    return _case_one(pid, *CASE_N, "topo-n") + _case_one(pid, *CASE_W, "topo-w")


# ---------------------------------------------------------------- cache (Pedro, 6 Dec 2026: "lean")
# A drawing is a pure function of its inputs and of this file, and the home's search over seeded layouts is most of a
# build's time (24 of 28 s profiled with six projects). So each drawing is kept, in this process and in .cache/topo/
# (git-ignored), under a hash of this file's source and the call's arguments: an edit here or a new commit count
# draws again; nothing else does. TOPO_NO_CACHE=1 turns it off.

import functools as _ft
import hashlib as _hl
import json as _json
import os as _os
import pathlib as _pl

_SRC = _hl.sha256(_pl.Path(__file__).read_bytes()).hexdigest()[:16]
_DIR = _pl.Path(__file__).resolve().parent.parent / ".cache" / "topo"
_MEM = {}


def _cached(fn):
    @_ft.wraps(fn)
    def wrapper(*args, **kw):
        if _os.environ.get("TOPO_NO_CACHE") == "1":
            return fn(*args, **kw)
        key = _hl.sha256(_json.dumps([fn.__name__, _SRC, args, kw], sort_keys=True, default=str).encode()).hexdigest()
        if key in _MEM:
            return _MEM[key]
        f = _DIR / f"{key}.svg"
        try:
            out = f.read_text(encoding="utf-8")
        except OSError:
            out = fn(*args, **kw)
            try:
                _DIR.mkdir(parents=True, exist_ok=True)
                tmp = f.with_suffix(".tmp")
                tmp.write_text(out, encoding="utf-8")
                tmp.replace(f)
            except OSError:
                pass
        _MEM[key] = out
        return out
    wrapper.uncached = fn
    return wrapper


home_terrain = _cached(home_terrain)
case_terrain = _cached(case_terrain)


if __name__ == "__main__":
    import sys
    print(home_terrain([{"id": "a", "code": "A", "commits": 1987}, {"id": "b", "code": "B", "commits": 45}]) if len(sys.argv) < 2
          else case_terrain(sys.argv[1]))
