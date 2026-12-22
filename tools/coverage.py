#!/usr/bin/env python3
"""Which field of each content folder reaches one of its two built case pages (rows C1 and R3).

A case is two pages (row R3): the brief, site/work/<id>/index.html, and the deep dive, site/work/<id>/deep/index.html.
For every content/<id>/ with a case.toml it lists each field: every key of case.toml (arrays item by item), each
`## ` section of case.md (its heading and every piece of its text), each diagram (its figure, caption and source),
each file of shots/, each key of facts.json, and notes.md. Each is `shown` (found on the page and in the place the
contract puts it; the note says which page: brief or deep), `not shown` (listed in NOT_SHOWN with the reason), or
`MISSING`. Row R8: every field is on the deep page, which stands without the brief; the brief's own fields are on
the brief too. Row T2b: the deep page is five parts (#what-i-got, #calls, #how-it-was-built, #what-changed,
#what-i-took) and the folder is read in its shape (build.new_shape): what leaves the pages (verdicts, evidence,
trade-offs, insights, not_measured, the timeline, the evidence trail, [shows], the decisions past the four calls, a
new folder's summary and orchestration) is `not shown` with its reason (NOT_SHOWN, shape_reason). Text counts only
where a reader can reach it (Page): inside a closed <details> with its own summary it does; under `hidden`, or in a
<details> without a summary, it does not. A field the folder files
in the wrong place (DEFECTS: the build reads it through a fallback) is also listed as a `data defect`, for the folder to
fix. Prints the table, then the defects; exits 1 on any MISSING. tests/test_coverage.py runs it on a fresh build.

    python3 tools/coverage.py [site-dir]        (default: site/, built by tools/build.py)

A text field is found when its words, with Markdown marks removed, are in the text of the page (or of the element
the contract names: the brief, a section, the held or needs-work list), case and spacing ignored. A link is found by
its href. Standard library only.
"""
import html
import json
import pathlib
import re
import sys
import tomllib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = pathlib.Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import build  # noqa: E402

# Fields kept off the case page on purpose: pattern (a field path, [] for any index, * for any key) -> reason.
NOT_SHOWN = {
    "accent": "PLAN §6: projects are told apart by code and number, not by a colour of their own",
    "stats[].source": "CONTRACT: required for the record, not shown",
    "method.*": "shown on /method/, in the side-by-side table (row M1), not on the case page",
    "cleared.people": "an input of the publishing check (PLAN §4), not content",
    "last_read": "step E4: the commit up to which the record was read; an input of the next read, not content",
    "facts.ref": "fetch input: the branch that was read",
    "facts.folder": "fetch flag: whether the repo has a portfolio/ folder",
    "notes.md": "CONTRACT: dated notes for the design chat, not published",
    # row T2b (docs/TONE.md): what leaves the case pages stays in the project's repo; the page does not link it
    "evidence[].*": "row T2b: no evidence trail on the page; it stays in the project's repo",
    "outcome.evidence": "row T2b: the outcome shows result, use, learned and next; how it is known stays in the repo",
    "outcome.not_measured": "row T2a: read, shown on no page (docs/TONE.md: a plan goes under next)",
    "decisions[].verdict": "row T2a: no verdict on a page (docs/TONE.md)",
    "decisions[].evidence": "row T2a: a call is a title and one text; its evidence stays in the repo",
    "decisions[].tradeoff": "row T2a: a call is a title and one text (an old folder: what)",
    "decisions[].insight": "row T2a: a call is a title and one text; lessons go to /method/ ([[lessons]])",
    "decisions[].section": "row T2a: an input of the old shape (where the insight went); no page uses it",
    "timeline[].*": "row T2b: the deep page is five parts, with no timeline",
    "shows.*": "row T2b: shown on the home's method tiles, not on the case pages",
    # rows_for uses these by shape (they match no field path)
    "summary (new shape)": "row T2b: the new shape opens on the result (What I got); summary is the description tag",
    "decisions (not a call)": "row T2a: a case shows at most four calls, the three key ones and the first other one",
    "orchestration (new shape)": "row T2b: How it was built is [role], the loop and the case.md text",
    "next (old shape)": "row T2b review: an old folder has no learned, and a plan alone is not What I took from it",
    "head (new shape)": "row T2b review: no commit hash on a new-shape page (docs/TONE.md rule 7)",
    "diagram source (new shape)": "row T2b review: a new-shape page prints no source line (docs/TONE.md rule 7)",
    "role (new shape)": "row T2e (P-deep-words): a new-shape page shows [role].me; the loop's names say who else did "
                        "what, and ai, stack and state stay in the folder",
    "loop jobs (new shape)": "row T2e (P-deep-words): the loop on a new-shape page draws the roles' names only; each "
                             "job stays in diagrams/loop.json",
    # row A5: not a path pattern (it matches no field); rows_for uses it for a `why` that is still the placeholder
    "why (pending)": "a new folder's placeholder: the passage is not written yet (row A5)",
}


# Data defects the build works round (and warns about): field -> what is wrong. check.py (row F3) is to reject them.
DEFECTS = {
    "method.summary": "`summary` is written after the [method] header, so TOML files it under [method]; the build "
                      "shows it as the case summary and warns. Move it above [method] in case.toml",
}


def misplaced_summary(case):
    return "summary" not in case and isinstance(case.get("method", {}).get("summary"), str)


def defects(root=ROOT):
    """(id, file, field, what) for every data defect of every folder with a case.toml."""
    out = []
    for folder in sorted(d for d in (pathlib.Path(root) / "content").iterdir() if (d / "case.toml").exists()):
        case = tomllib.loads((folder / "case.toml").read_text(encoding="utf-8"))
        if misplaced_summary(case):
            out.append((folder.name, f"content/{folder.name}/case.toml", "method.summary", DEFECTS["method.summary"]))
    return out


