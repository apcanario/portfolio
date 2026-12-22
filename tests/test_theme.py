"""Tests for row F2: design/theme.css, tools/topo.py, tools/contrast.py, and the built site's requests.

Standard library only: python3 -m unittest discover -s tests
"""
import hashlib
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import contrast  # noqa: E402
import topo  # noqa: E402

THEME = (ROOT / "design" / "theme.css").read_text(encoding="utf-8")
FIXTURE = [{"id": "academy", "code": "ACADEMY", "commits": 1987},
           {"id": "groovebox", "code": "GRV", "commits": 256},
           {"id": "rstr", "code": "RSTR", "commits": 89},
           {"id": "rlx", "code": "RLX", "commits": 45},
           {"id": "wado-ryu", "code": "WADO", "commits": 28}]


def narrow(svg):
    """The first drawing (topo-n) of a terrain string."""
    return svg[:svg.index("</svg>") + 6]


class Determinism(unittest.TestCase):
    def test_same_seed_same_bytes(self):
        self.assertEqual(topo.home_terrain(FIXTURE), topo.home_terrain(FIXTURE))
        self.assertEqual(topo.case_terrain("rlx"), topo.case_terrain("rlx"))

    def test_different_seed_different_lines(self):
        self.assertNotEqual(topo.case_terrain("rlx"), topo.case_terrain("academy"))

    def test_across_processes_and_hash_seeds(self):
        code = ("import sys, json, hashlib; sys.path.insert(0, %r); import topo; "
                "p = json.loads(sys.argv[1]); "
                "print(hashlib.sha256((topo.home_terrain(p, '../') + topo.case_terrain('rlx')).encode()).hexdigest())"
                % str(ROOT / "tools"))
        digests = set()
        for seed in ("0", "1", "4242", "random"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            out = subprocess.run([sys.executable, "-c", code, json.dumps(FIXTURE)], env=env, capture_output=True,
                                 text=True, check=True)
            digests.add(out.stdout.strip())
        local = hashlib.sha256((topo.home_terrain(FIXTURE, "../") + topo.case_terrain("rlx")).encode()).hexdigest()
        self.assertEqual(digests, {local})

    def test_fixed_decimals(self):
        svg = topo.home_terrain(FIXTURE) + topo.case_terrain("rlx")
        for n in re.findall(r"-?\d+\.\d+", svg):
            self.assertLessEqual(len(n.split(".")[1]), 1, n)
        self.assertNotIn("-0.0", svg)


class Peaks(unittest.TestCase):
    def test_one_peak_per_project_with_code_and_count(self):
        for svg in (topo.home_terrain(FIXTURE, "./"),):
            first = narrow(svg)
            peaks = re.findall(r'<a class="pk" href="([^"]+)" aria-label="[^"]+">(.*?)</a>', first)
            self.assertEqual(len(peaks), len(FIXTURE))
            for (href, inner), p in zip(peaks, FIXTURE):
                self.assertEqual(href, f"./work/{p['id']}/")
                self.assertEqual(inner.count('class="x"'), 1, "one orange cross")
                self.assertIn(f">{p['code']}</text>", inner)
                self.assertIn(f'class="v"', inner)
                self.assertIn(f">{p['commits']}</text>", inner)
            # the wide drawing carries the same peaks
            self.assertEqual(len(re.findall(r'<a class="pk"', svg)), 2 * len(FIXTURE))

    def test_height_on_a_log_scale(self):
        hs = topo._heights(FIXTURE)
        self.assertAlmostEqual(hs[0], 1.0)
        import math
        self.assertAlmostEqual(hs[3], math.log(45) / math.log(1987))

    def test_no_count_an_en_dash(self):
        """A project with no commit count still gets its number plate, with an en dash: never a bare peak."""
        for bad in (None, "many", True):
            svg = narrow(topo.home_terrain([{"id": "a", "code": "A", "commits": 10}, {"id": "b", "code": "B", "commits": bad}]))
            b = re.search(r'<a class="pk" href="work/b/" aria-label="B, no commit count">(.*?)</a>', svg).group(1)
            self.assertIn(">B</text>", b)
            self.assertIn('<text class="v"', b)
            self.assertIn(">\u2013</text>", b)
            self.assertIn('class="vb"', b)

    def test_every_fourth_contour_heavier(self):
        svg = narrow(topo.home_terrain(FIXTURE))
        self.assertIn('class="c idx"', svg)
        self.assertIn('class="c"', svg)

    def test_motion_hooks(self):
        """Every line sits in a group that scales about its core (g.sw, transform-origin); a case page has one
        core, its peak, under the cross."""
        for svg in (topo.home_terrain(FIXTURE), topo.case_terrain("rlx")):
            self.assertEqual(re.sub(r'<g class="sw g\d+" transform-origin="[^"]+">(?:<path class="c[^"]*" d="[^"]+"/>)+</g>', "",
                                    svg).count('class="c'), 0, "a line outside a core group")
            self.assertNotIn("<canvas", svg)
            self.assertNotIn("<script", svg)
            self.assertNotIn("style=", svg)
        case = drawings_of(topo.case_terrain("rlx"))[0]
        origins = re.findall(r'<g class="sw g\d+" transform-origin="([^"]+)">', case)
        self.assertEqual(len(origins), 1)
        ox, oy = map(float, origins[0].split())
        m = re.search(r'<path class="x" d="M(-?[\d.]+) (-?[\d.]+)h(-?[\d.]+)', case)
        self.assertAlmostEqual(float(m.group(1)) + float(m.group(3)) / 2, ox, delta=0.1)
        self.assertAlmostEqual(float(m.group(2)), oy, delta=0.1)

    def test_built_home_has_a_peak_per_project(self):
        """Every built project has its peak with its code and its commit count (never a dash: all three have one)."""
        with tempfile.TemporaryDirectory() as tmp:
            build.build(root=ROOT, out=pathlib.Path(tmp) / "site")
            home = (pathlib.Path(tmp) / "site" / "index.html").read_text(encoding="utf-8")
        projects = [d for d in sorted((ROOT / "content").iterdir()) if (d / "case.toml").exists()]
        self.assertTrue(projects)
        for start in ('<svg class="topo topo-home topo-n"', '<svg class="topo topo-home topo-w"'):
            svg = narrow(home[home.index(start):])
            for d in projects:
                facts = json.loads((d / "facts.json").read_text(encoding="utf-8"))
                self.assertIsInstance(facts.get("commits"), int, f"{d.name}: no commit count in facts.json")
                m = re.search(rf'<a class="pk" href="work/{re.escape(d.name)}/" aria-label="[^"]+">(.*?)</a>', svg)
                self.assertIsNotNone(m, d.name)
                self.assertIn(f">{d.name.upper()}</text>", m.group(1))
                self.assertRegex(m.group(1), rf'<text class="v"[^>]*>{facts["commits"]}</text>')
                self.assertNotIn(">\u2013</text>", m.group(1))
            self.assertEqual(svg.count('<a class="pk"'), len(projects))


class Theme(unittest.TestCase):
    def test_reduced_motion_is_still(self):
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        self.assertRegex(css, r"@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{[^}]*\.topo[^{]*\{\s*animation:\s*none")
        # every animation that is not `none` is declared inside a no-preference block
        allowed = "".join(re.findall(r"@media\s*\(prefers-reduced-motion:\s*no-preference\)\s*\{(.*?\})\s*\}", css, re.S))
        for decl in re.findall(r"animation:\s*([^;]+);", css):
            if decl.strip().startswith("none"):
                continue
            self.assertIn(decl, allowed)
        # the swell is a transform only: the drawing never zooms as a whole
        self.assertNotRegex(css, r"\.topo\s*\{[^}]*animation")
        self.assertNotRegex(css, r"svg\.topo\s*\{[^}]*animation")

    def test_hard_edges(self):
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        self.assertNotRegex(css, r"border-radius:(?!\s*0\s*;)")
        self.assertNotIn("box-shadow", css)
        self.assertNotIn("gradient(", css)
        self.assertIn("--band-rule: 3px", css)
        self.assertIn("--row-rule: 1.5px", css)

    def test_colours(self):
        for c in ("#FF5A1F", "#161614", "#131311", "#EFECE3", "#ECE8DE"):
            self.assertIn(c, THEME)
        self.assertIn('[data-theme="dark"]', THEME)
        self.assertIn("prefers-color-scheme: dark", THEME)

    def test_contrast_measured(self):
        rows = contrast.measure(THEME)
        self.assertEqual({r[0] for r in rows}, {"light", "dark"})
        for theme, fg, bg, fv, bv, r in rows:
            self.assertGreaterEqual(r, 4.5, f"{theme} {fg} on {bg}: {r:.2f}")

    def test_contrast_fails_orange_text_on_light(self):
        bad = THEME.replace("--hi-fg: #161614;", "--hi-fg: #FF5A1F;", 1).replace("--hi-bg: #FF5A1F;", "--hi-bg: transparent;", 1)
        self.assertTrue(any(r[5] < 4.5 for r in contrast.measure(bad)))

    def test_dark_copies_agree(self):
        bad = THEME.replace("--quiet: #9A968B;", "--quiet: #555555;", 1)
        with self.assertRaises(ValueError):
            contrast.themes(bad)

    def test_fonts_are_files(self):
        for url in re.findall(r"url\(([^)]+)\)", THEME):
            u = url.strip("\"'")
            self.assertTrue(u.startswith("fonts/"), u)
            self.assertTrue((ROOT / "design" / u).exists(), u)
        self.assertIn("font-display: swap", THEME)


def built_site():
    """Build the real content once per test class into a temporary folder; returns {relative path: html}."""
    tmp = tempfile.TemporaryDirectory()
    out = pathlib.Path(tmp.name) / "site"
    build.build(root=ROOT, out=out)
    pages = {str(f.relative_to(out)): f.read_text(encoding="utf-8") for f in out.rglob("*.html")}
    tmp.cleanup()
    return pages


def terrain_pages(pages):
    """The pages that carry a terrain: the home and each case's deep page (PLAN §6; row R3 keeps the brief to its length
    limits, so its terrain is the deep page's). Row S4 (13 Dec 2026): /about/, /beliefs/ and /cv/ carry their own
    (build.page_terrain). The briefs and /method/ have none."""
    return {k: v for k, v in pages.items() if k == "index.html" or (k.startswith("work/") and "/deep/" in k)
            or k in ("about/index.html", "beliefs/index.html", "cv/index.html")}


def built_ids():
    return [d.name for d in sorted((ROOT / "content").iterdir()) if (d / "case.toml").exists()]


# ---------------------------------------------------------------- the swell: geometry of the lines

def _polylines(d):
    """The polylines of one of topo's paths (M, l relative steps, z)."""
    out, x, y, cmd = [], 0.0, 0.0, None
    toks = re.findall(r"[MmLlZz]|-?(?:\d+\.?\d*|\.\d+)", d)
    i = 0
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                out[-1].append(out[-1][0])
            continue
        a, b = float(toks[i]), float(toks[i + 1])
        i += 2
        if cmd == "M":
            x, y = a, b
            out.append([(x, y)])
            cmd = "L"
        elif cmd == "L":
            x, y = a, b
            out[-1].append((x, y))
        elif cmd == "l":
            x, y = x + a, y + b
            out[-1].append((x, y))
    return out


def groups(svg):
    """[(grow, (ox, oy), body)] of one drawing: each core group's own swell, from its class gNN and theme.css."""
    out = []
    for cls, origin, body in re.findall(r'<g class="sw ([^"]+)" transform-origin="([^"]+)">(.*?)</g>', svg):
        g = re.fullmatch(r"g(\d+)", cls).group(1)
        rule = re.search(r"\.topo \.g" + g + r" \{ --topo-grow: ([\d.]+); \}", THEME)
        assert rule, f"theme.css has no .g{g}"
        out.append((float(rule.group(1)), tuple(map(float, origin.split())), body))
    return out


def _swollen(svg, t):
    """Every line of one drawing at the moment `t` of the swell (0 rest, 1 full): each core group scaled about its
    core by 1 + t x its own grow. A number is that moment; True means full swell."""
    lines = []
    for g, (ox, oy), body in groups(svg):
        k = 1 + float(t) * g
        for d in re.findall(r'<path class="c[^"]*" d="([^"]+)"', body):
            for pl in _polylines(d):
                lines.append([(ox + (x - ox) * k, oy + (y - oy) * k) for x, y in pl])
    return lines


def crossings(svg, grow):
    """Pairs of lines that cross (proper intersections of their segments), bucketed on a 20-unit grid."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    segs = [(n, a, b) for n, pl in enumerate(_swollen(svg, grow)) for a, b in zip(pl, pl[1:])]
    grid = {}
    for k, (n, a, b) in enumerate(segs):
        for i in range(int(min(a[0], b[0]) // 20), int(max(a[0], b[0]) // 20) + 1):
            for j in range(int(min(a[1], b[1]) // 20), int(max(a[1], b[1]) // 20) + 1):
                grid.setdefault((i, j), []).append(k)
    hits = set()
    for ks in grid.values():
        for x in range(len(ks)):
            for y in range(x + 1, len(ks)):
                (n1, a, b), (n2, c, d) = segs[ks[x]], segs[ks[y]]
                if n1 == n2:
                    continue
                d1, d2, d3, d4 = side(c, d, a), side(c, d, b), side(a, b, c), side(a, b, d)
                if d1 * d2 < 0 and d3 * d4 < 0:
                    hits.add((min(n1, n2), max(n1, n2)))
    return hits


def topo_grow():
    """The ceiling: --topo-grow in :root."""
    return float(re.search(r"--topo-grow:\s*([\d.]+)", THEME).group(1))


def drawn_home():
    """The home terrain exactly as build.py draws it: every project build.py loads, through terrain_input."""
    site = build.load_toml(ROOT / "site.toml")
    return topo.home_terrain(build.terrain_input(build.load_projects(ROOT / "content", site)))


def drawings_of(svg):
    return [one + "</svg>" for one in svg.split("</svg>") if one.strip()]


class Swell(unittest.TestCase):
    def test_shift_proportional_to_distance(self):
        """PLAN §6: a point r from its core moves r x grow. One scale per core group, the same for every line:
        no per-line distance factor, nothing quantised."""
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        frames = re.search(r"@keyframes topo-swell\s*\{(.*?)\}\s*\}", css, re.S).group(1)
        self.assertIn("scale(1)", frames)
        self.assertIn("scale(calc(1 + var(--topo-grow)))", frames)
        self.assertNotIn("--d", css)
        self.assertRegex(css, r"\.topo \.sw\s*\{[^}]*animation:\s*topo-swell")
        self.assertNotRegex(css, r"\.topo \.c[^{]*\{[^}]*animation")
        # a point moved by the scale is exactly r x grow further from the core
        svg = drawings_of(topo.case_terrain("rlx"))[0]
        g, (ox, oy), _ = groups(svg)[0]
        for (x, y), (sx, sy) in zip(_swollen(svg, 0)[0], _swollen(svg, 1)[0]):
            r = math.hypot(x - ox, y - oy)
            self.assertAlmostEqual(math.hypot(sx - ox, sy - oy) - r, r * g, places=6)

    def test_no_two_lines_cross_at_full_swell(self):
        """The home exactly as build.py draws it (every project it loads, those with only facts.json included) and
        every built project's case terrain, both drawings each: no crossing at rest, half way or at full swell, each
        core group at its own grow."""
        ids = built_ids()
        self.assertEqual(len(ids), len([d for d in (ROOT / "content").iterdir() if (d / "case.toml").exists()]))
        self.assertGreaterEqual(len(ids), 4)
        drawings = {}
        for pid in ids:
            drawings[f"case-{pid}-n"], drawings[f"case-{pid}-w"] = drawings_of(topo.case_terrain(pid))
        site = build.load_toml(ROOT / "site.toml")
        drawn = build.terrain_input(build.load_projects(ROOT / "content", site))
        self.assertEqual(len(drawn), len(list((ROOT / "content").iterdir())))
        self.assertTrue({"groovebox", "rstr"} <= {p["id"] for p in drawn})
        drawings["home-n"], drawings["home-w"] = drawings_of(drawn_home())
        for name, svg in drawings.items():
            self.assertTrue(_swollen(svg, 0), name)
            for t in (0, 0.5, 1):
                self.assertEqual(crossings(svg, t), set(), f"{name} at swell {t}")

    def test_no_crossing_for_any_number_of_projects(self):
        """The safe swell is a property of the terrain, not of today's folders: home terrains of one to seven projects
        (fixture ids and counts, a missing count among them) and their case terrains never cross, at rest, half
        way or at full swell."""
        for n in range(1, 8):
            projects = [{"id": f"p{k}", "name": f"P{k}", "code": f"P{k}", "commits": (None if k == 2 else 10 * 3 ** k),
                         "page": k != 1} for k in range(n)]
            for name, svg in zip(("n", "w"), drawings_of(topo.home_terrain(projects))):
                self.assertTrue(_swollen(svg, 0), f"{n} projects, {name}")
                for t in (0, 0.5, 1):
                    with self.subTest(projects=n, drawing=name, swell=t):
                        self.assertEqual(crossings(svg, t), set())
            for name, svg in zip(("n", "w"), drawings_of(topo.case_terrain(f"p{n}"))):
                for t in (0, 0.5, 1):
                    with self.subTest(case=f"p{n}", drawing=name, swell=t):
                        self.assertEqual(crossings(svg, t), set())

    def test_the_swell_stays_visible(self):
        """Every core group of the drawn home and the case terrains swells by at least .03 and at most the ceiling
        (theme.css :root --topo-grow); the step classes are all defined in theme.css."""
        svgs = drawings_of(drawn_home()) + [d for pid in built_ids() for d in drawings_of(topo.case_terrain(pid))]
        for svg in svgs:
            gs = [g for g, _, _ in groups(svg)]
            self.assertTrue(gs)
            self.assertGreaterEqual(min(gs), 0.03, re.match(r"<svg [^>]+>", svg).group(0))
            self.assertLessEqual(max(gs), topo_grow())
        for g in topo.GROWS:
            self.assertIn(f".topo .{topo.grow_class(g)} {{ --topo-grow: {str(g).lstrip('0')}; }}", THEME)

    def test_safe_grow_steps_down_a_crossing_pair(self):
        """A line of one core 10 units short of a line of the other: at .06 they cross, so both step down until clean."""
        geo = {("0", "0"): [[(100, -50), (100, 50)]], ("202", "0"): [[(110, 0), (150, 0)]]}
        grows = topo.safe_grow(geo)
        self.assertLess(max(grows), 0.06)
        self.assertEqual(topo._hits_at(geo, grows, 1.0), set())
        self.assertEqual(topo._hits_at(geo, [0.06, 0.06], 1.0), {0, 1})

    def test_join_low_holds_the_floor_when_no_step_can(self):
        """Three squares 4 units apart, each about its own core: they cross at .03, so safe_grow goes under the
        floor. _join_low joins what crosses: every swell is at least .03 and no line crosses at any check."""
        def square(x, y):
            return [(x - 100, y - 100), (x + 100, y - 100), (x + 100, y + 100), (x - 100, y + 100), (x - 100, y - 100)]
        cores = [(0, 0), (204, 10), (408, 0)]
        geo = {(str(x), str(y)): [square(x, y)] for x, y in cores}
        groups = {k: [f"line {n}"] for n, k in enumerate(geo)}
        self.assertLess(min(topo.safe_grow(geo)), topo.SWELL_FLOOR)
        grows = topo._join_low(geo, groups)
        self.assertGreaterEqual(min(grows), topo.SWELL_FLOOR)
        self.assertEqual(len(grows), len(geo))
        self.assertEqual(list(geo), list(groups))
        self.assertEqual(sorted(line for g in groups.values() for line in g), ["line 0", "line 1", "line 2"])
        for t in topo.SWELL_CHECKS:
            self.assertEqual(topo._hits_at(geo, grows, t), set(), t)

    def test_crossing_check_sees_a_crossing(self):
        svg = ('<g class="sw g60" transform-origin="0 0"><path class="c" d="M0 0l10 10"/></g>'
               '<g class="sw g60" transform-origin="10 0"><path class="c" d="M10 0l-10 10"/></g>')
        self.assertEqual(crossings(svg, 0), {(0, 1)})


class Weight(unittest.TestCase):
    LIMIT = 40_000
    PER_PEAK = 8_000   # row G1

    def test_terrain_at_most_40_kb_per_page(self):
        pages = built_site()
        for name in ("method/index.html",):
            self.assertNotIn('<svg class="topo', pages.get(name, ""), name)
        for name, text in terrain_pages(pages).items():
            terrain = sum(len(m.encode("utf-8")) for m in re.findall(r'<svg class="topo.*?</svg>', text, re.S))
            self.assertGreater(terrain, 0, name)
            # row G1: the home draws one peak per project, so its budget is 8 kB a peak (40 kB at five)
            limit = self.LIMIT
            if name == "index.html":
                site = build.load_toml(ROOT / "site.toml")   # row S4: a peak per project, not per leading project
                limit = max(self.LIMIT, self.PER_PEAK * len(build.load_projects(ROOT / "content", site)))
            self.assertLessEqual(terrain, limit, f"{name}: {terrain} bytes of terrain")

    def test_two_drawings_on_a_case_page_each_uncropped(self):
        """A narrow and a wide drawing; theme.css gives the case band each one's proportion, so none is cropped."""
        svg = topo.case_terrain("rlx")
        self.assertEqual(svg.count("<svg"), 2)
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        for one, (w, h), cls in zip(drawings_of(svg), (topo.CASE_N, topo.CASE_W), ("topo-n", "topo-w")):
            self.assertIn(f'class="topo topo-case {cls}" viewBox="0 0 {w} {h}"', one)
        self.assertRegex(css, r"\.terrain-band\.case-terrain \.terrain \{ height: auto; aspect-ratio: %d / %d; \}" % topo.CASE_N)
        wide = css[css.index("@media (min-width: 768px) {\n  .topo-n"):]
        self.assertRegex(wide, r"\.terrain-band\.case-terrain \.terrain \{ height: auto; aspect-ratio: %d / %d; \}" % topo.CASE_W)

    def test_case_peak_centred(self):
        for pid in ("rlx", "academy", "wado-ryu"):
            for one, (w, h) in zip(drawings_of(topo.case_terrain(pid)), (topo.CASE_N, topo.CASE_W)):
                x0, y, dx = re.search(r'<path class="x" d="M(-?[\d.]+) (-?[\d.]+)h(-?[\d.]+)', one).groups()
                self.assertAlmostEqual(float(x0) + float(dx) / 2, w / 2, places=1)
                self.assertTrue(0.4 * h <= float(y) <= 0.6 * h)

    def test_paths_are_simplified_within_tolerance(self):
        """RDP keeps every dropped point within EPS of the kept line."""
        pts = [(x, math.sin(x / 9) * 20) for x in range(0, 200)]
        kept = topo._rdp(pts, 0.35)
        self.assertLess(len(kept), len(pts) / 4)
        for px, py in pts:
            seg = min(((a, b) for a, b in zip(kept, kept[1:]) if a[0] <= px <= b[0]), key=lambda s: s[0][0])
            (ax, ay), (bx, by) = seg
            dist = abs((by - ay) * (px - ax) - (bx - ax) * (py - ay)) / math.hypot(bx - ax, by - ay)
            self.assertLessEqual(dist, 0.35 + 1e-9)


class _Classes(HTMLParser):
    """Each start tag with the classes of all its ancestors."""
    VOID = {"meta", "link", "img", "br", "hr", "input", "source", "path", "rect", "circle"}

    def __init__(self):
        super().__init__()
        self.stack, self.seen = [], []

    def handle_starttag(self, tag, attrs):
        cls = set((dict(attrs).get("class") or "").split())
        self.seen.append((tag, cls, [c for _, c in self.stack]))
        if tag not in self.VOID:
            self.stack.append((tag, cls))

    def handle_startendtag(self, tag, attrs):
        cls = set((dict(attrs).get("class") or "").split())
        self.seen.append((tag, cls, [c for _, c in self.stack]))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


class Uses(unittest.TestCase):
    """contrast.py's real uses, and the guards behind its 'cannot occur' list."""

    def test_every_real_use_passes(self):
        uses, never = contrast.measure_uses(THEME)
        self.assertEqual({u[0] for u in uses}, {"light", "dark"})
        for theme, what, fv, bv, r, need, ok in uses:
            self.assertTrue(ok, f"{theme} {what}: {fv} on {bv} {r:.2f}:1 needs {need}")
        self.assertTrue(never)

    def test_orange_cross_needs_its_edge_in_light(self):
        """Orange on the light ground is 2.64:1, under the 3:1 of a mark: without the ink edge the check fails."""
        bad = THEME.replace("--x-edge: #161614;", "--x-edge: #EFECE3;", 1)
        uses, _ = contrast.measure_uses(bad)
        self.assertTrue(any(not u[6] and u[0] == "light" and "cross" in u[1] for u in uses))

    def test_a_label_without_its_halo_fails(self):
        bad = THEME.replace("paint-order: stroke; stroke: var(--ground);", "paint-order: stroke; stroke: var(--orange);", 1)
        self.assertNotEqual(bad, THEME)
        uses, _ = contrast.measure_uses(bad)
        self.assertTrue(any(not u[6] and "peak label" in u[1] for u in uses))

    def test_colour_inside_media_stops_the_check(self):
        with self.assertRaises(ValueError):
            contrast.rules(THEME + "@media (min-width: 900px) { .x { color: #FF5A1F; } }")

    def test_no_text_on_a_terrain(self):
        """PLAN §6: lines never under body text. Every terrain sits in its own band, holding only its drawing (and
        on the home the .fig caption, a solid plate); no hero carries a terrain."""
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        self.assertNotIn("has-terrain", css)
        self.assertRegex(css, r"\.band > \.fig, \.fig\s*\{[^}]*background:\s*var\(--ground\)")
        for name, text in built_site().items():
            self.assertNotIn("has-terrain", text, name)
            for band in re.findall(r'<section class="band terrain-band[^"]*">(.*?)</section>', text, re.S):
                rest = re.sub(r'<div class="terrain"><svg class="topo.*?</svg>(?:<svg class="topo.*?</svg>)?</div>', "", band, flags=re.S)
                rest = re.sub(r'<p class="fig">.*?</p>', "", rest, flags=re.S)
                # row R10: the orange stance square, a solid plate like the caption's (topo.py keeps every peak clear)
                rest = re.sub(r'<div class="block stance-sq in-terrain">.*?</div>', "", rest, flags=re.S)
                self.assertEqual(rest.strip(), "", f"{name}: something besides the drawing in a terrain band")
            for hero in re.findall(r'<section class="band hero[^"]*">(.*?)</section>', text, re.S):
                self.assertNotIn("topo", hero, name)
            self.assertEqual(text.count('class="terrain"'), 1 if name in terrain_pages({name: ""}) else 0, name)

    def test_no_orange_on_orange(self):
        """An orange word or number (.hi, .value, .fig-n, em in a headline) inside .block is covered by the .block
        rule that turns it into an off-black plate, in the CSS and on every built page."""
        rs = contrast.rules(THEME)
        guard = ".block .hi, .block .value, .block .fig-n, .block h1 em, .block .display em"
        self.assertIn(guard, rs)
        self.assertEqual(rs[guard].get("background"), "var(--on-orange)")
        # every class whose colour comes from --hi-fg/--hi-bg; the ones the guard does not cover must stay out of .block
        uses_hi = {cls for sel, d in rs.items() if "var(--hi-fg)" in d.values()
                   for cls in re.findall(r"\.([\w-]+)", sel.split(",")[-1])}
        uncovered = uses_hi - {"hi", "value", "fig-n", "display", "project", "code"} | {"project"}
        for name, text in built_site().items():
            p = _Classes()
            p.feed(text)
            for tag, cls, ancestors in p.seen:
                if any("block" in a for a in ancestors) or "block" in cls:
                    self.assertFalse(cls & uncovered, f"{name}: {tag}.{sorted(cls)} inside .block is not covered")
        with self.assertRaises(KeyError):      # without the guard rule the measure stops
            contrast.measure_uses(THEME.replace(guard + " {", ".unused {", 1))


class Stamp(unittest.TestCase):
    """The stamp (placed by row C1 on an old-shape brief, its first key call, row T2b) is rendered here and measured from
    the rules that draw it, in both themes."""

    def test_rendered_stamp_is_legible(self):
        svg = build.stamp("One chat per unit", "Key", "t1")
        p = _Classes()
        p.feed(svg)
        tags = [(t, c) for t, c, _ in p.seen]
        self.assertIn(("svg", {"stamp"}), tags)
        self.assertIn(("circle", {"disc"}), tags)
        self.assertIn(("circle", {"ring"}), tags)
        self.assertIn(("text", {"m"}), tags)
        self.assertIn('href="#stamp-t1"', svg)
        self.assertIn(">One chat per unit</textPath>", svg)
        rs = contrast.rules(THEME)
        for theme, tokens in contrast.themes(THEME).items():
            ground = contrast._prop(rs, tokens, ("body", "background"))
            disc = contrast._prop(rs, tokens, (".stamp .disc", "fill"))
            disc = ground if disc in ("transparent", "none") else disc
            for el in ((".stamp text", "fill"), (".stamp text.m", "fill", ".stamp text")):
                self.assertGreaterEqual(contrast.ratio(contrast._prop(rs, tokens, el), disc), 4.5, f"{theme} {el}")
            ring = contrast._prop(rs, tokens, (".stamp .ring", "stroke"))
            self.assertGreaterEqual(contrast.ratio(ring, ground), 3, theme)
        self.assertNotRegex(svg, r"\sstyle=")


class StampSize(unittest.TestCase):
    """The ring text is at least 11 px at 1:1: its font size in viewBox units times the stamp's width over 100."""

    def test_ring_text_at_least_11_px(self):
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        size = float(re.search(r"\.stamp text \{[^}]*font:\s*\d+\s+([\d.]+)px", css).group(1))
        widths = [float(w) for w in re.findall(r"svg\.stamp \{[^}]*width:\s*([\d.]+)px", css)]
        self.assertTrue(widths)
        self.assertIn('viewBox="0 0 100 100"', build.stamp("x", "Key", "t"))
        for w in widths:
            self.assertGreaterEqual(size * w / 100, 11, f"ring text {size} units on a {w} px stamp")
        self.assertEqual(size, build.STAMP_TEXT)

    def test_ring_holds_every_stamped_title(self):
        for d in sorted((ROOT / "content").iterdir()):
            if (d / "case.toml").exists():
                case = build.load_toml(d / "case.toml")
                key = [x for x in case.get("decisions", []) if x.get("key")]   # row T2b: the first key call
                if key and len(key[0]["title"]) + 3 <= build.STAMP_RING:
                    self.assertTrue(build.case_stamp({"id": d.name, "case": case}), d.name)


class Gallery(unittest.TestCase):
    def test_one_sideways_strip(self):
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        rule = re.search(r"\.gallery \{([^}]*)\}", css).group(1)
        self.assertIn("display: flex", rule)
        self.assertIn("overflow-x: auto", rule)
        self.assertIn("scroll-snap-type: x", rule)
        self.assertNotIn("grid", rule)
        self.assertNotIn("wrap", rule)
        fig = re.search(r"\.gallery figure \{([^}]*)\}", css).group(1)
        self.assertIn("scroll-snap-align", fig)
        self.assertIn("flex: 0 0 auto", fig)


class TerrainAccess(unittest.TestCase):
    def test_home_terrain_is_a_named_group_with_named_links(self):
        projects = [dict(p, name=p["code"].title(), page=True) for p in FIXTURE]
        svg = topo.home_terrain(projects)
        for one in (svg[:svg.index("</svg>") + 6], svg[svg.index("</svg>") + 6:]):
            head = re.match(r"<svg [^>]+>", one).group(0)
            self.assertIn('role="group"', head)
            self.assertIn('aria-label="Terrain. One peak per project. Height from commits, log scale."', head)
            self.assertNotIn("aria-hidden", head)
            names = re.findall(r'<a class="pk" href="[^"]+" aria-label="([^"]+)">', one)
            self.assertEqual(names, [f"{p['name']}, {p['commits']} commits" for p in projects])
        self.assertIn("Terrain. One peak per project. Height from commits, log scale.", build.UI)

    def test_only_the_shown_drawing_is_exposed(self):
        """Both drawings carry links; theme.css hides one with display: none (out of the tab order and the
        accessibility tree) at every width."""
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        self.assertRegex(css, r"(?m)^\.topo-w \{ display: none !important; \}")
        wide = css[css.index("@media (min-width: 768px) {\n  .topo-n"):]
        self.assertRegex(wide, r"\.topo-n \{ display: none !important; \}")
        self.assertNotRegex(css, r"\.topo-[nw][^{]*\{[^}]*(visibility|opacity)")


class PlateClear(unittest.TestCase):
    def test_no_peak_label_under_the_fig_plate(self):
        """The built home's peaks and the fixture's: no label box meets the Fig. 01 plate, in either drawing."""
        site = build.load_toml(ROOT / "site.toml")
        real = build.terrain_input(build.load_projects(ROOT / "content", site))
        for projects in (real, FIXTURE):
            svg = topo.home_terrain(projects)
            for one, (w, h), k in zip(svg.split("</svg>")[:2], (topo.NARROW, topo.WIDE),
                                      (topo.LABEL_K["topo-n"], topo.LABEL_K["topo-w"])):
                s = h / topo.NARROW[1]
                plate = (0, h - topo.PLATE_H * s, topo.PLATE_W * w, h)
                xs = re.findall(r'<path class="x" d="M(-?[\d.]+) (-?[\d.]+)h(-?[\d.]+)', one)
                self.assertEqual(len(xs), len(projects))
                for p, (x0, y, dx) in zip(projects, xs):
                    x, y = float(x0) + float(dx) / 2, float(y)
                    b = topo.label_box(p, k)   # at the largest scale theme.css gives the label group
                    self.assertFalse(topo._hits((x + b[0], y + b[1], x + b[2], y + b[3]), plate), (p["id"], w))


class LabelsInView(unittest.TestCase):
    def test_every_peak_mark_and_label_inside_the_frame(self):
        """The drawn home and the fixture: every peak's label box (cross, code, count plate) lies inside the part of
        its drawing that the frame shows at 320, 360 and 412 px (phone; theme.css: max(300px, 100vw x 300/412) tall,
        slice) and at 768 to 2560 px (wide, row R10: 100vw / 2.4 tall to 1023 px, then between 100vw / 2.6 and
        100vw / 1.8), with EDGE to spare, at the largest scale theme.css sets the label group to (topo.LABEL_K)."""
        frames = {topo.NARROW: [(320, 300), (360, 300), (412, 300)],
                  topo.WIDE: [(768, 320), (1023, 426.25), (1024, 1024 / 2.6), (1024, 1024 / 1.8), (1440, 1440 / 2.6),
                              (1440, 1440 / 1.8), (2560, 2560 / 2.6), (2560, 2560 / 1.8)]}
        ks = {topo.NARROW: topo.LABEL_K["topo-n"], topo.WIDE: topo.LABEL_K["topo-w"]}
        site = build.load_toml(ROOT / "site.toml")
        real = build.terrain_input(build.load_projects(ROOT / "content", site))
        for projects in (real, FIXTURE):
            for one, wh in zip(drawings_of(topo.home_terrain(projects)), (topo.NARROW, topo.WIDE)):
                w, h = wh
                xs = re.findall(r'<path class="x" d="M(-?[\d.]+) (-?[\d.]+)h(-?[\d.]+)', one)
                self.assertEqual(len(xs), len(projects))
                for fw, fh in frames[wh]:
                    k = max(fw / w, fh / h)
                    cx, cy = (w - fw / k) / 2, (h - fh / k) / 2
                    for p, (x0, y, dx) in zip(projects, xs):
                        x, y = float(x0) + float(dx) / 2, float(y)
                        b = topo.label_box(p, ks[wh])
                        box = (x + b[0], y + b[1], x + b[2], y + b[3])
                        self.assertGreaterEqual(box[0], cx + topo.EDGE - 1e-6, (p["id"], fw))
                        self.assertLessEqual(box[2], w - cx - topo.EDGE + 1e-6, (p["id"], fw))
                        self.assertGreaterEqual(box[1], cy + topo.EDGE - 1e-6, (p["id"], fw))
                        self.assertLessEqual(box[3], h - cy - topo.EDGE + 1e-6, (p["id"], fw))


class StanceClear(unittest.TestCase):
    """Row R10: from 1024 px the orange stance square covers the wide drawing's top left corner; no peak's label box
    (cross, code, count plate, at the largest label step) meets the part of the drawing it covers at any frame it is
    shown in, on the drawn home and the fixture; theme.css holds the frame to topo's proportions."""

    def test_no_peak_under_the_stance_square(self):
        site = build.load_toml(ROOT / "site.toml")
        real = build.terrain_input(build.load_projects(ROOT / "content", site))
        rect = topo.stance_box(*topo.WIDE)
        for projects in (real, FIXTURE):
            wide = drawings_of(topo.home_terrain(projects))[1]
            k = topo.LABEL_K["topo-w"]
            xs = crosses(wide)
            self.assertEqual(len(xs), len(projects))
            for p, xy in zip(projects, xs):
                self.assertFalse(topo._hits(topo._at(topo.label_box(p, k), xy, 0), rect), p["id"])

    def test_the_square_box_bounds_every_frame(self):
        """The failing proof and the geometry: a peak at the drawing's top left is under the square's box; the box holds
        the square at 1024, 1440 and 1920 px at the drawing's own proportion (square side a fifth of the width less the
        gutters, at --gut)."""
        w, h = topo.WIDE
        rect = topo.stance_box(w, h)
        self.assertTrue(topo._hits(topo._at(topo.label_box(FIXTURE[0], 1), (60, 60), 0), rect))
        for fw, gut in ((1024, 0), (1440, 0), (1920, 120), (2560, 440)):
            fh = fw * h / w
            k = fw / w
            side = (fw - 2 * gut) / 5
            self.assertLessEqual(rect[0], gut / k + 1e-6)
            self.assertGreaterEqual(rect[2], (gut + side) / k - 1e-6)
            self.assertGreaterEqual(rect[3], side / k - 1e-6)

    def test_theme_holds_the_wide_frame_to_topo(self):
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        self.assertIn(f"min-height: calc(100vw / {topo.RATIO_MAX} + var(--band-rule))", css)
        self.assertIn(f"max-height: calc(100vw / {topo.RATIO_MIN} + var(--band-rule))", css)
        self.assertIn(".terrain-band .terrain { height: calc(100vw / 2.4); }", css)
        self.assertTrue(topo.RATIO_MIN <= 2.4 <= topo.RATIO_MAX)
        self.assertIn("width: calc((100% - 2 * var(--gut)) / 5)", css)


class LabelSize(unittest.TestCase):
    def test_peak_labels_at_least_11_px_at_every_width(self):
        """Row R2: the peak labels (9 units) times the drawing's scale times the label group's --lab step that
        theme.css sets at that width are 11 px or more from 320 to 2560 px; the largest step is topo.LABEL_K."""
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        size = float(re.search(r"\.topo text \{[^}]*font:\s*\d+\s+([\d.]+)px", css).group(1))
        steps = {"topo-n": [(0, None)], "topo-w": [(0, None)]}
        for m in re.finditer(r"(?:@media \(min-width: (\d+)px\) \{ )?\.(topo-[nw]) \{ --lab: ([\d.]+); \}", css):
            steps[m.group(2)].append((int(m.group(1) or 0), float(m.group(3))))
        for cls in steps:
            base = [k for at, k in steps[cls] if at == 0 and k]
            self.assertEqual(max(k for _, k in steps[cls] if k), topo.LABEL_K[cls], cls)
            self.assertTrue(base, cls)

        def lab(cls, vw):
            return [k for at, k in sorted((a, k) for a, k in steps[cls] if k) if vw >= at][-1]
        for vw in range(320, 2561):
            if vw < 768:
                w, h = topo.NARROW
                fh = max(300, vw * 300 / 412)
                cls = "topo-n"
            else:
                w, h = topo.WIDE
                fh = vw / 2.4 if vw < 1024 else vw / 2.6   # row R10: the shortest frame (the smallest scale)
                cls = "topo-w"
            scale = max(vw / w, fh / h)
            self.assertGreaterEqual(size * lab(cls, vw) * scale, 11 - 1e-6, (vw, cls))


def crosses(svg):
    """The (x, y) of each peak cross of one drawing."""
    return [(float(x0) + float(dx) / 2, float(y)) for x0, y, dx in
            re.findall(r'<path class="x" d="M(-?[\d.]+) (-?[\d.]+)h(-?[\d.]+)', svg)]


def rings_of(svg):
    """The closed contour lines of one drawing (paths that end in z), as the SVG draws them."""
    return [pl for d in re.findall(r'<path class="c[^"]*" d="([^"]+z)"', svg) for pl in _polylines(d)]


class Ringed(unittest.TestCase):
    """Row X30: every peak of the home stands inside a closed contour that every frame shows whole; no two peaks'
    labels meet; each code sits on its knockout."""

    def home_sets(self):
        site = build.load_toml(ROOT / "site.toml")
        real = build.terrain_input(build.load_projects(ROOT / "content", site))
        self.assertGreaterEqual(len(real), len(site["featured"]))   # row G1: one peak per project, however many; row S4: `featured` is the leading ones
        return {"drawn": (real, drawn_home()), "fixture": (FIXTURE, topo.home_terrain(FIXTURE))}

    def test_every_peak_inside_a_closed_contour(self):
        for name, (projects, svg) in self.home_sets().items():
            for one, (w, h), frames in zip(drawings_of(svg), (topo.NARROW, topo.WIDE),
                                           (topo.NARROW_FRAMES, topo.WIDE_FRAMES)):
                rings, vis = rings_of(one), topo.visible(w, h, frames)
                xs = crosses(one)
                self.assertEqual(len(xs), len(projects))
                for p, (x, y) in zip(projects, xs):
                    with self.subTest(home=name, drawing=w, peak=p["id"]):
                        self.assertTrue(topo.ringed(x, y, rings, vis), f"{p['id']}: no closed contour round its cross")

    def test_ringed_sees_an_open_peak(self):
        """The failing proof: a ring beside the point, a ring round it cut by the frame, and a ring round it inside."""
        square = [(0, 0), (10, 0), (10, 10), (0, 10)]
        self.assertFalse(topo.ringed(20, 5, [square], (0, 0, 100, 100)))
        self.assertFalse(topo.ringed(5, 5, [square], (2, 0, 100, 100)))
        self.assertTrue(topo.ringed(5, 5, [square], (0, 0, 100, 100)))

    def test_no_two_labels_meet(self):
        """Each peak's label box at the largest step theme.css scales it to (so at every step: a smaller step is inside
        it, and every box holds its cross) keeps clear of every other peak's box, in both drawings."""
        for name, (projects, svg) in self.home_sets().items():
            for one, cls in zip(drawings_of(svg), ("topo-n", "topo-w")):
                k = topo.LABEL_K[cls]
                boxes = [topo._at(topo.label_box(p, k), xy, 0) for p, xy in zip(projects, crosses(one))]
                for i in range(len(boxes)):
                    for j in range(i + 1, len(boxes)):
                        self.assertFalse(topo._hits(boxes[i], boxes[j]), (name, cls, projects[i]["id"], projects[j]["id"]))

    def test_each_code_on_its_knockout(self):
        """The code's knockout (rect.kb, drawn just before it) covers its advance and the face's cap height with room to
        spare; the count's plate keeps PLATE_PAD (3.5 units, 4.3 px or more on screen) round its figures."""
        svg = narrow(topo.home_terrain(FIXTURE))
        for p in FIXTURE:
            m = re.search(r'<rect class="kb" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"/>'
                          rf'<text x="([\d.]+)" y="([\d.]+)">{p["code"]}</text>', svg)
            self.assertIsNotNone(m, p["id"])
            kx, ky, kw, kh, tx, ty = map(float, m.groups())
            self.assertLessEqual(kx, tx - topo.KNOCK + .05)
            self.assertGreaterEqual(kx + kw, tx + len(p["code"]) * 9 * .612 + .05)
            self.assertLessEqual(ky, ty - .722 * 9 - 1.5)
            self.assertGreaterEqual(ky + kh, ty + 1.5)
        self.assertGreaterEqual(topo.PLATE_PAD * 11 / 9, 4)
        css = re.sub(r"/\*.*?\*/", "", THEME, flags=re.S)
        self.assertRegex(css, r"\.topo \.kb \{ fill: var\(--ground\); \}")


class LocalResource(HTMLParser):
    """Collects every resource URL a page would load (not plain <a> links)."""
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("href") and a.get("rel") != "canonical":   # a canonical link loads nothing
            self.urls.append(a["href"])
        for key in ("src", "srcset", "poster", "data"):
            if a.get(key) and tag != "a":
                self.urls.extend(u.strip().split(" ")[0] for u in a[key].split(","))
        if tag in ("image", "use", "feimage") and (a.get("href") or a.get("xlink:href")):
            self.urls.append(a.get("href") or a.get("xlink:href"))

    handle_startendtag = handle_starttag


class NoRequestLeaves(unittest.TestCase):
    def test_theme_has_no_url(self):
        self.assertNotRegex(re.sub(r"/\*.*?\*/", "", THEME, flags=re.S), r"https?://|url\(\s*['\"]?//")
        self.assertNotIn("@import", THEME)

    def test_built_site_requests_only_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "site"
            build.build(root=ROOT, out=out)
            for f in out.rglob("*"):
                if f.suffix == ".html":
                    p = LocalResource()
                    p.feed(f.read_text(encoding="utf-8"))
                    for u in p.urls:
                        parsed = urlparse(u)
                        self.assertFalse(parsed.scheme or parsed.netloc, f"{f.relative_to(out)}: {u}")
                elif f.suffix == ".css":
                    text = f.read_text(encoding="utf-8")
                    self.assertNotRegex(text, r"url\(\s*['\"]?(https?:)?//", f.name)
                    self.assertNotIn("@import", text)

    def test_only_stylesheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = pathlib.Path(tmp) / "x.html"
            page.write_text('<link rel="stylesheet" href="theme.css"><p>ok</p>', encoding="utf-8")
            build.only_stylesheet(page)
            for bad in ('<link rel="stylesheet" href="theme.css"><style>p{}</style>',
                        '<link rel="stylesheet" href="theme.css"><p style="color:red">x</p>',
                        '<link rel="stylesheet" href="theme.css"><link rel="stylesheet" href="other.css">'):
                page.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    build.only_stylesheet(page)


if __name__ == "__main__":
    unittest.main()
