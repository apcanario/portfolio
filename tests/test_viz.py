"""Tests for row C2: tools/viz.py, the diagram kinds of PLAN §5, and how build.py places them.

Standard library only, plus Playwright for the Browser class (skipped when Playwright or Chrome is missing):
python3 -m unittest discover -s tests
"""
import copy
import functools
import hashlib
import html
import http.server
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unicodedata
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import contrast  # noqa: E402
import viz  # noqa: E402

SVG = "{http://www.w3.org/2000/svg}"
REAL = sorted(ROOT.glob("content/*/diagrams/*.json"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _browser import CHROME  # noqa: E402
LONG = "Supercalifragilisticexpialidociousandthensomemorewithoutanyspaceatall"


def frame(kind, **body):
    return {"kind": kind, "caption": f"A {kind} fixture.", "source": "tests/test_viz.py, 27 Nov 2026", **body}


def chain(depth):
    node = {"label": f"Level {depth}", "note": "the deepest page", "state": "planned"}
    for k in range(depth - 1, -1, -1):
        node = {"label": f"Level {k}", "state": "live", "children": [node, {"label": f"Side {k}", "state": "cut"}]}
    return node


FIXTURES = {
    "sitemap": frame("sitemap", root={"label": "Home", "note": "the start", "state": "live", "children": [
        {"label": "Shop", "state": "live", "children": [{"label": "Cart"}, {"label": "Checkout", "state": "planned"}]},
        {"label": "Help", "note": "questions people asked", "state": "cut"}]}),
    "sitemap-deep": frame("sitemap", root=chain(12)),
    "sitemap-long": frame("sitemap", root={"label": LONG, "note": LONG + " and a note that runs on for a long while", "children": [
        {"label": "A page whose name is a whole sentence about what the page is for", "note": LONG},
        {"label": "Short"}]}),
    "sitemap-empty-children": frame("sitemap", root={"label": "Only", "children": []}),
    "decision": frame("decision", tree={"ask": "Is it raining?", "yes": {"end": "Take the umbrella", "note": "the long one"},
                                        "no": {"ask": "Is it cold?", "no": {"end": "Go"}, "yes": {"end": "Coat"}}}),
    "decision-deep": frame("decision", tree=functools.reduce(
        lambda node, k: {"ask": f"Question {k}: does the long question wrap inside its box as it should?",
                         "yes": {"end": f"Outcome {k}", "note": "a note under the outcome"}, "no": node},
        range(7, 0, -1), {"end": "Last outcome", "note": LONG})),
    "loop": frame("loop", roles=[{"who": "Me", "job": "Decide"}, {"who": "Builder", "job": "Builds the row " * 6},
                                 {"who": LONG, "job": LONG}]),
    "loop-one": frame("loop", roles=[{"who": "Me", "job": "Everything"}]),
    "loop-twelve": frame("loop", roles=[{"who": w, "job": "a job"} for w in (
        "Me", "Design chat (most capable model)", "Main chat (Sonnet 5.5)", "Builder", "Reviewer", "Fixer",
        "Applier and filer", "Fresh checker", "Scripts", "Player", "Me, on a phone", "Pull request")]),
    "flow": frame("flow", steps=[{"label": "Read the row"}, {"label": "Build", "note": "on a branch"}, {"label": "Ship"}]),
    "flow-branches": frame("flow", steps=[
        {"label": "Draft", "note": "from the brief", "branches": [
            {"when": "rewrite open", "label": "Stop", "note": "the earlier unit first"},
            {"when": "brief missing", "label": "Ask for the brief"},
            {"when": "source down", "label": "Mark unverified", "note": LONG}]},
        {"label": "Fresh check", "branches": [{"when": "rewrite", "label": "Discard the draft"}, {"label": "Note it"}]},
        {"label": "Apply"},
        {"label": "File", "branches": [{"when": "build fails", "label": "Fix the build"}]},
        {"label": "Publish " + LONG}]),
    "system": frame("system", lanes=[
        {"name": "In", "nodes": [{"id": "a", "label": "content folder"}, {"id": "b", "label": "theme"}]},
        {"name": "Engine", "nodes": [{"id": "c", "label": "build"}, {"id": "d", "label": "viz"}, {"id": "e", "label": "topo"}]},
        {"name": "Checks", "nodes": [{"id": "f", "label": "check"}]},
        {"name": "Out", "nodes": [{"id": "g", "label": "site"}, {"id": "h", "label": LONG}]}],
        edges=[{"from": "a", "to": "c", "label": "read"}, {"from": "b", "to": "c"}, {"from": "d", "to": "c", "label": "svg"},
               {"from": "e", "to": "c"}, {"from": "c", "to": "f"}, {"from": "f", "to": "g", "label": "passes"},
               {"from": "c", "to": "h", "label": "skips a lane"}, {"from": "g", "to": "a", "label": "feedback, long way up"},
               {"from": "f", "to": "d", "label": "fails"}]),
    # a node directly above another, each with one port, and two edges that cross: the stems must not line up
    "system-stacked": frame("system", lanes=[
        {"name": "Top", "nodes": [{"id": "p", "label": "left source"}, {"id": "q", "label": "right source"}]},
        {"name": "Bottom", "nodes": [{"id": "r", "label": "left target"}, {"id": "s", "label": "right target"}]}],
        edges=[{"from": "p", "to": "s", "label": "crosses over"}, {"from": "q", "to": "r"}]),
    "system-column": frame("system", lanes=[
        {"name": "One", "nodes": [{"id": "a", "label": "a"}]}, {"name": "Two", "nodes": [{"id": "b", "label": "b"}]},
        {"name": "Three", "nodes": [{"id": "c", "label": "c"}]}],
        edges=[{"from": "a", "to": "b", "label": "first"}, {"from": "b", "to": "c"}, {"from": "a", "to": "c", "label": "skip"},
               {"from": "c", "to": "a", "label": "back up"}, {"from": "b", "to": "a"}]),
    "system-lane": frame("system", lanes=[
        {"name": "A lane with a long name that runs across", "nodes": [
            {"id": "a", "label": "first"}, {"id": "b", "label": "second"}, {"id": "c", "label": "third"}]},
        {"name": "Below", "nodes": [{"id": "d", "label": "fourth"}]}],
        edges=[{"from": "a", "to": "b"}, {"from": "c", "to": "a", "label": "around"}, {"from": "d", "to": "a"},
               {"from": "d", "to": "b"}, {"from": "d", "to": "c"}, {"from": "b", "to": "d", "label": "down"}]),
    "wide-chars": frame("system", lanes=[
        {"name": "日本語のレーン", "nodes": [{"id": "j", "label": "設定画面から通知を受け取る"}, {"id": "e", "label": "🚀🚀 launch 🎉🎉🎉"}]},
        {"name": "Mixed", "nodes": [{"id": "m", "label": "cafe\u0301 cre\u0300me, nai\u0308ve"}]}],
        edges=[{"from": "j", "to": "m", "label": "送信する"}, {"from": "e", "to": "m", "label": "✅ done"}]),
    "states": frame("states", states=[{"id": "draft", "label": "Draft"}, {"id": "check", "label": "In check"},
                                      {"id": "filed", "label": "Filed"}, {"id": "live", "label": "Live"},
                                      {"id": "stale", "label": "Stale, waiting for the six-month check"}],
                    moves=[{"from": "draft", "to": "check", "on": "written"}, {"from": "check", "to": "draft", "on": "rewrite"},
                           {"from": "check", "to": "filed", "on": "held"}, {"from": "filed", "to": "live", "on": "published"},
                           {"from": "live", "to": "stale", "on": "six months"}, {"from": "stale", "to": "draft", "on": "patch or rewrite"},
                           {"from": "live", "to": "live", "on": "rebuilt"}]),
    "states-far": frame("states", states=[{"id": f"s{k}", "label": f"State {k}"} for k in range(10)],
                        moves=[{"from": "s0", "to": "s9", "on": "jump across every row"},
                               {"from": "s9", "to": "s0", "on": "back"}, {"from": "s3", "to": "s4", "on": "next"}]),
    "timeline": frame("timeline", events=[{"at": "25 Nov 2026", "text": "First screen"},
                                          {"at": "26 Nov 2026, evening", "text": "v1 cut down to two games " * 5},
                                          {"at": "27 Nov", "text": LONG}]),
    "compare": frame("compare", rows=[{"label": "Before", "value": 13, "note": "minutes"}, {"label": "After", "value": 2.5},
                                      {"label": "Zero", "value": 0}]),
    "compare-text": frame("compare", rows=[{"label": "From the idea to the first screen", "value": "13 min"},
                                           {"label": "Commits", "value": "45", "note": "on main"},
                                           {"label": LONG, "value": "a value that is a whole sentence"}]),
}


# ---------------------------------------------------------------- helpers

def drawings(svg_html):
    """[(class, ElementTree root)] of the drawings render() returned."""
    out = []
    for m in re.finditer(r"<svg .*?</svg>", svg_html, re.S):
        root = ET.fromstring(m.group(0))
        out.append((root.get("class"), root))
    return out


def strings(data):
    """Every value of a diagram's data as text: strings, and numbers as JSON writes them."""
    out = []

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str):
            out.append(" ".join(v.split()))
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            out.append(json.dumps(v))
    walk(data)
    return out


def texts(root):
    return [(t.get("class"), t.text or "") for t in root.iter(SVG + "text")]


ROLES = {r[0]: r for r in (viz.R_LABEL, viz.R_NOTE, viz.R_BODY, viz.R_TAG, viz.R_NUM, viz.R_LINK, viz.R_ON, viz.R_ONNOTE, viz.R_LEAD)}
ROLES["t-ontag"] = ("t-ontag",) + viz.R_TAG[1:]


def extent(t):
    """The estimated box of a text element (x0, y0, x1, y1), from viz's own fixed-width measure."""
    role = ROLES[t.get("class")]
    w = viz.tw(t.text or "", role)
    x, y = float(t.get("x")), float(t.get("y"))
    a = t.get("text-anchor") or "start"
    x0 = x - {"start": 0, "middle": w / 2, "end": w}[a]
    return x0, y - role[1] * 0.8, x0 + w, y + role[1] * 0.25


def render(data, name="fixture"):
    return viz.render(name, copy.deepcopy(data))


# ---------------------------------------------------------------- tests

class Kinds(unittest.TestCase):
    def test_all_eight_kinds(self):
        self.assertEqual(sorted(viz.KINDS), sorted(viz.KINDS_DOC))
        self.assertEqual({d["kind"] for d in FIXTURES.values()}, set(viz.KINDS))

    def test_every_fixture_and_real_diagram_draws(self):
        for name, data in list(FIXTURES.items()) + [(str(f), json.loads(f.read_text(encoding="utf-8"))) for f in REAL]:
            with self.subTest(name):
                out = drawings(render(data, name))
                self.assertEqual([c.split()[-1] for c, _ in out], ["viz-n", "viz-w"])

    def test_fifteen_real_diagrams(self):
        # every diagram file of every project (20 with rstr's five); counted from the folders, not a literal
        self.assertTrue(REAL)
        self.assertEqual(len(REAL), sum(len(list(d.glob("diagrams/*.json"))) for d in (ROOT / "content").iterdir()))
        kinds = {json.loads(f.read_text())["kind"] for f in REAL}
        self.assertTrue({"sitemap", "decision", "loop", "system"} <= kinds)
        self.assertTrue(kinds <= set(viz.KINDS_DOC), kinds - set(viz.KINDS_DOC))   # rstr's findings.json: a compare


class Labels(unittest.TestCase):
    """Every text node is a piece of a value of the diagram's data, or one of viz.UI_WORDS."""

    def check(self, name, data):
        vals = strings({k: v for k, v in data.items() if k not in ("kind", "caption", "source")})
        for cls, root in drawings(render(data, name)):
            for role, t in texts(root):
                with self.subTest(name=name, drawing=cls, text=t):
                    self.assertTrue(t.strip(), "an empty text node")
                    self.assertTrue(t in viz.UI_WORDS or any(t in v for v in vals), f"{t!r} is not in the data")

    def test_fixtures(self):
        for name, data in FIXTURES.items():
            self.check(name, data)

    def test_real_diagrams(self):
        for f in REAL:
            self.check(str(f), json.loads(f.read_text(encoding="utf-8")))

    def test_every_data_label_is_drawn(self):
        """Nothing in the data is dropped: each label's words all appear, in order, in the drawn text."""
        for f in REAL:
            data = json.loads(f.read_text(encoding="utf-8"))
            for cls, root in drawings(render(data, str(f))):
                drawn = "".join(t for _, t in texts(root)).replace(" ", "")
                for v in strings({k: v for k, v in data.items() if k not in ("kind", "caption", "source")}):
                    if re.fullmatch(r"[a-z]+", v) and v not in ("planned", "cut"):
                        continue  # ids and the live state are not drawn
                    with self.subTest(f=str(f), drawing=cls, value=v):
                        self.assertIn(v.replace(" ", ""), drawn)

    def test_ui_words_are_only_answers_and_order_numbers(self):
        self.assertEqual(viz.UI_WORDS, frozenset({"yes", "no"}) | frozenset(f"{k:02d}" for k in range(1, 100)))


class Frame(unittest.TestCase):
    def test_no_caption_or_no_source_stops(self):
        for key in ("caption", "source"):
            for bad in (None, "", "   "):
                data = dict(FIXTURES["loop"])
                if bad is None:
                    data.pop(key)
                else:
                    data[key] = bad
                with self.subTest(key=key, value=bad), self.assertRaises(viz.VizError) as e:
                    viz.render("loop-x", data)
                self.assertIn("loop-x", str(e.exception))
                self.assertIn(key, str(e.exception))

    def test_build_stops_naming_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "r"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("site", ".git", "__pycache__", "reference"))
            for key in ("caption", "source"):
                f = root / "content" / "rlx" / "diagrams" / "ia.json"
                data = json.loads((ROOT / "content" / "rlx" / "diagrams" / "ia.json").read_text(encoding="utf-8"))
                del data[key]
                f.write_text(json.dumps(data), encoding="utf-8")
                with self.subTest(key=key), self.assertRaises(ValueError) as e:
                    build.build(root=root, out=pathlib.Path(tmp) / "s")
                self.assertIn(str(pathlib.Path("rlx") / "diagrams" / "ia.json"), str(e.exception))
                self.assertIn(key, str(e.exception))

    def test_unknown_kind_stops(self):
        with self.assertRaises(viz.VizError):
            viz.render("x", frame("pie", rows=[]))

    def test_role_img_label_title_desc(self):
        for name, data in FIXTURES.items():
            for cls, root in drawings(render(data, name)):
                with self.subTest(name=name, drawing=cls):
                    self.assertEqual(root.get("role"), "img")
                    self.assertEqual(root.get("aria-label"), data["caption"])
                    self.assertEqual(root.find(SVG + "title").text, data["caption"])
                    self.assertTrue(root.find(SVG + "desc").text)

    def test_styled_only_by_classes(self):
        for name, data in FIXTURES.items():
            out = render(data, name)
            with self.subTest(name):
                self.assertNotRegex(out, r'\s(?:style|fill|stroke|color|font-family|font-size|rx|ry)=')
                self.assertNotIn("<style", out)
                self.assertNotRegex(out, r"#[0-9a-fA-F]{3,6}\b")

    def test_every_class_has_a_rule(self):
        css = (ROOT / "design" / "theme.css").read_text(encoding="utf-8")
        used = set()
        for name, data in FIXTURES.items():
            used |= {c for cl in re.findall(r'class="([^"]+)"', render(data, name)) for c in cl.split()}
        ruled = set(re.findall(r"\.([\w-]+)", re.sub(r"/\*.*?\*/", "", css, flags=re.S)))
        kinds = {f"viz-{k}" for k in viz.KINDS}  # hooks for a later row; no rule needs them
        self.assertEqual(sorted(used - ruled - kinds - {"box", "edge"}), [])  # g.box, g.edge: groups, no style

    def test_deterministic_across_processes(self):
        code = ("import sys, json, hashlib; sys.path.insert(0, %r); import viz; "
                "d = json.loads(sys.stdin.read()); "
                "print(hashlib.sha256(''.join(viz.render(k, v) for k, v in sorted(d.items())).encode()).hexdigest())"
                % str(ROOT / "tools"))
        payload = json.dumps(FIXTURES)
        digests = set()
        for seed in ("0", "1", "random"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            out = subprocess.run([sys.executable, "-c", code], input=payload, env=env, capture_output=True, text=True, check=True)
            digests.add(out.stdout.strip())
        local = hashlib.sha256("".join(viz.render(k, copy.deepcopy(v)) for k, v in sorted(FIXTURES.items())).encode()).hexdigest()
        self.assertEqual(digests, {local})


class EdgeCases(unittest.TestCase):
    def test_unknown_sitemap_state_stops(self):
        data = copy.deepcopy(FIXTURES["sitemap"])
        data["root"]["children"][0]["state"] = "archived"
        with self.assertRaises(viz.VizError) as e:
            viz.render("ia", data)
        self.assertIn("archived", str(e.exception))

    def test_move_to_unknown_state_stops(self):
        data = copy.deepcopy(FIXTURES["states"])
        data["moves"].append({"from": "draft", "to": "nowhere", "on": "lost"})
        with self.assertRaises(viz.VizError) as e:
            viz.render("states", data)
        self.assertIn("nowhere", str(e.exception))

    def test_edge_to_unknown_node_stops(self):
        data = copy.deepcopy(FIXTURES["system"])
        data["edges"].append({"from": "a", "to": "zz"})
        with self.assertRaises(viz.VizError):
            viz.render("system", data)

    def test_question_needs_yes_and_no(self):
        with self.assertRaises(viz.VizError):
            viz.render("d", frame("decision", tree={"ask": "Only one?", "yes": {"end": "Fine"}}))

    def test_empty_children_is_a_leaf(self):
        a = render(FIXTURES["sitemap-empty-children"])
        b = render(frame("sitemap", root={"label": "Only"}))
        self.assertEqual(a, b)

    def test_deep_tree_on_a_phone(self):
        """Twelve levels: the phone drawing shrinks its indent before its boxes, and widens (to scroll) only past that."""
        (_, n), _ = drawings(render(FIXTURES["sitemap-deep"]))
        rects = [r for r in n.iter(SVG + "rect")]
        self.assertTrue(all(float(r.get("width")) >= 150 for r in rects))
        self.assertLessEqual(float(n.get("width")), viz.NARROW + 70)

    def test_states_across_rows_fall_back_to_the_rail(self):
        out = render(FIXTURES["states-far"])
        self.assertEqual(len(drawings(out)), 2)

    def test_long_word_is_broken_into_pieces_of_itself(self):
        lines = viz.wrap(LONG, viz.R_LABEL, 100)
        self.assertGreater(len(lines), 1)
        self.assertEqual("".join(lines), LONG)
        self.assertTrue(all(viz.tw(ln, viz.R_LABEL) <= 100 for ln in lines))


class Geometry(unittest.TestCase):
    """Static: with viz's own measure, every text sits inside its box and every shape inside the viewBox. The Browser
    class checks the same with the real font."""

    def test_inside(self):
        cases = list(FIXTURES.items()) + [(str(f), json.loads(f.read_text(encoding="utf-8"))) for f in REAL]
        for name, data in cases:
            for cls, root in drawings(render(data, name)):
                W, H = float(root.get("width")), float(root.get("height"))
                for t in root.iter(SVG + "text"):
                    x0, y0, x1, y1 = extent(t)
                    with self.subTest(name=name, drawing=cls, text=t.text):
                        self.assertGreaterEqual(x0, -0.5)
                        self.assertLessEqual(x1, W + 0.5)
                        self.assertGreaterEqual(y0, -0.5)
                        self.assertLessEqual(y1, H + 0.5)
                for r in root.iter(SVG + "rect"):
                    x, y, w, h = (float(r.get(k)) for k in ("x", "y", "width", "height"))
                    with self.subTest(name=name, drawing=cls, rect=r.get("class")):
                        self.assertTrue(-0.5 <= x and x + w <= W + 0.5 and -0.5 <= y and y + h <= H + 0.5)
                for g in root.iter(SVG + "g"):
                    if g.get("class") != "box":
                        continue
                    r = g[0]
                    x, y, w, h = (float(r.get(k)) for k in ("x", "y", "width", "height"))
                    for t in g.iter(SVG + "text"):
                        x0, y0, x1, y1 = extent(t)
                        with self.subTest(name=name, drawing=cls, boxed=t.text):
                            self.assertTrue(x - 0.5 <= x0 and x1 <= x + w + 0.5 and y - 0.5 <= y0 and y1 <= y + h + 0.5,
                                            (x0, y0, x1, y1, x, y, w, h))

    def test_real_phone_drawings_fit_a_360_phone(self):
        for f in REAL:
            (cls, n), _ = drawings(render(json.loads(f.read_text(encoding="utf-8")), str(f)))
            with self.subTest(str(f)):
                self.assertLessEqual(float(n.get("width")), 332)


class BriefMode(unittest.TestCase):
    """Row R4 fix: render(name, data, "brief"), the brief's compact drawing, declared by viz.BRIEF_FIELDS: per kind,
    the one field of each item it draws. One svg.viz-brief.viz-1, BRIEF_W units (it fits the 292 px frame of a 320 px
    phone), its names in order and nothing else of the data; its desc is those names. A kind without a compact
    drawing draws its phone drawing alone, as viz-1."""

    def brief(self, data, name="fixture"):
        return viz.render(name, copy.deepcopy(data), "brief")

    def test_declared_as_data(self):
        self.assertEqual(viz.BRIEF_FIELDS, {"loop": ("roles", "who"), "flow": ("steps", "label")})
        self.assertLessEqual(viz.BRIEF_W, 292 - 4)
        with self.assertRaises(viz.VizError):
            viz.render("x", copy.deepcopy(FIXTURES["loop"]), "tiny")

    def test_names_only_in_order(self):
        cases = [(n, d) for n, d in FIXTURES.items() if d["kind"] in viz.BRIEF_FIELDS]
        cases += [(str(f), json.loads(f.read_text(encoding="utf-8"))) for f in REAL]
        cases = [(n, d) for n, d in cases if d["kind"] in viz.BRIEF_FIELDS]
        self.assertTrue(any(d["kind"] == "flow" for _, d in cases) and any(d["kind"] == "loop" for _, d in cases))
        for name, data in cases:
            with self.subTest(name):
                out = drawings(self.brief(data, name))
                self.assertEqual(len(out), 1)
                cls, root = out[0]
                chain = data["kind"] == "loop"
                self.assertEqual(cls, f"viz viz-{data['kind']} viz-brief {'viz-chain ' if chain else ''}viz-1")
                self.assertLessEqual(float(root.get("width")), viz.BRIEF_W)
                key, field = viz.BRIEF_FIELDS[data["kind"]]
                names = [it[field] for it in data[key]]
                labels = [t.text for t in root.iter(SVG + "text") if t.get("class") in ("t-label", "t-lead")]
                self.assertEqual(" ".join(labels).replace(" ", ""), "".join(names).replace(" ", ""))
                nums = [t.text for t in root.iter(SVG + "text") if t.get("class") == "t-num"]
                self.assertEqual(nums, [] if chain else list(viz.ORDINALS[:len(names)]))
                self.assertEqual(root.find(SVG + "desc").text, ". ".join(names))
                self.assertEqual(len(root.findall(f".//{SVG}path[@class='head']")),
                                 len(names) - 1 + (1 if chain and len(names) > 1 else 0))
                for t in root.iter(SVG + "text"):   # inside the drawing, by viz's own measure
                    x0, y0, x1, y1 = extent(t)
                    self.assertTrue(x0 >= -0.5 and x1 <= float(root.get("width")) + 0.5, t.text)

    def test_compact_is_short(self):
        """Row R6: each real loop's chain is at most CHAIN_MAX_H (260) units tall at BRIEF_W (288) units wide."""
        self.assertEqual((viz.CHAIN_MAX_H, viz.BRIEF_W), (260, 288))
        seen = 0
        for f in REAL:
            data = json.loads(f.read_text(encoding="utf-8"))
            if data["kind"] != "loop":
                continue
            seen += 1
            (_, root), = drawings(self.brief(data, str(f)))
            with self.subTest(str(f)):
                self.assertEqual(float(root.get("width")), viz.BRIEF_W)
                self.assertLessEqual(float(root.get("height")), viz.CHAIN_MAX_H)
        self.assertEqual(seen, len(list((ROOT / "content").glob("*/diagrams/loop.json"))))

    def test_other_kinds_draw_their_phone_drawing_alone(self):
        for kind in ("sitemap", "decision", "states", "system", "timeline", "compare"):
            data = FIXTURES[kind]
            full = drawings(render(data, kind))
            out = drawings(self.brief(data, kind))
            with self.subTest(kind):
                self.assertEqual(len(out), 1)
                self.assertTrue(out[0][0].endswith(" viz-1"))
                self.assertEqual(out[0][1].get("width"), full[0][1].get("width"))

    def test_brief_mode_checks_the_data_in_full(self):
        bad = copy.deepcopy(FIXTURES["loop"])
        bad["roles"][0]["extra"] = "x"
        with self.assertRaises(viz.VizError):
            self.brief(bad)


class Chain(unittest.TestCase):
    """Row R6: the brief's loop as a chain. Passing fixtures: the real loops, `loop` (a name with no space, broken
    between characters), `loop-one` and `loop-twelve`; failing: a role without a who, and a chain past the ceiling
    (twenty roles of long names), which is drawn whole, every name, and reported by its height (never cut)."""

    def chain(self, data):
        (cls, root), = drawings(viz.render("loop", copy.deepcopy(data), "brief"))
        return root

    def boxes(self, root):
        out = []
        for g in root.iter(SVG + "g"):
            if g.get("class") == "box":
                r = g[0]
                out.append((r.get("class"), _rect(r), "".join(t.text for t in g.iter(SVG + "text"))))
        return out

    def test_first_role_is_the_orange_block(self):
        for f in [f for f in REAL if f.name == "loop.json"] + [None]:
            data = json.loads(f.read_text(encoding="utf-8")) if f else FIXTURES["loop"]
            root = self.chain(data)
            bx = self.boxes(root)
            with self.subTest(str(f)):
                self.assertEqual([c for c, _, _ in bx], ["lead"] + ["node"] * (len(bx) - 1))
                self.assertEqual(len(bx), len(data["roles"]))
                lead = [t.text for t in root.iter(SVG + "text") if t.get("class") == "t-lead"]
                self.assertEqual("".join(lead).replace(" ", ""), data["roles"][0]["who"].replace(" ", ""))
        for f in (ROOT / "content").glob("*/diagrams/loop.json"):
            self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["roles"][0]["who"], "Me", str(f))

    def test_left_to_right_then_down_no_overlap(self):
        cases = [(str(f), json.loads(f.read_text(encoding="utf-8"))) for f in REAL if f.name == "loop.json"]
        cases += [("loop", FIXTURES["loop"]), ("loop-twelve", FIXTURES["loop-twelve"])]
        for name, data in cases:
            bx = [r for _, r, _ in self.boxes(self.chain(data))]
            with self.subTest(name):
                for a, b in zip(bx, bx[1:]):   # the next box is to the right on the same row, or on a lower row
                    self.assertTrue((abs(a[1] - b[1]) < 0.05 and b[0] > a[2]) or b[1] > a[3], (a, b))
                for i, a in enumerate(bx):
                    for b in bx[i + 1:]:
                        self.assertFalse(_hits(a, b), (a, b))
                for a in bx:
                    self.assertGreaterEqual(a[0], viz.CHAIN_X0 - 0.05)
                    self.assertLessEqual(a[2], viz.BRIEF_W + 0.05)

    def test_one_role_has_no_arrow(self):
        root = self.chain(FIXTURES["loop-one"])
        self.assertEqual(root.findall(f".//{SVG}path[@class='head']"), [])
        self.assertEqual([c for c, _, _ in self.boxes(root)], ["lead"])

    def test_same_data_same_bytes(self):
        for name in ("loop", "loop-twelve"):
            a = viz.render("loop", copy.deepcopy(FIXTURES[name]), "brief")
            b = viz.render("loop", copy.deepcopy(FIXTURES[name]), "brief")
            self.assertEqual(a, b)

    def test_failing_fixtures(self):
        bad = copy.deepcopy(FIXTURES["loop"])
        del bad["roles"][1]["who"]
        with self.assertRaises(viz.VizError):
            viz.render("loop", bad, "brief")
        tall = frame("loop", roles=[{"who": f"Role {k} with a long name of its own", "job": "x"} for k in range(20)])
        root = self.chain(tall)
        self.assertGreater(float(root.get("height")), viz.CHAIN_MAX_H)
        self.assertEqual(len(self.boxes(root)), 20)


