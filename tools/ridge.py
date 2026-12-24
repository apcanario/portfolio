#!/usr/bin/env python3
"""The map of the stages on /stack/ (row STACK): one ridge, a peak for each stage in the order of the work, and the way from
each to the next. A peak is as high as its stage has tools, so its rings count for something. Each peak has its stage's
name and that number, and links the stage under the map. The land, its lines, their swell and the cross are tools/topo.py's.

  ridge([(id, name, tools), ...]) -> svg string: two drawings, `topo-n` (a phone: two peaks side by side, the way goes down
  the page) and `topo-w` (from 768 px: one ridge from left to right).

The text of a label is set by theme.css (.topo-ridge) at a size of its own, and scaled about its cross where the wide
drawing is small (.lab), so no name is under 11 px; each peak stands where its label has room on the
screen from 320 px on (under 412 px the sides of the phone drawing are cropped, and nothing gets smaller).
Repeatable, as topo.py: the seed is a CRC-32 of the stages. Standard library only."""
import hashlib
import html
import pathlib
import random

import topo

NARROW, WIDE = (412, 384), (1200, 340)
SEEN = 46          # what a phone of 320 px does not show of the narrow drawing, on each side
SIZE = 12          # the label's size in drawing units (theme.css .topo-ridge text), and the plate's height round it
PLATE = 18
EPS = .5           # how far a line may lie from its true place, in units: topo.py's .2 made this map 45 kB, this makes it 34


def places(n, narrow):
    """Where the n peaks stand: on a phone two to a line, the way going right, down, left, down; wide, one line that
    climbs and falls a little."""
    if narrow:
        rows = (n + 1) // 2
        out = []
        for k in range(n):
            row, left = k // 2, (k % 2 == 0) == (k // 2 % 2 == 0)
            out.append((104 + 14 * (row % 2) if left else 268 - 14 * (row % 2), 62 + row * (NARROW[1] - 128) / max(1, rows - 1) + (k % 2) * 16))
        return out
    step = (WIDE[0] - 200) / (n - 1)
    return [(74 + k * step, 206 - (k % 2) * 82) for k in range(n)]


def label(x, y, name, count, narrow):
    """The name on the ground's own colour and the number on its orange plate, under the peak's cross."""
    wide = topo.MONO_ADVANCE * SIZE
    a, b = len(name) * wide + 8, len(str(count)) * wide + 10
    left = x - (a + b) / 2
    if narrow:
        left = max(SEEN + 4, min(left, NARROW[0] - SEEN - 4 - a - b))
    top = y + 12
    base = top + PLATE / 2 + SIZE * .36
    return (f'<rect class="kb" x="{topo._c(left)}" y="{topo._c(top)}" width="{topo._c(a)}" height="{PLATE}"/>'
            f'<text x="{topo._c(left + 4)}" y="{topo._c(base)}">{html.escape(name)}</text>'
            f'<rect class="vb" x="{topo._c(left + a)}" y="{topo._c(top)}" width="{topo._c(b)}" height="{PLATE}"/>'
            f'<text class="v" x="{topo._c(left + a + 5)}" y="{topo._c(base)}">{count}</text>')


def one(stages, size, cls):
    w, h = size
    narrow = size == NARROW
    rng = random.Random(topo._seed("ridge:" + cls + ",".join(f"{i}={n}" for i, _, n in stages)))
    s = 1 if narrow else 1.35
    most = max(n for *_, n in stages)
    at = places(len(stages), narrow)
    turn = lambda: rng.uniform(0, 6.283)
    peaks = [(x, y, .34 + .66 * n / most, (30 + 14 * n / most) * s, turn(), turn()) for (x, y), (*_, n) in zip(at, stages)]
    low = [(w * rng.uniform(k / 5, (k + 1) / 5), h * rng.choice((.04, .96)), rng.uniform(.16, .26), 34 * s, turn(), turn()) for k in range(5)]
    _, _, lines = topo._lines(peaks + low, w, h, rng, topo.STEP * s, EPS * s, cores=[p[:2] for p in peaks], floor=True)
    way = "M" + "L".join(f"{topo._c(x)} {topo._c(y)}" for x, y in at)
    marks = "".join(f'<a class="pk" href="#stage-{html.escape(i, quote=True)}" aria-label="{html.escape(name, quote=True)}, {n}">'
                    f'{topo._cross(x, y, 6)}<g transform="translate({topo._c(x)} {topo._c(y)})"><g class="lab" transform="translate({topo._c(-x)} {topo._c(-y)})">'
                    f'{label(x, y, name, n, narrow)}</g></g></a>' for (x, y), (i, name, n) in zip(at, stages))
    return topo._svg(f"topo-ridge {cls}", w, h, f'<g class="lines" aria-hidden="true">{lines}</g><path class="edge" d="{way}"/>'
                     f'<path class="thread" d="{way}"/><g class="peaks">{marks}</g>', " to ".join((stages[0][1], stages[-1][1])), role="group")


def both(stages, source):
    return one(stages, NARROW, "topo-n") + one(stages, WIDE, "topo-w")


_both = topo._cached(both)   # kept as topo.py keeps its drawings; `source` is this file's, so an edit here draws again
_SRC = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()[:16]


def ridge(stages):
    return _both([list(s) for s in stages], _SRC)
