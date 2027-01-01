#!/usr/bin/env python3
"""Which text reaches which page, and whether a page says anything that no text of ours says (rows C1 and PF-37).

The page of a project, site/work/<id>/index.html, is held to its file, content/pages/<id>.toml, both ways. expected() says, from the file
alone, what each part of the page says and in which order; said() reads the built page. A text field is `shown` when it stands in its part, once and
letter for letter; `MISSING` when it does not. A field that is no text (a colour, a glyph, the name of a screen) is `not shown`, with the reason
(NOT_TEXT). What the page says and no field, no word of project.UI and no line of site.toml has is `NO FIELD`.

A project's folder, content/<id>/, gives its page the kind and the summary of the head, and no text of the page itself; the rest of it is `not
shown` (KEPT). One folder is the text of /method/ (row 113): what an entry of site.toml [method] names is on that page, or MISSING.
Each field of site.toml and cv.toml is held to its page too (site_rows). A field that a folder files in the wrong place (DEFECTS: the build reads it
through a fallback) is listed as a `data defect`.

    python3 tools/coverage.py [site-dir]        (default: site/, built by tools/build.py)

Prints the table, then the defects, what may not read alone on a page, and the words of each page; exits 1 on a MISSING, a NO FIELD or a page
over its words (PAGE_WORDS). tests/test_coverage.py runs it on a fresh build. Standard library only.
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
import check  # noqa: E402
import project  # noqa: E402

# A field of content/pages/<id>.toml that is no text: pattern ([] for any index) -> what it is.
NOT_TEXT = {
    "colours": "an input: the colours of the grounds and of the steps",
    "ground": "an input: the last word and the screens stand on the ground of the picture",
    "ink": "an input: dark or light letters on that ground",
    "next": "an input: the next page, whose name is shown",
    "strategy.part[].glyph": "an input: the sign of a step (tools/pictures.py)",
    "strategy.part[].page": "an input: the page that a step leads to, with its picture",
    "screens.item[].shot": "a screen; tests/test_project.py holds that it is there",
    "screens.item[].drawing": "an input: the drawing of Method, Stack or Systems, with the words of site.toml [[process.way]]",
    "two.shots": "screens; tests/test_project.py holds that they are there", "shaped[].shots": "screens; tests/test_project.py holds that they are there",
    "shaped[].colour": "an input: the ground of the picture", "link[].to": "an address; every link of a page is followed by tests/test_project.py",
    "link[].code": "an address, the name of a public repo", "two.name": "read aloud with the second screen, not drawn",
}
KEPT = "row PF-37: the texts of a page are content/pages/<id>.toml's; the folder is the project's own record"
NO_PAGE = "the project has no page of its own"
NOT_SHOWN = {
    "loop jobs": "row T2e (P-deep-words): the loop on a page draws the roles' names only; each job stays in "
                 "diagrams/loop.json",
    "notes.md": "CONTRACT: dated notes for the design chat, not published",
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


# ---------------------------------------------------------------- the page of a project (row PF-37)

def is_code(p, n):
    """True for a link of a page that leads to a repo and is off (site.toml [work] code = false)."""
    return "code" in p["link"][n]


def expected(p, pages, site):
    """[(part, [(field, text)])]: what the page of `p` says, in the order of the drawing, from its file, project.UI and site.toml alone."""
    ui, code = project.UI, site.get("work", {}).get("code", True)
    labels = {w["id"]: w["labels"] for w in site.get("process", {}).get("way", [])}
    at = lambda *paths: [(path, build.field(p, path)) for path in paths]
    each = lambda path, items, *keys: [(f"{path}[{n}].{k}", x[k]) for n, x in enumerate(items) for k in keys if k in x]

    listed = lambda path: [(f"{path}[{n}]", t) for n, t in enumerate(build.field(p, path))]
    out = [("p-hero", at("name", "line") + (at("go") if "go" in p else [])), ("why", at("why.title", "why.text")),
           ("strategy", [("UI", ui[0]), *at("strategy.text"), *each("strategy.part", p["strategy"]["part"], "word", "title", "text"),
                        *[(f"site.toml work.inside.{p['id']}", w) for q, line in build.members(site, p, pages) for w in (q["name"], q.get("two", {}).get("name") or q["name"], line)]])]
    screens = at("screens.title", "screens.text")
    for n, x in enumerate(p["screens"]["item"]):
        screens += [("site.toml process.way", w) for pair in labels.get(x.get("drawing"), []) for w in pair] + [(f"screens.item[{n}].says", x["says"])]
    out.append(("screens", screens))
    if "works" in p:
        out.append(("works", [("works.title", p["works"]["title"]) if "title" in p["works"] else ("UI", ui[1]), *at("works.text")]))
    out.append(("built", [("UI", ui[2]), *at("built.text"), ("UI", ui[3]), *each("built.detail", p["built"]["detail"], "name", "text")]))
    if "two" in p:
        out.append(("two", [("UI", ui[4]), *listed("two.text")]))
    out += [("shaped", [("UI", ui[5]), *each("shaped", p["shaped"], "title", "text")]), ("here", [("UI", ui[6]), *listed("here.text")]),
            ("ethos", [("UI", ui[7]), *at("ethos.text")]), ("pledge", at("big")),
            ("ends", [(f"link[{n}].text", x["text"]) for n, x in enumerate(p.get("link", [])) if code or "to" in x] + [("UI", ui[10])]),
            ("next", [("UI", ui[8]), ("next", pages[p["next"]]["name"]), ("UI", ui[9])])]
    return [(part, [(path, shown_as(t)) for path, t in items]) for part, items in out]


def shown_as(text):
    """A text of ours as a reader sees it: its Markdown marks off, its letters as they are."""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", build.inline(text))).split())


BLOCKS = {"h1", "h2", "h3", "p", "dt", "dd", "summary", "a", "text"}   # `a`: one that stands alone; `text`: a word of a drawing


def said(page_html):
    """[(part, [text])]: what a built page says, part by part. The arrow of a link and the words of a project's own picture, its logo, are left out: a
    reader hears neither. So are the words of its drawing, which are of no file (tools/drawings.py). The word of a step's sign is there."""
    tree = check.Tree()
    tree.feed(page_html)
    main = next(n for n in tree.root.walk() if n.tag == "main")
    out = []
    for part in (n for n in main.kids if isinstance(n, check.Node) and n.tag != "svg"):
        texts = []

        def read(n):
            if n.tag in ("script", "style", "title", "desc") or {"ar", "back", "shared", "drawing"} & set(n.classes()) or n.tag == "a" and "aria-hidden" in n.attrs:
                return
            if "pic" in n.classes():
                word = [t for t in n.walk() if t.tag == "text"][-1:] if any("steps" in a.classes() for a in n.ancestors()) and not brand_of(n) else []
                texts.extend(" ".join("".join(t.texts()).split()) for t in word)
                return
            if n.tag in BLOCKS and not (n.tag == "a" and any("apps" in a.classes() for a in n.ancestors())):   # a project that another holds: its names and its line, one by one
                texts.append(" ".join("".join(words_of(n)).split()))
                return
            for k in n.kids:
                if isinstance(k, check.Node):
                    read(k)
                elif k.strip():
                    texts.append(" ".join(k.split()))   # a text in no block: no field has it
        read(part)
        name = part.attrs.get("id") or next((c for c in part.classes() if c in ("p-hero", "pledge", "ends")), part.tag)
        out.append((name, texts))
    return out