class Ring(unittest.TestCase):
    """Row X31: the method page's loop as a ring (mode "method", svg.viz-r, viz.ring_draw), RING_W units wide: the
    roles in two columns, the first half down the left and the rest up the right; one box per role, one arrow per role
    (each to the next, and the return from the last to the first); no box over another, every text inside its box;
    the same bytes twice; one role draws no ring, and every other kind draws in mode "method" what it draws in full."""

    CASES = None

    def setUp(self):
        two = frame("loop", roles=[{"who": "Me", "job": "Asks"}, {"who": "Agent", "job": "Answers"}])
        three = frame("loop", roles=[{"who": f"Role {k}", "job": f"Job {k}"} for k in range(3)])
        self.cases = [(str(f), json.loads(f.read_text(encoding="utf-8"))) for f in REAL if f.name == "loop.json"]
        self.cases += [("loop", FIXTURES["loop"]), ("loop-twelve", FIXTURES["loop-twelve"]), ("two", two),
                       ("three", three)]

    def ring(self, data):
        got = [(c, r) for c, r in drawings(viz.render("loop", copy.deepcopy(data), "method")) if "viz-r" in c]
        return got[0][1] if got else None

    def test_every_role_a_box_and_an_arrow(self):
        for name, data in self.cases:
            root = self.ring(data)
            n = len(data["roles"])
            with self.subTest(name):
                self.assertEqual(float(root.get("width")), viz.RING_W)
                boxes = [_rect(g[0]) for g in root.iter(SVG + "g") if g.get("class") == "box" and
                         g[0].get("class") == "node"]
                self.assertEqual(len(boxes), n)
                self.assertEqual(len(root.findall(f".//{SVG}path[@class='head']")), n)
                for i, a in enumerate(boxes):
                    for b in boxes[i + 1:]:
                        self.assertFalse(_hits(a, b), (a, b))
                rows = (n + 1) // 2
                left, right = boxes[:rows], boxes[rows:]
                for a, b in zip(left, left[1:]):        # down the left column
                    self.assertGreater(b[1], a[3])
                    self.assertAlmostEqual(a[0], b[0])
                for a, b in zip(right, right[1:]):      # up the right column
                    self.assertLess(b[3], a[1])
                for b in right:
                    self.assertGreater(b[0], left[0][2])
                if right:                               # the turn is at the foot: the first right box on the last row
                    self.assertAlmostEqual(right[0][1], left[-1][1])
                W, H = float(root.get("width")), float(root.get("height"))
                for g in root.iter(SVG + "g"):
                    if g.get("class") != "box" or g[0].get("class") != "node":
                        continue
                    x, y, x1, y1 = _rect(g[0])
                    self.assertTrue(0 <= x and x1 <= W and 0 <= y and y1 <= H)
                    for t in g.iter(SVG + "text"):
                        a0, b0, a1, b1 = extent(t)
                        self.assertTrue(x - 0.5 <= a0 and a1 <= x1 + 0.5 and y - 0.5 <= b0 and b1 <= y1 + 0.5, t.text)

    def test_every_word_of_the_data_is_drawn(self):
        for name, data in self.cases:
            root = self.ring(data)
            drawn = " ".join(t.text for t in root.iter(SVG + "text"))
            for r in data["roles"]:
                for w in (r["who"] + " " + r["job"]).split():
                    with self.subTest(name=name, word=w):
                        self.assertIn(w[:6], drawn.replace(" ", "") if len(w) > 20 else drawn)

    def test_same_data_same_bytes(self):
        for name, data in self.cases:
            self.assertEqual(viz.render("loop", copy.deepcopy(data), "method"),
                             viz.render("loop", copy.deepcopy(data), "method"), name)

    def test_one_role_no_ring_and_other_kinds_unchanged(self):
        self.assertIsNone(self.ring(FIXTURES["loop-one"]))
        self.assertIsNone(viz.ring_draw([{"who": "Me", "job": "All"}]))
        for name, data in FIXTURES.items():
            if data["kind"] == "loop":
                continue
            self.assertEqual(viz.render(name, copy.deepcopy(data), "method"), viz.render(name, copy.deepcopy(data)),
                             name)
        full = viz.render("loop", copy.deepcopy(FIXTURES["loop"]))
        self.assertTrue(viz.render("loop", copy.deepcopy(FIXTURES["loop"]), "method").startswith(full))


