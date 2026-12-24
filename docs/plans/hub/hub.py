"""The hub of the process as HTML and SVG, for the proposal page (make.py). After the yes it moves to tools/ and templates/.

switch(here, up)            the three words at the top of /method/, /stack/ and /systems/, the page the reader is on marked
rows(tools, looks, hrefs)   the hub: one line of six stages, drawn three times, each row a way to its page. With `says` the
                            sentence of each page, else (the start page) a caption of each drawing

The numbers of tools come from content/stack/page.toml, the colours of the buttons from the token files of the looks. No word
stands in an SVG, so a narrow phone makes no letter smaller."""
import html
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tools"))
import topo  # noqa: E402

e = lambda s: html.escape(str(s), quote=True)
PAGES = (("method", "Method"), ("stack", "Stack"), ("systems", "Systems"))
WORDS = ("Idea", "Plan", "Look", "Build", "Release", "Upkeep")
STAGES = ("ideation", "strategy", "design", "development", "release", "upkeep")
SAYS = {"method": "Who does what between me and the agents, until I give the green light.",
        "stack": "What my websites and apps are made of, and what they share.",
        "systems": "One list of components, shown live in each app's own design system."}
CAPTIONS = {"method": "How. From a lot of ideas to one release.",
            "stack": "With what. One layer for each tool.",
            "systems": "What it looks like. One button, from sketch to app."}
W, COL = 362, 362 / 6
cx = lambda i: COL * (i + .5)
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def switch(here, up="../"):
    return ('<nav class="band trio" aria-label="Process">' + "".join(
        f'<a href="{up}{i}/"{" aria-current=page" if i == here else ""}>{w}</a>' for i, w in PAGES) + "</nav>")


def svg(h, inner, cls=""):
    lines = "".join(f'<path class="col" d="M{n(COL * i)} 0V{h}"/>' for i in range(1, 6))
    return f'<svg class="sign {cls}" viewBox="0 0 {W} {h}" aria-hidden="true">{lines}{inner}</svg>'


def cross(x, y, r=3):
    return f'<path class="ink" d="M{n(x - r)} {n(y - r)}l{2 * r} {2 * r}m0 {-2 * r}l{-2 * r} {2 * r}"/>'


def method_sign(h=92):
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


def stack_sign(counts, h=84):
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


def systems_sign(looks, h=72):
    return svg(h, "".join(button(i, cx(i), h / 2, looks) for i in range(6)), "s-systems")


def signs_of(counts, looks):
    return {"method": method_sign(), "stack": stack_sign(counts), "systems": systems_sign(looks)}


def rows(counts, looks, hrefs, says=True):
    signs = signs_of(counts, looks)
    words = f'<ol class="six" aria-hidden="true">{"".join(f"<li>{w}</li>" for w in WORDS)}</ol>'
    out = "".join(f'<li><a href="{hrefs[i]}"{" class=down" if hrefs[i].startswith("#") else ""}><h3>{w}</h3>'
                  f'<p>{e((SAYS if says else CAPTIONS)[i])}</p>{words}{signs[i]}</a></li>' for i, w in PAGES)
    return f'<section class="band hub{"" if says else " bare"}" id="process"><h2>Process</h2><ul class="three">{out}</ul></section>'