def brand_of(pic):
    """A step that leads to another page has that page's picture, not a sign: its title is a link."""
    li = next(a for a in pic.ancestors() if a.tag == "li")
    return any(n.tag == "a" for h in li.walk() if h.tag == "h3" for n in h.walk())


def words_of(n):
    return [w for k in n.kids for w in ([k] if isinstance(k, str) else [] if "ar" in k.classes() else words_of(k))]


def page_rows(p, pages, site, site_dir):
    """The rows of one page: each field of its file, then each text of the page that no field has."""
    f = pathlib.Path(site_dir) / "work" / p["id"] / "index.html"
    want, got = expected(p, pages, site), said(f.read_text(encoding="utf-8")) if f.is_file() else []
    rows, found = [], {part: list(texts) for part, texts in got}
    for part, items in want:
        left = found.get(part, [])
        moved = sorted(left) == sorted(t for _, t in items) and left != [t for _, t in items]
        for path, t in items:
            there = t in left
            if there:
                left.remove(t)
            if path != "UI" and not path.startswith("site.toml ") or not there:
                rows.append((p["id"], path, "shown" if there else "MISSING", f"#{part}"))
        if moved:
            rows.append((p["id"], f"the order of #{part}", "MISSING", "its texts stand in another order than in the file"))
    if [part for part, _ in got] != [part for part, _ in want]:
        rows.append((p["id"], "the order of the parts", "MISSING", f"{[x for x, _ in got]}, not {[x for x, _ in want]}"))
    rows += [(p["id"], f"{t[:60]!r}", "NO FIELD", f"#{part}") for part, texts in found.items() for t in texts]
    texts = {re.sub(r"\.text\[\d+\]$", ".text", path) for _, items in want for path, _ in items}
    for path, _ in walk({k: v for k, v in p.items() if k != "id"}, ""):
        if path in texts and path != "next":
            continue
        if re.fullmatch(r"link\[\d+\]\.text", path):   # the only text that a switch takes away
            rows.append((p["id"], path, "not shown", "site.toml [work].code is false: no link leads to a repo"))
        else:
            rows.append((p["id"], path, "not shown", NOT_TEXT[pattern(path)]) if pattern(path) in NOT_TEXT else (p["id"], path, "MISSING", "no part says it"))
    return rows