def _decisions(held, work):
    return ([{"title": f"Held {k}", "verdict": "held"} for k in range(held)]
            + [{"title": f"Work {k}", "verdict": "needs work"} for k in range(work)])


class Verdicts(unittest.TestCase):
    """Row R6: the verdict bar from case.toml's [[decisions]]: one segment per decision, held first in ink, then
    needs work in orange, the two counts (build.tally's) as its labels. Passing fixtures: each folder's decisions, a
    mixed order, lopsided counts; failing: an unknown or missing verdict, no decisions."""

    def parts(self, out):
        (cls, root), = drawings(out)
        segs = [r.get("class") for r in root.iter(SVG + "rect") if r.get("class", "").startswith("seg-")]
        labels = [t.text for t in root.iter(SVG + "text")]
        return cls, root, segs, labels

    def test_each_folder(self):
        import tomllib
        for d in sorted((ROOT / "content").iterdir()):
            if not (d / "case.toml").exists():
                continue
            decisions = tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))["decisions"]
            p = {"id": d.name, "case": {"decisions": decisions}}
            cls, root, segs, labels = self.parts(build.verdict_bar(p, viz))
            nums = re.findall(r'<span class="value">(\d+)</span>', build.tally(decisions))
            words = re.findall(r'<span class="word">([^<]+)</span>', build.tally(decisions))
            with self.subTest(d.name):
                self.assertEqual(cls, "viz viz-verdicts viz-1")
                self.assertEqual(len(segs), len(decisions))
                held = sum(x["verdict"] == "held" for x in decisions)
                self.assertEqual(segs, ["seg-held"] * held + ["seg-work"] * (len(decisions) - held))
                self.assertEqual(labels, [f"{nums[0]} {words[0]}", f"{nums[1]} {words[1]}"])
                self.assertEqual(float(root.get("width")), viz.BRIEF_W)

    def test_held_first_whatever_the_order(self):
        mixed = [{"title": "b", "verdict": "needs work"}, {"title": "a", "verdict": "held"},
                 {"title": "c", "verdict": "needs work"}, {"title": "d", "verdict": "held"}]
        _, root, segs, labels = self.parts(viz.render_verdicts(mixed))
        self.assertEqual(segs, ["seg-held", "seg-held", "seg-work", "seg-work"])
        self.assertEqual(labels, ["2 held", "2 need work"])
        self.assertEqual(root.find(SVG + "title").text, "2 held. 2 need work")
        self.assertEqual(root.find(SVG + "desc").text, "held: a. held: d. needs work: b. needs work: c")
        xs = [float(r.get("x")) for r in root.iter(SVG + "rect") if r.get("class", "").startswith("seg-")]
        self.assertEqual(xs, sorted(xs))

    def test_labels_inside_and_apart(self):
        for held, work in ((1, 11), (11, 1), (6, 6), (0, 2), (12, 12)):
            _, root, _, _ = self.parts(viz.render_verdicts(_decisions(held, work)))
            W = float(root.get("width"))
            boxes = [_rect(g[0]) for g in root.iter(SVG + "g") if g.get("class") == "box"]
            with self.subTest((held, work)):
                self.assertEqual(len(boxes), 2)
                self.assertFalse(_hits(boxes[0], boxes[1]))
                for b in boxes:
                    self.assertTrue(b[0] >= 0 and b[2] <= W)
                for t in root.iter(SVG + "text"):
                    x0, _, x1, _ = extent(t)
                    self.assertTrue(x0 >= -0.5 and x1 <= W + 0.5)

    def test_worded_as_tally(self):
        """The labels agree with build.tally: `1 needs work`, `N need work` (0 and 2 or more), `N held` always."""
        for held, work in ((1, 1), (3, 0), (0, 2), (6, 6), (11, 1)):
            ds = _decisions(held, work)
            _, _, _, labels = self.parts(viz.render_verdicts(ds))
            t = build.tally(ds)
            with self.subTest((held, work)):
                self.assertEqual(labels, [f"{a} {b}" for a, b in zip(
                    re.findall(r'<span class="value">(\d+)</span>', t), re.findall(r'<span class="word">([^<]+)</span>', t))])

    def test_too_many_to_draw(self):
        """A segment never goes under viz.SEG_MIN units: 91 decisions fit the 288-unit bar, 92 stop it (and 136,
        where the width went negative before the fix)."""
        _, root, segs, _ = self.parts(viz.render_verdicts(_decisions(50, 41)))
        self.assertEqual(len(segs), 91)
        widths = [float(r.get("width")) for r in root.iter(SVG + "rect") if r.get("class", "").startswith("seg-")]
        self.assertGreaterEqual(min(widths), viz.SEG_MIN - 0.05)
        for n in (92, 136, 400):
            with self.subTest(n), self.assertRaisesRegex(viz.VizError, "do not fit"):
                viz.render_verdicts(_decisions(n // 2, n - n // 2))

    def test_same_data_same_bytes(self):
        self.assertEqual(viz.render_verdicts(_decisions(5, 4)), viz.render_verdicts(_decisions(5, 4)))

    def test_failing_fixtures(self):
        for bad in ([], [{"title": "x", "verdict": "maybe"}], [{"title": "x"}], "held"):
            with self.subTest(bad), self.assertRaises(viz.VizError):
                viz.render_verdicts(bad)


class CaseTimeline(unittest.TestCase):
    """Row R6: the existing timeline kind fed case.toml's [[timeline]] by build.timeline_diagram. Passing: every
    folder (every `at` and `text` drawn, nothing else); failing: an entry without its text, which viz refuses."""

    def test_each_folder(self):
        import tomllib
        for d in sorted((ROOT / "content").iterdir()):
            if not (d / "case.toml").exists():
                continue
            case = tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))
            p = {"id": d.name, "case": case}
            data = build.timeline_diagram(p)
            with self.subTest(d.name):
                self.assertEqual(data["events"], [{"at": e["at"], "text": e["text"]} for e in case["timeline"]])
                out = build.timeline_svg(p, viz)
                self.assertEqual(out, build.timeline_svg(p, viz))
                vals = strings(data["events"])
                for cls, root in drawings(out):
                    drawn = "".join(t.text for t in root.iter(SVG + "text")).replace(" ", "")
                    for v in vals:
                        self.assertIn(v.replace(" ", ""), drawn)
                    for _, t in texts(root):
                        self.assertTrue(any(t in v for v in vals), t)
        self.assertIsNone(build.timeline_diagram({"id": "x", "case": {}}))
        self.assertEqual(build.timeline_svg({"id": "x", "case": {}}, viz), "")

    def test_failing_fixture(self):
        p = {"id": "x", "case": {"timeline": [{"at": "1 Dec", "text": ""}]}}
        with self.assertRaises(viz.VizError):
            build.timeline_svg(p, viz)


