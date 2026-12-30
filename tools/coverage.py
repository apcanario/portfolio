#!/usr/bin/env python3
"""Which field of each content folder reaches one of its two built case pages (rows C1 and R3).

A case is two pages (row R3): the brief, site/work/<id>/index.html, and the deep dive, site/work/<id>/deep/index.html.
For every content/<id>/ with a case.toml it lists each field: every key of case.toml (arrays item by item), each
`## ` section of case.md (its heading and every piece of its text), each diagram (its figure, caption and source),
each file of shots/, each key of facts.json, and notes.md. Each is `shown` (found on the page and in the place the
contract puts it; the note says which page: brief or deep), `not shown` (listed in NOT_SHOWN with the reason), or
`MISSING`. Row R8: every field is on the deep page, which stands without the brief; the brief's own fields are on
the brief too. Row T2b: the deep page is five parts (#what-i-got, #calls, #how-it-was-built, #what-changed,
#what-i-took) and what left them (verdicts, evidence,
trade-offs, insights, not_measured, the timeline, the evidence trail, [shows], the decisions past the four calls, the
summary, the orchestration table) is `not shown` with its reason (NOT_SHOWN, call_reason). Text counts only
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

ROLE_KEPT = ("row T2e (P-deep-words): a page shows [role].me; the loop's names say who else did what, and ai, stack and "
             "state stay in the folder")
# Fields kept off the case page on purpose: pattern (a field path, [] for any index, * for any key) -> reason.
NOT_SHOWN = {
    "accent": "PLAN §6: projects are told apart by code and number, not by a colour of their own",
    "stats[].source": "CONTRACT: required for the record, not shown",
    "method.*": "row 113: the table of the projects side by side is gone; a folder may keep [method], shown on no page",
    "cleared.people": "an input of the publishing check (PLAN §4), not content",
    "private": "row P1: an input of the publishing check: the repos are private, so no live link is asked for",
    "show_started": "row PF9: a switch: whether the deep page says when the case started",
    "started (switched off)": "row PF9: show_started = false: the deep page does not say when the case started",
    "lead_figure": "row P2: an input: the diagram that shows open in How it was built, and on the brief",
    "last_read": "step E4: the commit up to which the record was read; an input of the next read, not content",
    "facts.ref": "fetch input: the branch that was read",
    "facts.folder": "fetch flag: whether the repo has a portfolio/ folder",
    "facts.colours_from": "fetch flag: the commit of an older token file that stays; the link of /systems/<id>/ goes to it",
    "notes.md": "CONTRACT: dated notes for the design chat, not published",
    # row T2b (docs/TONE.md): what leaves the case pages stays in the project's repo; the page does not link it
    "evidence[].*": "row T2b: no evidence trail on the page; it stays in the project's repo",
    "outcome.evidence": "row T2b: the outcome shows result, use, learned and next; how it is known stays in the repo",
    "outcome.not_measured": "row T2a: read, shown on no page (docs/TONE.md: a plan goes under next)",
    "decisions[].verdict": "row T2a: no verdict on a page (docs/TONE.md)",
    "decisions[].evidence": "row T2a: a call is a title and one text; its evidence stays in the repo",
    "decisions[].tradeoff": "row T2a: a call is a title and one text",
    "decisions[].insight": "row T2a: a call is a title and one text",
    "decisions[].what": "row T2a: a call is a title and one text",
    "decisions[].section": "row T2a: no page uses it",
    "timeline[].*": "row T2b: the deep page is five parts, with no timeline",
    "shows.*": "row T2b: shown on the home's method tiles, not on the case pages",
    "summary": "row T2b: the pages open on the result (What I got); summary is the description tag",
    "method.summary": "the summary, misplaced (DEFECTS): the description tag",
    "orchestration[].*": "row T2b: How it was built is [role], the loop and the case.md text",
    "checks[].*": "row T2b: How it was built is [role], the loop and the case.md text",
    "facts.head": "row T2b review: no commit hash on a page (docs/TONE.md rule 7)",
    "role.ai": ROLE_KEPT, "role.stack": ROLE_KEPT, "role.state": ROLE_KEPT,
    # row PF9
    "early.results[].open": "a switch: whether the result is open when the page opens",
    # rows_for uses these itself (they match no field path)
    "decisions (not a call)": "row T2a: a case shows at most four calls, the three key ones and the first other one",
    "loop jobs": "row T2e (P-deep-words): the loop on a page draws the roles' names only; each job stays in "
                 "diagrams/loop.json",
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
        self.froms = set()   # data-from: the project of a note of /method/, kept in the link's attributes
        self.skip = 0
        self.unreachable = []
        # the drawings (row R6): each svg.viz as {"texts": its <text> labels in order}
        self.svgs, self._svg, self._in_text = [], 0, False

    def _drawing(self, tag, a, closed):
        if tag == "svg":
            if not self._svg and "viz" in (a.get("class") or "").split():
                self.svgs.append({"texts": []})
                self._svg = 0 if closed else 1
            elif self._svg and not closed:   # an svg inside a drawing
                self._svg += 1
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


def call_reason(path, case):
    """The reason a field of a decision past the four calls is shown on no page (row T2a), else None."""
    m = re.fullmatch(r"decisions\[(\d+)\]\.(\w+)", path)
    if m and int(m.group(1)) not in {n for n, _ in build.calls(case)}:
        return NOT_SHOWN["decisions (not a call)"]
    return None


def check_field(path, value, case, pg, brief=None):
    """(found, where) for one case.toml leaf. `pg` is the deep page, `brief` the brief (row R3). Row R8: every field
    is on the deep page (the brief's own fields on both), its text reachable (Page: a closed <details> counts). Row
    T2b: the five parts, What I got (#what-i-got), The calls that shaped it (#calls), How it was built
    (#how-it-was-built), What changed along the way (#what-changed), What I took from it (#what-i-took)."""
    brief = brief or pg
    m = re.fullmatch(r"decisions\[(\d+)\]\.(\w+)", path)
    if m:   # a call (call_reason has left out the decisions that are not, NOT_SHOWN the fields no call shows)
        n = int(m.group(1))
        d = case["decisions"][n]
        did = build.decision_id(case["decisions"], n)
        title = plain(d.get("title", ""))
        if m.group(2) == "key":   # the brief's three
            return (title in brief.of("key-decisions")) == bool(value), \
                "brief key-decisions" if value else "not in brief key-decisions"
        # the brief shows a key call's title and its text (row T2e)
        in_brief = (plain(str(value)) in brief.of("key-decisions")
                    if d.get("key") and (m.group(2) == "title" or not case.get("notes")) else True)   # row PF9: titles alone
        return plain(str(value)) in pg.of(did) and did in pg.ids and in_brief, \
            f"deep {did}" + (", brief key-decisions" if d.get("key") else "")
    if path == "notes":   # row PF9: the four texts are read once, on the brief
        return all(plain(str(v)) in brief.of("notes") for v in value), "brief notes"
    if path.startswith("early."):
        n = re.match(r"early\.results\[(\d+)\]\.(title|number)$", path)   # on the brief too: a result with a number
        titled = (plain(str(value)) in brief.of("early")
                  if n and case["early"]["results"][int(n.group(1))].get("number") else True)
        if path.endswith(".figure"):
            return f"fig-{value}" in pg.ids, "deep early"
        if isinstance(value, list):
            return all(plain(str(v)) in pg.of("early") for v in value), "deep early"
        return plain(str(value)) in pg.of("early") and titled, "deep early"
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
    if path == "why" or re.fullmatch(r"stats\[\d+\]\.\w+", path):
        return plain(str(value)) in brief.of("brief") and plain(str(value)) in pg.of("top"), "brief and deep head"
    if re.fullmatch(r"role\.\w+", path):
        return plain(str(value)) in pg.of("how-it-was-built"), "deep how-it-was-built"
    if path == "outcome.result":   # the brief's opening; the deep page's What I got
        return plain(str(value)) in brief.of("brief") and plain(str(value)) in pg.of("what-i-got"), \
            "brief and deep what-i-got"
    if path == "outcome.use":
        return plain(str(value)) in pg.of("what-i-got"), "deep what-i-got"
    if path == "outcome.learned":
        return plain(str(value)) in brief.of("learned") and plain(str(value)) in pg.of("what-i-took"), \
            "brief learned and deep what-i-took"
    if path == "outcome.next":
        part = "what-i-took" if case.get("outcome", {}).get("learned") else "next"   # row PF-WORK: a case with no `learned`
        return plain(str(value)) in pg.of(part), f"deep {part}"
    if path == "line":
        return plain(str(value)) in pg.of("what-i-got"), "deep what-i-got (What it is)"
    if plain(str(value)) in pg.all():
        return True, "deep"
    drawn = compact(plain(str(value)))   # a field drawn only in a figure
    return bool(drawn) and drawn in pg.drawn(), "deep drawing"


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

    for path, value in walk(case, ""):
        if reason(path) or call_reason(path, case):
            rows.append((pid, path, "not shown", call_reason(path, case) or reason(path)))
            continue
        if path == "started" and case.get("show_started") is False:
            rows.append((pid, path, "not shown", NOT_SHOWN["started (switched off)"]))
            continue
        if path == "why" and build.why_pending(value):   # row A5: the placeholder is not published
            rows.append((pid, path, "not shown", NOT_SHOWN["why (pending)"]))
            continue
        found, where = check_field(path, value, case, pg, brief)
        add(path, found, where)

    md_file = folder / "case.md"
    md = build.clean(md_file.read_text(encoding="utf-8")) if md_file.exists() else ""
    # row T2b: its text is How it was built's, its shots What I got's
    shot_md, text_md = build.split_shots(md)
    lost = [t for t in texts_of(build.render(text_md, diagram=lambda name: "")) if t not in pg.of("how-it-was-built")]
    add("case.md (text)", not lost, "how-it-was-built" + (f" (lost: {lost[0][:40]!r})" if lost else ""))
    if shot_md:
        lost = [t for t in texts_of(build.render(shot_md)) if t not in pg.of("what-i-got")]
        add("case.md (shots)", not lost, "what-i-got" + (f" (lost: {lost[0][:40]!r})" if lost else ""))

    for f in sorted((folder / "diagrams").glob("*.json")) if (folder / "diagrams").is_dir() else []:
        data = json.loads(f.read_text(encoding="utf-8"))
        fid = f"fig-{f.stem}"
        # row R8: a folded figure's summary holds its caption's first sentence, its figcaption the rest
        caption = build.sentences(data.get("caption", "")) or [data.get("caption", "")]
        ok = fid in pg.ids and all(norm(c) in pg.of(fid) for c in caption)
        where = fid
        if case.get("lead_figure") == f.stem and f.stem != "loop":   # row P3: drawn on the brief too, with its caption
            ok = ok and all(norm(c) in brief.of("lead") for c in caption)
            where = f"{fid}, and on the brief"
        add(f"diagrams/{f.name}", ok, where)
        if data.get("kind") == "loop":   # row T2e: names drawn, jobs in the file
            rows.append((pid, f"diagrams/{f.name} roles[].job", "not shown", NOT_SHOWN["loop jobs"]))

    for f in sorted((folder / "shots").iterdir()) if (folder / "shots").is_dir() else []:
        add(f"shots/{f.name}", f"../shots/{f.name}" in pg.srcs, "deep img")

    facts_file = folder / "facts.json"
    if facts_file.exists():
        facts = json.loads(facts_file.read_text(encoding="utf-8"))
        record = pg.of("how-it-was-built")   # row T2b: the repo's record closes How it was built
        for k, v in facts.items():
            field = f"facts.{k}"
            if reason(field):
                rows.append((pid, field, "not shown", reason(field)))
                continue
            shown = {"first_commit": str(v)[:10], "last_commit": str(v)[:10]}.get(k, str(v))
            add(field, norm(shown) in record, "deep how-it-was-built")

    if (folder / "notes.md").exists():
        rows.append((pid, "notes.md", "not shown", NOT_SHOWN["notes.md"]))
    return rows


METHOD_OUT = "row 113: no entry of site.toml [method] names it, so it is on no page (the story says it once)"
METHOD_INPUT = "row 113: /method/ is the story alone: no record, no dates, no status, no kind"


def method_named(site):
    """What site.toml [method] names of its case: {field path or "case.md N" or "diagrams/<name>": the entry}."""
    conf = site.get("method", {})
    said = ([conf["opening"]] if conf.get("opening") else []) + [e for p in conf.get("part", []) for e in p.get("body", [])]
    named = {}
    for e in said:
        how, path, para, sentence = build.METHOD_ITEM.fullmatch(e.strip()).groups()
        named[f"diagrams/{path}" if how in ("figure", "drawing") else f"case.md {para}" if path == "case.md" else path] = e
    for p in conf.get("part", []):
        if "title" in p:
            named[p["title"]] = "title"
    return named


def method_rows(folder, site_dir, site):
    """The fields of the case whose texts are /method/ (row 113): what an entry of site.toml [method] names is on
    /method/, word for word, or MISSING; what no entry names is `not shown`. The case has no page of its own."""
    pid = folder.name
    pg = page_of(site_dir / "method" / "index.html")
    opens = site.get("process", {}).get("opening")   # row HUB: the entry that opens /process/
    case = tomllib.loads((folder / "case.toml").read_text(encoding="utf-8"))
    named = method_named(site)
    rows = []

    def said(path):
        """The entry that names this leaf: itself, or a table it is in (decisions[2] for decisions[2].text)."""
        while path:
            if path in named:
                return named[path]
            path = re.sub(r"(?:\.\w+|\[\d+\])$", "", path) if re.search(r"[.\[]", path) else ""
        return None

    for path, value in walk(case, ""):
        entry = said(path)
        if re.fullmatch(r"links\.\w+", path):
            rows.append((pid, path, "shown" if value in pg.hrefs else "MISSING", "method/ href"))
        elif entry and isinstance(value, bool):
            rows.append((pid, path, "not shown", "a switch, not content"))
        elif entry:
            texts = value if isinstance(value, list) else [value]
            m = re.search(r" sentence (\d+)$", entry)
            if m:
                texts = [build.sentences(value)[int(m.group(1)) - 1]]
            found = f"fig-{value}" in pg.ids if path.endswith(".figure") else all(plain(str(v)) in pg.all() for v in texts)
            rows.append((pid, path, "shown" if found else "MISSING", f"method/ ({entry})"))
        else:
            why = reason(path) if reason(path) and pattern(path) not in ("summary",) else None
            rows.append((pid, path, "not shown", why or (METHOD_INPUT if isinstance(value, bool) or hasattr(value, "isoformat")
                                                         or path in ("id", "kind", "status") else METHOD_OUT)))
    proj = {"id": pid, "dir": folder, "case": case, "md": build.clean((folder / "case.md").read_text(encoding="utf-8"))
            if (folder / "case.md").exists() else ""}
    for n, text in enumerate(build.md_paragraphs(proj), 1):
        if opens == f"case.md {n}":
            rows.append((pid, opens, "shown" if plain(text) in page_of(site_dir / "process" / "index.html").all() else "MISSING", "process/"))
        elif f"case.md {n}" in named:
            rows.append((pid, f"case.md {n}", "shown" if plain(text) in pg.all() else "MISSING", "method/"))
        else:
            rows.append((pid, f"case.md {n}", "not shown", METHOD_OUT))
    for f in sorted((folder / "diagrams").glob("*.json")) if (folder / "diagrams").is_dir() else []:
        data = json.loads(f.read_text(encoding="utf-8"))
        entry = named.get(f"diagrams/{f.stem}") or next((e for p, e in named.items() if build.field(case, p) and isinstance(build.field(case, p), dict) and build.field(case, p).get("figure") == f.stem), None)
        if not entry:
            rows.append((pid, f"diagrams/{f.name}", "not shown", METHOD_OUT))
            continue
        ok = f"fig-{f.stem}" in pg.ids and (entry.startswith("drawing ") or norm(data.get("caption", "")) in pg.of(f"fig-{f.stem}"))
        rows.append((pid, f"diagrams/{f.name}", "shown" if ok else "MISSING", f"method/ fig-{f.stem}"))
        if data.get("kind") == "loop":
            rows.append((pid, f"diagrams/{f.name} roles[].job", "not shown", NOT_SHOWN["loop jobs"]))
    if (folder / "facts.json").exists():
        for k in json.loads((folder / "facts.json").read_text(encoding="utf-8")):
            rows.append((pid, f"facts.{k}", "not shown", reason(f"facts.{k}") or METHOD_INPUT))
    if (folder / "notes.md").exists():
        rows.append((pid, "notes.md", "not shown", NOT_SHOWN["notes.md"]))
    return rows


def coverage(root=ROOT, site_dir=None):
    root = pathlib.Path(root)
    site_dir = pathlib.Path(site_dir) if site_dir else root / "site"
    site = tomllib.loads((root / "site.toml").read_text(encoding="utf-8"))
    rows = []
    for folder in sorted(d for d in (root / "content").iterdir() if (d / "case.toml").exists()):
        rows += method_rows(folder, site_dir, site) if folder.name == build.method_id(site) else rows_for(folder, site_dir)
    return rows


# ---------------------------------------------------------------- the brief reads alone (row R3)

# Words that send the reader elsewhere on a page ("see below"), and codes a stranger cannot read: a backlog row (R3,
# G0, PF1), a section sign. Common terms that look like codes are allowed (A3 paper, MP3). Every pattern ignores case,
# so "Rows" is caught as "rows" is.
POINTERS = re.compile(r"\b(?:see (?:below|above)|below|above|as (?:noted|shown) (?:earlier|later))\b|§", re.I)
CODES = re.compile(r"\b(?:(?-i:(?!v\d))[A-Z]{1,2}\d{1,2}|session \d+)\b", re.I)   # a version (v2, v73) reads
PLAIN_TERMS = {"A3", "A4", "A5", "MP3", "MP4", "H264"}
# House words: true in the data, but a reader meets them without the deep page's account of the method: the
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
    """(field, text) for every data field the brief shows (CONTRACT, The pages it makes: the brief): kind, `why`, the
    stats, the three key calls (title and text), the result and `learned`."""
    why = "" if build.why_pending(case.get("why")) else case.get("why", "")   # row A5
    out = [("kind", case.get("kind", "")), ("why", why)]
    out += [(f"stats[{i}].{k}", s.get(k, "")) for i, s in enumerate(case.get("stats", [])) for k in ("value", "label")]
    out += [(f"notes[{i}]", t) for i, t in enumerate(case.get("notes", []))]
    for i, d in build.calls(case):
        if d.get("key"):
            out += [(f"decisions[{i}].title", d.get("title", "")), (f"decisions[{i}].text", d.get("text", ""))]
    return out + [(f"outcome.{k}", case.get("outcome", {}).get(k, "")) for k in ("result", "learned")]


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
    the shots the brief shows (the first three image lines of case.md) and its lead figure, when it names one (row P3: its caption
    and every label of its data)."""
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
        # the lead figure (row P3): its caption and every label of its data
        name = build.lead_figure({"case": case, "dir": folder})
        if name:
            dfile = folder / "diagrams" / f"{name}.json"
            draw = dfile.read_text(encoding="utf-8")
            data = json.loads(draw)
            texts = [("caption", data.get("caption", ""))]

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

SHEET_MAX_WORDS = 300       # docs/TONE.md, its length table: the words a brief's sheet reads from the folder; 200 until
#                             row T2e (Pedro's pick of 10 Dec 2026, P-brief-calls: the key calls show their texts,
#                             the cap "about 300"; the pilot measures 296)
SHEET_APPROVED = {"hikite": 302}   # row PF-34: Pedro approved the texts of this case word for word, and they measure 302; none is cut
SHEET_LEAD_WORDS = 130      # row P3: the allowance for a lead figure on a brief (its labels and caption)


def sheet_max_words(case):
    """The brief's word ceiling for a folder; a brief that shows its lead figure carries the drawing's labels and caption
    on top of its prose (row P3)."""
    lead = case.get("lead_figure")
    return SHEET_APPROVED.get(case.get("id"), SHEET_MAX_WORDS) + (SHEET_LEAD_WORDS if isinstance(lead, str) and lead != "loop" else 0)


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
        if f.exists() and 'http-equiv="refresh"' not in f.read_text(encoding="utf-8"):   # row 113: a moved address is no brief
            out[folder.name] = sheet_words(f.read_text(encoding="utf-8"), ui)[0]
    return out


# ---------------------------------------------------------------- site.toml and cv.toml (row M1)

# Fields of site.toml and cv.toml kept off every page on purpose: pattern -> reason. Gated fields are decided per row
# in site_rows (an unconfirmed reference, an empty contact, the employer switch).
SITE_NOT_SHOWN = {
    "site.toml order": "an input: the order of the projects (build.display_order)",
    "site.toml featured": "an input: which projects the home lists (build.display_order)",
    "site.toml counts": "a switch: whether a project's number says how many projects there are (row PF9)",
    "site.toml nav": "a switch: which pages the bar links, in order (row PF4)",
    "site.toml home.layout": "a switch: the order of the home (row PF4)",
    "site.toml home.process": "a switch: whether the home has the Process band (row HUB)",
    "site.toml process.opening": "an input: the entry of the case that opens /process/",
    "site.toml process.way[].id": "an input: the page a row of /process/ leads to",
    "site.toml home.systems": "a switch: whether the home has the Systems band",
    "site.toml home.pace": "a switch: whether the home has the Pace band",
    "site.toml home.totals": "a switch: whether the home has the Totals band",
    "site.toml home.method": "a switch: whether the home has the Method tiles",
    "site.toml home.chapters[].to": "an input: what a chapter of the home leads to (row HOME-HUB)",
    "site.toml home.chapters[].from": "an input: the case's number a chapter shows (row HOME-HUB)",
    "site.toml home.chapters[].count": "an input: what a chapter counts, the case studies (row PF-WORK)",
    "site.toml work.group[].projects": "an input: which projects a group of /work/ holds (row HOME-HUB)",
    "site.toml work.group[].suite": "a switch: the group that takes its title and text from [suite] (row HOME-HUB)",
    "site.toml work.group[].child": "an input: which project stands inside the tile of another (row PF-WORK)",
    "site.toml work.group[].live[].shot": "an input: the picture of a live thing's tile (row PF-WORK)",
    "site.toml inside.case": "an input: the case whose name each link into hikiteOS shows (row PF-34)",
    "site.toml inside.chapters": "an input: the cases that lead to that case (row PF-34)",
    "site.toml home.pictures": "an input: which shot each large tile shows",
    "site.toml home.numbers[].count": "an input: what a number of the home counts, the case studies (row PF-WORK)",
    "site.toml home.numbers[].from": "an input: the case's number the home shows",
    "site.toml switchboard.on": "a switch: /systems/ is the switchboard (row PF5)",
    "site.toml switchboard.library": "how the library is managed, on /systems/ when the switchboard is on (row PF5)",
    "site.toml library.apps": "an input: the cases that say Built with armory on their deep page (row PF-ARMORY)",
    "site.toml library.public": "a switch: whether the site leads to the documentation of the library (row PF-10)",
    "site.toml method.case": "an input: the case whose texts are /method/ (row 113)",
    "site.toml method.moved": "an input: the addresses of before that lead to /method/",
    "site.toml method.route": "an input: the map between the parts of /method/ (tools/route.py, row METHOD-2)",
    "site.toml method.opening": "an input: the entry of the case that opens /method/",
    "site.toml method.part[].id": "an input: the anchor of a part of /method/",
    "site.toml method.part[].title": "an input: the field of the case that heads the part",
    "site.toml method.part[].body": "an input: the entries of the case that the part shows, in order",
    "site.toml method.note[].beside": "an input: the entry a note of /method/ stands beside",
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
    for name in ("", "work/", "process/", "method/", "about/", "cv/", "systems/"):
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
    conf = build.home_conf(site)
    chapters = conf["layout"] == "chapters"
    board = "work/" if chapters else ""   # row HOME-HUB: where the thesis and the Suite text stand
    for path, value in walk(site, ""):
        field = f"site.toml {pattern(path)}"
        if path.startswith("home.pictures."):
            field = "site.toml home.pictures"
        if path.startswith("home.") and value in ("", [], {}):
            rows.append(("site.toml", path, "not shown", "empty: the home stays without it (row PF4)"))
            continue
        if path == "stance" and conf["layout"] != "today" or path.startswith("pace.") and not conf["pace"]:
            rows.append(("site.toml", path, "not shown", "its band is off (row PF4, [home])"))
            continue
        if chapters and re.match(r"home\.numbers\b", path) or not chapters and path.startswith("home.chapters"):
            rows.append(("site.toml", path, "not shown", "an input of another layout of the home (row HOME-HUB)"))
            continue
        if path.startswith("inside.homes."):   # row PF-34: beside the app's own address, on its tile
            if not chapters:
                rows.append(("site.toml", path, "not shown", "an input of another layout of the home (row HOME-HUB)"))
                continue
            add("site.toml", path, value in pages["work/"].hrefs, "work/ .home2 href")
            continue
        if path.startswith("library.") and field not in SITE_NOT_SHOWN:   # row PF-10
            if not build.hook("library").conf(site)["public"]:
                rows.append(("site.toml", path, "not shown", "the documentation of the library is not public ([library])"))
            elif path in ("library.site", "library.repo", "library.releases"):
                add("site.toml", path, value in pages["systems/"].hrefs, "systems/ #library href")
            else:
                add("site.toml", path, text_on("systems/", value), "systems/ #library")
            continue
        if path.startswith("head."):   # row WP-2: in the head of its page, and not in what the page shows
            at, key = path.removeprefix("head./").rsplit(".", 1)
            f = site_dir / at / "index.html" if not at or at.endswith("/") else site_dir / at
            if f.is_file():
                tag = f"<title>{build.esc(value)}</title>" if key == "title" else f'<meta name="description" content="{build.esc(value)}">'
                add("site.toml", path, tag in f.read_text(encoding="utf-8").split("</head>")[0], f"{at or 'home'} head")
            else:
                rows.append(("site.toml", path, "not shown", "the site has no such page"))
            continue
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
            elif m.group(2) == "pull" and chapters:   # row HOME-HUB: the home has no quote; the text it is from is on /about/
                add("site.toml", path, text_on("about/", value), "about/ #references")
            elif m.group(2) == "text" and not r.get("pull") and r.get("home") and not chapters:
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
        elif path == "thesis":
            add("site.toml", path, text_on(board, value), board or "home")
        elif path in ("title", "stance"):
            add("site.toml", path, text_on("", value), "home")
        elif re.fullmatch(r"work\.group\[\d+\]\.live\[\d+\]\.\w+", path):   # row PF-BLOG
            add("site.toml", path, value in pages["work/"].hrefs if path.endswith(".live") else text_on("work/", value), "work/ tile of a live thing")
        elif re.fullmatch(r"work\.group\[\d+\]\.title", path):   # row HOME-HUB
            add("site.toml", path, text_on("work/", value), "work/ group head")
        elif path == "about.contact":
            if not str(value).strip():
                rows.append(("site.toml", path, "not shown", "empty: no address to publish (H3)"))
            else:
                add("site.toml", path, all(f"mailto:{value}" in pages[q].hrefs for q in ("about/", "cv/")), "about/, cv/ mailto")
        elif path.startswith("about."):
            add("site.toml", path, value in pages["about/"].hrefs if path == "about.linkedin" else text_on("about/", value),
                "about/")
        elif path.startswith("home."):   # row PF4: the texts and numbers of the new home
            add("site.toml", path, text_on("", str(value).replace("*", "")), "home")
        elif path in ("pace.text", "pace.caption"):   # row S1: the home's Pace band
            add("site.toml", path, text_on("", value), "home #pace")
        elif path == "suite.title":   # row W1: the home's Suite band
            add("site.toml", path, text_on(board, value), f"{board or 'home'} #suite")
        elif path == "suite.text":
            add("site.toml", path, all(text_on(board, t) for t in value), f"{board or 'home'} #suite")
        elif re.fullmatch(r"outside\[\d+\]\.(title|text)", path):   # row S3: /about/ #outside
            add("site.toml", path, text_on("about/", value), "about/ #outside")
        elif path == "process.words":   # row HUB: /process/ and the home's band
            add("site.toml", path, all(text_on(q, w) for w in value for q in ("", "process/")), "process/, home #process")
        elif re.fullmatch(r"process\.way\[\d+\]\.(name|says)", path) or path == "switchboard.line":
            on = "process/" if site.get("process") else ""   # with no /process/ the line is in the home's Systems band
            add("site.toml", path, text_on(on, value), on or "home #systems")
        elif re.fullmatch(r"process\.way\[\d+\]\.caption", path):
            add("site.toml", path, text_on("", value), "home #process")
        elif re.fullmatch(r"method\.note\[\d+\]\.text", path):   # row 113: the notes of /method/
            add("site.toml", path, text_on("method/", value), "method/ note")
        elif re.fullmatch(r"method\.note\[\d+\]\.from", path):   # the reader sees the project's name; the id is the link's
            add("site.toml", path, value in pages["method/"].froms, "method/ note data-from")
        elif re.fullmatch(r"method\.part\[\d+\]\.label", path):
            add("site.toml", path, text_on("method/", value), "method/ part head")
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
    print("\nwords read from the folder on each brief (at most %d, %d more with a lead figure): %s" % (
        SHEET_MAX_WORDS, SHEET_LEAD_WORDS, ", ".join(f"{pid} {n}" for pid, n in counts.items())))
    for pid, n in over.items():
        print(f"OVER: {pid}'s brief holds {n} words read from its folder, over {most[pid]}")
    print(f"\n{len(rows)} fields: {shown} shown, {len(rows) - shown - len(missing)} not shown with a reason, "
          f"{len(missing)} missing; {len(bad)} data defect{'' if len(bad) == 1 else 's'}")
    return 1 if missing or over else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
