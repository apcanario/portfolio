#!/usr/bin/env python3
"""Diagrams for the portfolio (row C2, PLAN §5): a project declares a diagram as JSON in diagrams/<name>.json and
build.py calls render(name, data) for each ```diagram block of its case.md. The result is inline SVG, styled only by
the diagram section of design/theme.css (classes, no colour in any attribute), drawn at build time, the same bytes for
the same data.

Started from Academy's kit/viz.py (apcanario/learning, 27 Nov 2026): sitemap (the row-and-stack tree, stack_from),
decision (the tidy tree, each subtree packed against its neighbour level by level), states (_gridflow: rows of boxes,
transitions in the gaps and in lanes between rows), system (from swimlanes: lanes, steps, links routed in channels),
flow (wrapped, measured boxes), timeline and compare (bars against a shared maximum, a phone drawing with the label
above its bar), and its phone rule: a second drawing as wide as a phone's frame, shown below 768 px in place of the
wide one, so a diagram on a phone is read without scrolling where its kind allows. `loop` is new here. Changed for
this theme: one face (Space Mono) for every label, measured as a fixed-width face; hard edges (no rx); one ink, one
quiet tone, orange only as the accent (arrowheads, the peak bar, numbers on their --hi plate); no tones.

The kinds and their data (docs/CONTRACT.md):

  sitemap    {"root": {"label", "note"?, "state"?: live|planned|cut, "children"?: [...]}}
  decision   {"tree": {"ask", "yes": node, "no": node}}       a node is another question or {"end", "note"?}
  loop       {"roles": [{"who", "job"}]}                      in order; the last hands back to the first
  flow       {"steps": [{"label", "note"?, "branches"?: [{"label", "when"?, "note"?}]}]}
  system     {"lanes": [{"name", "nodes": [{"id", "label"}]}], "edges": [{"from", "to", "label"?}]}
  states     {"states": [{"id", "label"}], "moves": [{"from", "to", "on"}]}
  timeline   {"events": [{"at", "text"}]}
  compare    {"rows": [{"label", "value", "note"?}]}          numbers: bars to scale; any text value: a ruled table

Every diagram also carries "caption" and "source"; a diagram without either stops the build (VizError names it).

Row R6 adds two drawings that no file of diagrams/ holds: render(name, loop, "brief") draws the loop as a chain
(svg.viz-chain: the roles' who left to right, wrapping, the first an orange block, the return to the first), at most
CHAIN_MAX_H units tall on the five folders; render_verdicts(decisions) draws case.toml's [[decisions]] as one bar
(svg.viz-verdicts). build.timeline_diagram feeds case.toml's [[timeline]] to the timeline kind.

Every word a diagram draws is read from its data: a label, a note, a value as written, a state, or one of UI_WORDS
(the yes and no of a decision branch, which are the data's own keys; the order number of a role or a step). Text is
drawn at 11 px or more (MIN_TEXT) and shown as written (the theme transforms no diagram text). It is measured per
character (Space Mono's advance is 0.612 em, MONO adds a margin for a fallback face; a wide East Asian or emoji
character counts WIDE_EM, a combining mark or joiner nothing) and wrapped to its box; boxes grow to their text, so
no label is clipped. A word too long for its box is broken between characters (never hyphenated, so every line is a
piece of the data). A key a kind does not read stops the build, naming it.

Each diagram is one or two <svg class="viz viz-<kind> viz-n|viz-w|viz-1"> with role="img", an aria-label and a
<title> from the caption and a <desc> with its text in reading order. viz-n is the phone drawing (NARROW units, shown
below 768 px), viz-w the wide one (WIDE units or wider, shown from 768 px), viz-1 a single drawing for both. 1 unit
draws as 1 px (width and height are set), so text keeps its size and a drawing wider than its frame scrolls inside it.

Standard library only.
"""
import html
import itertools
import json
import re
import unicodedata

WIDE = 700        # the wide drawing, in units (px); a tree that needs more widens and its frame scrolls
NARROW = 328      # the phone drawing: the frame of a figure on a 360 px phone is 332 px (14 px gutters); 4 px spare
BRIEF_W = 288     # the brief's compact drawing: the frame of the brief's figure on a 320 px phone is 292 px; 4 px spare
TIMELINE_N = 288  # the timeline's phone drawing: whole in the frame from 320 px; theme.css scales it up to its frame
RING_W = 920      # row X31: the method page's loop as a ring of two columns; the frame of /method/'s figure is 944 px
                  # at 1024, so 1 unit is at least 1 px wherever it shows (theme.css: from 1024 px, scaled to its band)
# The brief's compact drawing (render(..., mode="brief"), row R4 fix): per kind, the one field of each item it draws
# (the step's name); every other field (a job, a note) stays on the deep page's full drawing. A kind not named here
# has no compact drawing: in brief mode it draws its phone drawing alone.
BRIEF_FIELDS = {"loop": ("roles", "who"), "flow": ("steps", "label")}
MODES = ("full", "brief", "method")
MONO = 0.62       # Space Mono advance in em (0.612), rounded up so a fallback mono face still fits
BASE = 0.36       # a mono baseline below the middle of its line, in em (Academy's _BASE for Space Mono)

STATES = ("live", "planned", "cut")
ORDINALS = tuple(f"{n:02d}" for n in range(1, 100))
UI_WORDS = frozenset(("yes", "no") + ORDINALS)   # the only words a diagram draws that are not a value of its data
KINDS_DOC = ("sitemap", "decision", "loop", "flow", "system", "states", "timeline", "compare")

# text roles: (class, size px, letter-spacing em, line height). Nothing is drawn under 11 px (MIN_TEXT): 1 unit is 1 px.
MIN_TEXT = 11
R_LABEL = ("t-label", 12, 0.0, 15)
R_NOTE = ("t-note", 11, 0.0, 14)
R_BODY = ("t-body", 11, 0.0, 14.5)
R_TAG = ("t-tag", 11, 0.06, 13.5)
R_NUM = ("t-num", 11, 0.04, 14)
R_LINK = ("t-link", 11, 0.0, 13.5)
R_ON = ("t-on", 12, 0.0, 15)
R_ONNOTE = ("t-onnote", 11, 0.0, 14)
R_LEAD = ("t-lead", 12, 0.0, 15)     # a name on its orange block (the chain's first role, the needs-work count)
ROLES = (R_LABEL, R_NOTE, R_BODY, R_TAG, R_NUM, R_LINK, R_ON, R_ONNOTE, R_LEAD)
# Row R6 (PLAN §5): the brief's loop is a chain at most CHAIN_MAX_H units tall at BRIEF_W wide (tests, verify.py rule
# diagram); the verdict bar is drawn from case.toml's [[decisions]], one segment per decision, held first.
CHAIN_MAX_H = 260
VERDICTS = ("held", "needs work")
WIDE_EM = 1.1     # a wide (East Asian W/F) or emoji character, drawn by a fallback face: about 1 em, with a margin


class VizError(ValueError):
    pass


def fail(where, msg):
    raise VizError(f"diagram {where}: {msg}")


def esc(s):
    return html.escape(str(s), quote=True)


def n(v):
    """A coordinate with one decimal, never -0.0."""
    s = f"{v:.1f}"
    return "0.0" if s == "-0.0" else s


def char_em(c):
    """The advance of one character in em: a combining mark, a joiner or a variation selector 0; a wide (East Asian
    Width W or F) or emoji character WIDE_EM; anything else Space Mono's advance (MONO)."""
    if unicodedata.combining(c) or unicodedata.category(c) in ("Mn", "Me", "Cf"):
        return 0.0
    o = ord(c)
    if unicodedata.east_asian_width(c) in ("W", "F") or 0x1F000 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF:
        return WIDE_EM
    return MONO


def tw(s, role):
    """The width of s in px: each character's advance, plus the role's letter-spacing on every drawn character."""
    _, size, ls, _ = role
    return sum(char_em(c) + (ls if char_em(c) else 0) for c in str(s)) * size


def _pieces(word):
    """A word cut after each hyphen run: the places a line may break inside a word without breaking a letter."""
    return re.findall(r"[^-]*-+|[^-]+", word) or [word]


def _chars(piece, role, px):
    """A piece too wide for px, cut between characters (a combining mark stays with its base)."""
    out, cur = [], ""
    for c in piece:
        if cur and char_em(c) and tw(cur + c, role) > px:
            out.append(cur)
            cur = c
        else:
            cur += c
    return out + ([cur] if cur else [])


def wrap(s, role, px):
    """Lines of s no wider than px, measured per character: at spaces, else after a hyphen, else between characters
    (never hyphenated, so every line is a piece of s)."""
    words = str(s).split()
    lines, cur = [], ""
    for w in words:
        for k, p in enumerate(_pieces(w)):
            sep = " " if (k == 0 and cur) else ""
            if tw(cur + sep + p, role) <= px:
                cur += sep + p
                continue
            if cur:
                lines.append(cur)
                cur = ""
            for q in _chars(p, role, px):
                if cur:
                    lines.append(cur)
                cur = q
    if cur:
        lines.append(cur)
    return lines


def balanced(s, role, px):
    """Academy's H-2: the same number of lines at the narrowest width that keeps it, so a wrap ends on a fair line."""
    lines = wrap(s, role, px)
    if len(lines) < 2:
        return lines
    step = role[1] * MONO
    longest = max(tw(w, role) for w in str(s).split())
    while px - step >= longest and len(wrap(s, role, px - step)) == len(lines):
        px -= step
    return wrap(s, role, px)


def width(lines, role):
    return max((tw(ln, role) for ln in lines), default=0)


def text(lines, role, x, top, anchor="start"):
    cls, size, _, lh = role
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    return "".join(f'<text class="{cls}" x="{n(x)}" y="{n(top + lh / 2 + size * BASE + i * lh)}"{a}>{esc(ln)}</text>'
                   for i, ln in enumerate(lines))


def box(inner, rect):
    """A box and the text inside it: one <g class="box">, the box first (the Playwright check keeps text inside it)."""
    return f'<g class="box">{rect}{inner}</g>'


def rect(cls, x, y, w, h):
    return f'<rect class="{cls}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"/>'


def wire(pts, cls="wire"):
    pts = _dedupe(pts)
    return f'<path class="{cls}" d="M' + " L".join(f"{n(x)},{n(y)}" for x, y in pts) + '"/>'


def _dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(out[-1][0] - p[0]) > 0.05 or abs(out[-1][1] - p[1]) > 0.05:
            out.append(p)
    return out


def arrow(pts):
    """A wire whose last point is the tip of an orange head; the wire stops under the head (Academy's _arrow)."""
    pts = _dedupe(pts)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    L = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    bx, by = x2 - ux * 7, y2 - uy * 7
    return (wire(list(pts[:-1]) + [(bx, by)]) +
            f'<path class="head" d="M{n(x2)},{n(y2)} L{n(bx - uy * 4)},{n(by + ux * 4)} L{n(bx + uy * 4)},{n(by - ux * 4)} Z"/>')


def plate(lines, role, cx, cy, lo, hi):
    """A connector's label on a ground plate centred on (cx, cy), kept inside [lo, hi]."""
    lh = role[3]
    w, h = width(lines, role) + 8, len(lines) * lh + 4
    x = max(lo, min(cx - w / 2, hi - w))
    return box(text(lines, role, x + w / 2, cy - h / 2 + 2, "middle"), rect("plate", x, cy - h / 2, w, h))


def num(label, x, top):
    """An order number on its --hi plate: orange text on dark, an orange block behind off-black text on light."""
    w = tw(label, R_NUM) + 6
    return box(text([label], R_NUM, x + 3, top), rect("num-bg", x, top, w, R_NUM[3])), w