class Page(unittest.TestCase):
    def test_figures_are_numbered_and_framed(self):
        with tempfile.TemporaryDirectory() as tmp:
            build.build(root=ROOT, out=pathlib.Path(tmp) / "s")
            for p in ("academy", "rlx", "wado-ryu"):
                text = (pathlib.Path(tmp) / "s" / "work" / p / "deep" / "index.html").read_text(encoding="utf-8")
                md = build.clean((ROOT / "content" / p / "case.md").read_text(encoding="utf-8"))
                # row R8: in page order, each section's open figure, then the ones folded under it
                names = []
                for title, body in build.sections(md):
                    first, folded = build.section_figures(title, body)
                    names += ([first] if first else []) + folded
                figs = re.findall(r'<figure class="diagram" id="fig-([\w-]+)" data-kind="(\w+)">'
                                  r'<div class="frame" role="group" aria-label="FIG\. (\d\d)"><svg class="viz viz-\2 viz-n".*?</svg>'
                                  r'<svg class="viz viz-\2 viz-w".*?</svg></div><figcaption><span class="fig-n">FIG\. \3</span> (.*?)'
                                  r' <span class="source">Source: (.*?)</span></figcaption></figure>', text, re.S)
                folds = re.findall(r'<details class="fold" id="fig-([\w-]+)" data-kind="(\w+)"><summary><span class="fig-n">'
                                   r'FIG\. (\d\d)</span> <span class="cap">(.*?)</span></summary><figure class="diagram" '
                                   r'data-kind="\2"><div class="frame" role="group" aria-label="FIG\. \3"><svg class="viz '
                                   r'viz-\2 viz-n".*?</svg><svg class="viz viz-\2 viz-w".*?</svg></div><figcaption>(.*?)'
                                   r'<span class="source">Source: (.*?)</span></figcaption></figure></details>', text, re.S)
                every = sorted([(int(n), name, kind, cap, src) for name, kind, n, cap, src in figs]
                               + [(int(n), name, kind, (first + " " + rest).strip(), src)
                                  for name, kind, n, first, rest, src in folds])
                with self.subTest(p):
                    self.assertEqual([f[1] for f in every], names)
                    self.assertEqual([f[0] for f in every], list(range(1, len(names) + 1)))
                    for _, name, kind, caption, source in every:
                        data = json.loads((ROOT / "content" / p / "diagrams" / f"{name}.json").read_text(encoding="utf-8"))
                        self.assertEqual(html.unescape(caption), data["caption"])
                        self.assertEqual(html.unescape(source), data["source"])

    def test_contrast_covers_the_diagrams(self):
        uses, _ = contrast.measure_uses((ROOT / "design" / "theme.css").read_text(encoding="utf-8"))
        mine = [u for u in uses if u[1].startswith("diagram")]
        self.assertGreaterEqual(len(mine), 2 * 14)
        for theme, what, fv, bv, r, need, ok in mine:
            self.assertTrue(ok, f"{theme} {what}: {r:.2f}")


