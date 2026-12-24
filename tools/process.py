#!/usr/bin/env python3
"""The hub of the process (row HUB, 24 Dec 2026): one way to Method, Stack and Systems. Standard library and topo.py.

  switch(ways, here)      the words at the top of the pages of `ways`, the one the reader is on marked
  rows(ways, words, counts, key, up, level)
                          one line of stages, drawn once for each page, each row a way to its page: on /process/ with what
                          the page says (key "says"), in the start page's band with a caption of the drawing ("caption"), and there each row has its page's id as its anchor (/#systems is an address of before)

`ways` is [{"id", "name", "says", "caption"}] and `words` the names of the stages: site.toml [process] holds each text once.
`counts` is the number of tools of each stage, from content/stack/page.toml: a layer for each. BUTTON is the ground and the
sign of one button in three apps, colours of their own tokens (tests/test_process.py holds them to the pin). No word stands
in a drawing, so a narrow phone makes no letter smaller. theme.css paints it (.trio, .hub, .sign)."""
import functools
import html
import random

import topo

BUTTON = {"esc": ("#c6ffee", "#0b3558"), "wado": ("#c41230", "#f7f5f0"), "grv": ("#e67d45", "#2b2a27")}
e = functools.partial(html.escape, quote=True)
W, COL = 362, 362 / 6      # the drawing's width at 390 px, and one stage of it
cx = lambda i: COL * (i + .5)
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def switch(ways, here):
    return ('<nav class="band trio" aria-label="Process">' + "".join(
        f'<a href="../{w["id"]}/"{" aria-current=" + chr(34) + "page" + chr(34) if w["id"] == here else ""}>{e(w["name"])}</a>' for w in ways) + "</nav>")


def svg(h, inner, cls=""):
    lines = "".join(f'<path class="col" d="M{n(COL * i)} 0V{h}"/>' for i in range(1, 6))
    return f'<svg class="sign {cls}" viewBox="0 0 {W} {h}" aria-hidden="true">{lines}{inner}</svg>'


def cross(x, y, r=3):
    return f'<path class="ink" d="M{n(x - r)} {n(y - r)}l{2 * r} {2 * r}m0 {-2 * r}l{-2 * r} {2 * r}"/>'


@functools.lru_cache(maxsize=None)
def method_sign(h=92):
    """Many ideas, most of them cut; the route of one, with agents on both sides of the build and a gate before the release; what
    drifts goes back to the plan."""
    rng = random.Random(7)
    turn = lambda: rng.uniform(0, 6.283)
    peaks = [(cx(4), 24, 1, 44, turn(), turn()), (cx(1), 86, .5, 40, turn(), turn()), (cx(2) + 10, 4, .4, 34, turn(), turn()), (4, 0, .4, 30, turn(), turn()),
             (cx(5) + 26, 92, .5, 34, turn(), turn())]
    _, _, land = topo._lines(peaks, W, h, rng, topo.STEP, .5, cores=[], floor=True)
    y = lambda i: (46, 52, 54, 42, 24)[i]
    way = f"M{n(cx(0))} {y(0)}C{n(cx(0) + 24)} 38 {n(cx(1) - 22)} 58 {n(cx(1))} {y(1)}S{n(cx(2) - 24)} 62 {n(cx(2))} {y(2)}S{n(cx(3) - 22)} 50 {n(cx(3))} {y(3)}S{n(cx(4) - 18)} 26 {n(cx(4))} {y(4)}"
    ideas = ((12, 14, 40, 6, 66, 16), (46, 22, 66, 30, 84, 26), (10, 66, 24, 84, 50, 80), (44, 66, 60, 74, 74, 78))
    cut = "".join(f'<path class="ink dash" d="M{a} {b}Q{c} {d} {p} {q}"/><circle class="dot" cx="{a}" cy="{b}" r="2.6"/>{cross(p, q)}' for a, b, c, d, p, q in ideas)
    back = f"M{n(cx(4))} {y(4)}C{n(cx(5) - 10)} 14 {n(cx(5) + 22)} 30 {n(cx(5))} 58S{n(cx(3))} 86 {n(cx(2))} 82S{n(cx(1) + 14)} 78 {n(cx(1) + 5)} 60"
    agents = "".join(f'<path class="track" d="M{n(cx(2))} {y(2)}C{n(cx(2) + 24)} {a} {n(cx(3) + 4)} {a} {n(cx(3) + 26)} 34"/><path class="bed" d="M{n(cx(2))} {y(2)}C{n(cx(2) + 24)} {a} {n(cx(3) + 4)} {a} {n(cx(3) + 26)} 34"/>'
                     for a in (24, 74))
    gx = COL * 4 + 8
    return svg(h, f'<g class="land">{land}</g>{cut}<path class="halo" d="{back}"/><path class="ink dash" d="{back}"/>'
               f'<path class="fill" d="M{n(cx(1) + 3)} 55l9 5l-8 5z"/>{agents}<path class="edge" d="{way}"/><path class="thread" d="{way}"/>'
               f'<path class="post" d="M{n(gx)} 14v9M{n(gx)} 36v9"/><circle class="dot hot" cx="{n(cx(0))}" cy="{y(0)}" r="3.6"/>'
               f'<path class="summit" d="M{n(cx(4) - 7)} {y(4)}h14M{n(cx(4))} {y(4) - 7}v14"/>', "s-method")