def svg(kind, which, w, h, body, d, desc=None):
    return (f'<svg class="viz viz-{kind} {which}" viewBox="0 0 {n(w)} {n(h)}" width="{n(w)}" height="{n(h)}" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(d["caption"])}">'
            f'<title>{esc(d["caption"])}</title><desc>{esc(said(d) if desc is None else desc)}</desc>{body}</svg>')


def said(d):
    """The diagram's words in reading order, for the desc: every string of its data but the ids and the frame."""
    out = []

    def walk(v, key=None):
        if isinstance(v, dict):
            for k, x in v.items():
                if k not in ("kind", "caption", "source", "id", "from", "to"):
                    walk(x, k)
        elif isinstance(v, list):
            for x in v:
                walk(x, key)
        elif isinstance(v, (str, int, float)) and not isinstance(v, bool):
            out.append(f"{key}: {v}" if key in ("yes", "no") else str(v))
    walk(d)
    return ". ".join(s for s in out if s)


def need(o, key, where, kind=str):
    v = o.get(key) if isinstance(o, dict) else None
    if kind is str and (not isinstance(v, str) or not v.strip()):
        fail(where, f'needs a "{key}" (text): {json.dumps(o, ensure_ascii=False)[:90]}')
    if kind is list and not isinstance(v, list):
        fail(where, f'needs a "{key}" list: {json.dumps(o, ensure_ascii=False)[:90]}')
    return v


def opt(o, key, where):
    v = o.get(key)
    if v is None:
        return ""
    if not isinstance(v, str):
        fail(where, f'"{key}" must be text: {json.dumps(o, ensure_ascii=False)[:90]}')
    return v


FRAME_KEYS = ("kind", "caption", "source")
TOP_KEYS = {"sitemap": ("root",), "decision": ("tree",), "loop": ("roles",), "flow": ("steps",),
            "system": ("lanes", "edges"), "states": ("states", "moves"), "timeline": ("events",), "compare": ("rows",)}


def only(o, allowed, where, what):
    """Stop on a key the kind does not read: a misspelt or misplaced key would otherwise be dropped without a word."""
    if not isinstance(o, dict):
        fail(where, f"{what} must be an object: {json.dumps(o, ensure_ascii=False)[:90]}")
    extra = [k for k in o if k not in allowed]
    if extra:
        fail(where, f'unknown key {extra[0]!r} in {what}; it takes {", ".join(allowed)}')


# ---------------------------------------------------------------- trees (sitemap, and decision on a phone)

def tree_body(root, stack_from, Wd, NW, IND=20, heads=False):
    """Academy's _sitemap_body. root: {"_spec": fn(NW) -> (h, draw(bx, by) -> svg), "children": [...]}. From depth
    stack_from children stack under their parent on a spine, indented IND; above it they sit in rows that wrap with a
    trunk in a left gutter. Returns (body, width, height); the width grows past Wd when the tree needs it."""
    GX, GY, SG, G = 14, 36, 10, 16

    def prep(t):
        t["_h"], t["_draw"] = t["_spec"](NW)
        for c in t["children"]:
            prep(c)

    def measure(t, depth, avail):
        kids = t["children"]
        t["_mode"] = None
        if not kids:
            t["_w"], t["_bh"] = NW, t["_h"]
            return
        if depth + 1 >= stack_from:
            t["_mode"] = "stack"
            for c in kids:
                measure(c, depth + 1, avail - IND)
            t["_w"] = max(NW, IND + max(c["_w"] for c in kids))
            t["_bh"] = t["_h"] + sum(SG + c["_bh"] for c in kids)
            return
        t["_mode"] = "rows"
        for c in kids:
            measure(c, depth + 1, avail)
        lim = avail
        if sum(c["_w"] for c in kids) + GX * (len(kids) - 1) > avail:
            for c in kids:
                measure(c, depth + 1, avail - G)
            lim = avail - G
        rows, cur, cw = [], [], 0
        for c in kids:
            add = c["_w"] + (GX if cur else 0)
            if cur and cw + add > lim:
                rows.append(cur)
                cur, cw = [c], c["_w"]
            else:
                cur.append(c)
                cw += add
        rows.append(cur)
        t["_rows"], t["_wrap"] = rows, len(rows) > 1
        t["_roww"] = [sum(c["_w"] for c in r) + GX * (len(r) - 1) for r in rows]
        t["_w"] = max(NW, (G if t["_wrap"] else 0) + max(t["_roww"]))
        t["_bh"] = t["_h"] + GY + sum(max(c["_bh"] for c in r) for r in rows) + GY * (len(rows) - 1)

    def boxx(t, x):
        return x + (t["_w"] - NW) / 2 if t["_mode"] == "rows" else x

    def join(pts):
        return arrow(pts) if heads else wire(pts)

    def draw(t, x, y):
        bx = boxx(t, x)
        lines, boxes = "", t["_draw"](bx, y)
        kids = t["children"]
        if not kids:
            return lines, boxes
        bottom = y + t["_h"]
        if t["_mode"] == "stack":
            sx, cy, last = bx + IND / 2, bottom + SG, bottom
            for c in kids:
                l2, b2 = draw(c, bx + IND, cy)
                last = cy + min(c["_h"] / 2, 18)
                lines += l2 + join([(sx, last), (bx + IND, last)])
                boxes += b2
                cy += c["_bh"] + SG
            return wire([(sx, bottom), (sx, last)]) + lines, boxes
        pcx, gut, ry, buses = bx + NW / 2, (G if t["_wrap"] else 0), bottom + GY, []
        for r, rw in zip(t["_rows"], t["_roww"]):
            rx, bus, cxs = x + gut + (t["_w"] - gut - rw) / 2, ry - GY / 2, []
            for c in r:
                l2, b2 = draw(c, rx, ry)
                ccx = boxx(c, rx) + NW / 2
                cxs.append(ccx)
                lines += l2 + join([(ccx, bus), (ccx, ry)])
                boxes += b2
                rx += c["_w"] + GX
            buses.append((bus, cxs))
            ry += max(c["_bh"] for c in r) + GY
        if not t["_wrap"]:
            bus, cxs = buses[0]
            lines += wire([(pcx, bottom), (pcx, bus)]) + wire([(min(cxs + [pcx]), bus), (max(cxs + [pcx]), bus)])
        else:
            tx = x + G / 2
            lines += wire([(pcx, bottom), (pcx, buses[0][0]), (tx, buses[0][0]), (tx, buses[-1][0])])
            for k, (bus, cxs) in enumerate(buses):
                lines += wire([(tx, bus), (max(cxs + ([pcx] if k == 0 else [])), bus)])
        return lines, boxes

    prep(root)
    measure(root, 0, Wd - 16)
    W = max(Wd, root["_w"] + 16)
    lines, boxes = draw(root, (W - root["_w"]) / 2, 8)
    return lines + boxes, W, 8 + root["_bh"] + 8


def depth_of(t):
    return 1 + max((depth_of(c) for c in t["children"]), default=-1)