def folder_rows(folder, pages, moved, site_dir):
    """The rows of a project's own folder: the kind and the summary are in the head of its page, the rest is on no page of a project."""
    pid, rows = folder.name, []
    f = pathlib.Path(site_dir) / "work" / pid / "index.html"
    head = f.read_text(encoding="utf-8").split("</head>")[0] if pid in pages and f.is_file() else ""
    case = tomllib.loads((folder / "case.toml").read_text(encoding="utf-8"))
    for path, value in walk(case, ""):
        if path in ("kind", "summary") and pid in pages:
            tag = (f' · {build.esc(value)} · ' in re.search(r"<title>(.*?)</title>", head).group(1) if path == "kind" else
                   f'<meta name="description" content="{build.esc(build.plain(value))}">' in head) if head else False
            rows.append((pid, path, "shown" if tag else "MISSING", "the head of its page"))
        else:
            rows.append((pid, path, "not shown", KEPT if pid in pages else f"[work.moved]: {moved[pid]} took it in" if pid in moved else NO_PAGE))
    return rows


# ---------------------------------------------------------------- /method/ (row 113)

def page_of(f):
    pg = Page()
    if f.exists():
        pg.feed(f.read_text(encoding="utf-8"))
    return pg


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
    /method/, word for word, or MISSING; what no entry names is `not shown`."""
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
            off = value.startswith("https://github.com/") and not site.get("work", {}).get("code", True)   # row PF-37
            rows.append((pid, path, "shown" if value in pg.hrefs else "not shown" if off else "MISSING", "site.toml [work].code is off" if off else "method/ href"))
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
            rows.append((pid, path, "not shown", METHOD_INPUT if isinstance(value, bool) or hasattr(value, "isoformat")
                         or path in ("id", "kind", "status") else METHOD_OUT))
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
            rows.append((pid, f"facts.{k}", "not shown", METHOD_INPUT))
    if (folder / "notes.md").exists():
        rows.append((pid, "notes.md", "not shown", NOT_SHOWN["notes.md"]))
    return rows


def coverage(root=ROOT, site_dir=None):
    root = pathlib.Path(root)
    site_dir = pathlib.Path(site_dir) if site_dir else root / "site"
    site = tomllib.loads((root / "site.toml").read_text(encoding="utf-8"))
    pages, rows = project.load(root / "content"), []
    for p in pages.values():
        rows += page_rows(p, pages, site, site_dir)
    for folder in sorted(d for d in (root / "content").iterdir() if (d / "case.toml").exists()):
        rows += folder_rows(folder, pages, build.moved_projects(site), site_dir)
        if folder.name == build.method_id(site):
            rows += method_rows(folder, site_dir, site)
    return rows


# ---------------------------------------------------------------- a page reads alone (rows R3 and PF-37)

# Words that send the reader elsewhere on a page ("see below"), and codes a stranger cannot read: a backlog row (R3,
# G0, PF1), a section sign. Common terms that look like codes are allowed (A3 paper, MP3). Every pattern ignores case,
# so "Rows" is caught as "rows" is.
POINTERS = re.compile(r"\b(?:see (?:below|above)|below|above|as (?:noted|shown) (?:earlier|later))\b|§", re.I)
CODES = re.compile(r"\b(?:(?-i:(?!v\d))[A-Z]{1,2}\d{1,2}|session \d+)\b", re.I)   # a version (v2, v73) reads
PLAIN_TERMS = {"A3", "A4", "A5", "MP3", "MP4", "H264"}
# House words: true in the data, but a reader meets them without an account of the method: the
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


def page_report(root=ROOT):
    """Every place where a text of a page may not read alone: a pointer elsewhere, a code, a backlog word, a file name, a hash. Each a dict: id,
    file, line, field, kind, words. The words are Pedro's or approved by him; this lists them, it changes nothing and fails nothing."""
    out = []
    for f in sorted((pathlib.Path(root) / "content" / project.FOLDER).glob("*.toml")):
        raw = f.read_text(encoding="utf-8")
        for field, text in check.all_strings(tomllib.loads(raw)):
            if pattern(field.replace("].", "]\0")).split("\0")[0] in ("colours[]",) or pattern(field) in NOT_TEXT or pattern(field).removesuffix("[]") in NOT_TEXT:
                continue
            out += [{"id": f.stem, "file": f"content/{project.FOLDER}/{f.name}", "line": line_of(raw, text, words, start), "field": field, "kind": kind,
                     "words": words} for kind, words, start in hits(text)]
    return out


