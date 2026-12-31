#!/usr/bin/env python3
"""The process of the site: one way to Method, Stack and Systems (rows HUB and PF-36). Standard library only.

  switch(ways, here)      the words at the top of the pages of `ways`, the one the reader is on marked
  rows(ways, up, level)   the three squares, on the home and on /process/: a name, a line and a drawing in one link each.
                          On the home each has its page's id as its anchor (/#systems is an address of before)
  plates(pairs, hot)      how a project works or what it is built on, on its page (row PF-37); local(), why no file leaves

`ways` is [{"id", "name", "says", "labels"}]: site.toml [[process.way]] holds each word once, those in a drawing too
(`labels`, one pair for each plate, from the foot to the top). The three drawings are one family: one view, one plate, one
line, the words on the right and one orange part, and each is read from the foot to the top. They are computed, the same
at each build. theme.css paints them (.three, .sign) and keeps their words at 11 px or more."""
import functools
import html
import math

e = functools.partial(html.escape, quote=True)
LABELS = {"method": 5, "stack": 5, "systems": 3}   # the plates that a drawing has words for


def switch(ways, here):
    return ('<nav class="band trio" aria-label="Process">' + "".join(
        f'<a href="../{w["id"]}/"{" aria-current=" + chr(34) + "page" + chr(34) if w["id"] == here else ""}>{e(w["name"])}</a>' for w in ways) + "</nav>")


W, H = 362, 200  # the drawing's width at 390 px, so its words are as large as they are written
CX, HW, HH, T = 104, 96, 34, 8  # a plate: its middle, half its width and depth, how thick it is
FOOT = H - 6 - HH - T  # the height of the plate on the ground


def xy(u, v, y):
    """A place on a plate (u, v in 0..100) whose top is at height y, on the page."""
    return CX + (u - v) * HW / 100, y + (u + v - 100) * HH / 100


def pt(p):
    return f"{p[0]:.1f} {p[1]:.1f}"


def poly(q, y):
    return 'M' + 'L'.join(pt(xy(u, v, y)) for u, v in q) + 'Z'


def solid(q, y, t, c=''):
    """a plate of any outline (u, v in 0..100), its top at height y, t thick"""
    P = [xy(u, v, y) for u, v in q]
    l = min(P)
    r = max(P)
    o = f'<path class="p{c}" d="{poly(q,y+t)}"/>'
    o += f'<path class="w{c}" d="' + ''.join(f'M{pt(a)}L{pt(b)}l0 {t}L{a[0]:.1f} {a[1]+t:.1f}Z' for a, b in zip(P, P[1:] + P[:1])) + '"/>'
    o += f'<path class="w{c}" d="' + ''.join(poly(q, y + k) for k in range(0, t, 3)) + '"/>'
    return o + f'<path class="e" d="M{pt(l)}v{t}M{pt(r)}v{t}"/><path class="p{c}" d="{poly(q,y)}"/>'


PLATE = [(0, 0), (100, 0), (100, 100), (0, 100)]


def plate(y, c=''):
    x = CX
    return solid(PLATE, y, T, c) + f'<path class="e" d="M{x} {y+HH}v{T}"/>'


def flat(y, body):
    return f'<g transform="matrix({HW/100} {HH/100} {-HW/100} {HH/100} {CX} {y-HH})">{body}</g>'


def words(x, y, a, b):
    """What a plate is and, under it, one line on it."""
    return f'<text x="{x}" y="{y-1:.1f}" class="n">{e(a)}</text><text x="{x}" y="{y+11:.1f}" class="s">{e(b)}</text>'


def label(y, a, b, x0=None):
    x0 = CX + HW if x0 is None else x0
    return f'<path class="lead" d="M{x0:.1f} {y:.1f}H{CX+HW+14}"/>' + words(CX + HW + 19, y, a, b)


def wrap(o, top):
    return f'<svg class="sign" viewBox="0 {top} {W} {H-top}" aria-hidden="true">{o}</svg>'