def stacked(root, Wd, heads=False, MINW=150):
    """A tree stacked from its first level, for a phone: the indent shrinks for a deep tree before the boxes do, and
    below MINW the drawing widens and scrolls."""
    dp = depth_of(root)
    IND = 20
    if dp and Wd - 16 - IND * dp < MINW:
        IND = max(10, (Wd - 16 - MINW) // dp)
    NW = max(MINW, Wd - 16 - IND * dp)
    return tree_body(root, 1, Wd, NW, IND, heads)


def sitemap_node(t, where, path="root"):
    only(t, ("label", "note", "state", "children"), where, f"the page {path}")
    label = need(t, "label", f"{where} {path}")
    note = opt(t, "note", where)
    state = t.get("state")
    if state is not None and state not in STATES:
        fail(where, f'{label!r} has the state {state!r}; a state is one of {", ".join(STATES)}')
    kids = t.get("children") or []
    if not isinstance(kids, list):
        fail(where, f'the children of {label!r} must be a list')

    def spec(NW):
        TXT = NW - 16
        tag = wrap(state, R_TAG, TXT) if state and state != "live" else []
        lab = wrap(label, R_LABEL, TXT)
        nt = wrap(note, R_NOTE, TXT)
        h = 8 + len(tag) * R_TAG[3] + (2 if tag else 0) + len(lab) * R_LABEL[3] + (len(nt) * R_NOTE[3] + 2 if nt else 0) + 8
        cls = "node" + ("" if not state or state == "live" else " dash") + (" cut" if state == "cut" else "")

        def draw(bx, by):
            s, yy = "", by + 8
            if tag:
                s += text(tag, R_TAG, bx + 8, yy)
                yy += len(tag) * R_TAG[3] + 2
            s += text(lab, R_LABEL, bx + 8, yy)
            yy += len(lab) * R_LABEL[3]
            if nt:
                s += text(nt, R_NOTE, bx + 8, yy + 2)
            return box(s, rect(cls, bx, by, NW, h))
        return h, draw
    return {"_spec": spec, "children": [sitemap_node(c, where, f"{path} > {label}") for c in kids]}


def sitemap(d, where):
    if not isinstance(d.get("root"), dict):
        fail(where, 'needs a "root" node')
    root = d["root"]
    wb, ww, wh = tree_body(sitemap_node(root, where), 2, WIDE, 150)
    nb, nw, nh = stacked(sitemap_node(root, where), NARROW)
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


# ---------------------------------------------------------------- decision

def decision_tree(t, where, path="tree"):
    """{"ask", "yes", "no"} or {"end", "note"?} -> Academy's shape: {"q"|"outcome", "note", "branches": [(label, node)]}."""
    if not isinstance(t, dict):
        fail(where, f"{path}: a branch must lead to a question or an end, got {t!r}")
    if "end" in t:
        only(t, ("end", "note"), where, f"the end {path}")
        return {"outcome": need(t, "end", f"{where} {path}"), "note": opt(t, "note", where), "branches": []}
    only(t, ("ask", "note", "yes", "no"), where, f"the question {path}")
    ask = need(t, "ask", f"{where} {path}")
    keys = [k for k in t if k in ("yes", "no")]
    if keys != [k for k in t if k not in ("ask", "note")] or sorted(keys) != ["no", "yes"]:
        fail(where, f"{path}: the question {ask!r} needs a yes and a no branch and nothing else")
    return {"q": ask, "note": opt(t, "note", where),
            "branches": [(k, decision_tree(t[k], where, f"{path}.{k}")) for k in keys]}


def _decision_lines(t, NW, fit=wrap):
    TXT = NW - 16
    if "outcome" in t:
        return fit(t["outcome"], R_ON, TXT), fit(t["note"], R_ONNOTE, TXT)
    return fit(t["q"], R_LABEL, TXT), fit(t["note"], R_NOTE, TXT)


def decision_wide(root):
    """Academy's decision: question boxes, a labelled arrow per branch, outcomes as solid boxes; branches keep their
    order left to right and each subtree is packed against its neighbour depth by depth."""
    NW, GX = 150, 18

    def prep(t, depth):
        t["_d"] = depth
        lab, note = _decision_lines(t, NW, balanced)   # centred lines: Academy's H-2, no word left alone
        t["_lab"], t["_note"] = lab, note
        role = R_ON if "outcome" in t else R_LABEL
        nrole = R_ONNOTE if "outcome" in t else R_NOTE
        t["_h"] = 16 + len(lab) * role[3] + (len(note) * nrole[3] + 4 if note else 0)
        for _, c in t["branches"]:
            prep(c, depth + 1)

    def lay(t):
        if not t["branches"]:
            return {0: (0.0, 0.0)}
        acc, offs = None, []
        for _, c in t["branches"]:
            cont = lay(c)
            shift = 0.0 if acc is None else max(acc[k][1] - cont[k][0] + NW + GX for k in cont if k in acc)
            offs.append(shift)
            moved = {k: (lo + shift, hi + shift) for k, (lo, hi) in cont.items()}
            if acc is None:
                acc = moved
            else:
                for k, v in moved.items():
                    acc[k] = (min(acc[k][0], v[0]), max(acc[k][1], v[1])) if k in acc else v
        mid = (offs[0] + offs[-1]) / 2
        t["_offs"] = [o - mid for o in offs]
        out = {0: (0.0, 0.0)}
        for k in sorted(acc):
            out[k + 1] = (acc[k][0] - mid, acc[k][1] - mid)
        return out

    def place(t, cx):
        t["_cx"] = cx
        for (_, c), o in zip(t["branches"], t.get("_offs", [])):
            place(c, cx + o)

    prep(root, 0)
    cont = lay(root)
    lo, hi = min(v[0] for v in cont.values()), max(v[1] for v in cont.values())
    place(root, -lo + NW / 2)
    span = hi - lo + NW
    levels, gaps = {}, {}

    def walk(t):
        levels[t["_d"]] = max(levels.get(t["_d"], 0), t["_h"])
        if t["branches"]:
            gaps[t["_d"]] = 50
        for _, c in t["branches"]:
            walk(c)
    walk(root)
    tops, y = {}, 8
    for k in sorted(levels):
        tops[k] = y
        y += levels[k] + gaps.get(k, 0)
    Wd = max(WIDE, span + 16)
    x0 = (Wd - span - 16) / 2 + 8
    body, links = [], []

    def draw(t):
        cx, top = x0 + t["_cx"], tops[t["_d"]]
        leaf = "outcome" in t
        role, nrole = (R_ON, R_ONNOTE) if leaf else (R_LABEL, R_NOTE)
        inner = text(t["_lab"], role, cx, top + 8, "middle")
        if t["_note"]:
            inner += text(t["_note"], nrole, cx, top + 8 + len(t["_lab"]) * role[3] + 4, "middle")
        body.append(box(inner, rect("solid" if leaf else "node", cx - NW / 2, top, NW, t["_h"])))
        if leaf:
            return
        bus = top + levels[t["_d"]] + 14
        for label, c in t["branches"]:
            ccx, ctop = x0 + c["_cx"], tops[c["_d"]]
            pts = [(cx, top + t["_h"]), (cx, bus), (ccx, bus), (ccx, ctop)] if abs(ccx - cx) > 0.5 else [(cx, top + t["_h"]), (cx, ctop)]
            links.append(arrow(pts))
            links.append(plate([label], R_TAG, ccx, (bus + ctop - 7) / 2 + 1, 4, Wd - 4))
            draw(c)
    draw(root)
    return Wd, y - gaps.get(max(levels), 0) + 8, "".join(links) + "".join(body)


def decision_phone(t):
    """The phone rule for a decision: the tree stacked, each answer a tag at the top of the box it leads to."""
    def node(t, answer):
        def spec(NW):
            lab, note = _decision_lines(t, NW)
            leaf = "outcome" in t
            role, nrole = (R_ON, R_ONNOTE) if leaf else (R_LABEL, R_NOTE)
            tag = [answer] if answer else []
            h = 8 + (R_TAG[3] + 2 if tag else 0) + len(lab) * role[3] + (len(note) * nrole[3] + 2 if note else 0) + 8

            def draw(bx, by):
                s, yy = "", by + 8
                if tag:
                    s += text(tag, ("t-ontag" if leaf else "t-tag",) + R_TAG[1:], bx + 8, yy)
                    yy += R_TAG[3] + 2
                s += text(lab, role, bx + 8, yy)
                yy += len(lab) * role[3]
                if note:
                    s += text(note, nrole, bx + 8, yy + 2)
                return box(s, rect("solid" if leaf else "node", bx, by, NW, h))
            return h, draw
        return {"_spec": spec, "children": [node(c, a) for a, c in t["branches"]]}
    return stacked(node(t, None), NARROW, heads=True)


def decision(d, where):
    if not isinstance(d.get("tree"), dict):
        fail(where, 'needs a "tree"')
    nb, nw, nh = decision_phone(decision_tree(d["tree"], where))
    ww, wh, wb = decision_wide(decision_tree(d["tree"], where))
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


# ---------------------------------------------------------------- loop

def loop_draw(roles, Wd, side):
    """Roles in order, top to bottom, each with its order number, who and job; an arrow from each to the next and a
    return on the right from the last to the first. side: who and job side by side (wide) or job under who (phone)."""
    RAIL = 26
    BW = min(Wd - 16 - RAIL, 600)
    x = 8 + (Wd - 16 - RAIL - BW) / 2
    nw = tw("00", R_NUM) + 6
    who_w = min(170, max(tw(r["who"], R_LABEL) for r in roles)) if side else 0
    rows, y, GAP = [], 8, 20
    for k, r in enumerate(roles):
        lab = ORDINALS[k] if k < len(ORDINALS) else str(k + 1)
        if side:
            who = wrap(r["who"], R_LABEL, who_w)
            job = wrap(r["job"], R_BODY, BW - 8 - nw - 10 - who_w - 14 - 8)
            h = 16 + max(len(who) * R_LABEL[3], len(job) * R_BODY[3], R_NUM[3])
        else:
            who = wrap(r["who"], R_LABEL, BW - 8 - nw - 8 - 8)
            job = wrap(r["job"], R_BODY, BW - 16)
            h = 16 + max(len(who) * R_LABEL[3], R_NUM[3]) + 4 + len(job) * R_BODY[3]
        rows.append((lab, who, job, y, h))
        y += h + GAP
    body = []
    for k, (lab, who, job, top, h) in enumerate(rows):
        plate_svg, _ = num(lab, x + 8, top + 8)
        inner = plate_svg + text(who, R_LABEL, x + 8 + nw + 8, top + 8)
        if side:
            inner += text(job, R_BODY, x + 8 + nw + 10 + who_w + 14, top + 8)
        else:
            inner += text(job, R_BODY, x + 8, top + 8 + max(len(who) * R_LABEL[3], R_NUM[3]) + 4)
        body.append(box(inner, rect("node", x, top, BW, h)))
        if k + 1 < len(rows):
            body.append(arrow([(x + BW / 2, top + h), (x + BW / 2, rows[k + 1][3])]))
    if len(rows) > 1:
        lt, lh = rows[-1][3], rows[-1][4]
        ft, fh = rows[0][3], rows[0][4]
        rx = x + BW + RAIL - 8
        body.append(arrow([(x + BW, lt + lh / 2), (rx, lt + lh / 2), (rx, ft + fh / 2), (x + BW, ft + fh / 2)]))
    return Wd, y - GAP + 8, "".join(body)


def loop(d, where):
    roles = need(d, "roles", where, list)
    if not roles:
        fail(where, "a loop needs roles")
    for r in roles:
        only(r, ("who", "job"), where, "a role")
        need(r, "who", where), need(r, "job", where)
    nw, nh, nb = loop_draw(roles, NARROW, False)
    ww, wh, wb = loop_draw(roles, WIDE, True)
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


def ring_draw(roles, Wd=RING_W):
    """Row X31: the loop as a ring, for the method page's band, which is wider than the column of loop_draw. The roles
    in two columns of boxes: the first half down the left, the rest up the right, so the order runs round: an arrow
    down from each left box to the next, across from the left foot to the right foot, up the right column, and the
    return across the top from the last role to the first (with an odd count the right column is a box short at the
    top, and the return climbs to the first row before it turns). Each box: order number and who, the job under them.
    Every box of a row is as tall as the row's tallest. None for fewer than two roles (no ring to draw)."""
    if len(roles) < 2:
        return None
    G, GAP = 56, 24
    BW = (Wd - 16 - G) / 2
    xs = (8, 8 + BW + G)
    nw = tw("00", R_NUM) + 6
    rows = (len(roles) + 1) // 2
    place = []                                   # (column, row) of each role, in order
    for k in range(len(roles)):
        place.append((0, k) if k < rows else (1, rows - 1 - (k - rows)))
    lines = []
    for r in roles:
        who = wrap(r["who"], R_LABEL, BW - 8 - nw - 8 - 8)
        job = wrap(r["job"], R_BODY, BW - 16)
        lines.append((who, job, 16 + max(len(who) * R_LABEL[3], R_NUM[3]) + 4 + len(job) * R_BODY[3]))
    heights = [max(lines[k][2] for k in range(len(roles)) if place[k][1] == row) for row in range(rows)]
    tops, y = [], 8
    for h in heights:
        tops.append(y)
        y += h + GAP
    body = []
    for k, r in enumerate(roles):
        col, row = place[k]
        x, top, h = xs[col], tops[row], heights[row]
        who, job, _ = lines[k]
        lab = ORDINALS[k] if k < len(ORDINALS) else str(k + 1)
        plate_svg, _ = num(lab, x + 8, top + 8)
        inner = (plate_svg + text(who, R_LABEL, x + 8 + nw + 8, top + 8) +
                 text(job, R_BODY, x + 8, top + 8 + max(len(who) * R_LABEL[3], R_NUM[3]) + 4))
        body.append(box(inner, rect("node", x, top, BW, h)))
    mid = lambda row, f=0.5: tops[row] + heights[row] * f
    one = rows == 1                              # two roles side by side: out and back on two levels of the row
    for k in range(len(roles) - 1):
        (c1, r1), (c2, r2) = place[k], place[k + 1]
        if c1 == c2 == 0:
            cx = xs[0] + BW / 2
            body.append(arrow([(cx, tops[r1] + heights[r1]), (cx, tops[r2])]))
        elif c1 == c2 == 1:
            cx = xs[1] + BW / 2
            body.append(arrow([(cx, tops[r1]), (cx, tops[r2] + heights[r2])]))
        else:
            yy = mid(r1, 1 / 3 if one else 0.5)
            body.append(arrow([(xs[0] + BW, yy), (xs[1], yy)]))
    c, r = place[-1]
    if r == 0:
        yy = mid(0, 2 / 3 if one else 0.5)
        body.append(arrow([(xs[1], yy), (xs[0] + BW, yy)]))
    else:
        cx = xs[1] + BW / 2
        body.append(arrow([(cx, tops[r]), (cx, mid(0)), (xs[0] + BW, mid(0))]))
    return Wd, y - GAP + 8, "".join(body)


# ---------------------------------------------------------------- the brief's compact drawing

def compact_draw(names, Wd, loop_back):
    """The brief's compact drawing of a flow: one box per item, its order number and its name (no other field), top
    to bottom, an arrow from each to the next; with loop_back, a return on the right from the last to the first. Wd
    units wide (BRIEF_W: it fits the brief's frame from a 320 px phone), so it never scrolls."""
    RAIL = 26 if loop_back else 0
    BW = Wd - 16 - RAIL
    x = 8
    nw = tw("00", R_NUM) + 6
    rows, y, GAP, PADV = [], 8, 14, 5
    for k, name in enumerate(names):
        lab = ORDINALS[k] if k < len(ORDINALS) else str(k + 1)
        lines = wrap(name, R_LABEL, BW - 8 - nw - 8 - 8)
        h = 2 * PADV + max(len(lines) * R_LABEL[3], R_NUM[3])
        rows.append((lab, lines, y, h))
        y += h + GAP
    body = []
    for k, (lab, lines, top, h) in enumerate(rows):
        plate_svg, _ = num(lab, x + 8, top + PADV + (R_LABEL[3] - R_NUM[3]) / 2)
        body.append(box(plate_svg + text(lines, R_LABEL, x + 8 + nw + 8, top + PADV), rect("node", x, top, BW, h)))
        if k + 1 < len(rows):
            body.append(arrow([(x + BW / 2, top + h), (x + BW / 2, rows[k + 1][2])]))
    if loop_back and len(rows) > 1:
        lt, lh = rows[-1][2], rows[-1][3]
        ft, fh = rows[0][2], rows[0][3]
        rx = x + BW + RAIL - 8
        body.append(arrow([(x + BW, lt + lh / 2), (rx, lt + lh / 2), (rx, ft + fh / 2), (x + BW, ft + fh / 2)]))
    return Wd, y - GAP + 8, "".join(body)


# The chain (row R6): the loop's roles by name, left to right, wrapping to as many rows as it needs; an arrow between
# each pair (across a row, and from the end of a row down to the start of the next) and the return from the last to
# the first, down past the last row, up a rail on the left and into the first box from its left. The first role is
# the orange block. Each name is wrapped inside its box at the widest text width that gives the shortest drawing
# (ties: the fewest lines), so a long name takes two or three lines rather than a row of its own; no name is cut.
CHAIN_X0 = 18     # the first box's left edge: the rail runs at CHAIN_RAIL, the return's arrow has the rest
CHAIN_RAIL = 5
CHAIN_PADX, CHAIN_PADV = 8, 5
CHAIN_GX, CHAIN_GY = 20, 22    # between two boxes of a row (an arrow), between two rows (the turn)
CHAIN_FOOT = 14                # under the last row: the return's run to the rail


def _chain_rows(names, Wd, mw):
    """[(row: [(lines, w)], h)] with each name wrapped to mw, packed greedily into rows Wd units wide."""
    avail = Wd - CHAIN_X0 - 4
    rows, cur, x = [], [], 0
    for name in names:
        lines = balanced(name, R_LABEL, mw)
        w = width(lines, R_LABEL) + 2 * CHAIN_PADX
        if cur and x + CHAIN_GX + w > avail:
            rows.append(cur)
            cur, x = [], 0
        x += (CHAIN_GX if cur else 0) + w
        cur.append((lines, w))
    rows.append(cur)
    return [(r, max(len(ln) for ln, _ in r) * R_LABEL[3] + 2 * CHAIN_PADV) for r in rows]


def _chain_height(rows, back):
    return 8 + sum(h for _, h in rows) + CHAIN_GY * (len(rows) - 1) + (CHAIN_FOOT if back else 0) + 4


def chain_layout(names, Wd=BRIEF_W):
    """The rows of the chain. The text width of a box is tried from the widest it may take down to five characters,
    one character at a time; of the drawings within CHAIN_MAX_H the one with the least height plus a line's height
    for every line of text wins (a name wraps only where that saves a row), then the fewest lines, then the widest
    text; when none is within CHAIN_MAX_H, the shortest (tests and verify.py report it)."""
    step = R_LABEL[1] * MONO
    widest = Wd - CHAIN_X0 - 4 - 2 * CHAIN_PADX
    fits, short = None, None
    k = 0
    while widest - k * step >= 5 * step or k == 0:
        rows = _chain_rows(names, Wd, widest - k * step)
        h = _chain_height(rows, len(names) > 1)
        lines = sum(len(ln) for r, _ in rows for ln, _ in r)
        if h <= CHAIN_MAX_H and (fits is None or (h + R_LABEL[3] * lines, lines) < fits[0]):
            fits = ((h + R_LABEL[3] * lines, lines), rows)
        if short is None or (h, lines) < short[0]:
            short = ((h, lines), rows)
        k += 1
    return (fits or short)[1]


def chain_draw(names, Wd=BRIEF_W):
    back = len(names) > 1
    rows = chain_layout(names, Wd)
    boxes, y = [], 8
    for r, h in rows:
        x = CHAIN_X0
        for lines, w in r:
            boxes.append((lines, x, y, w, h))
            x += w + CHAIN_GX
        y += h + CHAIN_GY
    body = []
    starts = set()
    k = 0
    for r, _ in rows:
        starts.add(k)
        k += len(r)
    for k, (lines, x, top, w, h) in enumerate(boxes):
        lead = k == 0
        role = R_LEAD if lead else R_LABEL
        ty = top + (h - len(lines) * R_LABEL[3]) / 2
        body.append(box(text(lines, role, x + CHAIN_PADX, ty), rect("lead" if lead else "node", x, top, w, h)))
    for k in range(len(boxes) - 1):
        _, x, top, w, h = boxes[k]
        _, nx, ntop, nw_, nh = boxes[k + 1]
        if k + 1 in starts:   # the turn: down from this box, along the gap between the rows, down into the next
            mid = top + h + CHAIN_GY / 2
            body.append(arrow([(x + w / 2, top + h), (x + w / 2, mid), (nx + nw_ / 2, mid), (nx + nw_ / 2, ntop)]))
        else:
            body.append(arrow([(x + w, top + h / 2), (nx, ntop + nh / 2)]))
    if back:
        _, x, top, w, h = boxes[-1]
        _, fx, ftop, fw, fh = boxes[0]
        low = top + h + CHAIN_FOOT
        body.append(arrow([(x + w / 2, top + h), (x + w / 2, low), (CHAIN_RAIL, low), (CHAIN_RAIL, ftop + fh / 2),
                           (fx, ftop + fh / 2)]))
    # centred in its width (Bundle 3 end pass: the rows end where they end, so the drawing sat left with up to about
    # 30 units blank on its right): the rail to the widest row's end, moved to the middle
    right = max(x + w for _, x, _, w, _ in boxes)
    dx = round(max(0.0, (Wd - right - (CHAIN_RAIL if back else CHAIN_X0)) / 2), 1)
    out = "".join(body)
    if dx >= 1:
        out = f'<g transform="translate({n(dx)} 0)">{out}</g>'
    return Wd, _chain_height(rows, back), out


def brief(d, where):
    """The compact drawing of a diagram whose kind is in BRIEF_FIELDS: its items' names, from the data, nothing else.
    A loop is the chain (row R6); a flow the column of numbered boxes (row R4)."""
    key, field = BRIEF_FIELDS[d["kind"]]
    names = [it[field] for it in d[key]]
    if d["kind"] == "loop":
        w, h, b = chain_draw(names, BRIEF_W)
        return [("viz-brief viz-chain viz-1", w, h, b)]
    w, h, b = compact_draw(names, BRIEF_W, False)
    return [("viz-brief viz-1", w, h, b)]


# ---------------------------------------------------------------- the verdict bar (row R6, from case.toml)

def verdict_counts(decisions):
    """(held, needs work): the two counts the bar draws, as build.tally counts them."""
    return (sum(d.get("verdict") == "held" for d in decisions), sum(d.get("verdict") == "needs work" for d in decisions))


def verdict_labels(decisions):
    """The bar's two labels, worded as build.tally words them: `6 held`, `1 needs work`, `6 need work`."""
    held, work = verdict_counts(decisions)
    return f"{held} held", f"{work} {'needs work' if work == 1 else 'need work'}"


SEG_MIN = 1       # units: the narrowest segment of the verdict bar; more decisions than fit stop the drawing


def verdicts_draw(decisions, Wd, where="case.toml [[decisions]]"):
    held, work = verdict_counts(decisions)
    count = held + work
    GAP, BH, X = 2, 16, 8
    sw = (Wd - 2 * X - GAP * (count - 1)) / count
    if sw < SEG_MIN:
        most = int((Wd - 2 * X + GAP) // (SEG_MIN + GAP))
        fail(where, f"{count} decisions do not fit one bar {n(Wd)} units wide: a segment would be {n(sw)} units, "
             f"under {SEG_MIN}; at most {most} fit")
    body = []
    for k in range(count):
        cls = "seg-held" if k < held else "seg-work"
        body.append(rect(cls, X + k * (sw + GAP), 8, sw, BH))
    top = 8 + BH + 6
    labels = []
    for s, cls, trole, anchor in zip(verdict_labels(decisions), ("solid", "lead"), (R_ON, R_LEAD), ("start", "end")):
        w = tw(s, trole) + 12
        x = X if anchor == "start" else Wd - X - w
        labels.append(box(text([s], trole, x + 6, top + 2), rect(cls, x, top, w, trole[3] + 4)))
    return Wd, top + R_LEAD[3] + 4 + 8, "".join(body) + "".join(labels)


def render_verdicts(decisions, where="case.toml [[decisions]]", Wd=BRIEF_W):
    """case.toml's [[decisions]] -> one svg.viz.viz-verdicts.viz-1, Wd units wide: one segment per decision, the held
    first in ink, then the needs-work in orange, and the two counts as its labels (`6 held`, `6 need work`, worded
    as build.tally words them: `1 needs work`), the held one under the bar's start on an ink block, the needs-work
    one under its end on an orange block. Its title and aria-label are those labels; its desc each decision's verdict
    and title in the order drawn. No file of diagrams/ holds it (a copy of the decisions would drift)."""
    if not isinstance(decisions, list) or not decisions:
        fail(where, "a verdict bar needs decisions")
    for d in decisions:
        if not isinstance(d, dict):
            fail(where, f"a decision must be a table: {d!r:.90}")
        if d.get("verdict") not in VERDICTS:
            fail(where, f'a decision\'s verdict is {d.get("verdict")!r}; it is one of {", ".join(VERDICTS)}')
    order = [d for d in decisions if d["verdict"] == "held"] + [d for d in decisions if d["verdict"] == "needs work"]
    desc = ". ".join(f'{d["verdict"]}: {d["title"]}' if isinstance(d.get("title"), str) and d["title"].strip()
                     else d["verdict"] for d in order)
    w, h, b = verdicts_draw(decisions, Wd, where)
    frame_ = {"caption": ". ".join(verdict_labels(decisions))}
    return svg("verdicts", "viz-1", w, h, b, frame_, desc)


# ---------------------------------------------------------------- flow

def flow_draw(steps, Wd):
    """Steps in order down a column, each numbered, an arrow to the next; a step's branches leave to the right, one
    box each, stacked beside it, the condition ("when") as a tag at the top of its box (Academy's flow: measured,
    wrapped boxes that grow to their text)."""
    any_b = any(s.get("branches") for s in steps)
    GX = 28
    if any_b:
        MW = min(300, (Wd - 16 - GX) * 0.5)
        BW = min(300, Wd - 16 - GX - MW)
    else:
        MW, BW = min(Wd - 16, 460), 0
    x = 8 if any_b else 8 + (Wd - 16 - MW) / 2
    bx = x + MW + GX
    nw = tw("00", R_NUM) + 6
    VG = 22
    body, y, mains = [], 8, []
    for k, s in enumerate(steps):
        lab = wrap(s["label"], R_LABEL, MW - 16 - nw - 8)
        note = wrap(s.get("note", ""), R_NOTE, MW - 16)
        h = 16 + max(len(lab) * R_LABEL[3], R_NUM[3]) + (len(note) * R_NOTE[3] + 4 if note else 0)
        bs = []
        for b in s.get("branches") or []:
            tag = wrap(b.get("when", ""), R_TAG, BW - 16)
            bl = wrap(b["label"], R_LABEL, BW - 16)
            bn = wrap(b.get("note", ""), R_NOTE, BW - 16)
            bh = 16 + (len(tag) * R_TAG[3] + 2 if tag else 0) + len(bl) * R_LABEL[3] + (len(bn) * R_NOTE[3] + 4 if bn else 0)
            bs.append((tag, bl, bn, bh))
        side = sum(b[3] for b in bs) + 10 * max(0, len(bs) - 1)
        rowh = max(h, side)
        mains.append((y, h))
        ordl = ORDINALS[k] if k < len(ORDINALS) else str(k + 1)
        pl, _ = num(ordl, x + 8, y + 8)
        inner = pl + text(lab, R_LABEL, x + 8 + nw + 8, y + 8)
        if note:
            inner += text(note, R_NOTE, x + 8, y + 8 + max(len(lab) * R_LABEL[3], R_NUM[3]) + 4)
        body.append(box(inner, rect("node", x, y, MW, h)))
        by = y
        for j, (tag, bl, bn, bh) in enumerate(bs):
            inner, yy = "", by + 8
            if tag:
                inner += text(tag, R_TAG, bx + 8, yy)
                yy += len(tag) * R_TAG[3] + 2
            inner += text(bl, R_LABEL, bx + 8, yy)
            yy += len(bl) * R_LABEL[3]
            if bn:
                inner += text(bn, R_NOTE, bx + 8, yy + 4)
            body.append(box(inner, rect("node dash", bx, by, BW, bh)))
            ey = min(y + h - 6, y + 10 + j * 8)
            body.append(arrow([(x + MW, ey), (x + MW + GX / 2, ey), (x + MW + GX / 2, by + min(bh / 2, 16)), (bx, by + min(bh / 2, 16))]))
            by += bh + 10
        y += rowh + VG
    for k in range(len(mains) - 1):
        (y1, h1), (y2, _) = mains[k], mains[k + 1]
        body.append(arrow([(x + 24, y1 + h1), (x + 24, y2)]))
    W = max(Wd, (bx + BW + 8) if any_b else Wd)
    return W, y - VG + 8, "".join(body)


def flow(d, where):
    steps = need(d, "steps", where, list)
    if not steps:
        fail(where, "a flow needs steps")
    for s in steps:
        only(s, ("label", "note", "branches"), where, "a step")
        need(s, "label", where), opt(s, "note", where)
        br = s.get("branches")
        if br is not None:
            if not isinstance(br, list):
                fail(where, f'the branches of {s["label"]!r} must be a list')
            for b in br:
                only(b, ("label", "when", "note"), where, "a branch")
                need(b, "label", where), opt(b, "when", where), opt(b, "note", where)
    nw, nh, nb = flow_draw(steps, NARROW)
    ww, wh, wb = flow_draw(steps, WIDE)
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


# ---------------------------------------------------------------- system (from Academy's swimlanes)

def _hit(a, b):
    """Two rects (x0, y0, x1, y1) overlap."""
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _seg_rect(p, q, pad):
    return (min(p[0], q[0]) - pad, min(p[1], q[1]) - pad, max(p[0], q[0]) + pad, max(p[1], q[1]) + pad)


def _head_rect(pts, pad=3):
    """The box of the orange head at the end of a polyline (7 deep, 4 each side), grown by pad."""
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    L = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    xs = [x2, x2 - ux * 7 - uy * 4, x2 - ux * 7 + uy * 4]
    ys = [y2, y2 - uy * 7 + ux * 4, y2 - uy * 7 - ux * 4]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)


def _spread(items, mins=(14, 12, 10)):
    """items: [ideal, lo, hi, ...] stems that share one channel. Every stem gets its own x, at least MIN from every
    other, inside [lo, hi], in the order of their ideals, as near their ideals as that allows. Returns the xs."""
    items = sorted(items, key=lambda t: (t[0],) + tuple(t[3:]))
    best = None
    for MIN in mins:
        xs = []
        for ideal, lo, hi, *_ in items:
            xs.append(max(ideal, lo, xs[-1] + MIN if xs else lo))
        for k in range(len(xs) - 1, -1, -1):
            hi = items[k][2]
            xs[k] = min(xs[k], hi, xs[k + 1] - MIN if k + 1 < len(xs) else hi)
        ok = all(items[k][1] - 0.01 <= xs[k] <= items[k][2] + 0.01 for k in range(len(xs))) and \
            all(xs[k + 1] - xs[k] >= MIN - 0.01 for k in range(len(xs) - 1))
        best = xs
        if ok:
            break
    return items, best


def _order_tracks(keys, info, T):
    """Put a channel's tracks in the top-to-bottom order with the fewest crossings, a crossing being a run that
    passes over another run's stem between that run's track and the box or gutter the stem goes to. Up to six
    tracks are tried in every order (the packing order first, so a tie keeps it)."""
    if T < 2 or T > 6:
        return

    def crossings(pos):
        n = 0
        for a in keys:
            A = info[a]
            ya = pos[A["t"]]
            for x, way in ((A["x1"], A["ends"][0]), (A["x2"], A["ends"][1])):
                for b in keys:
                    B = info[b]
                    if b == a or B["t"] == A["t"]:
                        continue
                    if min(B["x1"], B["x2"]) < x < max(B["x1"], B["x2"]) and \
                            ((way == "u" and pos[B["t"]] < ya) or (way == "d" and pos[B["t"]] > ya)):
                        n += 1
        return n
    best = min(itertools.permutations(range(T)), key=crossings)
    for k in keys:
        info[k]["t"] = best[info[k]["t"]]


def system_draw(d, Wd, where, lw=None):
    """Lanes top to bottom, each named on a plate at its top left, its nodes in a row. An edge between neighbours in
    a lane is a short arrow in the gap between them; any other edge leaves its box by a stem, runs along a track in a
    channel between lanes and enters its target by a stem; an edge that skips a lane runs down a gutter on the right.
    Every stem in a channel has an x of its own (no two edges ever share a line), stems keep clear of the lane names,
    and an edge between two boxes of one lane takes the channel that keeps arrowheads off a side that sends. A label
    sits on a plate on the middle of the longest stretch of its own edge that no other line, box, head or plate
    crosses (Academy's swimlanes and _gridflow lanes); a label with no such stretch is wrapped narrower and the
    drawing laid out again (lw: edge -> wrap width)."""
    lw = lw or {}
    Wd0 = Wd
    lanes = d["lanes"]
    R = len(lanes)
    node, order = {}, []
    for r, l in enumerate(lanes):
        for c, nd in enumerate(l["nodes"]):
            if nd["id"] in node:
                fail(where, f'the node id {nd["id"]!r} is declared twice')
            node[nd["id"]] = {"r": r, "c": c, "label": nd["label"]}
            order.append(nd["id"])
    edges = []
    for e in d.get("edges", []):
        a, b = node.get(e.get("from")), node.get(e.get("to"))
        if a is None or b is None:
            fail(where, f"an edge names an unknown node: {json.dumps(e, ensure_ascii=False)[:90]}")
        if a is b:
            fail(where, f'an edge from {e["from"]!r} to itself')
        ra, rb = a["r"], b["r"]
        label = opt(e, "label", where)
        if ra == rb:
            how = "next" if abs(a["c"] - b["c"]) == 1 and not label else "same"
        else:
            how = "down" if rb == ra + 1 else "up" if rb == ra - 1 else "skipdown" if rb > ra else "skipup"
        edges.append({"a": e["from"], "b": e["to"], "how": how, "label": label})
    nskip = sum(e["how"].startswith("skip") for e in edges)
    GUT = 12 * nskip + (4 if nskip else 0)
    LP, GXN, GXA = (10, 16, 30) if Wd >= WIDE else (6, 10, 20)
    nexts = {(node[e["a"]]["r"], min(node[e["a"]]["c"], node[e["b"]]["c"])) for e in edges if e["how"] == "next"}
    gaps = [[GXA if (r, c) in nexts else GXN for c in range(len(l["nodes"]) - 1)] for r, l in enumerate(lanes)]
    MINB, MAXB = 84, 180
    needw = max(2 * LP + len(l["nodes"]) * MINB + sum(gaps[r]) for r, l in enumerate(lanes))
    Wd = max(Wd, 16 + GUT + needw)
    X0, X1 = 8, Wd - 8 - GUT
    bws = [min(MAXB, (X1 - X0 - 2 * LP - sum(gaps[r])) / len(l["nodes"])) for r, l in enumerate(lanes)]
    heads = [wrap(l["name"], R_TAG, X1 - X0 - 16) for l in lanes]
    for nid in order:
        nd = node[nid]
        nd["bw"] = bws[nd["r"]]
        nd["lines"] = wrap(nd["label"], R_LABEL, nd["bw"] - 16)
        nd["h"] = 16 + len(nd["lines"]) * R_LABEL[3]
    boxh = [max(node[i]["h"] for i in order if node[i]["r"] == r) for r in range(R)]
    headh = [len(h) * R_TAG[3] + 4 for h in heads]
    headw = [width(h, R_TAG) + 8 for h in heads]
    laneh = [8 + headh[r] + 8 + boxh[r] + LP for r in range(R)]
    for r, l in enumerate(lanes):
        k, BW = len(l["nodes"]), bws[r]
        roww = k * BW + sum(gaps[r])
        xx = X0 + LP + (X1 - X0 - 2 * LP - roww) / 2
        for c, nd in enumerate(l["nodes"]):
            node[nd["id"]]["x"] = xx
            xx += BW + (gaps[r][c] if c < k - 1 else 0)
    gx = {}
    k = 0
    for i, e in enumerate(edges):
        if e["how"].startswith("skip"):
            gx[i] = X1 + 10 + 12 * k
            k += 1
    # sides: which way each edge leaves and enters; an edge inside a lane takes the channel above or below it,
    # whichever puts fewer arrowheads on a side that also sends (above on a tie: heads come in from the top)
    SIDES = {"down": ("b", "t"), "up": ("t", "b"), "skipdown": ("b", "t"), "skipup": ("t", "b")}
    dirs = {}
    for e in edges:
        if e["how"] in SIDES:
            e["sa"], e["sb"] = SIDES[e["how"]]
            dirs.setdefault((e["a"], e["sa"]), set()).add("out")
            dirs.setdefault((e["b"], e["sb"]), set()).add("in")
    for e in edges:
        if e["how"] == "same":
            cost = {s: ("in" in dirs.get((e["a"], s), ())) + ("out" in dirs.get((e["b"], s), ())) for s in "tb"}
            s = "t" if cost["t"] <= cost["b"] else "b"
            e["sa"] = e["sb"] = s
            dirs.setdefault((e["a"], s), set()).add("out")
            dirs.setdefault((e["b"], s), set()).add("in")
    # ports: spread on each side in the order of their other ends, then every stem of a channel given its own x
    ports = {}
    for i, e in enumerate(edges):
        if e["how"] == "next":
            continue
        A, B = node[e["a"]], node[e["b"]]
        oa = gx[i] if i in gx else B["x"] + B["bw"] / 2
        ob = gx[i] if i in gx else A["x"] + A["bw"] / 2
        ports.setdefault((e["a"], e["sa"]), []).append((oa, i, "xa"))
        ports.setdefault((e["b"], e["sb"]), []).append((ob, i, "xb"))
    # a stem into or out of a box's top crosses its lane's name strip. The name sits at the left and the stems keep
    # off it where they still fit beside it; where they do not, the stems keep their places and the name slides
    # right to the first stretch of the strip no stem crosses.
    hx = [X0 + 8] * R
    slide = set()

    def side_iv(nid, side):
        nd = node[nid]
        lo, hi = nd["x"] + 12, nd["x"] + nd["bw"] - 12
        if side == "t" and nd["r"] not in slide:
            p0, p1 = X0 + 8 - 6, X0 + 8 + headw[nd["r"]] + 6
            if p0 < hi and lo < p1:
                left, right = (lo, min(hi, p0)), (max(lo, p1), hi)
                lo, hi = max(left, right, key=lambda iv: iv[1] - iv[0])
        return lo, hi
    for (nid, side), lst in ports.items():
        lo, hi = side_iv(nid, side)
        if side == "t" and hi - lo < 14 * (len(lst) - 1) + 8:
            slide.add(node[nid]["r"])
    chan_items = {}
    for (nid, side), lst in sorted(ports.items()):
        lst.sort()
        nd = node[nid]
        lo, hi = side_iv(nid, side)
        ch = nd["r"] + (1 if side == "b" else 0)
        for j, (_, i, key) in enumerate(lst):
            ideal = lo + (j + 1) / (len(lst) + 1) * (hi - lo) if hi > lo else lo
            chan_items.setdefault(ch, []).append([ideal, lo, hi, i, key])
    for ch, items in chan_items.items():
        items, xs = _spread(items)
        for it, x in zip(items, xs):
            edges[it[3]][it[4]] = x
    for r in sorted(slide):
        xs = sorted(edges[i][key] for (nid, side), lst in ports.items() if side == "t" and node[nid]["r"] == r
                    for _, i, key in lst)
        bounds = [X0 + 8 - 6] + [v for sx in xs for v in (sx, sx)] + [X1 - 8 + 6]
        free = [(a + 6, b - 6) for a, b in zip(bounds[::2], bounds[1::2]) if b - a > 12]
        fit = [iv for iv in free if iv[1] - iv[0] >= headw[r]]
        if fit:
            hx[r] = fit[0][0]
        elif free:   # no stretch is wide enough: the name wraps into the widest one
            a, b = max(free, key=lambda iv: iv[1] - iv[0])
            heads[r] = wrap(lanes[r]["name"], R_TAG, b - a - 8)
            headh[r] = len(heads[r]) * R_TAG[3] + 4
            headw[r] = width(heads[r], R_TAG) + 8
            laneh[r] = 8 + headh[r] + 8 + boxh[r] + LP
            hx[r] = a
    # horizontal runs: (channel, x1, x2, label); channel c lies above lane c (c = R: below the last lane)
    runs = []
    for i, e in enumerate(edges):
        A, B = node[e["a"]], node[e["b"]]
        ra, rb = A["r"], B["r"]
        h = e["how"]
        if h == "next":
            e["runs"] = []
            continue
        if h == "same":
            e["runs"] = [(ra + (1 if e["sa"] == "b" else 0), e["xa"], e["xb"], e["label"])]
        elif h == "down":
            e["runs"] = [(ra + 1, e["xa"], e["xb"], e["label"])]
        elif h == "up":
            e["runs"] = [(ra, e["xa"], e["xb"], e["label"])]
        elif h == "skipdown":
            e["runs"] = [(ra + 1, e["xa"], gx[i], ""), (rb, gx[i], e["xb"], e["label"])]
        else:
            e["runs"] = [(ra, e["xa"], gx[i], ""), (rb + 1, gx[i], e["xb"], e["label"])]
        for j, run in enumerate(e["runs"]):
            runs.append((i, j) + run)
    chans = {c: [] for c in range(R + 1)}
    info = {}
    for i, e in enumerate(edges):   # which way the stem at each end of a run leaves its track: "u"p or "d"own
        h, ends = e["how"], []
        if h == "next":
            continue
        first = "u" if e["sa"] == "b" else "d"
        last = "u" if e["sb"] == "b" else "d"
        if h == "skipdown":
            ends = [(first, "d"), ("u", last)]
        elif h == "skipup":
            ends = [(first, "u"), ("d", last)]
        else:
            ends = [(first, last)]
        e["ends"] = ends
    for i, j, c, x1, x2, label in runs:
        span = abs(x2 - x1)
        ll = wrap(label, R_LINK, lw.get(i, max(110, min(170, span - 12)))) if label else []
        pw = width(ll, R_LINK) + 8 if ll else 0
        mid = (x1 + x2) / 2
        fp = (min(x1, x2, mid - pw / 2) - 6, max(x1, x2, mid + pw / 2) + 6)
        ph = len(ll) * R_LINK[3] + 4 if ll else 0
        info[(i, j)] = {"c": c, "x1": x1, "x2": x2, "ll": ll, "fp": fp, "ph": ph, "ends": edges[i]["ends"][j]}
        chans[c].append((i, j))
    tracks = {}
    for c, lst in chans.items():
        occ = []
        for key in sorted(lst, key=lambda k: (info[k]["fp"][1] - info[k]["fp"][0], info[k]["fp"][0], k)):
            fp = info[key]["fp"]
            for t, o in enumerate(occ):
                if all(fp[1] <= a or fp[0] >= b for a, b in o):
                    o.append(fp)
                    info[key]["t"] = t
                    break
            else:
                occ.append([fp])
                info[key]["t"] = len(occ) - 1
        _order_tracks(lst, info, len(occ))
        tracks[c] = [max([14] + [info[k]["ph"] + 6 for k in lst if info[k]["t"] == t]) for t in range(len(occ))]
    chh = {c: (sum(v) + 8 if v else (0 if c in (0, R) else 14)) for c, v in tracks.items()}
    ctop, ltop, y = {}, {}, 8
    for c in range(R + 1):
        ctop[c] = y
        y += chh[c]
        if c < R:
            ltop[c] = y
            y += laneh[c]
    H = y + 8

    def track_y(c, t):
        return ctop[c] + 4 + sum(tracks[c][:t]) + tracks[c][t] / 2

    for nid in order:
        nd = node[nid]
        nd["y"] = ltop[nd["r"]] + 8 + headh[nd["r"]] + 8 + (boxh[nd["r"]] - nd["h"]) / 2
    # every edge as a polyline
    pairs = {}
    for e in edges:
        if e["how"] == "next":
            pairs.setdefault(frozenset((e["a"], e["b"])), []).append(e)
    for i, e in enumerate(edges):
        A, B = node[e["a"]], node[e["b"]]
        if e["how"] == "next":
            r = A["r"]
            yy = ltop[r] + 8 + headh[r] + 8 + boxh[r] / 2
            if len(pairs[frozenset((e["a"], e["b"]))]) > 1:
                yy += -5 if A["c"] < B["c"] else 5
            e["pts"] = [(A["x"] + A["bw"], yy), (B["x"], yy)] if B["c"] > A["c"] else [(A["x"], yy), (B["x"] + B["bw"], yy)]
            continue
        ya = A["y"] + (A["h"] if e["sa"] == "b" else 0)
        yb = B["y"] + (B["h"] if e["sb"] == "b" else 0)
        pts = [(e["xa"], ya)]
        for j in range(len(e["runs"])):
            f = info[(i, j)]
            ty = track_y(f["c"], f["t"])
            pts += [(f["x1"], ty), (f["x2"], ty)]
        pts.append((e["xb"], yb))
        e["pts"] = _dedupe(pts)
    # what a label plate may not cover
    lane_rects = [(X0, ltop[r], X1, ltop[r] + laneh[r]) for r in range(R)]
    head_rects = [(hx[r], ltop[r] + 8, hx[r] + headw[r], ltop[r] + 8 + headh[r]) for r in range(R)]
    fixed = [(nd["x"] - 3, nd["y"] - 3, nd["x"] + nd["bw"] + 3, nd["y"] + nd["h"] + 3) for nd in node.values()]
    fixed += [(a - 2, b - 2, c + 2, dd + 2) for a, b, c, dd in head_rects]
    for x0, y0, x1, y1 in lane_rects:
        fixed += [_seg_rect(p, q, 1.5) for p, q in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)),
                                                     ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)))]
    segs = {i: [_seg_rect(p, q, 2.5) for p, q in zip(e["pts"], e["pts"][1:])] + [_head_rect(e["pts"])]
            for i, e in enumerate(edges)}
    placed = []
    for i, e in enumerate(edges):
        if not e["label"]:
            continue
        ll = next((info[(i, j)]["ll"] for j in range(len(e["runs"])) if info[(i, j)]["ll"]), [])
        pw, ph = width(ll, R_LINK) + 8, len(ll) * R_LINK[3] + 4
        others = fixed + placed + [r for k, rs in segs.items() if k != i for r in rs] + [_head_rect(e["pts"], 2)]
        best = None
        segs_i = [(p, q) for p, q in zip(e["pts"], e["pts"][1:])]
        # the plate's centre on the line first; then shifted across it, the line still running through the plate
        # at least 6 px from its edge, the nearest shift that leaves a free stretch
        lim = max(pw, ph) / 2 - 6
        for off in sorted({0.0} | {float(k) for k in range(-int(lim), int(lim) + 1, 2)}, key=lambda o: (abs(o), o)):
            for p, q in segs_i:
                horiz = abs(p[1] - q[1]) < 0.5
                if abs(off) > (ph if horiz else pw) / 2 - (4 if horiz else 6):
                    continue
                a0, b0 = (min(p[0], q[0]), max(p[0], q[0])) if horiz else (min(p[1], q[1]), max(p[1], q[1]))
                run, k = [], a0
                while k <= b0 + 0.01:
                    cx, cy = (k, p[1] + off) if horiz else (p[0] + off, k)
                    rc = (cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2)
                    ok = rc[0] >= 4 and rc[2] <= Wd - 4 and rc[1] >= 2 and rc[3] <= H - 2 and not any(_hit(rc, o) for o in others)
                    if ok:
                        run.append(k)
                    if (not ok or k + 2 > b0 + 0.01) and run:
                        score = run[-1] - run[0] + (40 if horiz else 0)
                        if best is None or score > best[0]:
                            m = (run[0] + run[-1]) / 2
                            best = (score, (m, p[1] + off) if horiz else (p[0] + off, m))
                        run = []
                    k += 2
            if best is not None:
                break
        if best is None and pw - 8 > 50:   # nowhere free: wrap it narrower and lay the drawing out again
            return system_draw(d, Wd0, where, {**lw, i: max(50, (pw - 8) * 0.6)})
        if best is None:   # nowhere free at any width: the middle of its longest run (the test suite flags this)
            j = max(range(len(e["runs"])), key=lambda j: abs(info[(i, j)]["x2"] - info[(i, j)]["x1"]))
            f = info[(i, j)]
            best = (0, ((f["x1"] + f["x2"]) / 2, track_y(f["c"], f["t"])))
        cx, cy = best[1]
        cx = max(4 + pw / 2, min(Wd - 4 - pw / 2, cx))
        e["plate"] = plate(ll, R_LINK, cx, cy, 4, Wd - 4)
        placed.append((cx - pw / 2 - 2, cy - ph / 2 - 2, cx + pw / 2 + 2, cy + ph / 2 + 2))
    out_l, out_e, out_h, out_b = [], [], [], []
    for r in range(R):
        out_l.append(rect("lane", *lane_rects[r][:2], X1 - X0, laneh[r]))
        out_h.append(box(text(heads[r], R_TAG, hx[r] + 4, ltop[r] + 8 + 2), rect("plate", hx[r], ltop[r] + 8, headw[r], headh[r])))
    for nid in order:
        nd = node[nid]
        out_b.append(box(text(nd["lines"], R_LABEL, nd["x"] + 8, nd["y"] + 8), rect("node", nd["x"], nd["y"], nd["bw"], nd["h"])))
    for e in edges:
        out_e.append(f'<g class="edge">{arrow(e["pts"])}{e.get("plate", "")}</g>')
    return Wd, H, "".join(out_l) + "".join(out_h) + "".join(out_b) + "".join(out_e)