# ---------------------------------------------------------------- system routing (findings 1 and 2 of the C2 review)

NUMS = re.compile(r"-?[\d.]+")


def _pts(d):
    v = [float(x) for x in NUMS.findall(d)]
    return list(zip(v[::2], v[1::2]))


def _rect(r):
    x, y, w, h = (float(r.get(k)) for k in ("x", "y", "width", "height"))
    return (x, y, x + w, y + h)


def _hits(a, b, pad=0.0):
    return a[0] - pad < b[2] and b[0] - pad < a[2] and a[1] - pad < b[3] and b[1] - pad < a[3]


def _seg_box(p, q, pad):
    return (min(p[0], q[0]) - pad, min(p[1], q[1]) - pad, max(p[0], q[0]) + pad, max(p[1], q[1]) + pad)


def system_parts(root):
    """The edges of a system drawing: [{"segs": [(p, q)], "head": bbox, "tip": (x, y), "plates": [bbox]}], the node
    boxes and the lane-name plates."""
    edges, nodes, lane_plates = [], [], []
    inside = set()
    for g in root.iter(SVG + "g"):
        if g.get("class") == "edge":
            wire = next(c for c in g if c.get("class") == "wire")
            head = next(c for c in g if c.get("class") == "head")
            pts, hp = _pts(wire.get("d")), _pts(head.get("d"))
            plates = []
            for r in g.iter(SVG + "rect"):
                inside.add(id(r))
                plates.append(_rect(r))
            xs, ys = [p[0] for p in hp], [p[1] for p in hp]
            edges.append({"segs": list(zip(pts, pts[1:])) + [(pts[-1], hp[0])], "head": (min(xs), min(ys), max(xs), max(ys)),
                          "tip": hp[0], "plates": plates})
    for r in root.iter(SVG + "rect"):
        if r.get("class") == "node":
            nodes.append(_rect(r))
        elif r.get("class") == "plate" and id(r) not in inside:
            lane_plates.append(_rect(r))
    return edges, nodes, lane_plates