def method_sign(L):
    """A hill cut in thin plates, as an architect's model: a lot of ideas at the foot, one release at the top."""
    st, N = 11, 8
    y0 = FOOT
    R = [47, 41.5, 36, 30.5, 25, 19.5, 14, 8.5]

    def blob(n):
        r = R[n]
        cx, cy = 50 - 1.3 * n, 50 - 1.9 * n
        k = 1 - n / 11
        return [
            (
                min(98, max(2, cx + r * (1 + k * (0.11 * math.sin(3 * a + 0.5 + n * 0.12) + 0.07 * math.sin(5 * a + 2.1 - n * 0.2))) * math.cos(a))),
                min(98, max(2, cy + r * (1 + k * (0.10 * math.sin(2 * a + 1.2 + n * 0.1) + 0.07 * math.sin(4 * a - n * 0.15))) * math.sin(a))),
            )
            for a in (2 * math.pi * j / 90 for j in range(90))
        ]

    B = [blob(n) for n in range(N)]
    Y = [y0 - st * (n + 1) for n in range(N)]
    o = plate(y0) + ''.join(solid(q, y, st) for q, y in zip(B, Y))
    lab = label(y0 + T / 2, *L[0])
    for k in range(1, 5):
        q, y = B[2 * k - 1], Y[2 * k - 1]
        far = max(xy(u, v, y) for u, v in q)
        ly = y0 + T / 2 - 27 * k
        x = CX + HW
        lab += f'<path class="lead" d="M{far[0]:.1f} {far[1]+st/2:.1f}L{x-4} {ly:.1f}H{x+14}"/>' + words(x + 19, ly, *L[k])
    at = lambda n, a: B[n][round(a / 4) % 90]
    A = [86, 70, 54, 40, 30, 34, 46, 58]
    way = [xy(9, 92, y0), xy(20, 94, y0)]  # the angle at which it climbs each plate; 45 is the front
    for n in range(N):
        p = at(n, A[n])
        foot = xy(*p, Y[n] + st)
        way += [foot, xy(*p, Y[n])]
        if n < N - 1:
            for f in (0.35, 0.7):
                a = A[n] + (A[n + 1] - A[n]) * f
                u = at(n, a)
                w = at(n + 1, a)
                way.append(xy(u[0] * (1 - f) + w[0] * f, u[1] * (1 - f) + w[1] * f, Y[n]))
    s = xy(50 - 1.3 * 7, 50 - 1.9 * 7, Y[-1])
    way.append(s)
    d = 'M' + pt(way[0]) + ''.join('L' + pt(p) for p in way[1:])

    def dead(a, b, y):
        a, b = xy(*a, y), xy(*b, y)
        return (
            f'<path class="i dash" d="M{pt(a)}L{pt(b)}"/><circle class="dot" cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="2.6"/><path class="i" d="M{b[0]-3:.1f} {b[1]-2.4:.1f}l6 4.8m0-4.8l-6 4.8"/>'
        )

    x = dead((60, 97), (82, 96), y0) + dead((97, 62), (97, 84), y0)
    first = way[0]
    lx = CX - HW + 5
    back = (
        f'<path class="i dash" d="M{s[0]-8:.1f} {s[1]:.1f}C{s[0]-58:.1f} {s[1]+2:.1f} {lx-3} {y0-52} {lx} {y0-9}"/><path class="fill" d="M-4-8L4-8L0 0Z" transform="translate({lx} {y0-4})"/>'
    )
    return wrap(
        o
        + x
        + back
        + f'<path class="way0" d="{d}"/><path class="way" d="{d}"/><circle class="dot hotd" cx="{first[0]:.1f}" cy="{first[1]:.1f}" r="3.6"/><path class="e" d="M{s[0]:.1f} {s[1]:.1f}v-24"/><path class="hotf" d="M{s[0]:.1f} {s[1]-24:.1f}l17 5.5l-17 5.5z"/>'
        + lab,
        34,
    )


def stack_sign(L):
    """One app taken apart: five plates."""
    o = ''
    for n, (a, b) in enumerate(L):
        y = FOOT - 27 * n
        m = ''
        o += plate(y, ' hot' if n == 2 else '')
        if n == 4:
            m = '<rect class="z" x="22" y="30" width="56" height="40" rx="7"/><rect class="z of" x="30" y="40" width="26" height="20" rx="4"/><path class="z" d="M64 40v20M71 40v20"/>'
        if n == 3:
            m = ''.join(f'<circle class="{"kf" if (x+q)%4 else "z"}" cx="{x}" cy="{q}" r="5"/>' for x, q in [(88, v) for v in (12, 30, 48, 66, 84)] + [(u, 88) for u in (70, 52, 34, 16)])
        if n == 2:
            m = ''.join(f'<rect class="ko" x="81" y="{q}" width="12" height="13" rx="{r}"/>' for q, r in ((8, 6), (26, 1), (44, 6), (62, 1), (80, 6))) + ''.join(
                f'<rect class="ko" x="{x}" y="81" width="13" height="12" rx="{r}"/>' for x, r in ((62, 1), (44, 6), (26, 1), (8, 6))
            )
        if n == 1:
            m = '<path class="z" d="M88 4l-5 7 10 7-10 7 10 7-10 7 10 7-10 7 10 7-10 7 10 7-5 5"/><path class="z" d="M4 88l7-5 7 10 7-10 7 10 7-10 7 10 7-10 7 10 7-10 5 5"/>'
        if n == 0:
            m = ''.join(f'<path class="z" d="M84 {q}l4 5 7-11"/>' for q in (14, 32, 50, 68)) + ''.join(f'<path class="z" d="M{x} 88l4 5 7-10"/>' for x in (64, 46, 28, 10))
        o += flat(y, m) + label(y + T / 2, a, b)
    return wrap(o, 4)


