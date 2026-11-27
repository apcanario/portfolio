#!/usr/bin/env python3
"""Which field of each content folder reaches its built case page (row C1's done-when line).

For every content/<id>/ with a case.toml it lists each field: every key of case.toml (arrays item by item), each
`## ` section of case.md (its heading and every piece of its text), each diagram (its figure, caption and source),
each file of shots/, each key of facts.json, and notes.md. Each is `shown` (found on site/work/<id>/index.html, in the
place the contract puts it), `not shown` (listed in NOT_SHOWN with the reason), or `MISSING`. A field the folder files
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
    "facts.ref": "fetch input: the branch that was read",
    "facts.folder": "fetch flag: whether the repo has a portfolio/ folder",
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
    """Text of the whole page and of every element with an id; every href and img src."""
    VOID = {"img", "br", "hr", "meta", "link", "input", "path", "rect", "circle", "line", "polyline", "polygon"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.text, self.by_id, self.hrefs, self.srcs, self.ids = [], [], {}, set(), set(), set()
        self.froms = set()   # data-from: the source path of a habit, kept in the link's attributes
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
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
        self.stack.append((tag, a.get("id")))
        if a.get("id"):
            self.ids.add(a["id"])
            self.by_id.setdefault(a["id"], [])

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if a.get("href"):
            self.hrefs.add(a["href"])
        if tag == "img" and a.get("src"):
            self.srcs.add(a["src"])

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                if tag in ("script", "style"):
                    self.skip -= 1
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.skip:
            return
        self.text.append(data)
        for _, eid in self.stack:
            if eid:
                self.by_id[eid].append(data)

    def all(self):
        return norm(" ".join(self.text))

    def of(self, eid):
        return norm(" ".join(self.by_id.get(eid, [])))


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


def check_field(path, value, case, pg):
    """(found, where) for one case.toml leaf."""
    whole = pg.all()
    m = re.fullmatch(r"decisions\[(\d+)\]\.(\w+)", path)
    if m:
        d = case["decisions"][int(m.group(1))]
        title = plain(d.get("title", ""))
        if m.group(2) == "key":
            in_brief = title in pg.of("brief")
            return (in_brief == bool(value)), "brief" if value else "not in brief"
        if m.group(2) == "verdict":
            where = "needs-work" if value == "needs work" else "held"
            return title in pg.of(where), where
        if m.group(2) == "section":
            sid = "s-" + build.slug(value)
            return plain(d.get("insight", "")) in pg.of(sid), sid
        if m.group(2) == "insight":
            sid = "s-" + build.slug(d.get("section", ""))
            return (plain(value) in pg.of(sid) and plain(value) in pg.of("decisions-in-review")), \
                f"{sid}, decisions-in-review"
        return plain(str(value)) in pg.of("decisions-in-review"), "decisions-in-review"
    if re.fullmatch(r"(links\.\w+|evidence\[\d+\]\.url)", path):
        return value in pg.hrefs, "href"
    if isinstance(value, bool):
        return False, ""
    if hasattr(value, "isoformat"):
        return value.isoformat()[:10] in whole, "page"
    if isinstance(value, list):
        return all(plain(str(v)) in whole for v in value) and bool(value), "page"
    if path in ("summary", "method.summary") or re.fullmatch(r"(stats\[\d+\]\.\w+|role\.\w+)", path):
        return plain(str(value)) in pg.of("brief"), "brief"
    return plain(str(value)) in whole, "page"


def rows_for(folder, site_dir):
    pid = folder.name
    page_file = site_dir / "work" / pid / "index.html"
    pg = Page()
    pg.feed(page_file.read_text(encoding="utf-8"))
    case = tomllib.loads((folder / "case.toml").read_text(encoding="utf-8"))
    rows = []

    def add(field, found, where, value=None):
        why = reason(field) if not found else None
        rows.append((pid, field, "shown" if found else ("not shown" if why else "MISSING"), why or where))

    misplaced = misplaced_summary(case)
    for path, value in walk(case, ""):
        if path == "method.summary" and misplaced:
            found, where = check_field(path, value, case, pg)
            add(path, found, "brief (as summary: case.toml files it under [method])")
            continue
        if reason(path):
            rows.append((pid, path, "not shown", reason(path)))
            continue
        found, where = check_field(path, value, case, pg)
        add(path, found, where)

    md_file = folder / "case.md"
    md = build.clean(md_file.read_text(encoding="utf-8")) if md_file.exists() else ""
    for title, body in build.sections(md):
        sid = "s-" + build.slug(title)
        head = norm(title) in pg.of(sid) and sid in pg.ids
        rendered = build.render(body, diagram=lambda name: "")
        lost = [t for t in texts_of(rendered) if t not in pg.of(sid)]
        add(f"case.md ## {title or '(before the first heading)'}", head and not lost,
            sid + (f" (lost: {lost[0][:40]!r})" if lost else ""))

    for f in sorted((folder / "diagrams").glob("*.json")) if (folder / "diagrams").is_dir() else []:
        data = json.loads(f.read_text(encoding="utf-8"))
        fid = f"fig-{f.stem}"
        ok = fid in pg.ids and norm(data.get("caption", "")) in pg.of(fid) and norm(data.get("source", "")) in pg.of(fid)
        add(f"diagrams/{f.name}", ok, fid)

    for f in sorted((folder / "shots").iterdir()) if (folder / "shots").is_dir() else []:
        add(f"shots/{f.name}", f"shots/{f.name}" in pg.srcs, "img")

    facts_file = folder / "facts.json"
    if facts_file.exists():
        facts = json.loads(facts_file.read_text(encoding="utf-8"))
        record = pg.of("what-this-shows")
        for k, v in facts.items():
            field = f"facts.{k}"
            if reason(field):
                rows.append((pid, field, "not shown", reason(field)))
                continue
            shown = {"head": str(v)[:7], "first_commit": str(v)[:10], "last_commit": str(v)[:10]}.get(k, str(v))
            add(field, norm(shown) in record, "what-this-shows")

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


# ---------------------------------------------------------------- site.toml and cv.toml (row M1)

# Fields of site.toml and cv.toml kept off every page on purpose: pattern -> reason. Gated fields are decided per row
# in site_rows (an unconfirmed reference, an empty contact, the employer switch).
SITE_NOT_SHOWN = {
    "site.toml order": "an input: the order of the projects (build.display_order)",
    "site.toml featured": "an input: which projects the home lists (build.display_order)",
    "site.toml method_loop": "an input: which project's loop.json /method/ draws (its code heads the band)",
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
    for name in ("", "method/", "about/", "cv/"):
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
        if field in SITE_NOT_SHOWN:
            rows.append(("site.toml", path, "not shown", SITE_NOT_SHOWN[field]))
            continue
        m = re.fullmatch(r"references\[(\d+)\]\.(\w+)", path)
        if m:
            r = site["references"][int(m.group(1))]
            if r.get("confirmed") is not True:
                rows.append(("site.toml", path, "not shown", "confirmed = false: no reference is published before H4"))
                continue
            if m.group(2) == "link":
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
    print(f"\n{len(rows)} fields: {shown} shown, {len(rows) - shown - len(missing)} not shown with a reason, "
          f"{len(missing)} missing; {len(bad)} data defect{'' if len(bad) == 1 else 's'}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