def system_drawings():
    out = []
    for name, data in list(FIXTURES.items()) + [(str(f), json.loads(f.read_text(encoding="utf-8"))) for f in REAL]:
        if data["kind"] == "system":
            for cls, root in drawings(render(data, name)):
                out.append((name, cls, root))
    return out


class Routing(unittest.TestCase):
    """Every system drawing of the fixtures and the content: no two edges share a line, a label plate sits on its own
    edge and covers nothing else, an arrowhead has room around it."""

    def test_there_are_system_drawings(self):
        self.assertGreaterEqual(len(system_drawings()), 2 * 7)

    def test_no_two_edges_share_a_line(self):
        for name, cls, root in system_drawings():
            edges, nodes, _ = system_parts(root)
            for i, a in enumerate(edges):
                for j in range(i + 1, len(edges)):
                    for p, q in a["segs"]:
                        for r, t in edges[j]["segs"]:
                            vert = abs(p[0] - q[0]) < 0.5 and abs(r[0] - t[0]) < 0.5
                            horz = abs(p[1] - q[1]) < 0.5 and abs(r[1] - t[1]) < 0.5
                            if vert and abs(p[0] - r[0]) < 4:
                                lo1, hi1 = sorted((p[1], q[1]))
                                lo2, hi2 = sorted((r[1], t[1]))
                                gap = max(lo1, lo2) - min(hi1, hi2)
                                between = (min(hi1, hi2), max(lo1, lo2))
                                boxed = any(n[0] <= p[0] <= n[2] and n[1] >= between[0] - 1 and n[3] <= between[1] + 1 for n in nodes)
                                with self.subTest(name=name, drawing=cls, x=p[0], edges=(i, j)):
                                    self.assertFalse(gap < 40 and not boxed, f"two edges on the line x={p[0]:.1f}")
                            if horz and abs(p[1] - r[1]) < 4:
                                lo1, hi1 = sorted((p[0], q[0]))
                                lo2, hi2 = sorted((r[0], t[0]))
                                with self.subTest(name=name, drawing=cls, y=p[1], edges=(i, j)):
                                    self.assertGreaterEqual(max(lo1, lo2) - min(hi1, hi2), 10, f"two edges on the line y={p[1]:.1f}")

    def test_a_stacked_node_pair_keeps_its_stems_apart(self):
        """p above r and q above s, edges p->s and q->r: four stems, four xs."""
        for cls, root in drawings(render(FIXTURES["system-stacked"])):
            edges, _, _ = system_parts(root)
            xs = sorted(x for e in edges for x in (e["segs"][0][0][0], e["tip"][0]))
            with self.subTest(cls):
                self.assertTrue(all(b - a >= 10 for a, b in zip(xs, xs[1:])), xs)

    def test_label_plates_sit_on_their_own_edge_and_cover_nothing_else(self):
        for name, cls, root in system_drawings():
            edges, nodes, lane_plates = system_parts(root)
            all_plates = [pl for e in edges for pl in e["plates"]]
            for i, e in enumerate(edges):
                for pl in e["plates"]:
                    with self.subTest(name=name, drawing=cls, edge=i, plate=pl):
                        self.assertTrue(any(_hits(pl, _seg_box(p, q, 0.01), -1.5) for p, q in e["segs"]), "not on its own edge")
                        for k, o in enumerate(edges):
                            if k == i:
                                continue
                            for p, q in o["segs"]:
                                self.assertFalse(_hits(pl, _seg_box(p, q, 0.75)), f"covers edge {k}")
                            self.assertFalse(_hits(pl, o["head"]), f"covers the head of edge {k}")
                        self.assertFalse(_hits(pl, e["head"]), "covers its own head")
                        for n in nodes + lane_plates:
                            self.assertFalse(_hits(pl, n), "covers a box or a lane name")
                        for o in all_plates:
                            if o is not pl:
                                self.assertFalse(_hits(pl, o), "covers another plate")

    def test_arrowheads_are_clear(self):
        """No other edge's line passes within 3 px of an arrowhead; no lane name or plate covers one."""
        for name, cls, root in system_drawings():
            edges, _, lane_plates = system_parts(root)
            for i, e in enumerate(edges):
                for k, o in enumerate(edges):
                    if k == i:
                        continue
                    for p, q in o["segs"]:
                        with self.subTest(name=name, drawing=cls, head=i, edge=k):
                            self.assertFalse(_hits(e["head"], _seg_box(p, q, 0.75), 3), "a line runs by the head")
                for lp in lane_plates:
                    self.assertFalse(_hits(e["head"], lp), f"{name} {cls}: a lane name covers a head")

    def test_no_stem_crosses_a_lane_name(self):
        for name, cls, root in system_drawings():
            edges, _, lane_plates = system_parts(root)
            for i, e in enumerate(edges):
                for p, q in e["segs"]:
                    for lp in lane_plates:
                        with self.subTest(name=name, drawing=cls, edge=i):
                            self.assertFalse(_hits(lp, _seg_box(p, q, 0.75)), "a line crosses a lane name")

    def test_real_sides_do_not_mix_heads_and_stems(self):
        """In the content's system diagrams no box side both receives an arrowhead and sends a stem (the review found
        heads among build.py's outgoing stems)."""
        for name, cls, root in system_drawings():
            if not name.startswith(str(ROOT)):
                continue
            edges, nodes, _ = system_parts(root)
            sides = {}
            for e in edges:
                for (x, y), way in ((e["segs"][0][0], "out"), (e["tip"], "in")):
                    for k, n in enumerate(nodes):
                        if n[0] - 0.5 <= x <= n[2] + 0.5:
                            for side, yy in (("t", n[1]), ("b", n[3])):
                                if abs(y - yy) < 0.6:
                                    sides.setdefault((k, side), set()).add(way)
            for key, ways in sides.items():
                with self.subTest(name=name, drawing=cls, side=key):
                    self.assertNotEqual(ways, {"in", "out"})