def systems_sign(L):
    """One component on its way: from the app that needed it, into armory, to the next apps."""
    g = 54
    yb, ym, yt = FOOT, FOOT - g, FOOT - 2 * g + 6
    o = plate(yb) + flat(
        yb,
        '<path class="z" d="M12 14h40M12 24h26M88 14v34M78 14v22"/><circle class="z" cx="40" cy="48" r="13"/><rect class="z of" x="66" y="66" width="28" height="28" rx="4"/><path class="k2" d="M71 80h18"/><circle class="kf" cx="82" cy="80" r="4"/>',
    )
    f = xy(80, 80, yb)
    t = ym + HH + T
    o += f'<path class="way" d="M{CX} {f[1]-8:.1f}V{t+7}"/><path class="hotf" d="M-5 0L5 0L0-8Z" transform="translate({CX} {t+8})"/>'
    ic = [
        '<rect class="z" x="6" y="11" width="21" height="11" rx="5.5"/>',
        '<circle class="z" cx="16.5" cy="16.5" r="8"/>',
        '<path class="z" d="M8 10h17M8 17h17M8 24h10"/>',
        '<path class="z" d="M8 17l6 7 11-14"/>',
        '<rect class="z" x="8" y="8" width="17" height="17"/>',
        '<path class="z" d="M9 25V15M16.5 25V8M24 25v-7"/>',
        '<path class="z" d="M7 11h19M7 22h19"/>',
        '<circle class="z" cx="16.5" cy="16.5" r="8"/><circle class="kf" cx="16.5" cy="16.5" r="3.5"/>',
        '<rect class="of" width="33.3" height="33.3"/><path class="k2" d="M7 16.6h19"/><circle class="kf" cx="19" cy="16.6" r="4.4"/>',
    ]
    o += plate(ym) + flat(
        ym,
        ''.join(f'<g transform="translate({33.33*(i%3):.2f} {33.33*(i//3):.2f})">{p}</g>' for i, p in enumerate(ic)) + '<path class="z" d="M33.3 0v100M66.7 0v100M0 33.3h100M0 66.7h100"/>',
    )
    c = xy(83.3, 83.3, ym)
    tops = [(-65, 'r'), (0, 's'), (65, 'd')]
    s = 31
    for dx, k in tops:
        yy = yt + s * HH / 100 + T
        o += f'<path class="way0" d="M{CX} {c[1]-4:.1f}C{CX} {ym-4} {CX+dx} {ym+4} {CX+dx} {yy+8}"/>'
    for dx, k in tops:
        yy = yt + s * HH / 100 + T
        o += f'<path class="way" d="M{CX} {c[1]-4:.1f}C{CX} {ym-4} {CX+dx} {ym+4} {CX+dx} {yy+8}"/><path class="hotf" d="M-5 0L5 0L0-8Z" transform="translate({CX+dx} {yy+9:.1f})"/>'
    for dx, k in tops:
        d = dx / 2 / HW * 100
        q = [(50 + d - s / 2, 50 - d - s / 2), (50 + d + s / 2, 50 - d - s / 2), (50 + d + s / 2, 50 - d + s / 2), (50 + d - s / 2, 50 - d + s / 2)]
        o += solid(q, yt, T) + f'<path class="e" d="M{CX+dx} {yt+s*HH/100:.1f}v{T}"/>'
        m = {
            'r': '<rect class="z of" x="-10" y="-6" width="20" height="12" rx="6"/><circle class="kf" cx="4" cy="0" r="3.4"/>',
            's': '<path class="z" d="M-11 0h22"/><rect class="z of" x="-2" y="-8" width="8" height="16"/>',
            'd': '<path class="k3" d="M-11 0h22"/><rect class="z of" x="-1" y="-5" width="10" height="10" transform="rotate(45 4 0)"/>',
        }[k]
        o += flat(yt, f'<g transform="translate({50+d} {50-d})">{m}</g>')
    lx = CX - HW + 4
    o += f'<path class="i dash" d="M{CX-65-s*.96+2:.1f} {yt+5}C{lx-6} {yt+20} {lx-6} {ym-24} {lx} {ym-10}"/><path class="fill" d="M-4-8L4-8L0 0Z" transform="translate({lx+1} {ym-4})"/>'
    return wrap(o + label(yb + T / 2, *L[0]) + label(ym + T / 2, *L[1]) + label(yt + T / 2, *L[2], CX + 65 + s * 0.96), 32)