def system(d, where):
    lanes = need(d, "lanes", where, list)
    if not lanes:
        fail(where, "a system needs lanes")
    for l in lanes:
        only(l, ("name", "nodes"), where, "a lane")
        need(l, "name", where)
        nodes = need(l, "nodes", where, list)
        if not nodes:
            fail(where, f'the lane {l["name"]!r} has no nodes')
        for nd in nodes:
            only(nd, ("id", "label"), where, "a node")
            need(nd, "id", where), need(nd, "label", where)
    if not isinstance(d.get("edges", []), list):
        fail(where, '"edges" must be a list')
    for e in d.get("edges", []):
        only(e, ("from", "to", "label"), where, "an edge")
    nw, nh, nb = system_draw(d, NARROW, where)
    ww, wh, wb = system_draw(d, WIDE, where)
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


# ---------------------------------------------------------------- states

def states_grid(sts, moves, Wd, where, per_row=4):
    """Academy's states and _gridflow: states in rows of per_row in the order given; a move to the next box in a row
    (or back) is a straight arrow in the gap with its trigger above (or below); any other move leaves a port on the top
    or bottom of its box, runs along a lane in the channel between rows and enters its target; a move from a state to
    itself is a loop under its box. A move across more than one row raises (the caller then draws the rail)."""
    bw, gap = 116, 60
    lw = max((tw(w, R_LINK) for m in moves for w in m["on"].split()), default=0)
    gap = max(gap, int(lw + 0.999) + 8)
    gap_px = gap - 8
    items = []
    for s in sts:
        lab = wrap(s["label"], R_LABEL, bw - 16)
        h = max(40, len(lab) * R_LABEL[3] + 18)
        items.append({"id": s["id"], "_h": h, "lab": lab})
    idx = {it["id"]: k for k, it in enumerate(items)}
    N = len(items)
    R, cols = (N + per_row - 1) // per_row, min(N, per_row)
    width_ = 16 + cols * bw + (cols - 1) * gap
    if width_ > Wd:
        raise VizError("too wide")
    x0 = (Wd - width_) / 2 + 8
    pos = {k: divmod(k, per_row) for k in range(N)}
    X = {k: x0 + pos[k][1] * (bw + gap) for k in range(N)}
    rowh = [max(items[k]["_h"] for k in range(N) if pos[k][0] == r) for r in range(R)]
    gaps, chans, loops, ports = {}, {c: [] for c in range(R + 1)}, {}, {}
    edges = [dict(m) for m in moves]
    for e in edges:
        a, b = idx[e["from"]], idx[e["to"]]
        (ra, ca), (rb, cb) = pos[a], pos[b]
        if a == b:
            if a in loops:
                fail(where, f'{items[a]["id"]!r} has two moves to itself; join their triggers')
            loops[a] = e
            continue
        if ra == rb and abs(cb - ca) == 1:
            left, way = (a, "f") if cb > ca else (b, "r")
            if way in gaps.setdefault(left, {}):
                raise VizError("two moves one way between neighbours")
            gaps[left][way] = e
            continue
        if ra == rb:
            ch, sa, sb = (ra + 1, "b", "b") if cb > ca else (ra, "t", "t")
        elif rb == ra + 1:
            ch, sa, sb = ra + 1, "b", "t"
        elif rb == ra - 1:
            ch, sa, sb = ra, "t", "b"
        else:
            raise VizError("a move spans more than one row")
        e.update(_a=a, _b=b, _sa=sa, _sb=sb, _ch=ch)
        chans[ch].append(e)
        ports.setdefault((a, sa), []).append((e, "_xa", b))
        ports.setdefault((b, sb), []).append((e, "_xb", a))
    for (k, side), lst in sorted(ports.items(), key=lambda kv: kv[0]):
        lst.sort(key=lambda t: X[t[2]])
        lo, hi = X[k] + 12, X[k] + bw - 12 - (34 if side == "b" and k in loops else 0)
        bias = 0.1 if side == "t" else -0.1
        for i, (e, key, _) in enumerate(lst):
            e[key] = lo + min(0.95, max(0.05, (i + 1) / (len(lst) + 1) + bias)) * (hi - lo)
    padT, padB = [0.0] * R, [0.0] * R
    for left, g in gaps.items():
        r = pos[left][0]
        off = 7 if len(g) == 2 else 0
        for way, e in g.items():
            e["_ll"] = wrap(e["on"], R_LINK, gap_px)
            e["_off"] = -off if way == "f" else off
            nd = len(e["_ll"]) * R_LINK[3] + 5 + off
            if way == "f":
                padT[r] = max(padT[r], nd - rowh[r] / 2 + 2)
            else:
                padB[r] = max(padB[r], nd - rowh[r] / 2 + 2)
    loopband = [0.0] * R
    for k, e in loops.items():
        e["_ll"] = wrap(e["on"], R_LINK, 96)
        loopband[pos[k][0]] = max(loopband[pos[k][0]], 22 + len(e["_ll"]) * R_LINK[3] + 6)
    lanes = {}
    for c, lst in chans.items():
        rows_ = []
        for e in lst:
            xa, xb = e["_xa"], e["_xb"]
            span = abs(xb - xa)
            e["_ll"] = wrap(e["on"], R_LINK, max(70, min(170, span - 10)))
            pw = width(e["_ll"], R_LINK) + 8
            mid = (xa + xb) / 2
            e["_fp"] = (min(xa, xb, mid - pw / 2) - 6, max(xa, xb, mid + pw / 2) + 6)
            e["_ph"] = len(e["_ll"]) * R_LINK[3] + 4
        for e in sorted(lst, key=lambda e: (e["_fp"][1] - e["_fp"][0], e["_fp"][0])):
            for li, occ in enumerate(rows_):
                if all(e["_fp"][1] <= o[0] or e["_fp"][0] >= o[1] for o in occ):
                    occ.append(e["_fp"])
                    e["_lane"] = li
                    break
            else:
                rows_.append([e["_fp"]])
                e["_lane"] = len(rows_) - 1
        lanes[c] = [max([16] + [e["_ph"] + 8 for e in lst if e["_lane"] == li]) for li in range(len(rows_))]
    chh = {c: (sum(v) + 8 if v else 0) for c, v in lanes.items()}
    ctop, cy, y = {}, [0.0] * R, 8.0
    for r in range(R):
        ctop[r] = y
        y += max(chh[r], 22 if r else 0)
        cy[r] = y + padT[r] + rowh[r] / 2
        y = cy[r] + rowh[r] / 2 + padB[r] + loopband[r]
    ctop[R] = y
    y += chh[R]
    out, body = [], []

    def lane_y(c, li):
        return ctop[c] + 4 + sum(lanes[c][:li]) + lanes[c][li] / 2
    for k in range(N):
        it = items[k]
        it["_y"] = cy[pos[k][0]] - it["_h"] / 2
        top = it["_y"] + (it["_h"] - len(it["lab"]) * R_LABEL[3]) / 2
        body.append(box(text(it["lab"], R_LABEL, X[k] + bw / 2, top, "middle"), rect("node", X[k], it["_y"], bw, it["_h"])))

    def edge_y(k, side):
        return items[k]["_y"] + (items[k]["_h"] if side == "b" else 0)
    for c, lst in chans.items():
        for e in lst:
            ly = lane_y(c, e["_lane"])
            ya, yb = edge_y(e["_a"], e["_sa"]), edge_y(e["_b"], e["_sb"])
            out.append(arrow([(e["_xa"], ya), (e["_xa"], ly), (e["_xb"], ly), (e["_xb"], yb)]))
            out.append(plate(e["_ll"], R_LINK, (e["_xa"] + e["_xb"]) / 2, ly, 4, Wd - 4))
    for left in sorted(gaps):
        g = gaps[left]
        r = pos[left][0]
        x1, x2 = X[left] + bw, X[left + 1]
        for way in sorted(g):
            e = g[way]
            yy = cy[r] + e["_off"]
            out.append(arrow([(x1, yy), (x2, yy)] if way == "f" else [(x2, yy), (x1, yy)]))
            lt = yy - 5 - len(e["_ll"]) * R_LINK[3] if way == "f" else yy + 5
            out.append(text(e["_ll"], R_LINK, (x1 + x2) / 2, lt, "middle"))
    for k in sorted(loops):
        e = loops[k]
        x1, x2, yb = X[k] + bw - 32, X[k] + bw - 12, edge_y(k, "b")
        out.append(f'<path class="wire" d="M{n(x1)},{n(yb)} C{n(x1)},{n(yb + 24)} {n(x2)},{n(yb + 24)} {n(x2)},{n(yb + 7)}"/>'
                   f'<path class="head" d="M{n(x2)},{n(yb)} L{n(x2 - 4)},{n(yb + 7)} L{n(x2 + 4)},{n(yb + 7)} Z"/>')
        cxl = min((x1 + x2) / 2, Wd - 4 - width(e["_ll"], R_LINK) / 2)
        out.append(text(e["_ll"], R_LINK, cxl, yb + 22, "middle"))
    return Wd, y + 8, "".join(out) + "".join(body)