# ---------------------------------------------------------------- the words of a page (rows R7 and PF-37)

PAGE_WORDS = 900   # the longest page, pipeline, says 884 words with those of its drawings (31 December 2026), and Pedro said yes to each of them. A page
#                    that is longer than the longest he said yes to is a decision, made here
WORD = re.compile(r"[^\W_]+(?:['’.-][^\W_]+)*")


def page_words(root=ROOT, site_dir=None):
    """{id: how many words its page says}, those of the closed details and of Method, Stack and Systems among the screens too, but not those of its
    own drawing (said())."""
    root = pathlib.Path(root)
    site_dir = pathlib.Path(site_dir) if site_dir else root / "site"
    return {i: sum(len(WORD.findall(t)) for _, texts in said((site_dir / "work" / i / "index.html").read_text(encoding="utf-8")) for t in texts)
            for i in project.load(root / "content")}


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
    "site.toml work.large[].id": "an input: a large project of the home and of /work/ (row PF-36)",
    "site.toml work.tile[].id": "an input: the project that a square of /work/ leads to (row PF-36)",
    "site.toml work.inside.hikite": "an input: the projects that stand on the page of hikiteOS and not on /work/",
    "site.toml work.inside.brain": "an input: the same, for the second brain",
    "site.toml work.code": "a switch: whether the pages of the projects lead to the repos (row PF-37)",
    "site.toml references[].place": "an input: the place of a reference on /about/ (row PF-36)",
    "site.toml home.pictures": "an input: which shot each large tile shows",
    "site.toml home.numbers[].count": "an input: what a number of the home counts, the case studies (row PF-WORK)",
    "site.toml home.numbers[].from": "an input: the case's number the home shows",
    "site.toml switchboard.on": "a switch: /systems/ is the switchboard (row PF5)",
    "site.toml switchboard.library": "how the library is managed, on /systems/ when the switchboard is on (row PF5)",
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
    for name in ("", "work/", "process/", "method/", "about/", "cv/", "systems/", *(f"work/{f.parent.name}/" for f in sorted((site_dir / "work").glob("*/index.html")))):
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
    story = conf["layout"] == "story"
    other = "an input of another layout of the home (rows HOME-HUB and PF-36)"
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
        if (story and re.match(r"home\.numbers\b|suite\.", path)) or not story and path.removeprefix("home.") in build.STORY:
            rows.append(("site.toml", path, "not shown", other))
            continue
        if path.startswith("work.moved."):   # row PF-37: an address of before
            f = site_dir / "work" / path.removeprefix("work.moved.") / "index.html"
            add("site.toml", path, f.is_file() and f'url=../../work/{value}/"' in f.read_text(encoding="utf-8"), "leads to its page")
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
        if path.startswith("process.") and not (site_dir / "process").is_dir():
            rows.append(("site.toml", path, "not shown", "the site has no /process/, whose opening is a text of [method] (row HUB)"))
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
            elif m.group(2) == "pull" and story:   # the home has no quote; the text it is from is on /about/
                add("site.toml", path, text_on("about/", value), "about/ #references")
            elif m.group(2) == "text" and not r.get("pull") and r.get("home") and not story:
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
            add("site.toml", path, text_on("", value), "home")
        elif path in ("title", "stance"):
            add("site.toml", path, text_on("", value), "home")
        elif path.startswith("work."):   # row PF-36: a large project stands on the home too; one that another holds stands on the page of that one
            large = re.match(r"work\.large\[(\d+)\]", path)
            tile = re.match(r"work\.tile\[(\d+)\]", path)
            holder = tile and next((h for h, v in site["work"].get("inside", {}).items() if site["work"]["tile"][int(tile[1])]["id"] in v), None)
            if holder:
                pid = site["work"]["tile"][int(tile[1])]["id"]
                if pid in {x.get("page") for x in tomllib.loads((root / "content" / "pages" / f"{holder}.toml").read_text(encoding="utf-8"))["strategy"]["part"]}:
                    rows.append(("site.toml", path, "not shown", f"a step of the strategy of {holder}, whose page has words of its own for it"))
                    continue
            on = (f"work/{holder}/",) if holder else ("", "work/") if story and large else ("work/",)
            add("site.toml", path, all(text_on(q, value) for q in on), " and ".join(q or "home" for q in on))
        elif path == "about.contact":
            if not str(value).strip():
                rows.append(("site.toml", path, "not shown", "empty: no address to publish (H3)"))
            else:
                add("site.toml", path, all(f"mailto:{value}" in pages[q].hrefs for q in ("about/", "cv/")), "about/, cv/ mailto")
        elif path.startswith("about."):
            add("site.toml", path, value in pages["about/"].hrefs if path == "about.linkedin" else text_on("about/", str(value).replace("*", "") if path == "about.headline" else value),
                "about/")
        elif path.startswith("home."):   # row PF4: the texts and numbers of the new home
            add("site.toml", path, text_on("", str(value).replace("*", "")), "home")
        elif path in ("pace.text", "pace.caption"):   # row S1: the home's Pace band
            add("site.toml", path, text_on("", value), "home #pace")
        elif path == "suite.title":   # row W1: the home's Suite band
            add("site.toml", path, text_on("", value), "home #suite")
        elif path == "suite.text":
            add("site.toml", path, all(text_on("", t) for t in value), "home #suite")
        elif path in ("outside.title", "outside.text"):   # row S3: /about/ #outside
            add("site.toml", path, text_on("about/", value), "about/ #outside")
        elif re.fullmatch(r"process\.way\[\d+\]\.(name|says|labels)", path):   # the three squares, on both pages
            said = [w for pair in value for w in pair] if path.endswith(".labels") else [value]
            add("site.toml", path, all(text_on(q, w) for w in said for q in (("", "process/") if story or conf["process"] else ("process/",))), "process/, home #process")
        elif path == "switchboard.line":   # what a search engine reads of /systems/; with no /process/ it is in the home's Systems band too
            f = site_dir / "systems" / "index.html"
            add("site.toml", path, f.is_file() and f'content="{build.esc(value)}"' in f.read_text(encoding="utf-8") or text_on("", value), "systems/ head")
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
    wrong = [r for r in rows if r[2] in ("MISSING", "NO FIELD")]
    shown = sum(r[2] == "shown" for r in rows)
    bad = defects(ROOT)
    if bad:
        print("\ndata defects (the folder's to fix):")
        for pid, f, field, what in bad:
            print(f"{pid:10} {f} {field}: {what}")
    reading = page_report(ROOT)
    if reading:
        print("\ntext that may not read alone (reported, never a failure):")
        for r in reading:
            print(f"{r['file']}:{r['line']}  {r['field']}: {r['kind']} {r['words']!r}")
    counts = page_words(ROOT, site_dir)
    over = {pid: n for pid, n in counts.items() if n > PAGE_WORDS}
    print(f"\nwords of each page (at most {PAGE_WORDS}): " + ", ".join(f"{pid} {n}" for pid, n in counts.items()))
    for pid, n in over.items():
        print(f"OVER: the page of {pid} has {n} words, over {PAGE_WORDS}")
    print(f"\n{len(rows)} fields: {shown} shown, {len(rows) - shown - len(wrong)} not shown with a reason, "
          f"{len(wrong)} missing or without a field; {len(bad)} data defect{'' if len(bad) == 1 else 's'}")
    return 1 if wrong or over else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