def slab(x, y, a=20, b=7, t=3):
    return (f'<path class="slab" d="M{n(x - a)} {n(y)}L{n(x)} {n(y - b)}L{n(x + a)} {n(y)}V{n(y + t)}L{n(x)} {n(y + b + t)}L{n(x - a)} {n(y + t)}z"/>'
            f'<path class="slab" d="M{n(x - a)} {n(y)}L{n(x)} {n(y + b)}L{n(x + a)} {n(y)}M{n(x)} {n(y + b)}v{t}"/>')


def stack_sign(counts):
    """A layer for each tool; the drawing is as tall as its highest pile."""
    h = max(84, 9 * max(counts) + 15)
    return svg(h, "".join(slab(cx(i), h - 14 - 9 * k) for i, c in enumerate(counts) for k in range(c)), "s-stack")


def button(i, x, y, looks, k=1.0):
    """One button at stage i, its middle at x, y."""
    w, h = 40 * k, 20 * k
    box = lambda cls, r, dx=0, dy=0, s=1.0, more="": (f'<rect class="{cls}" x="{n(x + dx - w * s / 2)}" y="{n(y + dy - h * s / 2)}" width="{n(w * s)}" height="{n(h * s)}" rx="{n(r * k * s)}"{more}/>')
    tri = lambda dx=0, dy=0, s=1.0, fill="": f'<path{fill} d="M{n(x + dx - 3 * k * s)} {n(y + dy - 4.5 * k * s)}l{n(8 * k * s)} {n(4.5 * k * s)}l{n(-8 * k * s)} {n(4.5 * k * s)}z"/>'
    paint = lambda c: f' fill="{c}"'
    ground, on = looks[0]
    if i == 0:   # a scribble
        return (f'<path class="ink rough" d="M{n(x - 19 * k)} {n(y - 6 * k)}C{n(x - 8 * k)} {n(y - 14 * k)} {n(x + 14 * k)} {n(y - 11 * k)} {n(x + 19 * k)} {n(y - 4 * k)}S{n(x + 8 * k)} {n(y + 12 * k)} {n(x - 6 * k)} {n(y + 10 * k)}S{n(x - 24 * k)} {n(y + 4 * k)} {n(x - 17 * k)} {n(y - 9 * k)}"/>'
                f'<path class="ink rough" d="M{n(x - 4 * k)} {n(y - 5 * k)}l{n(9 * k)} {n(4 * k)}l{n(-8 * k)} {n(6 * k)}"/>')
    if i == 1:   # its size, on paper
        l, r, t, b = x - w / 2, x + w / 2, y - h / 2, y + h / 2
        return (box("ink dash", 0) + f'<path class="ink" d="M{n(l)} {n(b + 6 * k)}H{n(r)}M{n(l)} {n(b + 3 * k)}v{n(6 * k)}M{n(r)} {n(b + 3 * k)}v{n(6 * k)}"/>' + tri(fill=' class="ink dash"'))
    if i == 2:   # it has a look
        return box("rim", 10, more=paint(ground)) + tri(fill=paint(on))
    if i == 3:   # it answers a finger
        return (box("ring", 13, s=1.3) + box("rim", 10, more=paint(ground)) + tri(fill=paint(on))
                + f'<circle class="finger" cx="{n(x + 13 * k)}" cy="{n(y + 7 * k)}" r="{n(6.5 * k)}"/>')
    if i == 4:   # it is in a phone
        return (f'<rect class="ink phone" x="{n(x - 15 * k)}" y="{n(y - 26 * k)}" width="{n(30 * k)}" height="{n(52 * k)}" rx="{n(5 * k)}"/>'
                f'<path class="ink" d="M{n(x - 4 * k)} {n(y - 22 * k)}h{n(8 * k)}"/>' + box("rim", 10, dy=8 * k, s=.56, more=paint(ground)) + tri(dy=8 * k, s=.56, fill=paint(on)))
    out = ""     # the same button in the other apps
    for j, ((bg, fg), r) in enumerate(zip(looks, (10, 5, 2.5))):
        dy = (j - 1) * 20 * k
        out += box("rim", r, dy=dy, s=.8, more=paint(bg)) + tri(dy=dy, s=.8, fill=paint(fg))
    return out


def systems_sign(h=72):
    looks = list(BUTTON.values())
    return svg(h, "".join(button(i, cx(i), h / 2, looks) for i in range(6)), "s-systems")


def rows(ways, words, counts, key, up, level):
    sign = {"method": method_sign, "stack": lambda: stack_sign(counts), "systems": systems_sign}
    six = f'<ol class="six" aria-hidden="true">{"".join(f"<li>{e(w)}</li>" for w in words)}</ol>'
    return '<ul class="three">' + "".join(
        f'<li{"" if up else f" id={chr(34)}{w["id"]}{chr(34)}"}><a href="{up}{w["id"]}/"><h{level}>{e(w["name"])}</h{level}><p>{e(w[key])}</p>{six}{sign[w["id"]]()}</a></li>' for w in ways) + "</ul>"