def states_rail(sts, moves, Wd, where):
    """The phone rule for states: one column of boxes; each move leaves its box's right side, its trigger written
    above the exit, runs up or down a rail of its own and enters its target's right side under an orange head. Rails
    are shared by moves whose rows do not overlap; a move to itself is a short loop beside its box."""
    idx = {s["id"]: k for k, s in enumerate(sts)}
    N = len(sts)
    rails, occ = {}, []
    real = [(i, m) for i, m in enumerate(moves) if m["from"] != m["to"]]
    for i, m in sorted(real, key=lambda im: (abs(idx[im[1]["to"]] - idx[im[1]["from"]]), min(idx[im[1]["to"]], idx[im[1]["from"]]), im[0])):
        lo, hi = sorted((idx[m["from"]], idx[m["to"]]))
        for t, o in enumerate(occ):
            if all(hi < a or lo > b for a, b in o):
                o.append((lo, hi))
                rails[i] = t
                break
        else:
            occ.append([(lo, hi)])
            rails[i] = len(occ) - 1
    nr = len(occ)
    railw = 12 * nr + (6 if nr else 0)
    BW = max(110, min(170, (Wd - 16 - railw) * 0.5))
    LZ = Wd - 16 - BW - railw
    if LZ < 96:
        LZ = 96
        Wd = 16 + BW + railw + LZ
    x = 8
    rx0 = x + BW + LZ
    # ports on each box's right side, in the order of their other ends
    ports = {k: [] for k in range(N)}
    for i, m in enumerate(moves):
        a, b = idx[m["from"]], idx[m["to"]]
        ll = wrap(m["on"], R_LINK, LZ - 14)
        m["_ll"] = ll
        if a == b:
            ports[a].append((a + 0.5, i, "self", len(ll) * R_LINK[3] + 22))
            continue
        ports[a].append((b, i, "out", len(ll) * R_LINK[3] + 8))
        ports[b].append((a, i, "in", 12))
    layout, y = [], 8
    for k, s in enumerate(sts):
        lab = wrap(s["label"], R_LABEL, BW - 16)
        ph = sum(p[3] for p in ports[k])
        h = max(40, len(lab) * R_LABEL[3] + 18, ph + 12)
        layout.append((y, h, lab))
        y += h + 18
    H = y - 18 + 8
    pys = {}
    for k in range(N):
        top, h, _ = layout[k]
        lst = sorted(ports[k], key=lambda p: (p[0], p[1]))
        ph = sum(p[3] for p in lst)
        yy = top + (h - ph) / 2
        for other, i, kind, slot in lst:
            if kind == "in":
                pys[(i, kind)] = yy + slot / 2
            else:
                pys[(i, kind)] = yy + slot - 6 if kind == "out" else yy + len(moves[i]["_ll"]) * R_LINK[3] + 6
            yy += slot
    out, body = [], []
    for k, s in enumerate(sts):
        top, h, lab = layout[k]
        tt = top + (h - len(lab) * R_LABEL[3]) / 2
        body.append(box(text(lab, R_LABEL, x + BW / 2, tt, "middle"), rect("node", x, top, BW, h)))
    for i, m in enumerate(moves):
        if m["from"] == m["to"]:
            py = pys[(i, "self")]
            x1 = x + BW
            out.append(f'<path class="wire" d="M{n(x1)},{n(py)} C{n(x1 + 22)},{n(py)} {n(x1 + 22)},{n(py + 12)} {n(x1 + 7)},{n(py + 12)}"/>'
                       f'<path class="head" d="M{n(x1)},{n(py + 12)} L{n(x1 + 7)},{n(py + 8)} L{n(x1 + 7)},{n(py + 16)} Z"/>')
            out.append(text(m["_ll"], R_LINK, x1 + 6, py - 4 - len(m["_ll"]) * R_LINK[3]))
            continue
        ya, yb = pys[(i, "out")], pys[(i, "in")]
        rx = rx0 + 6 + 12 * rails[i]
        out.append(arrow([(x + BW, ya), (rx, ya), (rx, yb), (x + BW, yb)]))
        out.append(text(m["_ll"], R_LINK, x + BW + 6, ya - 3 - len(m["_ll"]) * R_LINK[3]))
    return Wd, H, "".join(out) + "".join(body)