# ---------------------------------------------------------------- the page

class Page(HTMLParser):
    """Text of the whole page and of every element with an id; every href and img src.

    Row R8: only text a reader can reach counts. Text inside a closed <details> is reachable (its summary opens it),
    but not inside a <details> whose first child is not its own <summary> (the browser's default one names nothing),
    nor under a `hidden` attribute or in a <template>. Unreachable text is kept apart (`unreachable`), never in
    all() or of()."""
    VOID = {"img", "br", "hr", "meta", "link", "input", "path", "rect", "circle", "line", "polyline", "polygon"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        # stack: [tag, id, hides] (hides: the element hides what is inside it from every reader)
        self.stack, self.text, self.by_id, self.hrefs, self.srcs, self.ids = [], [], {}, set(), set(), set()
        self.froms = set()   # data-from: the source path of a habit, kept in the link's attributes
        self.skip = 0
        self.unreachable = []
        # the drawings (row R6): each svg.viz as {"cls", "texts": its <text> labels in order, "rects": rect classes}
        self.svgs, self._svg, self._in_text = [], 0, False

    def _drawing(self, tag, a, closed):
        if tag == "svg":
            if not self._svg and "viz" in (a.get("class") or "").split():
                self.svgs.append({"cls": a.get("class", ""), "texts": [], "rects": []})
                self._svg = 0 if closed else 1
            elif self._svg and not closed:   # an svg inside a drawing
                self._svg += 1
        elif self._svg and tag == "rect":
            self.svgs[-1]["rects"].append(a.get("class", ""))
        elif self._svg and tag == "text" and not closed:
            self._in_text = True
            self.svgs[-1]["texts"].append("")

    def _first_child(self, tag):
        """A <details> whose first child element is not a <summary> hides its content (row R8)."""
        if self.stack and self.stack[-1][0] == "details" and self.stack[-1][3] is None:
            self.stack[-1][3] = tag == "summary"
            if tag != "summary":
                self.stack[-1][2] = True

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self._first_child(tag)
        self._drawing(tag, a, False)
        if a.get("href"):
            self.hrefs.add(a["href"])
        if a.get("data-from"):
            self.froms.add(a["data-from"])
        if tag == "img" and a.get("src"):
            self.srcs.add(a["src"])
        if tag in self.VOID:
            return
        if tag in ("script", "style"):
            self.skip += 1
        self.stack.append([tag, a.get("id"), "hidden" in a or tag == "template", None])
        if a.get("id"):
            self.ids.add(a["id"])
            self.by_id.setdefault(a["id"], [])

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        self._first_child(tag)
        self._drawing(tag, a, True)
        if a.get("href"):
            self.hrefs.add(a["href"])
        if tag == "img" and a.get("src"):
            self.srcs.add(a["src"])

    def handle_endtag(self, tag):
        if tag == "text":
            self._in_text = False
        elif tag == "svg" and self._svg:
            self._svg -= 1
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                if tag in ("script", "style"):
                    self.skip -= 1
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.skip:
            return
        if any(e[2] for e in self.stack):
            if data.strip():
                self.unreachable.append(data)
            return
        if self._in_text and self._svg:
            self.svgs[-1]["texts"][-1] += data
        self.text.append(data)
        for e in self.stack:
            if e[1]:
                self.by_id[e[1]].append(data)

    def all(self):
        return norm(" ".join(self.text))

    def of(self, eid):
        return norm(" ".join(self.by_id.get(eid, [])))

    def drawings(self, cls):
        """The drawings whose class names `cls` (viz-chain, viz-verdicts, viz-timeline)."""
        return [d for d in self.svgs if cls in d["cls"].split()]

    def drawn(self):
        """Every label the page's drawings draw, joined without spaces: a label wrapped (or a word broken between
        characters) over several <text> lines reads here as written, so a field drawn only in a figure is found."""
        return compact("".join(t for d in self.svgs for t in d["texts"]))


def compact(s):
    return "".join(html.unescape(s).split()).casefold()


def norm(s):
    return " ".join(html.unescape(s).split()).casefold()


def plain(s):
    """Markdown inline marks off, as the reader sees the text."""
    s = re.sub(r'!\[([^\]]*)\]\(\s*[^\s)"]+(?:\s+"((?:[^"\\]|\\.)*)")?\s*\)',
               lambda m: f"{m.group(1)} {(m.group(2) or '').replace(chr(92) + chr(34), chr(34))}", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"(?<![*\w])\*(?=\S)(.+?)(?<=\S)\*(?![*\w])", r"\1", s)
    return norm(s)


def texts_of(fragment):
    """The text nodes of an HTML fragment, each normalised."""
    p = Page()
    p.feed(fragment)
    return [norm(t) for t in p.text if norm(t)]


# ---------------------------------------------------------------- the fields

def walk(value, path):
    """(path, leaf) for every leaf of a TOML value."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, f"{path}.{k}" if path else k)
    elif isinstance(value, list) and value and all(isinstance(v, dict) for v in value):
        for i, v in enumerate(value):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, value


def pattern(path):
    return re.sub(r"\[\d+\]", "[]", path)


def reason(path):
    p = pattern(path)
    for pat, why in NOT_SHOWN.items():
        if p == pat or (pat.endswith(".*") and p.startswith(pat[:-1])):
            return why
    return None


def shape_reason(path, case):
    """The reason a field is shown on no page in this folder's shape (row T2a/T2b), else None."""
    new = build.new_shape(case)
    m = re.fullmatch(r"decisions\[(\d+)\]\.(\w+)", path)
    if m and int(m.group(1)) not in {n for n, _ in build.calls(case)}:
        return NOT_SHOWN["decisions (not a call)"]
    if m and m.group(2) == "what" and new:
        return NOT_SHOWN["decisions[].tradeoff"]   # a new-shape call shows its text; an old `what` it keeps is the repo's
    if new and path in ("summary", "method.summary"):
        return NOT_SHOWN["summary (new shape)"]
    if new and re.fullmatch(r"(?:orchestration|checks)\[\d+\]\.\w+", path):
        return NOT_SHOWN["orchestration (new shape)"]
    if not new and path == "outcome.next":
        return NOT_SHOWN["next (old shape)"]
    if new and path == "facts.head":
        return NOT_SHOWN["head (new shape)"]
    m = re.fullmatch(r"role\.(\w+)", path)
    if new and m and m.group(1) not in build.ROLE_NEW:
        return NOT_SHOWN["role (new shape)"]
    return None


def check_field(path, value, case, pg, brief=None):
    """(found, where) for one case.toml leaf. `pg` is the deep page, `brief` the brief (row R3). Row R8: every field
    is on the deep page (the brief's own fields on both), its text reachable (Page: a closed <details> counts). Row
    T2b: the five parts, What I got (#what-i-got), The calls that shaped it (#calls), How it was built
    (#how-it-was-built), What changed along the way (#what-changed), What I took from it (#what-i-took)."""
    brief = brief or pg
    new = build.new_shape(case)
    m = re.fullmatch(r"decisions\[(\d+)\]\.(\w+)", path)
    if m:   # a call (shape_reason has left out the decisions that are not, and the fields no call shows)
        n = int(m.group(1))
        d = case["decisions"][n]
        did = build.decision_id(case["decisions"], n)
        title = plain(d.get("title", ""))
        if m.group(2) == "key":   # the brief's three
            return (title in brief.of("key-decisions")) == bool(value), \
                "brief key-decisions" if value else "not in brief key-decisions"
        # the brief shows a key call's title and its text (`text`, an old folder's `what`; row T2e: the new brief's too)
        in_brief = plain(str(value)) in brief.of("key-decisions") if d.get("key") else True
        return plain(str(value)) in pg.of(did) and did in pg.ids and in_brief, \
            f"deep {did}" + (", brief key-decisions" if d.get("key") else "")
    m = re.fullmatch(r"changes\[(\d+)\]\.(\w+)", path)
    if m:
        return plain(str(value)) in pg.of("what-changed"), "deep what-changed"
    if re.fullmatch(r"links\.\w+", path):
        return value in brief.hrefs and value in pg.hrefs, "brief and deep href"
    if isinstance(value, bool):
        return False, ""
    if hasattr(value, "isoformat"):
        return value.isoformat()[:10] in pg.all(), "deep"
    if isinstance(value, list):
        return all(plain(str(v)) in pg.all() for v in value) and bool(value), "deep"
    if path in ("why", "summary", "method.summary") or re.fullmatch(r"stats\[\d+\]\.\w+", path):
        return plain(str(value)) in brief.of("brief") and plain(str(value)) in pg.of("top"), "brief and deep head"
    if path == "role.me" and not new:   # an old brief's Who did what
        return plain(str(value)) in brief.of("brief") and plain(str(value)) in pg.of("how-it-was-built"), \
            "brief and deep how-it-was-built"
    if re.fullmatch(r"role\.\w+", path):
        return plain(str(value)) in pg.of("how-it-was-built"), "deep how-it-was-built"
    if path == "outcome.result":   # the brief's opening (new) or its What I got (old); the deep page's What I got
        return plain(str(value)) in brief.of("brief") and plain(str(value)) in pg.of("what-i-got"), \
            "brief and deep what-i-got"
    if path == "outcome.use":
        return plain(str(value)) in pg.of("what-i-got"), "deep what-i-got"
    if path == "outcome.learned":
        return plain(str(value)) in brief.of("learned") and plain(str(value)) in pg.of("what-i-took"), \
            "brief learned and deep what-i-took"
    if path == "outcome.next":
        return plain(str(value)) in pg.of("what-i-took"), "deep what-i-took"
    if path == "line":
        return plain(str(value)) in pg.of("what-i-got"), "deep what-i-got (What it is)"
    if plain(str(value)) in pg.all():
        return True, "deep"
    drawn = compact(plain(str(value)))   # a field drawn only in a figure
    return bool(drawn) and drawn in pg.drawn(), "deep drawing"


def deep_sections(pg):
    """The titles of the story's sections on a deep page, read from its ids (s-<slug>)."""
    return [i[2:] for i in pg.ids if i.startswith("s-")]


def brief_name(folder):
    """The diagram the folder's brief draws, by build.brief_diagram_name (the loop unless its phone drawing is wider
    than viz.NARROW, when another kind stands in); None when none qualifies."""
    viz = build.hook("viz")
    md_file = folder / "case.md"
    md = build.clean(md_file.read_text(encoding="utf-8")) if md_file.exists() else ""
    return build.brief_diagram_name({"md": md}, build.check_diagrams({"dir": folder}, viz), viz)


def drawing_rows(case, loop, pg, brief):
    """Row R6: the brief's chain, checked label by label: every role's `who`, in order, and nothing else; required
    while an old-shape brief draws the loop (`loop` is the loop's data then, None when there is no loop, the brief
    draws another diagram, see brief_name, or the folder is in the new shape, whose brief has no figure: row T2b).
    Row T2b took the verdict bar and the timeline off the pages. (field, found, where) each."""
    out = []
    if loop is not None:
        names = [r.get("who", "") for r in loop.get("roles", [])]
        chains = brief.drawings("viz-chain")
        ok = len(chains) == 1 and compact("".join(chains[0]["texts"])) == compact("".join(names))
        out.append(("drawing: the loop's chain", ok, "brief svg.viz-chain"))
    return out


def page_of(f):
    pg = Page()
    if f.exists():
        pg.feed(f.read_text(encoding="utf-8"))
    return pg


def rows_for(folder, site_dir):
    pid = folder.name
    brief = page_of(site_dir / "work" / pid / "index.html")
    pg = page_of(site_dir / "work" / pid / "deep" / "index.html")
    case = tomllib.loads((folder / "case.toml").read_text(encoding="utf-8"))
    rows = []

    def add(field, found, where, value=None):
        why = reason(field) if not found else None
        rows.append((pid, field, "shown" if found else ("not shown" if why else "MISSING"), why or where))

    misplaced = misplaced_summary(case)
    for path, value in walk(case, ""):
        if path == "method.summary" and misplaced:
            found, where = check_field(path, value, case, pg, brief)
            add(path, found, "brief (as summary: case.toml files it under [method])")
            continue
        if reason(path) or shape_reason(path, case):
            rows.append((pid, path, "not shown", reason(path) or shape_reason(path, case)))
            continue
        if path == "why" and build.why_pending(value):   # row A5: the placeholder is not published
            rows.append((pid, path, "not shown", NOT_SHOWN["why (pending)"]))
            continue
        found, where = check_field(path, value, case, pg, brief)
        add(path, found, where)

    md_file = folder / "case.md"
    md = build.clean(md_file.read_text(encoding="utf-8")) if md_file.exists() else ""
    if build.new_shape(case):   # row T2b: its text is How it was built's, its shots What I got's
        shot_md, text_md = build.split_shots(md)
        rendered = build.render(text_md, diagram=lambda name: "")
        lost = [t for t in texts_of(rendered) if t not in pg.of("how-it-was-built")]
        add("case.md (text)", not lost, "how-it-was-built" + (f" (lost: {lost[0][:40]!r})" if lost else ""))
        if shot_md:
            lost = [t for t in texts_of(build.render(shot_md)) if t not in pg.of("what-i-got")]
            add("case.md (shots)", not lost, "what-i-got" + (f" (lost: {lost[0][:40]!r})" if lost else ""))
    for title, body in ([] if build.new_shape(case) else build.sections(md)):
        # row T2b: an old section is its own band (s-<slug>), but "Where it went wrong" is What changed along the way
        sid = "what-changed" if title == build.OLD_CHANGED else "s-" + build.slug(title)
        head = (norm(title) in pg.of(sid) or title == build.OLD_CHANGED) and sid in pg.ids
        rendered = build.render(body, diagram=lambda name: "")
        lost = [t for t in texts_of(rendered) if t not in pg.of(sid)]
        add(f"case.md ## {title or '(before the first heading)'}", head and not lost,
            sid + (f" (lost: {lost[0][:40]!r})" if lost else ""))

    for f in sorted((folder / "diagrams").glob("*.json")) if (folder / "diagrams").is_dir() else []:
        data = json.loads(f.read_text(encoding="utf-8"))
        fid = f"fig-{f.stem}"
        # row R8: a folded figure's summary holds its caption's first sentence, its figcaption the rest
        caption = build.sentences(data.get("caption", "")) or [data.get("caption", "")]
        ok = (fid in pg.ids and all(norm(c) in pg.of(fid) for c in caption)
              and (build.new_shape(case) or norm(data.get("source", "")) in pg.of(fid)))
        where = fid
        if fid in brief.ids:
            # the brief's one diagram (row R4): drawn there too, compact, under its caption by build.brief_caption
            ok = ok and norm(build.brief_caption(data.get("caption", ""))) in brief.of(fid)
            where = f"{fid}, and on the brief"
        add(f"diagrams/{f.name}", ok, where)
        if build.new_shape(case) and data.get("kind") == "loop":   # row T2e: names drawn, jobs in the file
            rows.append((pid, f"diagrams/{f.name} roles[].job", "not shown", NOT_SHOWN["loop jobs (new shape)"]))

    loop_file = folder / "diagrams" / "loop.json"
    loop = (json.loads(loop_file.read_text(encoding="utf-8"))
            if loop_file.exists() and not build.new_shape(case) and brief_name(folder) == "loop"
            else None)   # the chain is required only while the brief draws the loop (not when another kind stands in)
    for field, found, where in drawing_rows(case, loop, pg, brief):
        add(field, found, where)

    for f in sorted((folder / "shots").iterdir()) if (folder / "shots").is_dir() else []:
        add(f"shots/{f.name}", f"../shots/{f.name}" in pg.srcs, "deep img")

    facts_file = folder / "facts.json"
    if facts_file.exists():
        facts = json.loads(facts_file.read_text(encoding="utf-8"))
        record = pg.of("how-it-was-built")   # row T2b: the repo's record closes How it was built
        for k, v in facts.items():
            field = f"facts.{k}"
            if reason(field) or shape_reason(field, case):
                rows.append((pid, field, "not shown", reason(field) or shape_reason(field, case)))
                continue
            shown = {"head": str(v)[:7], "first_commit": str(v)[:10], "last_commit": str(v)[:10]}.get(k, str(v))
            add(field, norm(shown) in record, "deep how-it-was-built")

    if (folder / "notes.md").exists():
        rows.append((pid, "notes.md", "not shown", NOT_SHOWN["notes.md"]))
    return rows


def coverage(root=ROOT, site_dir=None):
    root = pathlib.Path(root)
    site_dir = pathlib.Path(site_dir) if site_dir else root / "site"
    rows = []
    for folder in sorted(d for d in (root / "content").iterdir() if (d / "case.toml").exists()):
        rows += rows_for(folder, site_dir)
    return rows


# ---------------------------------------------------------------- the brief reads alone (row R3)

# Words that send the reader elsewhere on a page ("see below"), and codes a stranger cannot read: a backlog row (R3,
# G0, PF1), a section sign. Common terms that look like codes are allowed (A3 paper, MP3). Every pattern ignores case,
# so "Rows" is caught as "rows" is.
POINTERS = re.compile(r"\b(?:see (?:below|above)|below|above|as (?:noted|shown) (?:earlier|later))\b|§", re.I)
CODES = re.compile(r"\b(?:(?-i:(?!v\d))[A-Z]{1,2}\d{1,2}|session \d+)\b", re.I)   # a version (v2, v73) reads
PLAIN_TERMS = {"A3", "A4", "A5", "MP3", "MP4", "H264"}
# House words: true in the data, but a hiring manager meets them without the deep page's account of the method: the
# backlog's rows and bundles, its Done-when lines and phases, a session's number, the design model's name, a smoke test.
# Row R4 fix (the fresh review's list): a backlog, the packets a run chat stages, the vault, a branch and a pull
# request, a Notes line and a should-fix grade.
HOUSE_WORDS = re.compile(r"\b(?:rows?|bundled|bundles?|done-when|fable|smoke(?: tests?)?|phase \d+|session \d+|backlogs?|"
                         r"packets?|vault|branch(?:es)?|pull requests?|notes line|should-fix)\b", re.I)
# File names a stranger cannot open: a repo path (docs/BACKLOG.md) or a source or data file (case.toml, build.py).
# Not .js: a library's name ends in it (Tone.js).
FILES = re.compile(r"(?<![\w/.-])(?:[\w.-]+/)*[\w-]+\.(?:md|toml|py|json|ya?ml|css|html)\b|\bdocs/[\w./-]+", re.I)
# A commit hash: 7 to 40 hex digits with at least one digit and one letter.
HASHES = re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", re.I)
# a file name before a backlog word, so docs/BACKLOG.md is one file name, not the word backlog inside it
KINDS = (("pointer", POINTERS), ("code", CODES), ("file name", FILES), ("backlog word", HOUSE_WORDS), ("hash", HASHES))


def plain_term(word):
    return word.upper() in PLAIN_TERMS


def brief_fields(case):
    """(field, text) for every data field the brief shows (CONTRACT, The pages it makes: the brief). Row T2b: the
    new shape's brief is `why`, the result, the stats, the three key calls (title and text) and `learned`; an old
    folder's keeps its summary, `[role].me` and its result, each key call its title and `what`."""
    new = build.new_shape(case)
    why = "" if build.why_pending(case.get("why")) else case.get("why", "")   # row A5
    out = [("kind", case.get("kind", "")), ("why", why)]
    if not new:
        out += [("summary", case.get("summary", ""))]
    out += [(f"stats[{i}].{k}", s.get(k, "")) for i, s in enumerate(case.get("stats", [])) for k in ("value", "label")]
    if not new:
        out += [("role.me", case.get("role", {}).get("me", ""))]
    for i, d in build.calls(case):
        if d.get("key"):
            out += [(f"decisions[{i}].title", d.get("title", "")),
                    (f"decisions[{i}].{'text' if d.get('text') else 'what'}", build.call_text(d))]
    out += [("outcome.result", case.get("outcome", {}).get("result", ""))]
    if new:
        out += [("outcome.learned", case.get("outcome", {}).get("learned", ""))]
    return out


def hits(text):
    """(kind, words, start) for every place in `text` that may not read alone, in order, overlaps kept once."""
    out, taken = [], []
    for kind, rx in KINDS:
        for m in rx.finditer(text):
            if kind == "code" and plain_term(m.group(0)):
                continue
            if any(a <= m.start() < b or m.start() <= a < m.end() for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            out.append((kind, m.group(0), m.start()))
    return sorted(out, key=lambda h: h[2])


def line_of(raw, value, words, start):
    """The line of case.toml that holds the `words` found at `start` in a field whose text is `value`: the same
    occurrence counted from where the value starts (its first 24 characters, as written), else the first in the
    file; 0 when the file does not hold the words."""
    value = str(value)
    rx = re.compile(re.escape(words), re.I)
    nth = len(rx.findall(value[:start]))
    begin = raw.find(value[:24]) if value[:24] else -1
    found = list(rx.finditer(raw, begin)) if begin >= 0 else []
    m = found[nth] if nth < len(found) else (found[0] if found else rx.search(raw))
    return raw.count("\n", 0, m.start()) + 1 if m else 0


def brief_report(root=ROOT, site_dir=None):
    """Every place the brief's data may not read alone: a pointer elsewhere, a code, a backlog word, a file name, a
    hash. Each a dict: id, file, line, field, kind, words, and on_brief (whether the built brief at site_dir shows
    those words; None when there is no built brief). The words are the folder's; this lists them for the folder to
    fix, it changes nothing and fails nothing. The fields are the brief's data fields (brief_fields), the labels of
    the shots the brief shows (the first three image lines of case.md) and the brief's one diagram (row R4: its caption
    as the brief shows it, build.brief_caption, and every label of its data: the names the brief's compact drawing
    draws and the rest the deep page's full drawing draws, on_brief saying which)."""
    root = pathlib.Path(root)
    out = []
    for folder in sorted(d for d in (root / "content").iterdir() if (d / "case.toml").exists()):
        raw = (folder / "case.toml").read_text(encoding="utf-8")
        case = tomllib.loads(raw)
        brief_text = None
        if site_dir is not None and (pathlib.Path(site_dir) / "work" / folder.name / "index.html").exists():
            brief_text = page_of(pathlib.Path(site_dir) / "work" / folder.name / "index.html").of("brief")
        found = []
        for field, text in brief_fields(case):
            for kind, words, start in hits(str(text)):
                found.append((f"content/{folder.name}/case.toml", line_of(raw, text, words, start), field, kind, words))
        md_file = folder / "case.md"
        if md_file.exists():
            n_shot = 0
            for n, line in enumerate(md_file.read_text(encoding="utf-8").split("\n"), 1):
                m = build.IMAGE.match(line.strip())
                if not (m and m.group(2).startswith("shots/")):
                    continue
                n_shot += 1
                label = (m.group(3) or "").partition("|")[0] if "|" in (m.group(3) or "") else ""
                for kind, words, _ in hits(label):
                    found.append((f"content/{folder.name}/case.md", n, f"shot {n_shot} label", kind, words))
                if n_shot == build.BRIEF_SHOTS:
                    break
        # the brief's one diagram (row R4): its caption as the brief shows it and every label of its data
        name = brief_name(folder)
        if name:
            dfile = folder / "diagrams" / f"{name}.json"
            draw = dfile.read_text(encoding="utf-8")
            data = json.loads(draw)
            texts = [("caption", build.brief_caption(data.get("caption", "")))]

            def leaves(v, path):
                if isinstance(v, dict):
                    for k, x in v.items():
                        if k not in ("kind", "caption", "source", "id"):
                            yield from leaves(x, f"{path}.{k}" if path else k)
                elif isinstance(v, list):
                    for i, x in enumerate(v):
                        yield from leaves(x, f"{path}[{i}]")
                elif isinstance(v, str):
                    yield path, v
            texts += list(leaves(data, ""))
            for field, text in texts:
                for kind, words, start in hits(text):
                    found.append((f"content/{folder.name}/diagrams/{name}.json", line_of(draw, text, words, start),
                                  f"diagram {name}: {field}", kind, words))
        for file, line, field, kind, words in sorted(found, key=lambda h: (h[0], h[1])):
            out.append({"id": folder.name, "file": file, "line": line, "field": field, "kind": kind, "words": words,
                        "on_brief": None if brief_text is None else
                        bool(re.search(r"(?<!\w)" + re.escape(norm(words)) + r"(?!\w)", brief_text))})
    return out


def brief_reading(root=ROOT):
    """(id, field, what, the words) for every entry of brief_report."""
    return [(r["id"], r["field"], r["kind"], r["words"]) for r in brief_report(root)]


# ---------------------------------------------------------------- the brief's words (row R7)

SHEET_MAX_WORDS = 360   # PLAN §7: the brief's sheet holds at most this many words read from the folder (row N2: 320
#                         before; the opening passage in, fifteen words of `summary` out)
SHEET_LEAD_WORDS = 130       # row P3: the allowance for a lead figure on a brief (its labels and caption)
SHEET_NEW_MAX_WORDS = 300   # row T2b (docs/TONE.md, its length table): a brief in the new shape; 200 until row T2e
#                             (Pedro's pick of 10 Dec 2026, P-brief-calls: the key calls show their texts, the cap
#                             "about 300"; the pilot measures 296)


def sheet_max_words(case):
    """The brief's word ceiling for a folder: 300 once it is in the new shape (rows T2b, T2e), 360 until then."""
    if build.new_shape(case):
        # row P3: a brief that shows its lead figure carries the drawing's labels and caption on top of its prose
        lead = case.get("lead_figure")
        return SHEET_NEW_MAX_WORDS + (SHEET_LEAD_WORDS if isinstance(lead, str) and lead != "loop" else 0)
    return SHEET_MAX_WORDS
WORD = re.compile(r"[^\W_]+(?:['’.-][^\W_]+)*")
COMPUTED_TEXT = re.compile(r"^[\d\W_]+$")   # counts, code numbers and the punctuation between them


class Sheet(HTMLParser):
    """The text nodes a reader sees inside the brief's sheet (the element with id="brief"): <script>, <style> and an
    SVG's <title> and <desc> (what a screen reader is told of a drawing, not drawn) left out."""
    HIDDEN = {"script", "style", "title", "desc"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        # nodes: (text, drawn in an svg, a number the page computes: set in a span.n, as the shots' and parts' counts)
        self.depth, self.hidden, self.svg, self.nodes, self.computed = 0, 0, 0, [], []

    def handle_starttag(self, tag, attrs):
        if tag in Page.VOID:
            return
        if self.depth or dict(attrs).get("id") == "brief":
            self.depth += 1
            self.hidden += tag in self.HIDDEN
            self.svg += tag == "svg"
            self.computed.append("n" in (dict(attrs).get("class") or "").split())

    def handle_endtag(self, tag):
        if self.depth and tag not in Page.VOID:
            self.hidden -= tag in self.HIDDEN
            self.svg -= tag == "svg"
            self.depth -= 1
            if self.computed:
                self.computed.pop()

    def handle_data(self, data):
        if self.depth and not self.hidden and data.strip():
            self.nodes.append((data, bool(self.svg), any(self.computed)))


def ui_words():
    """The words a page shows that are not read from a folder: build.UI and viz.UI_WORDS, case ignored."""
    viz = build.hook("viz")
    return {norm(w) for w in build.UI} | {norm(w) for w in getattr(viz, "UI_WORDS", ())}


def sheet_words(page_html, ui=None):
    """(count, words) of the words read from the folder on a brief: every word of each text node of its sheet, but a
    node that is only fixed words of the page (ui_words) with numbers and separators round them ("Shots", "6 held",
    "09 parts · 6,256 words") counts nothing. A drawn label counts (the chain's names, its "Me" too: in a drawing only
    viz.UI_WORDS and the numbers are fixed); a drawing's title and desc do not. A number alone counts, as a stat's
    value (R7 fix: it is read from the folder), unless the page computes it (in a span.n: the shots' count, the deep
    dive's parts and words)."""
    ui = ui_words() if ui is None else ui
    drawn_ui = {norm(w) for w in getattr(build.hook("viz"), "UI_WORDS", ())}
    p = Sheet()
    p.feed(page_html)
    words = []
    for node, in_svg, computed in p.nodes:
        t = norm(node)
        if in_svg:
            if not (COMPUTED_TEXT.match(t) or t in drawn_ui):
                words += WORD.findall(html.unescape(node))
            continue
        rest = " ".join(re.sub(r"[\d\W_]+", " ", t).split())
        if not rest:
            if not computed:
                words += WORD.findall(html.unescape(node))
            continue
        if rest in ui or all(norm(part) in ui for part in re.split(r"\s*[·:]\s*|\s+(?=\d)", t)
                                         if re.sub(r"[\d\W_]+", "", part)):
            continue
        words += WORD.findall(html.unescape(node))
    return len(words), words


def brief_words(root=ROOT, site_dir=None):
    """{id: words read from the folder on its built brief} for every folder with a case.toml and a built brief."""
    root = pathlib.Path(root)
    site_dir = pathlib.Path(site_dir) if site_dir else root / "site"
    ui = ui_words()
    out = {}
    for folder in sorted(d for d in (root / "content").iterdir() if (d / "case.toml").exists()):
        f = site_dir / "work" / folder.name / "index.html"
        if f.exists():
            out[folder.name] = sheet_words(f.read_text(encoding="utf-8"), ui)[0]
    return out


# ---------------------------------------------------------------- site.toml and cv.toml (row M1)

# Fields of site.toml and cv.toml kept off every page on purpose: pattern -> reason. Gated fields are decided per row
# in site_rows (an unconfirmed reference, an empty contact, the employer switch).
SITE_NOT_SHOWN = {
    "site.toml order": "an input: the order of the projects (build.display_order)",
    "site.toml featured": "an input: which projects the home lists (build.display_order)",
    "site.toml method_loop": "an input: which project's loop.json /method/ draws (its code heads the band)",
    "site.toml hero_who": "a switch: the name and headline over the home's thesis (row S2)",
    "site.toml pace.since": "an input: the first day of the home's Pace window (the band's head shows it as a date)",
    "site.toml pace.until": "an input: the last day of the home's Pace window (the band's head shows it as a date)",
    "site.toml pace.site_started": "an input: where this site's own bar begins in the Pace band",
    "site.toml about.name_employer": "a switch: whether /about/ names the employer (read from cv.toml)",
    "site.toml about.link_repos": "a switch: whether pages link the public repos",
    "site.toml references[].confirmed": "a switch: H4, a reference is published only when Pedro confirms it",
    "site.toml references[].home": "a switch: which confirmed reference the home quotes",
}


def site_rows(root=ROOT, site_dir=None):
    """(file, field, status, where) for every leaf of site.toml and cv.toml: shown on its page, not shown with a
    reason, or MISSING."""
    root = pathlib.Path(root)
    site_dir = pathlib.Path(site_dir) if site_dir else root / "site"
    pages = {}
    for name in ("", "method/", "about/", "cv/", "beliefs/"):
        f = site_dir / name / "index.html"
        pg = Page()
        if f.exists():
            pg.feed(f.read_text(encoding="utf-8"))
        pages[name] = pg
    site = tomllib.loads((root / "site.toml").read_text(encoding="utf-8"))
    rows = []

    def add(fname, path, found, where, why=None):
        rows.append((fname, path, "shown" if found else ("not shown" if why else "MISSING"), where if found else (why or where)))

    def text_on(name, value):
        return plain(str(value)) in pages[name].all()

    about = site.get("about", {})
    for path, value in walk(site, ""):
        field = f"site.toml {pattern(path)}"
        if path.startswith("systems."):   # row G3: names of colours, read by tools/systems.py for /systems/<id>/
            rows.append(("site.toml", path, "not shown", "an input: which colour paints that system's page"))
            continue
        if field in SITE_NOT_SHOWN:
            rows.append(("site.toml", path, "not shown", SITE_NOT_SHOWN[field]))
            continue
        m = re.fullmatch(r"references\[(\d+)\]\.(\w+)", path)
        if m:
            r = site["references"][int(m.group(1))]
            if r.get("confirmed") is not True:
                rows.append(("site.toml", path, "not shown", "confirmed = false: no reference is published before H4"))
                continue
            if m.group(2) == "full":
                add("site.toml", path, value in pages["about/"].hrefs, "about/ href")
            elif m.group(2) == "text" and not r.get("pull") and r.get("home"):
                add("site.toml", path, text_on("", value) and text_on("about/", value), "home quote, about/ #references")
            elif m.group(2) == "link":
                add("site.toml", path, value in pages["about/"].hrefs, "about/ href")
            elif m.group(2) == "pull":
                add("site.toml", path, text_on("", value), "home quote")
            else:
                add("site.toml", path, text_on("about/", value), "about/ #references")
            continue
        if path == "url":
            add("site.toml", path, any(h.startswith(value) for h in pages[""].hrefs), "canonical href")
        elif path in ("title", "thesis", "stance"):
            add("site.toml", path, text_on("", value), "home")
        elif path == "about.contact":
            if not str(value).strip():
                rows.append(("site.toml", path, "not shown", "empty: no address to publish (H3)"))
            else:
                add("site.toml", path, text_on("about/", value), "about/")
        elif path.startswith("about."):
            add("site.toml", path, value in pages["about/"].hrefs if path == "about.linkedin" else text_on("about/", value),
                "about/")
        elif path in ("pace.text", "pace.caption"):   # row S1: the home's Pace band
            add("site.toml", path, text_on("", value), "home #pace")
        elif path == "suite.title":   # row W1: the home's Suite band
            add("site.toml", path, text_on("", value), "home #suite")
        elif path == "suite.text":
            add("site.toml", path, all(text_on("", t) for t in value), "home #suite")
        elif re.fullmatch(r"beliefs\[\d+\]\.(title|text)", path):   # row S2: /beliefs/
            add("site.toml", path, text_on("beliefs/", value), "beliefs/")
        elif re.fullmatch(r"beliefs\[\d+\]\.from", path):
            add("site.toml", path, any(h.endswith(f"work/{value}/") for h in pages["beliefs/"].hrefs), "beliefs/ href")
        elif re.fullmatch(r"outside\[\d+\]\.(title|text)", path):   # row S3: /about/ #outside
            add("site.toml", path, text_on("about/", value), "about/ #outside")
        elif path == "method_note":   # row S1: the second line of /method/'s opening
            add("site.toml", path, text_on("method/", value), "method/ argument")
        elif path == "lessons" and value == []:   # row T2d: none moved yet; /method/ shows no band
            rows.append(("site.toml", path, "not shown", "empty: no lesson has moved to /method/ yet (row T2d)"))
        elif re.fullmatch(r"lessons\[\d+\]\.from", path):   # the reader sees the project's name; the id is the link's
            add("site.toml", path, value in pages["method/"].froms, "method/ #lessons data-from")
        elif path.startswith("lessons["):
            add("site.toml", path, text_on("method/", value), "method/ #lessons")
        elif re.fullmatch(r"habits\[\d+\]\.from", path):   # the reader sees the project's name; the path is the link's
            add("site.toml", path, value in pages["method/"].froms, "method/ #habits data-from")
        elif re.fullmatch(r"habits\[\d+\]\.kind", path):
            add("site.toml", path, value == "lesson" and text_on("method/", "Lesson learnt"), "method/ #habits label")
        elif path.startswith("habits["):
            add("site.toml", path, text_on("method/", value), "method/ #habits")
        else:
            add("site.toml", path, False, "")

    cv_file = root / "cv.toml"
    if cv_file.exists():
        cv = tomllib.loads(cv_file.read_text(encoding="utf-8"))
        for path, value in walk(cv, ""):
            if path == "linkedin":
                add("cv.toml", path, value in pages["cv/"].hrefs, "cv/ href")
            elif isinstance(value, list):
                add("cv.toml", path, bool(value) and all(text_on("cv/", v) for v in value), "cv/")
            else:
                add("cv.toml", path, text_on("cv/", value), "cv/")
        if about.get("name_employer"):
            add("cv.toml", "employer (newest role)", text_on("about/", build.employer(cv)), "about/")
    return rows


def main(argv):
    site_dir = pathlib.Path(argv[1]) if len(argv) > 1 else ROOT / "site"
    rows = coverage(ROOT, site_dir) + site_rows(ROOT, site_dir)
    w = max(len(r[1]) for r in rows)
    for pid, field, status, note in rows:
        print(f"{pid:10} {field:{w}}  {status:9}  {note}")
    missing = [r for r in rows if r[2] == "MISSING"]
    shown = sum(r[2] == "shown" for r in rows)
    bad = defects(ROOT)
    if bad:
        print("\ndata defects (the folder's to fix):")
        for pid, f, field, what in bad:
            print(f"{pid:10} {f} {field}: {what}")
    reading = brief_report(ROOT, site_dir)
    if reading:
        print("\nbrief text that may not read alone (the folder's to fix; the brief shows the data as written; "
              "reported, never a failure):")
        for r in reading:
            where = {True: "on the brief", False: "not on the brief", None: "no built brief"}[r["on_brief"]]
            print(f"{r['file']}:{r['line']}  {r['field']}: {r['kind']} {r['words']!r} ({where})")
        print(f"{len(reading)} place{'' if len(reading) == 1 else 's'}, "
              f"{sum(r['on_brief'] is True for r in reading)} on the brief")
    counts = brief_words(ROOT, site_dir)
    most = {pid: sheet_max_words(tomllib.loads((ROOT / "content" / pid / "case.toml").read_text(encoding="utf-8")))
            for pid in counts}
    over = {pid: n for pid, n in counts.items() if n > most[pid]}
    print("\nwords read from the folder on each brief (at most %d, %d in the new shape): %s" % (
        SHEET_MAX_WORDS, SHEET_NEW_MAX_WORDS, ", ".join(f"{pid} {n}" for pid, n in counts.items())))
    for pid, n in over.items():
        print(f"OVER: {pid}'s brief holds {n} words read from its folder, over {most[pid]}")
    print(f"\n{len(rows)} fields: {shown} shown, {len(rows) - shown - len(missing)} not shown with a reason, "
          f"{len(missing)} missing; {len(bad)} data defect{'' if len(bad) == 1 else 's'}")
    return 1 if missing or over else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