MARKS = (   # what lies on a plate of a page of a project, one after the other from the foot
    '<rect class="z" x="70" y="24" width="24" height="30" rx="2"/><path class="z" d="M76 32h12M76 39h12M76 46h7"/>',
    '<rect class="z" x="72" y="34" width="18" height="18"/><circle class="kf" cx="88" cy="30" r="9"/>',
    '<path class="z" d="M94 22v40"/><path class="z" d="M86 24c-12 4-12 8-3 10s6 7-2 9-3 6 4 8"/>',
    "".join(f'<rect class="z" x="{x}" y="{y}" width="11" height="11"/>' for x in (68, 83) for y in (20, 35, 50)),
    '<circle class="z" cx="82" cy="40" r="13"/><circle class="kf" cx="82" cy="40" r="5"/>',
)


def said(o, top, text):
    """A drawing of a page of a project: read aloud, unlike the three of the process, whose words stand beside them too."""
    return f'<svg class="sign works" viewBox="0 {top} {W} {H-top}" role="img" aria-label="{e(text)}">{o}</svg>'


def plates(L, hot):
    """How a project works, or what it is built on (row PF-37): one plate for each pair of L, from the foot to the top, the one at `hot` in orange."""
    gap, o = 29 if len(L) > 4 else 36, ""
    for k, (a, b) in enumerate(L):
        y, on, up, mark = FOOT - gap * k, k == hot, "", MARKS[k % len(MARKS)]
        dark = " dark" if on else ""
        if k < len(L) - 1:
            up = f'<path class="way{dark}" d="M{CX} {y+HH-5}V{y-gap+HH+T+6}"/><path class="hotf{dark}" d="M-5 0L5 0L0-7Z" transform="translate({CX} {y-gap+HH+T+7})"/>'
        if on:
            mark = mark.replace('class="z"', 'class="z dark"').replace('class="kf"', 'class="ko"')
        o += plate(y, " hot" if on else "") + flat(y, mark) + up + label(y + T / 2, a, b)
    return said(o, FOOT - gap * (len(L) - 1) - HH - 4, ", then ".join(a for a, _ in L))


def local(L, text):
    """Why no file leaves (hikiteOS): the app comes down, the work is done on the computer, nothing goes up. L: the computer, the cross, the site."""
    y, yt, s = FOOT, FOOT - 92, 44
    q = [(50 - s / 2, 50 - s / 2), (50 + s / 2, 50 - s / 2), (50 + s / 2, 50 + s / 2), (50 - s / 2, 50 + s / 2)]
    edge, foot, ux = xy(50 + s / 2, 50 - s / 2, yt), yt + s * HH / 100 + T, CX + 52
    doc = lambda u, v: f'<rect class="z" x="{u-10}" y="{v-12}" width="20" height="24" rx="2"/><path class="z" d="M{u-5} {v-5}h10M{u-5} {v+1}h10M{u-5} {v+7}h6"/>'
    o = plate(y) + flat(y, doc(20, 80) + '<rect class="of" x="37" y="37" width="26" height="26" rx="3"/><path class="k2" d="M43 45h14M43 52h9"/>' + doc(80, 20) + '<path class="z" d="M31 69l5-5M64 36l5-5M36 70v-6h-6M69 37v-6h-6"/>')
    o += f'<path class="way" d="M{CX} {foot-6}V{y-20}"/><path class="hotf" d="M-6 0L6 0L0 9Z" transform="translate({CX} {y-21})"/>'
    o += f'<path class="i dash" d="M{ux} {y-24}V{y-46}"/><path class="hot2" d="M{ux-6} {y-61}l12 12m0-12l-12 12"/>'
    o += solid(q, yt, T) + f'<path class="e" d="M{CX} {yt+s*HH/100:.1f}v{T}"/>' + flat(yt, '<circle class="z" cx="50" cy="50" r="13"/><path class="z" d="M37 50h26M50 37c-9 8-9 18 0 26M50 37c9 8 9 18 0 26"/>')
    o += label(yt + T / 2, *L[2], edge[0]) + f'<path class="lead" d="M{ux+10} {y-55}H{CX+HW+14}"/>' + words(CX + HW + 19, y - 55, *L[1]) + label(y + T / 2, *L[0])
    return said(o, yt - 24, text)


SIGNS = {"method": method_sign, "stack": stack_sign, "systems": systems_sign}


def rows(ways, up, level):
    return '<ul class="three">' + "".join(
        f'<li{"" if up else f" id={chr(34)}{w["id"]}{chr(34)}"}><a href="{up}{w["id"]}/"><h{level}>{e(w["name"])}</h{level}><p>{e(w["says"])}</p>{SIGNS[w["id"]](w["labels"])}</a></li>'
        for w in ways) + "</ul>"