def states(d, where):
    sts = need(d, "states", where, list)
    if not sts:
        fail(where, "a state diagram needs states")
    ids = []
    for s in sts:
        only(s, ("id", "label"), where, "a state")
        need(s, "id", where), need(s, "label", where)
        if s["id"] in ids:
            fail(where, f'the state {s["id"]!r} is declared twice')
        ids.append(s["id"])
    moves = need(d, "moves", where, list) if "moves" in d else []
    for m in moves:
        only(m, ("from", "to", "on"), where, "a move")
        for k in ("from", "to"):
            if m.get(k) not in ids:
                fail(where, f'a move names an unknown state {m.get(k)!r}: {json.dumps(m, ensure_ascii=False)[:90]}')
        need(m, "on", where)
    nw, nh, nb = states_rail(sts, [dict(m) for m in moves], NARROW, where)
    try:
        ww, wh, wb = states_grid(sts, moves, WIDE, where)
    except VizError as e:
        if str(e).startswith("diagram "):
            raise
        ww, wh, wb = states_rail(sts, [dict(m) for m in moves], WIDE, where)
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


# ---------------------------------------------------------------- timeline

def timeline_draw(events, Wd):
    """Events down a spine in the order given, each with its time on its --hi plate and its line beside it (Academy's
    timeline reads a numeric scale; these times are text as the project writes them, so they are spaced evenly).
    The phone drawing (Wd < WIDE; TIMELINE_N units, theme.css scales it to its frame) sets each time over its line,
    the line as wide as the drawing (Bundle 3 end pass: beside a time column the line had about 150 units and a long
    time wrapped)."""
    stacked = Wd < WIDE
    sx = 8 + 6
    ax = sx + 14
    if stacked:
        TW = Wd - 8 - ax
        tx, TXW = ax, Wd - 8 - ax
    else:
        TW = min(170, max(tw(e["at"], R_NUM) for e in events) + 6)
        tx = ax + TW + 12
        TXW = min(Wd - 8 - tx, 520)
    body, y = [], 8
    marks = []
    for e in events:
        at = wrap(e["at"], R_NUM, TW - 6)
        line = wrap(e["text"], R_BODY, TXW)
        ah = len(at) * R_NUM[3]
        aw = width(at, R_NUM) + 6
        body.append(box(text(at, R_NUM, ax + 3, y), rect("num-bg", ax, y, aw, ah)))
        if stacked:
            body.append(text(line, R_BODY, tx, y + ah + 4))
            h = ah + 4 + len(line) * R_BODY[3]
        else:
            body.append(text(line, R_BODY, tx, y))
            h = max(ah, len(line) * R_BODY[3])
        marks.append(y + R_NUM[3] / 2)
        y += h + 14
    spine = wire([(sx, marks[0]), (sx, marks[-1])]) if len(marks) > 1 else ""
    ticks = "".join(rect("tick", sx - 4, m - 4, 8, 8) for m in marks)
    return Wd, y - 14 + 8, spine + ticks + "".join(body)