class TextSize(unittest.TestCase):
    def test_no_role_under_eleven_px(self):
        for role in viz.ROLES:
            with self.subTest(role[0]):
                self.assertGreaterEqual(role[1], viz.MIN_TEXT)
        self.assertGreaterEqual(viz.MIN_TEXT, 11)

    def test_theme_draws_no_diagram_text_under_eleven_px(self):
        css = (ROOT / "design" / "theme.css").read_text(encoding="utf-8")
        sec = css[css.index("diagrams (row C2"):css.index("---- stamp")]
        sizes = [float(v) for v in re.findall(r"font(?:-size)?:[^;]*?([\d.]+)px", sec)]
        self.assertTrue(sizes)
        self.assertGreaterEqual(min(sizes), 11)
        for cls, size in re.findall(r"\.viz \.(t-[\w-]+) \{[^}]*font-size: ([\d.]+)px", sec):
            with self.subTest(cls):
                self.assertEqual(float(size), ROLES[cls][1])

    def test_every_drawn_text_is_eleven_px_or_more(self):
        for name, data in FIXTURES.items():
            for cls, root in drawings(render(data, name)):
                for t in root.iter(SVG + "text"):
                    with self.subTest(name=name, drawing=cls, cls_=t.get("class")):
                        self.assertGreaterEqual(ROLES[t.get("class")][1], 11)

    def test_no_text_transform_on_diagram_words(self):
        css = (ROOT / "design" / "theme.css").read_text(encoding="utf-8")
        sec = css[css.index("diagrams (row C2"):css.index("---- stamp")]
        rules = re.sub(r"/\*.*?\*/", "", sec, flags=re.S)
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", rules):
            if "text-transform" in body:
                with self.subTest(sel.strip()):
                    self.assertIn("text-transform: none", body)


class Width(unittest.TestCase):
    def test_wide_and_emoji_count_more_than_a_mono_cell(self):
        r = viz.R_LABEL
        self.assertAlmostEqual(viz.tw("日本", r), 2 * viz.WIDE_EM * r[1])
        self.assertAlmostEqual(viz.tw("🚀", r), viz.WIDE_EM * r[1])
        self.assertGreaterEqual(viz.WIDE_EM, 1.0)
        self.assertLessEqual(viz.WIDE_EM, 2.0)

    def test_combining_marks_and_joiners_count_zero(self):
        r = viz.R_LABEL
        self.assertAlmostEqual(viz.tw("e\u0301", r), viz.tw("e", r))
        self.assertAlmostEqual(viz.tw("\U0001F469\u200d\U0001F4BB", r), 2 * viz.WIDE_EM * r[1])
        self.assertAlmostEqual(viz.tw("\u2764\ufe0f", r), viz.WIDE_EM * r[1])

    def test_a_japanese_label_wraps_inside_its_width(self):
        s = "設定画面から通知を受け取る"
        lines = viz.wrap(s, viz.R_LABEL, 80)
        self.assertEqual("".join(lines), s)
        self.assertTrue(all(viz.tw(ln, viz.R_LABEL) <= 80 for ln in lines))

    def test_a_combining_mark_stays_with_its_letter(self):
        s = "e\u0301" * 30
        for ln in viz.wrap(s, viz.R_LABEL, 50):
            self.assertFalse(unicodedata.combining(ln[0]), ln)


class UnknownKeys(unittest.TestCase):
    CASES = {   # fixture: (the unknown key, where it goes)
        "decision": ("state", lambda d: d["tree"]["yes"].update(state="cut")),
        "sitemap": ("colour", lambda d: d["root"].update(colour="red")),
        "loop": ("when", lambda d: d["roles"][0].update(when="always")),
        "flow": ("lable", lambda d: d["steps"][0].update(lable="typo")),
        "flow-branches": ("on", lambda d: d["steps"][0]["branches"][0].update(on="x")),
        "system": ("style", lambda d: d["edges"][0].update(style="dashed")),
        "system-stacked": ("note", lambda d: d["lanes"][0]["nodes"][0].update(note="x")),
        "states": ("label", lambda d: d["moves"][0].update(label="x")),
        "timeline": ("note", lambda d: d["events"][0].update(note="x")),
        "compare": ("unit", lambda d: d["rows"][0].update(unit="min")),
        "compare-text": ("title", lambda d: d.update(title="x")),
    }

    def test_an_unknown_key_stops_naming_the_key(self):
        for name, (key, spoil) in self.CASES.items():
            data = copy.deepcopy(FIXTURES[name])
            spoil(data)
            with self.subTest(name), self.assertRaises(viz.VizError) as e:
                viz.render(name, data)
            self.assertIn(repr(key), str(e.exception))
            self.assertIn(name, str(e.exception))

    def test_build_names_the_file_and_the_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "r"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("site", ".git", "__pycache__", "reference"))
            f = root / "content" / "rlx" / "diagrams" / "ia.json"
            data = json.loads(f.read_text(encoding="utf-8"))
            data["root"]["shape"] = "round"
            f.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError) as e:
                build.build(root=root, out=pathlib.Path(tmp) / "s")
            self.assertIn(str(pathlib.Path("rlx") / "diagrams" / "ia.json"), str(e.exception))
            self.assertIn("'shape'", str(e.exception))


class EveryFile(unittest.TestCase):
    """build.py checks every diagrams/*.json of a folder, named in case.md or not (finding 5)."""

    def spoil(self, name, data):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "r"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("site", ".git", "__pycache__", "reference"))
            f = root / "content" / "academy" / "diagrams" / name
            f.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError) as e:
                build.build(root=root, out=pathlib.Path(tmp) / "s")
            return str(e.exception)

    def test_an_orphan_without_a_caption_stops_naming_the_file(self):
        data = copy.deepcopy(FIXTURES["loop"])
        del data["caption"]
        msg = self.spoil("orphan.json", data)
        self.assertIn(str(pathlib.Path("academy") / "diagrams" / "orphan.json"), msg)
        self.assertIn("caption", msg)

    def test_an_orphan_without_a_source_kind_or_with_a_bad_id_stops(self):
        for key, spoil in (("source", lambda d: d.pop("source")), ("kind", lambda d: d.pop("kind")),
                           ("zz", lambda d: d["edges"].append({"from": "a", "to": "zz"})),
                           ("twice", lambda d: d["lanes"][0]["nodes"].append({"id": "a", "label": "again"}))):
            data = copy.deepcopy(FIXTURES["system"])
            spoil(data)
            with self.subTest(key):
                msg = self.spoil("orphan.json", data)
                self.assertIn("orphan.json", msg)
                self.assertIn(key, msg)

    def test_an_orphan_that_is_not_json_stops(self):
        self.assertIn("orphan.json", self.spoil("orphan.json", "{not json"))

    def test_a_good_orphan_builds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "r"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("site", ".git", "__pycache__", "reference"))
            (root / "content" / "academy" / "diagrams" / "orphan.json").write_text(json.dumps(FIXTURES["loop"]), encoding="utf-8")
            build.build(root=root, out=pathlib.Path(tmp) / "s")