def timeline(d, where):
    events = need(d, "events", where, list)
    if not events:
        fail(where, "a timeline needs events")
    for e in events:
        only(e, ("at", "text"), where, "an event")
        need(e, "at", where), need(e, "text", where)
    nw, nh, nb = timeline_draw(events, TIMELINE_N)
    ww, wh, wb = timeline_draw(events, WIDE)
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


# ---------------------------------------------------------------- compare

def value_text(v):
    """A value as the data writes it: text as is, a number as JSON writes it."""
    return v if isinstance(v, str) else json.dumps(v)


def compare_bars(rows, Wd, phone):
    """Academy's compare: bars against the largest value, one per row; the largest (the peak) in orange. Wide: the
    label column at the left, wrapped at 240; phone: each label above its bar, the bar the drawing's width."""
    vals = [value_text(r["value"]) for r in rows]
    mx = max(r["value"] for r in rows) or 1
    VW = max(tw(v, R_NUM) for v in vals) + 14
    body, y = [], 8
    peak = max(r["value"] for r in rows)
    if not phone:
        labs = [wrap(r["label"], R_LABEL, 240) for r in rows]
        notes = [wrap(r.get("note", ""), R_NOTE, 240) for r in rows]
        LW = max(max(width(l, R_LABEL), width(nt, R_NOTE)) for l, nt in zip(labs, notes)) + 12
        bar_x = 8 + LW
        bar_w = Wd - 8 - bar_x - VW
        for r, lab, nt, v in zip(rows, labs, notes, vals):
            th = len(lab) * R_LABEL[3] + (len(nt) * R_NOTE[3] + 2 if nt else 0)
            rh = max(30, th + 12)
            cy = y + rh / 2
            body.append(text(lab, R_LABEL, bar_x - 10, cy - th / 2, "end"))
            if nt:
                body.append(text(nt, R_NOTE, bar_x - 10, cy - th / 2 + len(lab) * R_LABEL[3] + 2, "end"))
            body.append(_bar(r, bar_x, cy - 7, bar_w, mx, peak, v))
            y += rh
    else:
        bar_x, bar_w = 8, Wd - 16 - VW
        for r, v in zip(rows, vals):
            lab = wrap(r["label"], R_LABEL, Wd - 16)
            nt = wrap(r.get("note", ""), R_NOTE, Wd - 16)
            body.append(text(lab, R_LABEL, bar_x, y))
            y += len(lab) * R_LABEL[3]
            if nt:
                body.append(text(nt, R_NOTE, bar_x, y))
                y += len(nt) * R_NOTE[3]
            y += 4
            body.append(_bar(r, bar_x, y, bar_w, mx, peak, v))
            y += 14 + 14
    return Wd, y + 4, "".join(body)