class FrameFocus(unittest.TestCase):
    """Finding 6: the frame is a labelled group; it takes the keyboard only when its drawing is wider than it."""

    def test_scrolls(self):
        wide = viz.render("deep", copy.deepcopy(FIXTURES["decision-deep"]))
        self.assertTrue(build.scrolls(wide, viz))
        self.assertFalse(build.scrolls(viz.render("loop", copy.deepcopy(FIXTURES["loop"])), viz))

    def test_tabindex_only_on_a_frame_that_scrolls(self):
        p = {"id": "t", "dir": pathlib.Path(tempfile.mkdtemp())}
        (p["dir"] / "diagrams").mkdir()
        for name in ("loop", "decision-deep"):
            (p["dir"] / "diagrams" / f"{name}.json").write_text(json.dumps(FIXTURES[name]), encoding="utf-8")
        draw = build.diagram_html(p, viz)
        self.assertIn('<div class="frame" role="group" aria-label="FIG. 01">', draw("loop"))
        self.assertIn('<div class="frame" role="group" tabindex="0" aria-label="FIG. 02">', draw("decision-deep"))
        shutil.rmtree(p["dir"])


# ---------------------------------------------------------------- the real font, in a browser

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

PROBE = r"""
() => {
  const out = {pageOverflow: document.documentElement.scrollWidth > window.innerWidth, figs: []};
  for (const fig of document.querySelectorAll('figure.diagram')) {
    const fr = fig.querySelector('.frame'), b = fr.getBoundingClientRect();
    const f = {id: fig.id || (fig.closest('details') || {}).id || '', frameOut: b.left < -0.5 || b.right > window.innerWidth + 0.5, frameW: fr.clientWidth,
               scrollW: fr.scrollWidth, svgs: []};
    for (const s of fig.querySelectorAll('svg.viz')) {
      if (!s.getClientRects().length) continue;
      const vb = s.viewBox.baseVal, r = {cls: s.getAttribute('class'), w: vb.width, outside: [], unboxed: [],
        font: getComputedStyle(s.querySelector('text')).fontFamily};
      for (const el of s.querySelectorAll('text, rect, path')) {
        const q = el.getBBox();
        if (q.x < -0.5 || q.y < -0.5 || q.x + q.width > vb.width + 0.5 || q.y + q.height > vb.height + 0.5)
          r.outside.push(el.tagName + ' ' + el.textContent);
      }
      for (const g of s.querySelectorAll('g.box')) {
        const rb = g.firstElementChild.getBBox();
        for (const t of g.querySelectorAll('text')) {
          const q = t.getBBox();
          if (q.x < rb.x - 0.5 || q.x + q.width > rb.x + rb.width + 0.5 || q.y < rb.y - 1.5 || q.y + q.height > rb.y + rb.height + 1.5)
            r.unboxed.push(t.textContent);
        }
      }
      f.svgs.push(r);
    }
    out.figs.push(f);
  }
  return out;
}
"""


@unittest.skipIf(sync_playwright is None or not CHROME, "needs Playwright and Chrome")
class Browser(unittest.TestCase):
    """All fifteen diagrams at 360 and 1280 px, light and dark, in Chrome with the theme's fonts: no text or shape
    outside its svg's viewBox, no text outside its box, no frame wider than the page, no page that scrolls sideways.
    VIZ_SHOTS=<folder> also saves each figure at 360 and 1280 px, light and dark."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.site = pathlib.Path(cls.tmp.name) / "site"
        build.build(root=ROOT, out=cls.site)
        # every fixture on one page, in the case page's band, for the same checks with the real fonts: among them a
        # Japanese label, emoji and combining marks (finding 4: they must stay inside their boxes)
        figs = "".join(f'<figure class="diagram" id="fx-{k}"><div class="frame" role="group" aria-label="{k}">'
                       f'{viz.render(k, copy.deepcopy(v))}</div></figure>' for k, v in FIXTURES.items())
        (cls.site / "fixtures").mkdir()
        (cls.site / "fixtures" / "index.html").write_text(
            '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<link rel="stylesheet" href="../theme.css"></head><body><main><section class="band story">{figs}'
            '</section></main></body></html>', encoding="utf-8")

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(cls.site)))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def test_every_diagram_inside_its_frame(self):
        base = f"http://127.0.0.1:{self.srv.server_address[1]}"
        shots = os.environ.get("VIZ_SHOTS")
        seen = set()
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (360, 1280):
                    for scheme in ("light", "dark"):
                        ctx = b.new_context(viewport={"width": width, "height": 2400}, color_scheme=scheme)
                        page = ctx.new_page()
                        for proj in ("academy", "rlx", "wado-ryu"):
                            page.goto(f"{base}/work/{proj}/deep/")   # the diagrams are on the deep page (row R3)
                            page.evaluate("document.fonts.ready.then(() => true)")
                            # row R8: the folded figures are measured opened
                            page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
                            r = page.evaluate(PROBE)
                            where = f"{proj} {width}px {scheme}"
                            self.assertFalse(r["pageOverflow"], where)
                            for f in r["figs"]:
                                if f["id"].startswith("fig-"):   # the timeline (row R8) is drawn too, not a file
                                    seen.add((proj, f["id"]))
                                self.assertFalse(f["frameOut"], f"{where} {f['id']}")
                                self.assertEqual(len(f["svgs"]), 1, f"{where} {f['id']}: one drawing shown")
                                for s in f["svgs"]:
                                    self.assertIn("Space Mono", s["font"])
                                    self.assertEqual(s["outside"], [], f"{where} {f['id']} {s['cls']}")
                                    self.assertEqual(s["unboxed"], [], f"{where} {f['id']} {s['cls']}")
                                    self.assertIn("viz-n" if width == 360 else "viz-w", s["cls"])
                                if width == 360:  # the phone drawing never scrolls on a 360 px phone
                                    self.assertLessEqual(f["scrollW"], f["frameW"], f"{where} {f['id']}")
                            if shots:
                                page.add_style_tag(content=".bar{position:static}")
                                for f in r["figs"]:
                                    tag = f"{width}-{scheme}"
                                    page.locator(f"#{f['id']}").screenshot(path=f"{shots}/{proj}-{f['id']}-{tag}.png")
                        ctx.close()
            finally:
                b.close()
        self.assertEqual(len(seen), 15)

    def test_fixtures_inside_their_boxes(self):
        """Every fixture, wide characters included, in Chrome: no text outside its box or its drawing."""
        base = f"http://127.0.0.1:{self.srv.server_address[1]}"
        shots = os.environ.get("VIZ_SHOTS")
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME)
            try:
                for width in (360, 1280):
                    page = b.new_page(viewport={"width": width, "height": 2400})
                    page.goto(f"{base}/fixtures/")
                    page.evaluate("document.fonts.ready.then(() => true)")
                    r = page.evaluate(PROBE)
                    self.assertEqual(len(r["figs"]), len(FIXTURES))
                    for f in r["figs"]:
                        for s in f["svgs"]:
                            with self.subTest(width=width, fig=f["id"]):
                                self.assertEqual(s["outside"], [])
                                self.assertEqual(s["unboxed"], [])
                    if shots:
                        page.locator("#fx-wide-chars").screenshot(path=f"{shots}/fixture-wide-chars-{width}.png")
                    page.close()
            finally:
                b.close()


if __name__ == "__main__":
    unittest.main()