def _bar(r, bar_x, top, bar_w, mx, peak, v):
    wv = bar_w * float(r["value"]) / mx
    cls = "bar peak" if r["value"] == peak else "bar"
    s = rect("track", bar_x, top, bar_w, 14) + rect(cls, bar_x, top, wv, 14)
    x = bar_x + wv + 8                                  # Academy's _val_x: beyond the bar, or beyond the track
    if x + tw(v, R_NUM) > bar_x + bar_w - 4:
        x = max(x, bar_x + bar_w + 6)
    return s + text([v], R_NUM, x, top)


def compare_table(rows, Wd):
    """Values that are text: a ruled table, label (and note) at the left, the value on its --hi plate at the right."""
    vals = [value_text(r["value"]) for r in rows]
    VW = min((Wd - 16) * 0.45, max(tw(v, R_NUM) for v in vals) + 6)
    LW = Wd - 16 - VW - 12
    body, y = [], 8
    for r, v in zip(rows, vals):
        lab = wrap(r["label"], R_LABEL, LW)
        nt = wrap(r.get("note", ""), R_NOTE, LW)
        vl = wrap(v, R_NUM, VW - 6)
        h = max(len(lab) * R_LABEL[3] + (len(nt) * R_NOTE[3] + 2 if nt else 0), len(vl) * R_NUM[3]) + 16
        body.append(wire([(8, y), (Wd - 8, y)], "rule"))
        body.append(text(lab, R_LABEL, 8, y + 8))
        if nt:
            body.append(text(nt, R_NOTE, 8, y + 8 + len(lab) * R_LABEL[3] + 2))
        vw = width(vl, R_NUM) + 6
        body.append(box(text(vl, R_NUM, Wd - 8 - vw + 3, y + 8), rect("num-bg", Wd - 8 - vw, y + 8, vw, len(vl) * R_NUM[3])))
        y += h
    body.append(wire([(8, y), (Wd - 8, y)], "rule"))
    return Wd, y + 8, "".join(body)


def compare(d, where):
    rows = need(d, "rows", where, list)
    if not rows:
        fail(where, "a compare needs rows")
    for r in rows:
        only(r, ("label", "value", "note"), where, "a row")
        need(r, "label", where), opt(r, "note", where)
        v = r.get("value")
        if isinstance(v, bool) or not isinstance(v, (str, int, float)) or (isinstance(v, str) and not v.strip()):
            fail(where, f'the row {r["label"]!r} needs a value, a number or text')
    numeric = all(isinstance(r["value"], (int, float)) for r in rows)
    if numeric and any(r["value"] < 0 for r in rows):
        fail(where, "compare draws values of 0 or more")
    if numeric:
        nw, nh, nb = compare_bars(rows, NARROW, True)
        ww, wh, wb = compare_bars(rows, WIDE, False)
    else:
        nw, nh, nb = compare_table(rows, NARROW)
        ww, wh, wb = compare_table(rows, WIDE)
    return [("viz-n", nw, nh, nb), ("viz-w", ww, wh, wb)]


# ---------------------------------------------------------------- render

KINDS = {"sitemap": sitemap, "decision": decision, "loop": loop, "flow": flow, "system": system, "states": states,
         "timeline": timeline, "compare": compare}


def check(name, data):
    """The frame every diagram carries: a known kind, a caption and a source. Raises VizError naming the diagram."""
    if not isinstance(data, dict):
        fail(name, "is not a JSON object")
    for key in ("caption", "source"):
        v = data.get(key)
        if not isinstance(v, str) or not v.strip():
            fail(name, f'has no {key}: every diagram carries "caption" and "source" (docs/CONTRACT.md)')
    if data.get("kind") not in KINDS:
        fail(name, f'unknown kind {data.get("kind")!r}; the kinds are {", ".join(KINDS)}')
    only(data, FRAME_KEYS + TOP_KEYS[data["kind"]], f"{name} ({data['kind']})", "the diagram")


def render(name, data, mode="full"):
    """diagrams/<name>.json, parsed -> the inline SVG of its drawings. mode "full" (the deep page, /method/): a phone
    one and a wide one. mode "method" (the method page's loop, row X31): those two and the ring, svg.viz-r, RING_W
    units wide (ring_draw). mode "brief" (the brief's one diagram): the compact drawing of BRIEF_FIELDS, a single
    svg.viz-brief.viz-1 BRIEF_W units wide whose desc is the names it draws; a kind without one draws its phone
    drawing alone. The data is checked in full either way, so the brief never draws what the deep page would refuse."""
    if mode not in MODES:
        fail(name, f"unknown mode {mode!r}; the modes are {', '.join(MODES)}")
    check(name, data)
    where = f"{name} ({data['kind']})"
    drawings = KINDS[data["kind"]](data, where)
    if mode == "method" and data["kind"] == "loop":
        ring = ring_draw(data["roles"])
        if ring:
            drawings = drawings + [("viz-r",) + ring]
    if mode == "brief":
        if data["kind"] in BRIEF_FIELDS:
            key, field = BRIEF_FIELDS[data["kind"]]
            desc = ". ".join(it[field] for it in data[key])
            return "".join(svg(data["kind"], which, w, h, body, data, desc) for which, w, h, body in brief(data, where))
        drawings = [("viz-1",) + x[1:] for x in drawings if x[0] in ("viz-n", "viz-1")][:1]
    return "".join(svg(data["kind"], which, w, h, body, data) for which, w, h, body in drawings)


if __name__ == "__main__":
    import sys
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            print(render(path, json.load(f)))
