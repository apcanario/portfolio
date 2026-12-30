#!/usr/bin/env python3
"""Build the site: content/ + templates/ + site.toml + design/tokens.css + design/theme.css -> site/.

Pages: /, /work/<id>/ (the brief), /work/<id>/deep/ (the deep dive), /method/, /about/ and /cv/ (index.html in each
folder; the last three are row M1's, /method/ as it is now row 113's, the two case pages row R3's), and /systems/ with /systems/<id>/ (row G3,
tools/systems.py, from each source's token file). Shots are copied next to the brief (the deep page
reads them from ../shots/); design/fonts/ is copied to site/fonts/. Links are relative, so
the site works under any base path (the domain serves it at the root; /portfolio/ until row DM-1).

A project is any folder of content/ with a case.toml or a facts.json; its id is the folder name. One with a
case.toml gets a page; one with only facts.json (no case study yet) is a home row and a terrain peak with no link.
Adding, removing or reordering one edits no code. The display order is site.toml's `featured`, then the rest in
`order`, then by id; a project's code (01 / 05) is its place in that order, so the codes run 01, 02, 03 down the home,
across the terrain peaks, on each case page and in previous and next (see display_order).

Home (PLAN §7): the thesis (its one orange word is the one it marks with *...*, else its last word), the terrain,
the count with the stance, the featured rows (number, name, kind, the first stat), the totals computed from every
folder (projects, case studies, commits; row T2b: no count of verdicts), the method in six tiles from [shows], the
about band from site.toml. Case (docs/CONTRACT.md, rows R3 and T2b): two pages, each with a tab bar (Brief | Deep
dive). The folder has one shape (row LR1; tools/check.py fails a folder still in the older one, shape.old).
The brief, readable alone in a minute: kind, name, why, the result, the four stats, the first three shots, the three
key calls (title and text), What I took from it, the way into the deep dive. The deep dive: the head and its contents,
the terrain, then five parts, What I got, The calls that shaped it, How it was built, What changed along the way, What I
took from it. No verdict, bar, ledger, "Not measured", evidence trail or timeline on any page. Previous and next on both link the neighbours' briefs. Method (row 113): one story, the texts of the case that site.toml [method] names, in the order that table gives, with at most
five notes beside it; that case has no page of its own, and its two addresses lead to /method/. About: site.toml [about], the repos, the references. CV: cv.toml. A reference
([[references]]) reaches a page only with confirmed = true (H4). Fixed words are build.UI; what each folder's fields
become is tools/coverage.py.

Optional hooks, used when the file exists in tools/ and skipped when it does not:
  topo.home_terrain(projects, base='') -> svg string   projects: list of dicts (see terrain_input);
                                              peaks link to base + 'work/<id>/'
  topo.case_terrain(id)       -> svg string
  viz.render(name, data)      -> svg string   data: the parsed diagrams/<name>.json

Standard library only. No network request. The builder invents nothing: every
project fact on a page comes from that project's folder, every site fact from site.toml.
"""
import html
import importlib
import json
import pathlib
import datetime
import itertools
import math
import re
import shutil
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = pathlib.Path(__file__).resolve().parent


# ---------------------------------------------------------------- markdown subset
# docs/CONTRACT.md, case.md: `## ` and `### ` headings, paragraphs, `-`/`*` and `1.` lists,
# pipe tables, `> ` quotes (a last line `-- who, when` becomes the attribution), image lines
# (consecutive ones become one gallery; the title is `label | caption`), and ```diagram
# fenced blocks naming a file in diagrams/. Inline: **bold**, *italic*, `code`, [text](url).
# Everything else is escaped: no HTML passes.

IMAGE = re.compile(r'^!\[([^\]]*)\]\(\s*([^\s)"]+)(?:\s+"((?:[^"\\]|\\.)*)")?\s*\)\s*$')
ULIST = re.compile(r"^[-*]\s+(.*)$")
OLIST = re.compile(r"^\d+[.)]\s+(.*)$")
TABLE_RULE = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
FENCE = re.compile(r"^```\s*(\w*)\s*$")


def esc(s):
    return html.escape(s, quote=True)


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "section"


LINK = re.compile(r"\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)")  # one level of balanced () in the url
PLACE = re.compile(r"\x00(\d+)\x00")
BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")
ITALIC = re.compile(r"(?<![*\w])\*(?=\S)(.+?)(?<=\S)\*(?![*\w])")


def inline(text):
    """Inline marks on one line of plain text.

    Code spans, then links, are taken out to placeholders before emphasis, so a `*` in a
    url or a code span is never read as a mark. Emphasis only pairs marks within one text
    run: a link's text is its own run, and a <strong> is a unit the <em> pass cannot split,
    so the HTML is always well-formed. NUL is stripped first: it is the placeholder delimiter.
    """
    text = text.replace("\x00", "")
    kept = []

    def hold(fragment):
        kept.append(fragment)
        return f"\x00{len(kept) - 1}\x00"

    def emphasis(run):
        run = BOLD.sub(lambda m: hold("<strong>" + ITALIC.sub(r"<em>\1</em>", m.group(1)) + "</strong>"), run)
        return ITALIC.sub(r"<em>\1</em>", run)

    def link(m):
        label, url = emphasis(esc(m.group(1))), m.group(2)
        if re.match(r"^[a-z][a-z0-9+.-]*:", url, re.I) and not url.lower().startswith(("https:", "http:", "mailto:")):
            return hold(label)  # no javascript: or data: links
        return hold(f'<a href="{esc(url)}">{label}</a>')

    text = re.sub(r"`([^`]+)`", lambda m: hold(f"<code>{esc(m.group(1))}</code>"), text)
    text = LINK.sub(link, text)
    text = emphasis(esc(text))
    while PLACE.search(text):
        text = PLACE.sub(lambda m: kept[int(m.group(1))], text)
    return text


def image(m):
    alt, src, title = m.group(1), m.group(2), (m.group(3) or "").replace('\\"', '"')
    label, _, caption = title.partition("|")
    label, caption = label.strip(), caption.strip()
    if not caption and not _:
        label, caption = "", label
    cap = ""
    if label or caption:
        parts = []
        if label:
            parts.append(f'<span class="label">{inline(label)}</span>')
        if caption:
            parts.append(f'<span class="caption">{inline(caption)}</span>')
        cap = "<figcaption>" + " ".join(parts) + "</figcaption>"
    return f'<figure><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy">{cap}</figure>'


def image_size(path):
    """(width, height) of a PNG or JPEG from its header (standard library only), or None."""
    try:
        data = pathlib.Path(path).read_bytes()
    except OSError:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            size = int.from_bytes(data[i + 2:i + 4], "big")
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
            i += 2 + size
    return None


FIGURE_IMG = re.compile(r'<figure><img src="([^"]+)"')


def mark_landscape(html_text, base):
    """A shot wider than tall gets figure.landscape (theme.css draws it across the column, so its screen reads). Every
    shot whose size its header gives carries it as width and height (R8 review): the browser holds its box before the
    lazy image loads, so the page's height, and where a link into it lands, do not move as the shots load."""
    def one(m):
        wh = image_size(pathlib.Path(base) / html.unescape(m.group(1)))
        if not wh:
            return m.group(0)
        cls = ' class="landscape"' if wh[0] > wh[1] else ""
        return f'<figure{cls}><img src="{m.group(1)}" width="{wh[0]}" height="{wh[1]}"'
    return FIGURE_IMG.sub(one, html_text)


def one_height(strip):
    """Row PF-31: a strip (.gallery, .strip) whose shots differ in shape gets the class `even` and one that says the
    shapes in 1/10000 (width over height), each one in its order. strip_css() gives that class its rule. Shots of one
    shape have one height already: nothing changes."""
    of = [round(int(w) / int(h) * 10000) for w, h in re.findall(r'<img src="[^"]+" width="(\d+)" height="(\d+)"', strip)]
    if len(of) != strip.count("<figure") or max(of, default=0) - min(of, default=0) < 20:   # under a pixel or two of height
        return strip
    kind = "gallery" if 'class="gallery"' in strip else "strip"
    return strip.replace(f'class="{kind}"', f'class="{kind} even r-' + "-".join(map(str, of)) + '"', 1)


def strip_css(pages):
    """The rules of the strips in `pages` (HTML) that one_height() marked. A page has no CSS of its own (hard rule 3), so they end
    site/theme.css. A shot's frame (--row-rule) is no part of its shape: it comes off the width and is added to the height.

    A gallery is as high as its narrowest shot was at --shot wide, but never so high that its widest passes the column. On a
    phone that is so of its portrait shots alone: a landscape one has a row of its own under them (theme.css). The
    three of a brief on a phone share the row by their shapes; a landscape one has a row of its own there (theme.css)."""
    rule, frame = [], "2 * var(--row-rule)"
    tall = lambda wide, of: f"calc(({wide} - {frame}) / {of / 10000} + {frame})"
    for kind, name in sorted(set(re.findall(r'class="(gallery|strip) even (r-[\d-]+)"', "".join(pages)))):
        of = [int(n) for n in name[2:].split("-")]
        if kind == "gallery":
            tallest, up = tall("var(--shot)", min(of)), [x for x in of if x <= 10000]
            column = "100cqw + var(--band-rule)" if max(of) > 10000 else "100cqw"   # a landscape shot takes the width of the edge rule back
            rule.append(f".gallery.{name} img {{ height: min({tallest}, {tall(column, max(of))}); }}")
            if up and len(up) < len(of):
                rule.append(f"@media (max-width: 559px) {{ .gallery.{name} {{ display: grid; grid-template-columns: repeat({len(up)}, max-content); }} "
                            f".gallery.{name} > :not(.landscape) img {{ height: min({tallest}, {tall('100cqw', max(up))}); }} }}")
        elif max(of) <= 10000:
            rule.append("@media (max-width: 559px) { .strip.%s { display: flex; } %s }" % (name, " ".join(
                f".strip.{name} > :nth-child({n}) {{ flex: {x / 10000} 1 calc({frame}); }}" for n, x in enumerate(of, 1))))
    return "".join("\n" + x for x in rule) + "\n" if rule else ""


def cells(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def clean(md):
    """Normalise line ends and strip NUL (the inline placeholder delimiter)."""
    return md.replace("\r\n", "\n").replace("\x00", "")


def unclosed(source, n):
    return ValueError(f"{source}:{n}: code fence opened here is never closed")


def render(md, diagram=None, source="<markdown>"):
    """Markdown text -> HTML. `diagram(name)` returns the HTML of a ```diagram block.

    An unclosed fence stops the build. A heading starts at the first column.
    """
    lines = clean(md).split("\n")
    out, para, i = [], [], 0

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(s.strip() for s in para)) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            flush()
            i += 1
            continue
        fence = FENCE.match(s)
        if fence:
            flush()
            body, opened = [], i + 1
            i += 1
            while i < len(lines) and not FENCE.match(lines[i].strip()):
                body.append(lines[i])
                i += 1
            if i >= len(lines):
                raise unclosed(source, opened)
            i += 1  # the closing fence
            if fence.group(1) == "diagram":
                for name in (b.strip() for b in body):
                    if name:
                        out.append(diagram(name) if diagram else "")
            else:
                out.append("<pre><code>" + esc("\n".join(body)) + "</code></pre>")
            continue
        if line.startswith("### "):
            flush()
            t = s[4:].strip()
            out.append(f'<h3 id="{slug(t)}">{inline(t)}</h3>')
            i += 1
            continue
        if line.startswith("## "):
            flush()
            t = s[3:].strip()
            out.append(f'<h2 id="{slug(t)}">{inline(t)}</h2>')
            i += 1
            continue
        if IMAGE.match(s):
            flush()
            figs = []
            while i < len(lines) and IMAGE.match(lines[i].strip()):
                figs.append(image(IMAGE.match(lines[i].strip())))
                i += 1
            # one sideways strip (theme.css .gallery: scroll-snap); a keyboard stop, as it scrolls. The cue before it
            # says it scrolls; theme.css hides the cue where the whole strip fits the screen
            out.append('<p class="gallery-cue" aria-hidden="true">Scroll</p>'
                       '<div class="gallery" role="group" aria-label="Gallery" tabindex="0">' + "".join(figs) + "</div>")
            continue
        if s.startswith(">"):
            flush()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            who = ""
            if q and q[-1].startswith("-- "):
                who = f"<footer>{inline(q.pop()[3:].strip())}</footer>"
            body = " ".join(x for x in q if x)
            out.append(f"<blockquote><p>{inline(body)}</p>{who}</blockquote>")
            continue
        if s.startswith("|") and i + 1 < len(lines) and TABLE_RULE.match(lines[i + 1].strip()):
            flush()
            head = cells(s)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in head)
            # each cell names its column (theme.css stacks a row under 560 px, each cell under its data-label)
            labels = [esc(plain(c)) for c in head]
            trs = "".join("<tr>" + "".join(f'<td data-label="{labels[k]}">{inline(c)}</td>' if k < len(labels)
                                           else f"<td>{inline(c)}</td>" for k, c in enumerate(r)) + "</tr>"
                          for r in rows)
            out.append(f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        for pattern, tag in ((ULIST, "ul"), (OLIST, "ol")):
            if pattern.match(s):
                flush()
                items = []
                while i < len(lines) and lines[i].strip() and not FENCE.match(lines[i].strip()):
                    m = pattern.match(lines[i].strip())
                    if m:
                        items.append(m.group(1))
                    elif items and lines[i].startswith((" ", "\t")):
                        items[-1] += " " + lines[i].strip()  # continuation line
                    else:
                        break
                    i += 1
                out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
                break
        else:
            para.append(line)
            i += 1
    flush()
    return "\n".join(out)


def check_fences(md, source="<markdown>"):
    """An unclosed fence stops the build, naming its own line of case.md: split_shots moves the lines render() counts."""
    opened = 0
    for n, line in enumerate(clean(md).split("\n"), 1):
        if FENCE.match(line.strip()):
            opened = 0 if opened else n
    if opened:
        raise unclosed(source, opened)


WHY_PENDING = "Not written yet"   # the same words as check.WHY_PENDING; tests/test_check.py holds them equal


def why_pending(why):
    """Row A5: True when `why` is a new folder's placeholder, which no page shows."""
    return isinstance(why, str) and why.strip().startswith(WHY_PENDING)


MAX_CALLS = 4   # row T2a: a case shows at most four calls: the three key ones and the first other one


def calls(case):
    """[(n, decision)] of the calls a case shows (row T2a), in the folder's order: the key ones, then the first
    others until there are MAX_CALLS."""
    ds = [(n, d) for n, d in enumerate(case.get("decisions", [])) if isinstance(d, dict)]
    chosen = {n for n, _ in ([x for x in ds if x[1].get("key")] + [x for x in ds if not x[1].get("key")])[:MAX_CALLS]}
    return [x for x in ds if x[0] in chosen]


# ---------------------------------------------------------------- hooks

def hook(name):
    """tools/<name>.py if it exists, else None."""
    if not (TOOLS / f"{name}.py").exists():
        return None
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    return importlib.import_module(name)


# ---------------------------------------------------------------- fixed UI strings

# Every word a page shows that is not read from a project's folder, site.toml or computed (a count, a date, a
# code number) is one of these. tests/test_coverage.py (class Provenance) fails on any text node of a built page that is
# none of the three, and on any literal in templates/ that is missing here. Case does not matter: theme.css sets most of them
# in capitals.
UI = (
    # bar (templates/base.html)
    "/ Portfolio", "Theme",   # the initials before it are computed from site.toml's title (initials())
    # home
    "Fig.", "Terrain. One peak per project. Height from commits, log scale.", "projects.", "Work",
    "Height: idea 0, release 100.",   # row METHOD-2: the plate of the map of /method/ (tools/route.py)
    "No case study yet", "Repo", "Totals", "projects", "case studies", "commits", "Method", "About", "Location",
    "Education", "Pace", "days.", "Site",   # row S1: the Pace band
    "Outside work",   # row S3: a band of /about/
    "More work",   # row S4: the head of the home's following projects
    "All projects",   # row HOME-HUB: the home's way to /work/, a placeholder
    "In full", "Live",   # row S2: a reference's link to its whole, a live app
    # case: brief (rows R3, R7) and the tab bar
    "Case", "Case (end)", "Brief", "Me",
    "Deep dive", "Shots", "of", "shots", "Mockup", "parts", "words", "Contents",
    # case: the five parts of the deep page (row T2b, docs/TONE.md) and their labels
    "What I got", "The calls that shaped it", "How it was built", "What changed along the way",
    "What I took from it", "What it is", "Next",
    "Early results", "The code",   # row PF9: the optional sixth part, and the link of a case to its code
    "Status", "Started", "Updated", "Repository", "Commits", "First commit",
    "Last commit", "Previous",
    # aria-labels (not text nodes, kept here so every fixed word is in one list)
    "Gallery", "no commit count",
    # the cue over a sideways strip (case pages, theme.css .gallery-cue)
    "Scroll",
    # bar links (templates/base.html, nav_html), the method, about and CV pages (row M1)
    "CV", "Pages", "From", "Contact", "Employer",
    "Hands over", "Does", "Where", "Why", "Not chosen", "Before", "To maintain",   # row STACK: a stage and its tools on /stack/
    "Make your kit", "Documentation", "GitHub", "The board", "Built with",   # rows PF-10 and PF-ARMORY: the ways to armory, and the line of a case that takes its parts
    "Stack", "Together", "Apart", "this site",   # row STACK: /stack/, the ends of its slider, and the site among the projects
    "Blog", "Posts",   # row PF-BLOG: /blog/, and the head of its list
    "Privacy",   # row PV-8: the one word of the foot (foot_html)
    "Process",   # row HUB: /process/, the bar's word for Method, Stack and Systems
    "Repos", "References", "Design systems", "Systems", "Summary", "Experience", "Certificates", "Skills", "Languages", "Referees",
)
SHOWS_ORDER = ("strategy", "product", "design", "ai", "planning", "delivery")   # contract order of [shows]


LINK_WORDS = {"toolkit": "The code", "kit": "Make your kit", "board": "The board", "github": "GitHub"}   # rows PF9 and PF-ARMORY; any other key is its own word


def label_of(key):
    """A data key as a label: `ai` -> AI, `not_measured` -> Not measured. The words are the key's own, but for a link
    whose key is a repo's name (LINK_WORDS)."""
    return "AI" if key == "ai" else LINK_WORDS[key] if key in LINK_WORDS else key.replace("_", " ").capitalize()


# ---------------------------------------------------------------- data

def load_toml(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def load_projects(content, site):
    """Every content/<id>/ with a case.toml or a facts.json, in site order: `order` first, then the rest by id.

    A project with a case.toml has a page (`page` True). One with only facts.json (fetched from git, no case study
    yet) has no page: the home lists it from facts.json and site.toml only, and its peak links nowhere."""
    projects = []
    for d in sorted(p for p in content.iterdir() if p.is_dir()):
        has_case = (d / "case.toml").exists()
        facts_file = d / "facts.json"
        if not has_case and not facts_file.exists():
            continue
        case = load_toml(d / "case.toml") if has_case else {}
        if has_case and "summary" not in case and isinstance(case.get("method", {}).get("summary"), str):
            # content/rlx/case.toml has `summary` written after its [method] header, so TOML files it under
            # [method]. It is the case's summary by the contract; check.py (row F3) is to reject the misplacement.
            case["summary"] = case["method"]["summary"]
            print(f"warning: {d / 'case.toml'}: key `summary` is under [method] (read as method.summary); shown as the "
                  "case summary until the folder moves it above [method]", file=sys.stderr)
        facts = json.loads(facts_file.read_text(encoding="utf-8")) if facts_file.exists() else {}
        md_file = d / "case.md"
        projects.append({"id": d.name, "dir": d, "case": case, "facts": facts, "page": has_case,
                         "md": clean(md_file.read_text(encoding="utf-8")) if md_file.exists() else ""})
    projects = display_order(projects, site)
    for n, p in enumerate(projects, 1):
        p["number"] = n
        # row 113: the case of site.toml [method] has no page of its own; every way to it leads to /method/
        p["href"] = "method/" if p["page"] and p["id"] == method_id(site) else f"work/{p['id']}/"
        p["total"] = len(projects) if site.get("counts", True) else 0
    return projects


def display_order(projects, site):
    """The order every page shows the projects in: `featured` first (as the home lists them), then the rest in
    `order`, then by id. Codes are numbered in this order, so they climb down the home and never jump."""
    featured, order = list(site.get("featured", [])), list(site.get("order", []))

    def rank(p):
        pid = p["id"]
        if pid in featured:
            return (0, featured.index(pid), pid)
        return (1, order.index(pid) if pid in order else len(order), pid)
    return sorted(projects, key=rank)


def short(p):
    """The project's short code. The contract has no field for one, so it is the id upper-cased; a name of AS_WRITTEN is its own code."""
    return name_of(p) if name_of(p) in AS_WRITTEN else p["id"].upper()


AS_WRITTEN = ("hikiteOS",)   # names that no page sets in capitals or breaks (Pedro, 30 Dec 2026: "exactly as is, lowercase is mandatory")
AS_WRITTEN_AT = re.compile(rf'(?<=>)(\s*)({"|".join(map(re.escape, AS_WRITTEN))})(?=\s*</(?!title|desc|text|option))')


def as_written(body):
    """Each such name that stands alone in an element, in a span that keeps it as it is on one line (design/theme.css .as-is). In a
    sentence nothing changes it."""
    return AS_WRITTEN_AT.sub(r'\1<span class="as-is">\2</span>', body)


def name_of(p):
    return p["case"].get("name", p["id"])


def commits_of(p):
    c = p["facts"].get("commits")
    return c if isinstance(c, int) and not isinstance(c, bool) else None


def terrain_input(projects):
    """What topo.home_terrain receives: one dict per project, all read from its folder. `page` False: no link. A case
    with no commit count has no peak (row PF9): a peak's height is its commits. `pipeline` is the first, the process and
    not one of the projects."""
    return [{"id": p["id"], "code": short(p), "name": name_of(p), "kind": p["case"].get("kind", ""),
             "number": p["number"], "commits": commits_of(p), "page": p["page"],
             "href": p["href"] if p["page"] else None} for p in projects
            if commits_of(p) is not None or not p["page"]]


# ---------------------------------------------------------------- templates

def template(name):
    return (ROOT / "templates" / name).read_text(encoding="utf-8")


def fill(text, slots):
    """Replace {{slot}} with its value. An unknown slot stops the build."""
    def sub(m):
        key = m.group(1)
        if key not in slots:
            raise KeyError(f"template slot {{{{{key}}}}} has no value")
        return str(slots[key])
    return re.sub(r"\{\{\s*(\w+)\s*\}\}", sub, text)


def plain(text):
    """Inline Markdown marks off, for a meta description: links keep their text, `**`, `*` and backticks go."""
    text = LINK.sub(lambda m: m.group(1), text)
    text = text.replace("**", "").replace("`", "")
    text = ITALIC.sub(r"\1", text)
    return " ".join(text.split())


def initials(title):
    """The bar's initials: the first letter of each word of site.toml's `title` ("Pedro Canário" -> PC)."""
    return "".join(w[0] for w in title.split() if w[:1].isalpha()).upper()


NAV_WORDS = {"work": "Work", "process": "Process", "method": "Method", "systems": "Systems", "blog": "Blog", "about": "About", "cv": "CV"}
NAV_TODAY = ("method", "about", "cv")   # the bar's page links (PLAN §7); site.toml `nav` names others
NAV = [("method/", "Method"), ("about/", "About"), ("cv/", "CV")]   # set by build(): the links of this site
HAS_SYSTEMS = False   # set by build(): the site has /systems/
PROCESS = None      # set by build(): what process_of() gives; None: the site has no /process/ (row HUB)
HAS_LIBRARY = False   # set by build(): the design system is public and has its page, /work/<its name>/ (row PF-ARMORY)
HAS_BLOG = False    # set by build(): the site has /blog/ (row PF-BLOG: content/blog/blog.toml)
HAS_STACK = False   # set by build(): the site has /stack/ (row STACK: content/stack/page.toml)
HAS_PRIVACY = False   # set by build(): the site has /privacy.html (row PV-8: content/privacy/page.toml)


def library_of(site):
    """site.toml [library] over its defaults (tools/library.py)."""
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import library   # not a hook: a site without the file stops here, as main() does
    return library.conf(site)


def no_hidden_links(site, projects):
    """While the documentation of the library is not public, no case links it (row PF-ARMORY)."""
    if library_of(site)["public"]:
        return
    at = site.get("library", {}).get("site")
    if not at:
        return
    for p in projects:
        if isinstance(p["case"].get("links"), dict):
            p["case"]["links"] = {k: url for k, url in p["case"]["links"].items() if not str(url).startswith(at)}


def library_apps(site):
    """The ids of the cases that take parts from the library, while the site leads to it."""
    c = library_of(site)
    return c["apps"] if c["public"] else []


def library_link(site, root):
    """armory with the way to its own page; "" while the site does not have it (row PF-ARMORY)."""
    name = library_of(site)["name"]
    return f'<a href="{root}work/{esc(name)}/">{esc(name)}</a>' if HAS_LIBRARY else ""


INSIDE = None   # set by build(): site.toml [inside], while its case has a page


def inside_of(site, projects):
    """site.toml [inside] (row PF-34): hikiteOS and what is in it. {"name", "case", "chapters", "homes"}; None without the table, or while
    its case is not on the site: then no page names it."""
    c = site.get("inside")
    if c is None:
        return None
    homes, chapters = c.get("homes", {}), c.get("chapters", [])
    if set(c) - {"case", "chapters", "homes"} or not isinstance(c.get("case"), str) or not isinstance(chapters, list) or not isinstance(homes, dict):
        raise SystemExit("site.toml [inside]: case, an id; chapters, a list of ids; homes, {<id> = <address>}")
    for pid, url in homes.items():
        if not isinstance(url, str) or not url.startswith("https://"):
            raise SystemExit(f"site.toml [inside].homes.{pid}: {url!r} is not https")
    p = next((p for p in projects if p["id"] == c["case"] and p["page"]), None)
    return {"case": p["id"], "name": name_of(p), "chapters": chapters, "homes": homes} if p else None


def inside_link(pid, root, cls=""):
    """The second home of an app, its address in hikiteOS, or the way from a chapter of hikiteOS to the case; "" for any other project."""
    if not INSIDE:
        return ""
    url = f'{root}work/{INSIDE["case"]}/' if pid in INSIDE["chapters"] else INSIDE["homes"].get(pid, "")
    mark = f' class="{cls}"' if cls else ""
    return f'<a{mark} href="{esc(url)}">{esc(INSIDE["name"])}</a>' if url else ""


def case_links(p, root):
    """The links of a case, on both its pages: those of its [links], with its place in hikiteOS after the live one."""
    links = p["case"].get("links", {})
    own, more = links_html({k: u for k, u in links.items() if k == "live"}), inside_link(p["id"], root)
    if not more:
        return links_html(links)
    return own + f"<li>{more}</li>" + links_html({k: u for k, u in links.items() if k != "live"})


def nav_of(site, has_systems):
    """[(address, word)] of the bar, from site.toml `nav`: a page the site does not have is left out. A page left out
    of the list stays built."""
    ids = site.get("nav", list(NAV_TODAY))
    if not isinstance(ids, list) or not set(map(str, ids)) <= set(NAV_WORDS):
        raise SystemExit(f"site.toml nav: a list of {', '.join(NAV_WORDS)}")
    has = {"work": bool(site.get("work")), "process": bool(site.get("process")) and bool(method_id(site)), "method": bool(method_id(site)), "systems": has_systems, "blog": HAS_BLOG}
    return [(f"{i}/", NAV_WORDS[i]) for i in ids if has.get(i, True)]


def nav_html(root, path):
    """The bar's links (site.toml `nav`); the page the reader is on is marked aria-current. Process is marked "true" on the
    pages under it: Method, Stack and Systems, and the page of each look (row HUB); Work on every page of a project (row HOME-HUB), Blog on every post."""
    under = {w["id"] for w in PROCESS["ways"]} if PROCESS else set()

    def cur(href):
        return ' aria-current="page"' if path == href else ' aria-current="true"' if (href == "process/" and path.split("/")[0] in under) or (href in ("work/", "blog/") and path.startswith(href)) else ""
    return "".join(f'<a href="{root}{href}"{cur(href)}>{word}</a>' for href, word in NAV)


def foot_html(root):
    """The foot of each page (row PV-8): the way to /privacy.html, set as the links that a page ends on."""
    if not HAS_PRIVACY:
        return ""
    return f'<footer class="band ways"><ul class="links"><li><a href="{root}privacy.html">Privacy</a></li></ul></footer>'


def base_of(site):
    """The address of the site, site.toml's `url`, with its last slash; "" without one."""
    base = site.get("url", "").strip()
    return base if base.endswith("/") or not base else base + "/"


def link_picture(name, alt):
    """The picture of a shared link (row WP-2): a file of design/root/, 1200 x 630, and the words that it shows. None without the file."""
    return (name, alt) if (ROOT / "design" / "root" / name).is_file() else None


def head_texts(site, path):
    """site.toml [head]: the title or the description of a page for its head alone, where the page itself shows other words (row WP-2)."""
    own = site.get("head", {}).get(f"/{path}", {})
    if set(own) - {"title", "description"}:
        raise SystemExit(f'site.toml [head] "/{path}": title and description, no other key')
    return own


def page(site, title, description, root, body, path="", share=None, kind="website", data=None):
    """`path` is relative to the site root, and so is the picture of `share`, (picture, its words). og:url, og:image and the canonical link are absolute,
    from site.toml's `url`; with no `url` they are left out, never emitted relative. A shot in the place of a link picture has
    no words and no size. `kind`: og:type. `data`: the structured data of the page (schema.org)."""
    if PROCESS and path in [f'{w["id"]}/' for w in PROCESS["ways"]]:   # row HUB: the switch at the top of the three pages
        body = hook("process").switch(PROCESS["ways"], path.rstrip("/")) + body
    own, base = head_texts(site, path), base_of(site)
    title, description = own.get("title", title), own.get("description", description)
    tags = f'<meta property="og:type" content="{kind}">'
    if base:
        tags = (f'<link rel="canonical" href="{esc(base + path)}">\n{tags}\n'
                f'<meta property="og:url" content="{esc(base + path)}">')
        picture, words = share or ("", "")
        if picture:
            tags += f'\n<meta property="og:image" content="{esc(base + picture)}">'
        if words:
            tags += ('\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
                     f'\n<meta property="og:image:alt" content="{esc(words)}">\n<meta name="twitter:card" content="summary_large_image">')
        if data:
            tags += f'\n<script type="application/ld+json">{json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>'
    return fill(template("base.html"), {
        "title": esc(title), "description": esc(plain(description)), "root": root, "body": as_written(body),
        "share": tags, "initials": esc(initials(site.get("title", ""))), "nav": nav_html(root, path),
        "foot": foot_html(root)})


def number(p):
    """`01 / 05`: the project's place in the display order (display_order), of all projects. `counts = false` in
    site.toml (row PF9): the place alone, so no page counts the projects."""
    return f"{p['number']:02d}" + (f" / {p['total']:02d}" if p["total"] else "")


def code(p):
    return f'<span class="n">{number(p)}</span> <span class="sc">{esc(short(p))}</span>'


# ---------------------------------------------------------------- home

THESIS_MARK = re.compile(r"(?<![*\w])\*(?=\S)([^*]+?)(?<=\S)\*(?![*\w])")


SHORT_WORD = re.compile(r"(?:(?<=^)|(?<=\s))(\w) (?=\S)")


def keep_short(text):
    """A one-letter word (I, a) is joined to the word after it by a no-break space, so a headline never ends a line
    on it (`THE TOOLS I / CAN'T`). Adds no word and changes none."""
    return SHORT_WORD.sub("\\1\u00a0", text)


def thesis_html(text):
    """The thesis, one orange word: the one the text marks with *...* (the stars are not shown), else its last word.
    No word is added."""
    m = THESIS_MARK.search(text)
    if m:
        return keep_short((esc(text[:m.start()]) + f"<em>{esc(m.group(1))}</em>" + esc(text[m.end():])).strip())
    head, _, last = text.strip().rpartition(" ")
    return keep_short((esc(head) + " " if head else "") + f"<em>{esc(last)}</em>")


def project_row(p, site, short_row=False, follow=False, shot="", extra="", root="", one=False):
    """A project's row on the home (row R9): code, name, kind, its `line` and its first stat, nothing else from the
    folder, in one link, to the brief; no second link (never to the deep page). Source order is code, kind, name,
    line, stat: the order a phone shows them (the kind on the code's line), so the order read is the order seen. A short row (a project left out of
    `featured`) shows the same five, smaller. `shot`: a lead tile's picture, after them. `root`: the way from the page to the site's root. `one`: the first sentence of the line alone. A project with no case study: code, name, its commits."""
    c, pid = p["case"], esc(p["id"])
    cls = ("project-short" if short_row else ("project follow" if follow else "project")) + (f" {extra}" if extra else "")
    if p["page"]:
        first = (c.get("stats") or [{}])[0]
        fact = (f'<p class="fact"><span class="value">{inline(first.get("value", ""))}</span> '
                f'<span class="stat-label">{inline(first.get("label", ""))}</span></p>') if first else ""
        said = c.get("line", "")
        if shot or one:   # a lead tile has room for one whole sentence
            said = (sentences(said) or [said])[0]
        line = f'<p class="line">{inline(said)}</p>' if said else ""
        # row S2 (13 Dec 2026, Pedro: "all the others have public github pages where the apps are live, link
        # them"): a second link on the row, to the app itself, when the folder states [links].live
        url = (c.get("links") or {}).get("live", "")
        live = (f'<a class="live" href="{esc(url)}">Live</a>'
                if isinstance(url, str) and url.startswith("https://") else "")
        return (f'<li class="{cls}" id="p-{pid}"><a href="{root}{esc(p["href"])}">'
                f'<span class="code">{number(p)}</span><span class="kind">{esc(c.get("kind", ""))}</span>'
                f'<h3>{esc(name_of(p))}</h3>{line}{fact}{shot}</a>{live}{inside_link(p["id"], root, "live home2") if one else ""}</li>')
    # facts.json only: code, id, commit count, the fixed note, and the public repo when site.toml links repos
    n = commits_of(p)
    fact = (f'<p class="fact"><span class="value">{n}</span> <span class="stat-label">commits</span></p>'
            if n is not None else "")
    repo = p["facts"].get("repo", "")
    link = (f' <a class="repo" href="https://github.com/{esc(repo)}">Repo</a>'
            if site.get("about", {}).get("link_repos") and re.fullmatch(r"[\w.-]+/[\w.-]+", repo or "") else "")
    return (f'<li class="{cls} pending" id="p-{pid}"><div class="row">'
            f'<span class="code">{number(p)}</span><h3>{esc(name_of(p))}</h3>'
            f'<span class="kind">No case study yet</span>{fact}{link}</div></li>')


def method_tiles(projects, featured):
    """The method in six tiles, one per [shows] key: each takes its sentence from the featured case studies in
    turn (round robin, in `featured` order), so all of them speak and none twice in a row. Computed from data: a
    key no case study states gets no tile, and with no case study the band is left out."""
    cases = [p for p in featured if p["page"] and p["case"].get("shows")]
    if not cases:
        return ""
    tiles, n = [], 0
    for key in SHOWS_ORDER:
        for k in range(len(cases)):
            q = cases[(n + k) % len(cases)]
            text = q["case"]["shows"].get(key)
            if text:
                tiles.append(f'<li><span class="label">{label_of(key)}</span><p>{inline(text)}</p>'
                             f'<span class="code">{esc(short(q))}</span></li>')
                n = (n + k + 1) % len(cases)
                break
    return ('<section class="band" id="method"><h2>Method</h2>'
            f'<ul class="tiles">{"".join(tiles)}</ul></section>') if tiles else ""


def bio_html(a, cls=""):
    """[about].bio: one paragraph as it was; more (a blank line between them, row PF9) in one div, so that the grid of
    the band still places one block."""
    ps = [" ".join(b.split()) for b in re.split(r"\n\s*\n", a.get("bio", "").strip())]
    mark = f' class="{cls}"' if cls else ""
    if len(ps) == 1:
        return f'<p{mark}>{inline(a.get("bio", ""))}</p>'
    return '<div class="bio-text">' + "".join(f"<p{mark}>{inline(p)}</p>" for p in ps) + "</div>"


def contact_links(url, contact):
    """The ways to reach him, one list: LinkedIn, then the mail address of site.toml [about].contact (/about/, /cv/, the home's About)."""
    ways = [(url, re.sub(r"^https://(www.)?", "", url))] if url.startswith("https://") else []
    if contact.strip():
        ways.append((f"mailto:{contact.strip()}", contact.strip()))
    lis = "".join(f'<li><a href="{esc(to)}">{esc(word)}</a></li>' for to, word in ways)
    return f'<ul class="links">{lis}</ul>' if lis else ""


def about_html(site):
    a = site.get("about", {})
    if not a:
        return ""
    url = a.get("linkedin", "")
    rows = [("Location", esc(a.get("location", ""))), ("Education", esc(a.get("education", "")))]
    meta = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows if v)
    link = contact_links(url, a.get("contact", ""))
    return ('<section class="band" id="about"><h2>About</h2>'
            f'<p class="headline">{keep_short(inline(a.get("headline", "")))}</p>{bio_html(a)}'
            f'<dl>{meta}</dl>{link}</section>')

NUMBER_WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")


def pace_band(site, projects):
    """Row S1 (12 Dec 2026, Pedro: the speed and the spread of the work "first and foremost"). The home's Pace band,
    from site.toml [pace] and every project's facts.json; without [pace] there is no band. The window is `since` to
    `until`; the number of days and the count of projects whose first commit falls inside it are computed, never
    typed: `text` and `caption` are shown as written, and the build stops if a count or a number of days they state is not the computed one. One row per project, oldest
    first: its code, a bar from its first commit to its last on the window's axis (a project that began before the
    window starts at the left edge and is drawn as an outline), and the day it began. `site_started` adds this
    site's own row. The bars are SVG rects: no page carries a style attribute (only_stylesheet)."""
    pc = site.get("pace")
    if not pc:
        return ""
    since, until = pc["since"], pc["until"]
    span = (until - since).days
    if span <= 0:
        raise SystemExit("site.toml [pace]: until must be after since")

    def d(iso):
        return datetime.date.fromisoformat(iso[:10])
    rows = []
    for p in projects:
        f = p.get("facts") or {}
        if not f.get("first_commit"):
            continue
        rows.append((d(f["first_commit"]), d(f.get("last_commit") or f["first_commit"]), short(p), True))
    if pc.get("site_started"):
        rows.append((pc["site_started"], until, "Site", False))
    rows.sort(key=lambda r: r[0])
    inside = [r for r in rows if r[3] and since <= r[0] <= until]

    def row(start, end, label, _):
        early = start < since
        a = max(0, (start - since).days) / span * 100
        b = min(span, max((end - since).days, (start - since).days + 1)) / span * 100
        w = max(b - a, 3)
        a = min(a, 100 - w)
        when = f"{start.day} {start.strftime('%b')}" + (f" {start.year}" if start.year != until.year else "")
        return (f'<li{" class=\"earlier\"" if early else ""}><span class="code">{esc(label)}</span>'
                f'<svg viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">'
                f'<rect class="b" x="{a:.2f}" y="1" width="{w:.2f}" height="8"/></svg>'
                f'<span class="at">{esc(when)}</span></li>')
    n = len(inside)
    word = NUMBER_WORDS[n] if n < len(NUMBER_WORDS) else str(n)
    # the sentence and the caption are shown as written (every text on a page is in the data, word for word); the
    # build stops when a number they state is not the one the data gives
    text, cap = pc.get("text", ""), pc.get("caption", "")
    said = {w for w in NUMBER_WORDS if re.search(rf"\b{w}\b", text.lower())}
    if said and said != {word}:
        raise SystemExit(f"site.toml [pace].text says {sorted(said)}; {n} project(s) began inside the window ({word})")
    for field, value in (("text", text), ("caption", cap)):
        for m in re.findall(r"\b(\d+) days\b", value):
            if int(m) != span:
                raise SystemExit(f"site.toml [pace].{field} says {m} days; since to until is {span}")
    head = f"{since.day} {since.strftime('%b')} – {until.day} {until.strftime('%b')} {until.year}"
    return (f'<section class="band" id="pace"><h2>Pace <span class="r">{esc(head)}</span></h2>'
            f'<div class="pace-lead"><span class="big count">{span}</span>'
            f'<p class="stance"><span class="unit">days.</span> {inline(text)}</p></div>'
            f'<ol class="pace">{"".join(row(*r) for r in rows)}</ol>'
            + (f'<p class="pace-cap"><span class="fig-n">Fig. 02</span> {inline(cap)}</p>' if cap else "")
            + '</section>')


def suite_band(site):
    """Row W1 (20 Dec 2026, Pedro agreed the text word for word at 23:43): the home's Suite band, under Work and above
    Pace, from site.toml [suite]: `title`, one word like the other band heads, and `text`, a list of paragraphs shown
    as written. Without [suite] there is no band."""
    s = site.get("suite")
    if not s:
        return ""
    title, text = s.get("title"), s.get("text")
    if not isinstance(title, str) or not title.strip():
        raise SystemExit("site.toml [suite]: title must be a non-empty string")
    if not isinstance(text, list) or not text or not all(isinstance(t, str) and t.strip() for t in text):
        raise SystemExit("site.toml [suite]: text must be a list of non-empty paragraphs")
    return (f'<section class="band" id="suite"><h2>{esc(title)}</h2>'
            + "".join(f"<p>{inline(t)}</p>" for t in text) + "</section>")


# ---------------------------------------------------------------- home, the new order (row PF4)

HOME = {"layout": "today", "small": "", "main": "", "opening": "", "numbers": [], "pictures": {}, "systems": False,
        "process": False, "pace": True, "totals": True, "method": True, "chapters": []}   # site.toml [home]: each key and its default, which is the home as it was
MAIN_WORDS, OPENING_WORDS, LABEL_WORDS, VALUE_CHARS = 10, 90, 12, 8   # the opening: 80 until row PF9; Pedro's has 89


def home_conf(site):
    """site.toml [home] over the defaults. A key it does not know, a wrong type or a text over its limit stops the
    build: these are this repo's own words. What a project's folder gives is only ever left out with a warning."""
    given = site.get("home", {})
    for k, v in given.items():
        if k not in HOME:
            raise SystemExit(f"site.toml [home]: no key {k!r}; the keys are {', '.join(HOME)}")
        if type(v) is not type(HOME[k]):
            raise SystemExit(f"site.toml [home].{k}: {type(HOME[k]).__name__} expected, not {type(v).__name__}")
    conf = {**HOME, **given}
    if conf["layout"] not in ("today", "lead", "chapters"):
        raise SystemExit(f"site.toml [home].layout is {conf['layout']!r}; it is \"today\", \"lead\" or \"chapters\"")
    for key, most in (("main", MAIN_WORDS), ("opening", OPENING_WORDS)):
        if len(conf[key].split()) > most:
            raise SystemExit(f"site.toml [home].{key} has {len(conf[key].split())} words; at most {most}")
    if len(conf["numbers"]) > 3 or not all(isinstance(row, dict) for row in conf["numbers"]):
        raise SystemExit('site.toml [home].numbers: two or three tables, {from = "<id> / stats[<n>]"} or {value, label}')
    return conf


def wants_lead_css(site):
    """True when a page needs design/lead.css: with every key at its default the stylesheet is the one it was."""
    return home_conf(site)["layout"] != "today"


def warn(text):
    print(f"warning: {text}", file=sys.stderr)


def home_numbers(conf, projects, key="numbers"):
    """[(value, label)] of [home].numbers (or the one of a chapter, `key` its place in the messages): each row a `value` and a `label`, or `from = "<id> / stats[<n>]"`,
    whose label is the case's own, so a stat that moves takes its words with it. `count = "cases"` in the place of `value` is the number of case studies of the site (row PF-WORK). A stat that is gone or does not fit is left out with a warning: a project's
    own change must not stop the site."""
    by_id, out = {p["id"]: p for p in projects}, []
    for n, row in enumerate(conf["numbers"]):
        where, src = f"site.toml [home].{key}[{n}]", row.get("from")
        stat = row
        if "count" in row:
            if row["count"] != "cases" or set(row) != {"count", "label"}:
                raise SystemExit(f"{where}: count is \"cases\", and stands with a label alone")
            stat = {"value": str(sum(p["page"] for p in projects)), "label": row["label"]}
        if src:
            if len(row) > 1:
                raise SystemExit(f"{where}: `from` stands alone; the number keeps the case's own label")
            pid, _, path = (x.strip() for x in str(src).partition("/"))
            found = field(by_id[pid]["case"], path) if pid in by_id else None
            if not isinstance(found, dict):
                warn(f"{where}: {src!r} names no stat; left out")
                continue
            stat = found
        value, label = stat.get("value"), stat.get("label")
        ok = (isinstance(value, str) and isinstance(label, str) and 0 < len(value.strip()) <= VALUE_CHARS
              and 0 < len(label.split()) <= LABEL_WORDS)
        if not ok:
            say = (f"{where}: a value of 1 to {VALUE_CHARS} characters and a label of 1 to {LABEL_WORDS} words, not "
                   f"{value!r}, {label!r}")
            if not src:
                raise SystemExit(say)
            warn(say + "; left out")
            continue
        out.append((value, label))
    return out


# The advance of each capital of the display face (Archivo 900 at 68 %, letter-spacing -.02em), in thousandths of an
# em, measured in Chromium. A character that is not here counts as the widest letter.
ADVANCE = dict(zip("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ .,'\u2019-&:", (
    459, 398, 445, 456, 452, 453, 460, 410, 449, 460, 549, 522, 535, 531, 483, 424, 569, 544, 260, 467, 541, 449, 727,
    548, 578, 502, 578, 531, 489, 494, 535, 515, 752, 524, 508, 494, 101, 220, 220, 203, 196, 235, 597, 220)))
ONE_ROW_EM = 16   # a line up to this wide takes one row: 75 px high letters or more in the 1200 px of a 1280 px screen


def display_em(text):
    """How wide a headline is in its own em."""
    return sum(ADVANCE.get(c, 752) for c in text.upper()) / 1000


def fit_class(text):
    """The classes that set a headline in its row from 1024 px (design/lead.css .fit-N: the width is N em). One row
    up to ONE_ROW_EM, else the fewest rows its words need to stay that size."""
    words = text.replace("*", "").split()
    rows, best = 1, display_em(" ".join(words))
    while best > ONE_ROW_EM and rows < len(words):
        rows += 1
        best = min(max(display_em(" ".join(words[a:b])) for a, b in zip((0, *cut), (*cut, len(words))))
                   for cut in itertools.combinations(range(1, len(words)), rows - 1))
    return f"fit-{min(20, max(5, math.ceil(best * 1.03 + .1)))}" + (" one-row" if rows == 1 else "")


def tile_rows(n, most):
    """How many tiles each row of a grid of n holds, `most` at the most: as even as they go, the fuller rows first,
    so no row is short of its width and none holds a single tile (7 of 4: 4 and 3; 5 of 4: 3 and 2)."""
    if n < 1:
        return []
    rows = math.ceil(n / most)
    return [n // rows + (k < n % rows) for k in range(rows)]


TILE_STEPS = (("t", 3), ("d", 4), ("w", 7))   # the most tiles a row holds from 768, 1024 and 1440 px


def tile_classes(n, limit=9):
    """[classes] of n small tiles: `t3 d4 w7` is a tile in a row of three, of four and of seven at those widths;
    `t-first` and `t-end` open and close its row there. `limit`: the most a row holds at any width."""
    per = [[f"{s}{k}" + (f" {s}-first" if i == 0 else "") + (f" {s}-end" if i == k - 1 else "")
            for k in tile_rows(n, min(most, limit)) for i in range(k)]
           for s, most in TILE_STEPS]
    return [" ".join(c) for c in zip(*per)]


def tile_shot(p, conf, viz=None, root=""):
    """The picture of a lead tile, decoration beside the tile's own words: the file of shots/ that [home].pictures
    names for the project, else its share shot, else the lead figure of a case with no shot (row PF9); "" without one. `root`: the way from the page to the site's root."""
    src, want = share_shot(p), conf["pictures"].get(p["id"])
    if want and (p["dir"] / "shots" / str(want)).is_file():
        src = f"work/{p['id']}/shots/{want}"
    elif want:
        warn(f"site.toml [home].pictures: {p['id']} has no shots/{want}; its first shot is shown")
    wh = image_size(p["dir"] / src.split("/", 2)[2]) if src else None
    if not wh and viz and lead_figure(p):
        svg = check_diagrams(p, viz)[lead_figure(p)][1]
        svg = re.sub(r' role="img" aria-label="[^"]*"', "", SVG_SAID.sub("", svg))
        return f'<span class="shot drawn" aria-hidden="true">{svg}</span>'
    return (f'<span class="shot"><img src="{root}{esc(src)}" alt="" width="{wh[0]}" height="{wh[1]}" loading="lazy"></span>'
            if wh else "")


def systems_band(entries, site):
    """The way into /systems/: one link, a strip of each system's own colours, its name under it from 768 px. With the
    switchboard on (row PF10): its line, and the looks of the apps; without it, the token files."""
    import switchboard
    board = switchboard.conf(site)
    shown = switchboard.strips() if board["on"] else [(name_of(e["p"]), e["facts"]["swatches"]) for e in entries]
    if not shown:
        return ""

    def strip(name, colours):
        bars = "".join(f'<rect x="{i}" width="1" height="1" fill="{esc(x)}"/>' for i, x in enumerate(colours))
        return (f'<span class="system"><svg viewBox="0 0 {len(colours)} 1" preserveAspectRatio="none" aria-hidden="true">'
                f'{bars}</svg><span class="label">{esc(name)}</span></span>')
    count = "" if board["on"] else f' <span class="r">{len(entries):02d}</span>'
    line = f'<p class="line">{inline(board["line"])}</p>' if board["on"] and board["line"] else ""
    return (f'<section class="band systems-band" id="systems"><h2>Systems{count}</h2>{line}'
            f'<a href="systems/"><span class="strips">{"".join(strip(*s) for s in shown if s[1])}</span>'
            '<span class="go">Design systems</span></a></section>')


def process_band():
    """The way to Method, Stack and Systems on the home (row HUB): the drawing of /process/, a caption for each row."""
    return f'<section class="band hub bare" id="process"><h2>Process</h2>{hook("process").rows(PROCESS["ways"], PROCESS["words"], PROCESS["counts"], "caption", "", 3)}</section>'


def lead_home(site, projects, topo, conf, entries):
    """The home in the order of row PF4: the small line and the main line, the opening beside the numbers, the
    `featured` projects as large tiles, the Process band (or the Systems band), one reference, the thesis over the terrain and the other
    projects as small tiles, the suite, then Pace, Totals and Method where their keys ask for them, and About."""
    by_id = {p["id"]: p for p in projects}
    featured = [by_id[pid] for pid in site.get("featured", []) if pid in by_id]
    others = [p for p in projects if p not in featured]
    main = conf["main"].strip() or site.get("thesis", "")   # no main line yet: the thesis stays the headline
    numbers = "".join(f'<li><span class="value{" long" if len(v) > 3 else ""}">{inline(v)}</span> '
                      f'<span class="stat-label">{inline(w)}</span></li>' for v, w in home_numbers(conf, projects))
    text = f'<p class="opening-text">{inline(conf["opening"].strip())}</p>' if conf["opening"].strip() else ""
    numbers = f'<ul class="numbers">{numbers}</ul>' if numbers else ""
    small = "".join(project_row(p, site, follow=True, extra=cls)
                    for p, cls in zip(others, tile_classes(len(others))))
    thesis = (f'<section class="band thesis-band"><h2 class="display">{thesis_html(site.get("thesis", ""))}</h2></section>'
              if conf["main"].strip() else "")
    quote = home_quote(site)
    viz = hook("viz")
    count = f' <span class="r">{len(featured):02d} / {len(projects):02d}</span>' if site.get("counts", True) else ""
    return fill(template("home-lead.html"), {
        "who": who_line(site, conf), "main": thesis_html(main), "fit": fit_class(main),
        "opening": f'<section class="band opening" id="opening">{text}{numbers}</section>' if text or numbers else "",
        "lead": (f'<section class="band" id="leading"><h2>Work{count}</h2>'
                 '<ul class="projects leading">'
                 + "".join(project_row(p, site, shot=tile_shot(p, conf, viz)) for p in featured) + "</ul></section>") if featured else "",
        "systems": process_band() if conf["process"] and PROCESS else systems_band(entries, site) if conf["systems"] else "",
        "quote": quote, "with_quote": " with-quote" if quote else "", "thesis": thesis,
        "terrain": topo.home_terrain(terrain_input(projects)) if topo else "",
        "small": f'<section class="band" id="more"><ul class="projects small">{small}</ul></section>' if small else "",
        "suite": suite_band(site),
        "pace": pace_band(site, projects) if conf["pace"] else "",
        "totals": totals_band(projects) if conf["totals"] else "",
        "method": method_tiles(projects, featured + others) if conf["method"] else "",
        "about": about_html(site),
    })


def chapter(site, by_id, row, n):
    """One chapter of the home (row HOME-HUB): a number and what it counts, then the thing itself, in one link. `to` is
    a project's id, "process" (the way to Method, Stack and Systems) or "work" (the way to all projects). What the number has
    said is not said again: a project under its own number (`from`) shows its line, under another its first number. The
    number of a stat that is gone is left out with a warning, and its chapter stays."""
    where, to = f"site.toml [home].chapters[{n}]", row.get("to")
    if set(row) - {"to", "from", "value", "count", "label"}:
        raise SystemExit(f"{where}: its keys are to, and from, or value or count and label")
    num = home_numbers({"numbers": [{k: v for k, v in row.items() if k != "to"}]}, by_id.values(), f"chapters[{n}].number")
    head = "".join(f'<h2 class="num"><span class="value{" long" if len(v) > 3 else ""}">{inline(v)}</span> '
                   f'<span class="stat-label">{inline(w)}</span></h2>' for v, w in num)
    if to == "process":
        if not PROCESS:   # a site without [process]: no chapter, as the home before had no band
            return ""
        ways = hook("process").rows(PROCESS["ways"], PROCESS["words"], PROCESS["counts"], "caption", "", 4)
        return (f'<section class="band chap" id="process"><div class="chap-in">{head}<div class="chap-b hub bare">'
                f'<a class="chap-to" href="process/"><h3>Process</h3></a>{ways}</div></div></section>')
    if to == "work":
        if not site.get("work"):
            raise SystemExit(f"{where}: the site has no /work/")
        shown = {r.get("to") for r in site["home"]["chapters"]}
        old = ["leading", "products", "more", "suite", *(f"p-{pid}" for pid in by_id if pid not in shown)]
        anchors = "".join(f'<span class="old" id="{esc(i)}"></span>' for i in old)   # an address of the home before lands here
        return (f'<section class="band chap" id="projects">{anchors}'
                f'<a class="chap-in chap-to" href="work/">{head}<div class="chap-b"><h3>All projects</h3></div></a></section>')
    p = by_id.get(to)
    if not p and to in [*site.get("featured", []), *site.get("order", [])]:   # tools/gate.py left its folder out: the others still publish
        warn(f"{where}: {to} is not on the site; its chapter is left out")
        return ""
    if not p or not p["page"]:
        raise SystemExit(f"{where}: to is {to!r}; it is \"process\", \"work\" or a project with a page")
    c = p["case"]
    stat = (c.get("stats") or [{}])[0]
    if "from" in row:
        said = f'<p class="line">{inline((sentences(c.get("line", "")) or [""])[0])}</p>'
    else:
        said = (f'<p class="fact"><span class="value">{inline(stat["value"])}</span> '
                f'<span class="stat-label">{inline(stat["label"])}</span></p>') if stat else ""
    return (f'<section class="band chap" id="p-{esc(to)}"><a class="chap-in chap-to" href="{esc(p["href"])}">{head}'
            f'<div class="chap-b"><h3>{esc(name_of(p))}</h3>{said}</div></a></section>')


def chapter_home(site, projects, conf):
    """The home as chapters (row HOME-HUB): the small line and the main line, the opening, the chapters in the order of
    [home].chapters, and the way to About. It shows no picture and no list: the projects are on /work/."""
    if not conf["chapters"]:
        raise SystemExit("site.toml [home]: layout \"chapters\" needs chapters")
    by_id = {p["id"]: p for p in projects}
    main = conf["main"].strip() or site.get("thesis", "")
    text = f'<section class="band opening" id="opening"><p class="opening-text">{inline(conf["opening"].strip())}</p></section>'
    return (f'<section class="band hero lead-hero">\n  {who_line(site, conf)}<h1 class="display {fit_class(main)}">{thesis_html(main)}</h1>\n</section>\n'
            + (text if conf["opening"].strip() else "") + "\n"
            + "\n".join(chapter(site, by_id, row, n) for n, row in enumerate(conf["chapters"]))
            + '\n<section class="band chap"><span class="old" id="about"></span>'
            + ('<span class="old" id="reference"></span>' if home_quote(site) else "") + '<a class="chap-in chap-to" href="about/"><div class="chap-b"><h2 class="name">About</h2></div></a></section>')


def live_row(x, cls, where, shot=""):
    """A tile of /work/ for a thing that is live and has no case (row PF-BLOG): `name`, `kind`, `line`, and `live`, its
    address, where the whole tile leads. It is no project: no number, no peak, no page. `shot`: its picture, drawn (live_shot)."""
    if not isinstance(x, dict) or set(x) - {"shot"} != {"name", "kind", "line", "live"} or not all(isinstance(v, str) and v.strip() for v in x.values()):
        raise SystemExit(f"{where}: each entry of `live` has name, kind, line and live")
    if not x["live"].startswith("https://"):
        raise SystemExit(f"{where}: {x['live']!r} is not https")
    other = inside_link(x["name"], "../", "live home2")
    if other:   # two homes, both named (row PF-34)
        other = f'<a class="live" href="{esc(x["live"])}">Live</a>{other}'
    return (f'<li class="project follow {cls}" id="live-{esc(slug(x["name"]))}"><a href="{esc(x["live"])}"><span class="kind">{esc(x["kind"])}</span>'
            f'<h3>{esc(x["name"])}</h3><p class="line">{inline(x["line"])}</p>{shot}</a>{other}</li>')


def live_shot(x, by_id, root):
    """The picture of such a tile: `shot = "<id>/<file>"`, a file of the shots/ of a case that shows it. Without it, or when
    that case is not on the site, the tile has no picture."""
    pid, _, name = str(x.get("shot", "")).partition("/")
    if not pid:
        return ""
    f = by_id[pid]["dir"] / "shots" / name if pid in by_id and by_id[pid]["page"] else None
    wh = image_size(f) if f and f.is_file() else None
    if not wh:
        warn(f"site.toml [work]: {x['name']} names the shot {x['shot']!r}, which is not on the site; the tile has no picture")
        return ""
    return f'<span class="shot"><img src="{root}work/{esc(pid)}/shots/{esc(name)}" alt="" width="{wh[0]}" height="{wh[1]}" loading="lazy"></span>'


def child_tile(p, site, root):
    """A project inside the tile of the one before it (row PF-WORK): its picture, kind, name and first sentence, in one link to its case.
    Its first stat is left out: the tile it is in has one."""
    c = p["case"]
    return (f'<div class="child" id="p-{esc(p["id"])}"><a href="{root}{esc(p["href"])}"><span class="code">{number(p)}</span><span class="kind">{esc(c.get("kind", ""))}</span>'
            f'<h4>{esc(name_of(p))}</h4><p class="line">{inline((sentences(c.get("line", "")) or [""])[0])}</p>{tile_shot(p, home_conf(site), root=root)}</a></div>')


def work_page(site, projects, topo):
    """/work/ (row HOME-HUB): every project, in the groups of site.toml [work], then the thesis over the terrain. A group
    has a `title` and `projects`; the one with `suite = true` takes its title and its text from [suite]. A project
    that no group names is in the last one, so a new project is never lost. `live`: things with no case, where `projects` names
    them, else after the projects. The group of the suite is the hero (row PF-WORK): its first project large, and the others in one
    frame under it, each with its picture. `child`: the second project of the group. In the hero it is the first chapter of the first
    one: a framed tile beside the text of [suite] (row PF-34). In another group it stands inside the tile of the one before it, which
    then has a row of its own. When one of the two is not on the site, the other has the place and the text alone."""
    conf, by_id = site["work"], {p["id"]: p for p in projects}
    groups = conf.get("group", [])
    if not groups or set(conf) - {"group"} or any(set(g) - {"title", "projects", "suite", "live", "child"} for g in groups):
        raise SystemExit("site.toml [work]: one [[work.group]] or more, each with title or suite = true, and projects")
    named = [pid for g in groups for pid in g.get("projects", [])]
    if len(named) != len(set(named)):
        raise SystemExit("site.toml [work]: a project stands in one group only")
    out = ""
    for n, g in enumerate(groups):
        own = [by_id[pid] for pid in g.get("projects", []) if pid in by_id]
        if n == len(groups) - 1:
            own += [p for p in projects if p["id"] not in named]
        suite = site.get("suite", {}) if g.get("suite") else {}
        title, child = g.get("title") or suite.get("title"), g.get("child")
        if not title:
            raise SystemExit(f"site.toml [[work.group]] {n + 1}: no title")
        if not own:
            continue
        place = {name: k for k, name in enumerate(g.get("projects", []))}
        items = sorted([*((p["id"], p) for p in own), *((x.get("name"), x) for x in g.get("live", []))],
                       key=lambda i: place.get(i[0], len(place)))
        where = f"site.toml [[work.group]] {n + 1}"
        if child is not None and child not in g.get("projects", [])[1:2]:
            raise SystemExit(f"{where}: `child` is the second project of its group")
        both = child is not None and [i for i, _ in items[:2]] == g["projects"][:2] and all(x.get("page") for _, x in items[:2])

        def tiles(items, shots, limit=9):
            return "".join(
                project_row(x, site, follow=True, extra=cls, root="../", one=True, shot=tile_shot(x, home_conf(site), root="../") if shots else "")
                if "dir" in x else live_row(x, cls, where, live_shot(x, by_id, "../") if shots else "")
                for (_, x), cls in zip(items, tile_classes(len(items), limit)))
        text = "".join(f"<p>{inline(t)}</p>" for t in suite.get("text", []))
        if suite:
            first, rest = tiles(items[:1], True), items[2:] if both else items[1:]
            chapter = child_tile(items[1][1], site, "../") if both else ""
            out += (f'<section class="band group umbrella" id="{slug(title)}"><h2>{esc(title)}</h2><div class="over"><ul class="projects">{first}</ul>'
                    f'<div class="chapter-one{"" if both else " alone"}" id="suite">{chapter}<div class="group-text">{text}</div></div></div>'
                    + (f'<ul class="projects small under">{tiles(rest, True, 3)}</ul>' if rest else "") + "</section>\n")
            continue
        rows = tiles(items, False)
        if both:   # one of the two left out: plain tiles
            rows = project_row(items[0][1], site, follow=True, extra=f"{tile_classes(1)[0]} has-child", root="../", one=True)
            rows = rows.removesuffix("</li>") + child_tile(items[1][1], site, "../") + "</li>" + tiles(items[2:], False)
        out += (f'<section class="band group" id="{slug(title)}"><h2>{esc(title)}</h2><ul class="projects small">{rows}</ul></section>\n')
    # the home's own call, so that one search and one cached drawing serve every layout; its links go up one level
    terrain = topo.home_terrain(terrain_input(projects)).replace('href="', 'href="../') if topo else ""
    body = (f'<section class="band hero page-head"><h1 class="display">Work</h1></section>\n{out}<div class="products">'
            f'<section class="band thesis-band"><h2 class="display">{thesis_html(site.get("thesis", ""))}</h2></section>'
            f'<section class="band terrain-band"><div class="terrain">{terrain}</div>'
            '<p class="fig"><span class="fig-n">Fig. 01</span> Terrain. One peak per project. Height from commits, log scale.</p></section></div>')
    return page(site, f'Work · {site.get("title", "")}', site.get("thesis", ""), "../", body, path="work/", share=site_share(site, projects))


def who_line(site, conf):
    """The small line over the headline: the name, then [home].small, else the about headline (hero_who, row S2)."""
    text = conf["small"].strip() or (site.get("about", {}).get("headline", "") if site.get("hero_who") else "")
    return (f'<p class="who"><span class="name">{esc(site.get("title", ""))}</span> '
            f'<span class="headline">{inline(text)}</span></p>' if text else "")


def totals_band(projects):
    # row T2b: no verdict on any page (docs/TONE.md), so the totals no longer count decisions held and needing work
    commits = [n for n in map(commits_of, projects) if n is not None]
    totals = [(len(projects), "projects"), (sum(p["page"] for p in projects), "case studies")]
    if commits:
        totals.append((sum(commits), "commits"))
    lis = "".join(f'<li><span class="value">{n}</span> {w}</li>' for n, w in totals)
    return f'<section class="band" id="totals">\n  <h2>Totals</h2>\n  <ul class="totals">{lis}</ul>\n</section>'


def home(site, projects, topo, entries=()):
    conf = home_conf(site)
    if conf["layout"] == "chapters":
        return page(site, site.get("title", ""), conf["main"].replace("*", "") or site.get("thesis", ""), "./",
                    chapter_home(site, projects, conf), path="", share=site_share(site, projects), data=json.loads(template("home.ld.json")))
    if conf["layout"] == "lead":
        return page(site, site.get("title", ""), conf["main"].replace("*", "") or site.get("thesis", ""), "./",
                    lead_home(site, projects, topo, conf, entries), path="", share=site_share(site, projects), data=json.loads(template("home.ld.json")))
    by_id = {p["id"]: p for p in projects}
    featured = [by_id[pid] for pid in site.get("featured", []) if pid in by_id]
    others = [p for p in projects if p not in featured]

    body = fill(template("home.html"), {
        "thesis": thesis_html(site.get("thesis", "")),
        "stance": inline(site.get("stance", "")),
        "count": f"{len(projects):02d}",
        # row R10: the count and the stance as one orange square: in the terrain's top left corner from 1024 px, the
        # sixth square of the grid from 768 to 1023 (theme.css shows one at a time; below 768 the band above shows)
        "stance_sq": (f'<span class="big count">{len(projects):02d}</span>'
                      f'<p class="stance"><span class="unit">projects.</span> {inline(site.get("stance", ""))}</p>'),
        # row S4: with projects outside `featured`, the three lead and the others follow in their own grid, all shown
        "shown": f"{len(projects) if others else len(featured):02d} / {len(projects):02d}",
        "work_cls": " leads" if others else "",
        "terrain": topo.home_terrain(terrain_input(projects)) if topo else "",
        "projects": "".join(project_row(p, site) for p in featured),
        "who": who_line(site, conf),
        "more": (f'<h3 class="more-head">More work <span class="r">{len(others):02d}</span></h3>'
                 f'<ul class="projects follow">{"".join(project_row(p, site, follow=True) for p in others)}</ul>')
                if others else "",
        "totals": totals_band(projects) if conf["totals"] else "",
        "suite": suite_band(site),
        "pace": pace_band(site, projects) if conf["pace"] else "",
        "method": method_tiles(projects, featured + others) if conf["method"] else "",   # row S4: every case study speaks, the leading ones first
        "about": about_html(site),
        "quote": home_quote(site),
    })
    return page(site, site.get("title", ""), site.get("thesis", ""), "./", body, path="", share=site_share(site, projects))


def site_share(site, projects):
    """The site's link picture (of the home and of every page that has none of its own) and its words, the main line. Without the
    file: the first share shot of the featured projects, then of the rest."""
    by_id = {p["id"]: p for p in projects}
    featured = [by_id[pid] for pid in site.get("featured", []) if pid in by_id]
    return (link_picture("link.png", home_conf(site)["main"].replace("*", "") or site.get("thesis", ""))
            or (next((s for s in map(share_shot, featured + projects) if s), ""), ""))


def case_share(p):
    """The link picture of a case, on both its pages, and its words: the name and the summary. A case with no picture yet keeps its shot."""
    c = p["case"]
    return link_picture(f"link-{p['id']}.jpg", f'{name_of(p)}: {plain(c.get("summary") or c.get("line", ""))}') or (share_shot(p), "")


def person(site):
    """Pedro as the maker in the structured data of a case or a post; templates/home.ld.json says the rest about him under the same @id."""
    return {"@type": "Person", "@id": base_of(site) + "#pedro", "name": site.get("title", "")}


# ---------------------------------------------------------------- case

def shots(p):
    """The project's shots in the order case.md uses them, as paths relative to the site root."""
    found = re.findall(r'!\[[^\]]*\]\(\s*(shots/[^\s)"]+)', p["md"])
    return [f"work/{p['id']}/{s}" for s in found]


def share_shot(p):
    """The share image: the first shot that is neither a mockup (m-*) nor a v1 screen (v1-*), else the first shot."""
    found = shots(p)
    keep = [s for s in found if not re.match(r"(m|v1)-", s.rsplit("/", 1)[-1])]
    return (keep or found or [""])[0]


def check_diagrams(p, viz):
    """Every diagrams/*.json of a project, named in case.md or not: valid JSON with a caption, a source and a known
    kind, and (with viz) drawn once, so a bad id or an unknown key stops the build too. An error names the file.
    Returns {name: svg}. The contract's required diagrams (ia, loop, a decision) are check.py's (row F3), not this."""
    out = {}
    d = p["dir"] / "diagrams"
    for f in sorted(d.glob("*.json")) if d.is_dir() else []:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            raise ValueError(f"{f}: not valid JSON: {e}") from e
        if not isinstance(data, dict):
            raise ValueError(f"{f}: a diagram is a JSON object")
        for key in ("caption", "source"):
            if not isinstance(data.get(key), str) or not data[key].strip():
                raise ValueError(f"{f}: the diagram has no {key}; every diagram carries a caption and a source")
        if not isinstance(data.get("kind"), str) or not data["kind"].strip():
            raise ValueError(f"{f}: the diagram has no kind")
        try:
            out[f.stem] = (data, viz.render(f.stem, data) if viz else "")
        except ValueError as e:
            raise ValueError(f"{f}: {e}") from e
    return out


def scrolls(svg, viz):
    """True when a drawing is wider than the frame it was drawn for (the phone one past NARROW, the wide one past
    WIDE): only then does the frame scroll, so only then is it a stop for the keyboard."""
    if not viz:
        return False
    for which, w in re.findall(r'<svg class="viz [^"]*\b(viz-[nw])" viewBox="[^"]*" width="([\d.]+)"', svg):
        if float(w) > (viz.NARROW if which == "viz-n" else viz.WIDE) + 0.05:
            return True
    return False


def diagram_html(p, viz):
    """The ```diagram blocks of one case page, numbered FIG. 01, 02 ... in the order the page shows them. Every file
    of diagrams/ was checked and drawn by check_diagrams before this (CONTRACT.md: every diagram has a caption and a
    source). The frame is a labelled group; it takes the keyboard only when its drawing is wider than it.
    `render_one(name, folded=False, bare=False)`: a folded figure (row R8) is a native <details class="fold"> whose summary is
    its figure number and its caption's first sentence; opening it shows the drawing and the rest of the caption. Its
    id (fig-<name>) is on the <details>, so nothing inside a closed one is an anchor.
    Row T2e: a loop is drawn with its roles' names only (viz mode "names"), no job. No page prints a diagram's source
    (file names and commits, docs/TONE.md rule 7)."""
    count = [0]
    drawn = check_diagrams(p, viz)
    if viz:
        drawn = {k: (d, viz.render(k, d, "names") if d.get("kind") == "loop" else svg) for k, (d, svg) in drawn.items()}

    def render_one(name, folded=False, bare=False):
        f = p["dir"] / "diagrams" / f"{name}.json"
        if name not in drawn:
            raise FileNotFoundError(f"{p['id']}: case.md names diagram {name!r}, {f} does not exist")
        data, svg = drawn[name]
        tab = ' tabindex="0"' if scrolls(svg, viz) else ""
        kind = esc(data.get("kind", ""))
        if bare:   # row 113: the drawing alone, with no number and no caption under it: the text beside it says it
            return (f'<figure class="diagram" id="fig-{esc(name)}" data-kind="{kind}"><div class="frame" role="group"{tab} '
                    f'aria-label="{esc(data["caption"])}">{svg}</div></figure>')
        count[0] += 1
        fig = f"FIG. {count[0]:02d}"
        frame = f'<div class="frame" role="group"{tab} aria-label="{fig}">{svg}</div>'
        if folded:
            first, rest = fold_caption(data["caption"])
            return (f'<details class="fold" id="fig-{esc(name)}" data-kind="{kind}">'
                    f'<summary><span class="fig-n">{fig}</span> <span class="cap">{esc(first)}</span></summary>'
                    f'<figure class="diagram" data-kind="{kind}">{frame}'
                    f'<figcaption>{esc(rest)}</figcaption></figure></details>')
        return (f'<figure class="diagram" id="fig-{esc(name)}" data-kind="{kind}">{frame}'
                f'<figcaption><span class="fig-n">{fig}</span> {esc(data["caption"])}'
                f'</figcaption></figure>')
    return render_one


def fold_caption(caption):
    """(first sentence, the rest) of a caption: the summary of a folded figure is the first, its figcaption the rest,
    so no sentence of the caption is shown twice."""
    parts = sentences(caption) or [caption.strip()]
    return parts[0], " ".join(parts[1:])


def dl(pairs, cls=""):
    rows = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in pairs if v)
    if not rows:
        return ""
    return f'<dl class="{cls}">{rows}</dl>' if cls else f"<dl>{rows}</dl>"


def check_https(p):
    """PLAN §4: every link is https. An http:// one in [links] or [[evidence]] stops the build, naming file and key."""
    f = p["dir"] / "case.toml"
    for k, url in p["case"].get("links", {}).items():
        if isinstance(url, str) and url.lower().startswith("http://"):
            raise ValueError(f"{f}: links.{k} is http://; PLAN §4: every link is https")
    for n, e in enumerate(p["case"].get("evidence", [])):
        if str(e.get("url", "")).lower().startswith("http://"):
            raise ValueError(f"{f}: evidence[{n}].url is http://; PLAN §4: every link is https")


def links_html(links):
    same = next((k for k, url in links.items() if k != "live" and url == links.get("live")), None)   # row PF-ARMORY: the live address under a word that says what it is
    if same:
        links = {k: url for k, url in links.items() if k != same}
    return "".join(f'<li{" class=\"live\"" if k == "live" else ""}><a href="{esc(url)}">{esc(label_of(same if same and k == "live" else k))}</a></li>' for k, url in links.items()
                   if isinstance(url, str) and url.startswith("https://"))


def call_html(d, did, level=3, link="", text=True):
    """A call (row T2a): its title and its one text, no verdict, no trade-off. `did` is its anchor on the deep page;
    on the brief, `link` is the way there (deep/#<did>) and the title is that link. `text` False: the title alone
    (no page asks for it since row T2e: both briefs show each key call's text)."""
    title = f'<span class="title">{inline(d.get("title", ""))}</span>'
    if link:
        title = f'<a class="to" href="{esc(link)}">{title}</a>'
    anchor = f' id="{esc(did)}"' if did and not link else ""
    body = f'<p>{inline(d.get("text", ""))}</p>' if text else ""
    return f'<article class="decision call"{anchor}><h{level}>{title}</h{level}>{body}</article>'


def day(v):
    """A TOML date or a git timestamp as its ISO day, as written in the data."""
    return str(v)[:10] if v else ""


def decision_id(decisions, n):
    """The anchor of decisions[n] on the deep page: `d-` and its title's slug, numbered when two titles share one."""
    base = "d-" + slug(plain(decisions[n].get("title", "")) or str(n))
    same = [k for k in range(n) if "d-" + slug(plain(decisions[k].get("title", "")) or str(k)) == base]
    return base if not same else f"{base}-{len(same) + 1}"


BRIEF_SHOTS = 3   # the brief's strip: the first three shots of case.md (CONTRACT, The pages it makes)


def is_mockup(src):
    """A mockup, by its file name (CONTRACT: shots/m-*): a design before the build, not the product."""
    return pathlib.PurePosixPath(src).name.startswith("m-")


def brief_shots(p):
    """The first BRIEF_SHOTS image lines of case.md, each labelled by the part of its title before `|` (the caption is
    under the whole shot on the deep page), the story's numbering ("3. ") off. Ordered product first: the shots that
    are not mockups, then the mockups (each in case.md's order), so the first screen of the strip is the real product.
    A mockup's figure is figure.mock and its caption opens with the word Mockup (theme.css marks it)."""
    found = []
    for line in p["md"].split("\n"):
        m = IMAGE.match(line.strip())
        if m and m.group(2).startswith("shots/"):
            found.append(m)
        if len(found) == BRIEF_SHOTS:
            break
    figs = []
    for m in sorted(found, key=lambda m: is_mockup(m.group(2))):   # stable: case.md's order within each kind
        fig = image(m)
        if '<span class="label">' in fig:
            fig = re.sub(r' <span class="caption">.*?</span></figcaption>', "</figcaption>", fig)
            fig = re.sub(r'<span class="label">\d+\.\s+', '<span class="label">', fig)
        if is_mockup(m.group(2)):
            tag = '<span class="mock-tag">Mockup</span>'
            fig = (fig.replace("<figcaption>", f"<figcaption>{tag} ", 1) if "<figcaption>" in fig
                   else fig.replace("</figure>", f"<figcaption>{tag}</figcaption></figure>"))
        figs.append((fig, is_mockup(m.group(2))))
    return figs


def words_in(fragment):
    """How many words a reader meets in an HTML fragment (its text nodes; tags and scripts left out)."""
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", fragment, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return len(re.findall(r"[^\W_]+(?:['’.-][^\W_]+)*", text))


WIDE_DRAWING = re.compile(r'<svg class="[^"]*\b(?:viz-w|topo-w)\b[^"]*".*?</svg>', re.S)
SVG_SAID = re.compile(r"<(title|desc)>.*?</\1>", re.S)   # what a screen reader is told of a drawing, not drawn
TAB_BAR = re.compile(r'<nav class="band tabs".*?</nav>', re.S)


def reader_words(page_html):
    """The words of a deep page as the brief's Deep dive cell counts them (row R8): every figure once. Each drawing
    is drawn twice, for a phone (viz-n, topo-n) and for a wide screen (viz-w, topo-w), with the same labels: the wide
    one is left out, and so are a drawing's title and desc (said to a screen reader, not drawn) and the tab bars."""
    return words_in(SVG_SAID.sub(" ", WIDE_DRAWING.sub(" ", TAB_BAR.sub(" ", page_html))))


def thousands(n):
    return f"{n:,}"


def case_tabs(p, current, root_brief, label="Case"):
    """The tab bar on both pages of a case (row R3): the case code on the left, BRIEF and DEEP DIVE on the right, two
    real links; the page the reader is on is marked aria-current. `root_brief` is the brief's address from this page.
    `label` names the landmark: the deep page repeats the bar at its foot as "Case (end)", so no two landmarks of a
    page share a name."""
    cur = ' aria-current="page"'
    deep = root_brief + "deep/"
    return (f'<nav class="band tabs" aria-label="{esc(label)}">'
            f'<p class="case-code"><span>Case</span> {code(p)}</p>'
            f'<a class="tab" href="{root_brief or "./"}"{cur if current == "brief" else ""}>Brief</a>'
            f'<a class="tab" href="{deep if current == "brief" else "./"}"{cur if current == "deep" else ""}>Deep dive</a>'
            '</nav>')


def pager(prev, nxt, up):
    """Previous and next: each links the other project's brief. `up` is the way from this page to work/."""
    def one(q, rel, word):
        if not q:
            return ""
        href = f"{up}../{q['href']}" if q["href"] != f"work/{q['id']}/" else f"{up}{q['id']}/"   # row 113: the method case
        return (f'<a class="{rel}" rel="{rel}" href="{esc(href)}">'
                f'<span class="code">{word} · <span class="n">{number(q)}</span></span> {esc(name_of(q))}</a>')
    return one(prev, "prev", "Previous"), one(nxt, "next", "Next")


def case_common(p, site):
    """What both pages of a case read from its folder. Row T2b: the pages open on the result (What I got), so they show
    no `summary`; it is the brief's description tag."""
    c = p["case"]
    return {
        "kind": esc(c.get("kind", "")), "status": esc(c.get("status", "")), "name": esc(name_of(p)),
        # row N2: `why`, the opening passage (docs/NARRATIVE.md), the first text under the name on both pages
        # row A5: a new folder's placeholder `why` (check.WHY_PENDING) is not a passage, and no page shows it
        "why": f'<p class="why">{inline(c["why"])}</p>'
               if str(c.get("why", "")).strip() and not why_pending(c.get("why")) else "",
    }


# The five parts of the deep page (row T2b, docs/TONE.md): (anchor, title), in order.
PARTS = (("what-i-got", "What I got"), ("calls", "The calls that shaped it"), ("how-it-was-built", "How it was built"),
         ("what-changed", "What changed along the way"), ("what-i-took", "What I took from it"),
         ("next", "Next"),   # row PF-WORK: only for a case with no `learned`, which has Next under What I took from it
         ("early", "Early results"))   # row PF9: only for a case with [early]


def part_has(p):
    """{part anchor: whether the case has anything for it}: a part with nothing is left off the page and its contents."""
    c = p["case"]
    out = c.get("outcome", {}) if isinstance(c.get("outcome"), dict) else {}
    return {"what-i-got": True, "calls": bool(calls(c)), "how-it-was-built": True,
            "what-changed": bool(c.get("changes")), "what-i-took": bool(out.get("learned")), "next": bool(out.get("next") and not out.get("learned")),
            "early": bool(early_results(c))}


def early_results(c):
    """[(anchor, result)] of [early].results (row PF9): a case's first results, each a title and what stands under it."""
    e = c.get("early", {}) if isinstance(c.get("early"), dict) else {}
    return [("early-" + slug(plain(r.get("title", ""))), r) for r in e.get("results", []) if isinstance(r, dict)]


def early_html(c, draw):
    """The last part of the deep page, Early results (row PF9): `lead`, then each result as a native <details>, its
    title and its `number` in sight, and in it its `figure`, `text`, `steps` (a label beside a text) and `points`; then
    `close`. A result with open = true is open when the page opens."""
    e = c["early"]
    return (f'<p>{inline(e["lead"])}</p>' + "".join(early_one(a, r, draw) for a, r in early_results(c))
            + f'<p>{inline(e["close"])}</p>')


def early_one(anchor, r, draw):
    """One early result (row PF9), on the deep page and on /method/."""
    number = f' <span class="number">{esc(r["number"])}</span>' if r.get("number") else ""
    inner = (draw(r["figure"]) if r.get("figure") else "") + (f'<p>{inline(r["text"])}</p>' if r.get("text") else "")
    inner += dl([(esc(s["label"]), inline(s["text"])) for s in r.get("steps", [])], "steps") if r.get("steps") else ""
    if r.get("points"):
        inner += "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in r["points"]) + "</ul>"
    return (f'<details class="early" id="{esc(anchor)}"{" open" if r.get("open") is True else ""}>'
            f'<summary><h3 class="cap">{inline(r["title"])}</h3>{number}</summary>{inner}</details>')


def deep_parts(p):
    """The parts of the deep page in order, as (anchor, title): the five of row T2b that the case has, and Early
    results."""
    has = part_has(p)
    return [(a, t) for a, t in PARTS if has[a]]


def split_shots(md):
    """(the image lines of case.md, in order, as one block; the rest of its text). Row T2b: its shots are
    What I got's, its text How it was built's. A `## ` heading of the text is set as a `### ` (a part has the h2)."""
    shots, rest, fenced = [], [], False
    for line in clean(md).split("\n"):
        if FENCE.match(line.strip()):
            fenced = not fenced
        if not fenced and IMAGE.match(line.strip()):
            shots.append(line.strip())
            continue
        rest.append("#" + line if not fenced and line.startswith("## ") else line)
    return "\n".join(shots), "\n".join(rest)


def shot_lines(p):
    """The image lines of case.md, in order, read as the pages read them."""
    return [m for m in (IMAGE.match(line.strip()) for line in p["md"].split("\n")) if m]


def lead_figure(p):
    """Rows P2, P3: the diagram `lead_figure` of case.toml names, when it has a file and is not the loop; else ""."""
    lead = p["case"].get("lead_figure")
    ok = isinstance(lead, str) and lead != "loop" and (p["dir"] / "diagrams" / f"{lead}.json").exists()
    return lead if ok else ""


OLD_CALLS = {"suite": ("d-the-rings-keep-their-toggle",)}   # the place of a call that a case no longer has: its address still opens the calls (row PF-34)


def deep_body(p, prev, nxt, topo, viz, site):
    """The deep dive (row T2b, PLAN §7, docs/TONE.md): the head (kind, status, name, `why`,
    the four stats, the links), the contents, the terrain, then the five parts: What I got (What it is, the result,
    Pedro's line on use when there is one, the shots), The calls that shaped it (at most four, each title and text),
    How it was built (`[role]`, the loop, the case.md text, the dates and the repo's record), What changed along the
    way (the [[changes]]), What I took from it (learned, next); then the tab bar again and the pager.
    No verdict, no ledger, no "Not measured", no evidence trail, no timeline."""
    c = p["case"]
    out = c.get("outcome", {}) if isinstance(c.get("outcome"), dict) else {}
    decisions = c.get("decisions", [])
    draw = diagram_html(p, viz)
    source = f"content/{p['id']}/case.md"
    check_https(p)
    check_fences(p["md"], source=source)
    has = part_has(p)

    def shots_from(fragment):
        html_ = mark_landscape(fragment, p["dir"])
        return html_.replace('<img src="shots/', '<img src="../shots/')   # the shots sit beside the brief

    def opens(strip):   # row PF-31: as on the brief (row PF-13), each shot is the way to its own file
        return re.sub(r'<img src="([^"]+)"[^>]*>', r'<a href="\1">\g<0></a>', strip)

    def band(anchor, title, inner):
        return f'<section class="band story" id="{anchor}"><h2>{inline(title)}</h2>{inner}</section>'

    story = []
    lead = dl([("What it is", inline(c.get("line", "")))], "lead")
    got = f'<p class="result">{inline(out.get("result", ""))}</p>' if out.get("result") else ""
    if out.get("use"):   # Pedro's own line on use; absent, nothing is shown (row T2a)
        got += f'<p class="use">{inline(out["use"])}</p>'
    shot_md, text_md = split_shots(p["md"])
    gallery = opens(one_height(shots_from(render(shot_md, source=source)))) if shot_md else ""
    story.append(band("what-i-got", "What I got", lead + got + gallery))

    if has["calls"]:
        old = "".join(f'<span class="old" id="{i}"></span>' for i in OLD_CALLS.get(p["id"], ()))
        story.append(band("calls", "The calls that shaped it", '<div class="decisions calls">' + "".join(
            call_html(d, decision_id(decisions, n)) for n, d in calls(c)) + "</div>" + old))

    role = c.get("role", {}) if isinstance(c.get("role"), dict) else {}
    # row T2e (P-deep-words): `[role].me` alone; the loop's names say who else did what, and `ai`, `stack` and `state`
    # stay in the folder
    role_dl = dl([("Me", inline(role.get("me", "")))], "role")
    f = p["facts"]
    repo = f.get("repo", "")
    repo_link = (f'<a href="https://github.com/{esc(repo)}">{esc(repo)}</a>'
                 if site.get("about", {}).get("link_repos") and re.fullmatch(r"[\w.-]+/[\w.-]+", repo or "")
                 else esc(repo))
    record = dl([("Status", esc(c.get("status", ""))), ("Started", day(c.get("started")) if c.get("show_started", True) else ""),
                 ("Updated", day(c.get("updated"))), ("Reviewed", day(c.get("reviewed"))), ("Repository", repo_link),
                 ("Built with", library_link(site, "../../../") if p["id"] in library_apps(site) else ""),
                 ("Commits", esc(str(commits_of(p) or ""))), ("First commit", day(f.get("first_commit"))),
                 # no commit hash on a page (docs/TONE.md rule 7)
                 ("Last commit", day(f.get("last_commit")))], "meta")
    # the loop open after [role]; any other figure case.md names folds under it (one open figure a part)
    # row P2: `lead_figure` in case.toml names the diagram that shows open in place of the loop (a system's
    # architecture, say); the loop then folds under it. Without the key, or when its file is missing, the loop leads.
    lead = lead_figure(p) or "loop"
    has_loop = (p["dir"] / "diagrams" / "loop.json").exists()
    if lead == "loop":
        loop = draw("loop") if has_loop else ""
    else:
        loop = draw(lead) + (draw("loop", folded=True) if has_loop else "")
    text = shots_from(render(text_md, diagram=lambda n: "" if n in ("loop", lead) else draw(n, folded=True),
                             source=source))
    story.append(band("how-it-was-built", "How it was built", role_dl + loop + text + record))

    if has["what-changed"]:
        inner = '<div class="decisions changes">' + "".join(
            f'<article class="decision change"><h3>{inline(x.get("title", ""))}</h3><p>{inline(x.get("text", ""))}</p>'
            '</article>' for x in c.get("changes", []) if isinstance(x, dict)) + "</div>"
        story.append(band("what-changed", "What changed along the way", inner))

    if has["what-i-took"]:
        took = f'<p class="learned">{inline(out["learned"])}</p>'
        took += dl([("Next", inline(out.get("next", "")))], "next")
        story.append(band("what-i-took", "What I took from it", took))
    if has["next"]:
        story.append(band("next", "Next", f'<p>{inline(out["next"])}</p>'))

    if has["early"]:
        story.append(band("early", "Early results", early_html(c, draw)))

    prev_a, next_a = pager(prev, nxt, "../../")
    plist = deep_parts(p)
    links = case_links(p, "../../../")
    return fill(template("deep.html"), {
        **case_common(p, site),
        "tabs": case_tabs(p, "deep", "../"),
        "tabs_foot": case_tabs(p, "deep", "../", "Case (end)"),
        # row PF9: the four texts are read once, on the brief
        "stats": "" if c.get("notes") else f'<ul class="stats">{stats_html(c)}</ul>',
        "links": f'<ul class="links">{links}</ul>' if links else "",
        "part_count": f"{len(plist):02d}",
        "parts": "".join(f'<li><a href="#{a}"><span class="n">{n:02d}</span> {esc(t)}</a></li>'
                         for n, (a, t) in enumerate(plist, 1)),
        "terrain": topo.case_terrain(p["id"]) if topo else "",
        "story": "".join(story),
        "prev": prev_a,
        "next": next_a,
    })


def stats_html(c):
    """The four [[stats]], value and label, as both pages show them; the four texts of a case with `notes` (row PF9)."""
    if c.get("notes"):
        return "".join(f"<li><p>{inline(t)}</p></li>" for t in c["notes"])
    return "".join(f'<li><span class="value">{inline(s.get("value", ""))}</span> '
                   f'<span class="stat-label">{inline(s.get("label", ""))}</span></li>' for s in c.get("stats", []))


def sentences(text):
    """The sentences of a caption, in order, each ending in its . ! or ? (the last may have none)."""
    return [m.group(0).strip() for m in re.finditer(r"\S.*?(?:[.!?](?=\s|$)|$)", text.strip(), re.S) if m.group(0).strip()]


def brief_body(p, prev, nxt, site, deep_words, viz=None):
    """The brief (rows R7, T2b; PLAN §7), its cells in this order: the head (kind, status, live link, name); the
    opening (`why`, then the result); the four stats; the first three shots; the lead figure of a case that names one;
    The calls that shaped it (the three key calls, each its title, a link to it on the deep page, and its text); What I
    took from it (`learned`); the way into the deep dive; then the pager. Every cell links its part of the deep page."""
    c = p["case"]
    decisions = c.get("decisions", [])
    out = c.get("outcome", {}) if isinstance(c.get("outcome"), dict) else {}
    stats = stats_html(c)
    # row T2e (Pedro's pick of 10 Dec 2026, P-brief-calls: "Titles plus short text"): each key call's title, a link to
    # it on the deep page, and its text; the brief's ceiling is about 300 words (coverage.SHEET_MAX_WORDS)
    # row PF9: a case with `notes` has its words there, so its key calls are their titles alone, each the way to its text
    notes = bool(c.get("notes"))
    keys = "".join(call_html(d, did, link=f"deep/#{did}", text=not notes) for n, d in calls(c) if d.get("key")
                   for did in (decision_id(decisions, n),))
    figs = brief_shots(p)
    shots = ""
    if figs:
        total = len({m.group(2) for m in shot_lines(p) if m.group(2).startswith("shots/")})
        strip = "".join(mark_landscape(f, p["dir"]).replace("<figure", '<figure data-mock', 1) if mock
                        else mark_landscape(f, p["dir"]) for f, mock in figs)
        strip = re.sub(r'<figure data-mock(?: class="([^"]*)")?>',
                       lambda m: f'<figure class="{(m.group(1) + " ") if m.group(1) else ""}mock">', strip)
        # row PF-13: each picture is the way to its own file: small on a phone, it opens as wide as the screen
        strip = one_height(f'<div class="strip" role="group" aria-label="Shots">{strip}</div>')
        strip = re.sub(r'<img src="([^"]+)"[^>]*>', r'<a href="\1">\g<0></a>', strip)
        # the count links where the deep page shows the shots: What I got
        count = (f'<a class="to" href="deep/#what-i-got"><span class="n">{len(figs)}</span> of '
                 f'<span class="n">{total}</span> shots</a>')
        # the count, then the cue that the strip scrolls (theme.css shows it only where the strip is wider than the
        # screen, as over the deep page's galleries)
        shots = (f'<section class="cell c-shots" id="shots"><h2 class="sub">Shots <span class="r">{count}'
                 f'<span class="cue" aria-hidden="true">Scroll</span></span></h2>'
                 f'{strip}</section>')
    plist = deep_parts(p)
    deep_link = ('<nav class="cell block deep-link" aria-label="Deep dive"><a href="deep/">'
                 f'<span class="go">Deep dive</span>'
                 f'<span class="code"><span class="n">{len(plist):02d}</span> parts · '
                 f'<span class="n">{thousands(deep_words)}</span> words</span></a></nav>')
    links = case_links(p, "../../")
    prev_a, next_a = pager(prev, nxt, "../")
    result = f'<p class="result">{inline(out["result"])}</p>' if out.get("result") else ""
    # row P3: a case with `lead_figure` shows that diagram on the brief too, in its own cell after the shots; its
    # figure number links the same figure on the deep page (open there, so the link lands on a figure a reader sees)
    lead_cell = ""
    lead = lead_figure(p) if viz else ""
    if lead:
        fig = diagram_html(p, viz)(lead)
        fig = fig.replace(f' id="fig-{esc(lead)}"', "", 1).replace(
            '<span class="fig-n">FIG. 01</span>', f'<a class="fig-n to" href="deep/#fig-{esc(lead)}">FIG. 01</a>', 1)
        lead_cell = (f'<section class="cell c-lead" id="lead"><h2 class="sub">'
                     f'<a class="to" href="deep/#how-it-was-built">How it was built</a></h2>{fig}</section>')
    ending = ""
    if out.get("learned"):
        ending = ('<section class="cell c-learned" id="learned"><h2 class="sub">'
                  '<a class="to" href="deep/#what-i-took">What I took from it</a></h2>'
                  f'<p class="learned">{inline(out["learned"])}</p></section>')
    early = early_results(c)
    if early:   # row PF9: the way to the early results, and those with a number in sight
        ending += ('<section class="cell c-early" id="early"><h2 class="sub">'
                   '<a class="to" href="deep/#early">Early results</a></h2>'
                   + "".join(f'<p><span class="value">{esc(r["number"])}</span> {inline(r["title"])}</p>'
                             for _, r in early if r.get("number")) + "</section>")
    facts = f'<section class="cell c-stats">\n    <ul class="stats">{stats}</ul>\n  </section>\n  {shots}\n  \n  {lead_cell}'
    if notes:   # row PF9: the drawing first, so that the four texts do not run on from the opening
        facts = f'{shots}{lead_cell}<section class="cell c-stats" id="notes"><ul class="notes">{stats}</ul></section>'
    return fill(template("case.html"), {
        **case_common(p, site),
        "tabs": case_tabs(p, "brief", ""),
        "result": result,
        "sheet": "sheet" + ("" if figs else " no-shots"),
        "facts": facts,
        "key_decisions": keys,
        "links": f'<ul class="links">{links}</ul>' if links else "",
        "ending": ending,
        "deep_link": deep_link,
        "prev": prev_a,
        "next": next_a,
    })


def case_pages(p, prev, nxt, topo, viz, site=None):
    """The two pages of a case (row R3): (brief html, deep html). /work/<id>/ is the brief, readable alone in a
    minute; /work/<id>/deep/ is the full case in its ten parts. Each has its own title, description and canonical."""
    site = site or {}
    c = p["case"]
    deep = deep_body(p, prev, nxt, topo, viz, site)
    words = reader_words(deep)
    brief = brief_body(p, prev, nxt, site, words, viz)
    share, base = case_share(p), base_of(site)
    data = {"@context": "https://schema.org", "@type": "CreativeWork", "url": f"{base}work/{p['id']}/", "name": name_of(p), "genre": c.get("kind", ""),
            "description": plain(c.get("summary") or c.get("line", "")), "image": base + share[0], "creator": person(site)}
    if not share[0]:
        del data["image"]
    name_kind = [x for x in (name_of(p), c.get("kind", "")) if x]
    title = " · ".join(name_kind + [x for x in (site.get("title", ""),) if x])
    deep_title = " · ".join(name_kind[:1] + ["Deep dive"] + name_kind[1:] + [x for x in (site.get("title", ""),) if x])
    return (page(site, title, c.get("summary") or c.get("line", ""), "../../", brief, path=f"work/{p['id']}/",
                 share=share, data=data),
            page(site, deep_title, c.get("line") or c.get("summary", ""), "../../../", deep,
                 path=f"work/{p['id']}/deep/", share=share))

# ---------------------------------------------------------------- references (site.toml [[references]], row M1)

def references(site):
    """The references that may be published: those with confirmed = true (H4: Pedro confirms each person and their
    current title). An unconfirmed one reaches no page. A confirmed one must carry its name, role, an https link and
    its text; its `pull`, if any, must be the text's own words. Row S2 (13 Dec 2026): `text` may be an excerpt when
    `full` (https) links the whole recommendation; the page then shows "In full" beside the name. Anything else
    stops the build."""
    out = []
    for n, r in enumerate(site.get("references", [])):
        if r.get("confirmed") is not True:
            continue
        where = f"site.toml: references[{n}] ({r.get('name', '')!r})"
        for key in ("name", "role", "text", "link"):
            if not isinstance(r.get(key), str) or not r[key].strip():
                raise ValueError(f"{where} is confirmed but has no {key}; a reference is shown in full")
        if r.get("full") and not str(r["full"]).startswith("https://"):
            raise ValueError(f"{where}: full is not https; PLAN §4: every link is https")
        if not r["link"].startswith("https://"):
            raise ValueError(f"{where}: link is not https; PLAN §4: every link is https")
        if r.get("pull") and " ".join(r["pull"].split()) not in " ".join(r["text"].split()):
            raise ValueError(f"{where}: pull is not in its text; the home quotes a reference's own words")
        out.append(r)
    return out


def paras(text):
    """A text of one or more paragraphs (blank lines between them) as <p>s."""
    return "".join(f"<p>{inline(' '.join(b.split()))}</p>" for b in re.split(r"\n\s*\n", text.strip()) if b.strip())


def who_html(r):
    """A reference's name (linked to its profile) and role, each its own element, so the words stay the data's."""
    full = f' <a class="full" href="{esc(r["full"])}">In full</a>' if r.get("full") else ""
    return (f'<footer><cite><a href="{esc(r["link"])}">{esc(r["name"])}</a></cite> '
            f'<span class="role">{inline(r["role"])}</span>{full}</footer>')


def home_quote(site):
    """The one reference quoted on the home (PLAN §7): the confirmed one marked home = true, else the first confirmed;
    its `pull`, else its whole text. None confirmed: no band."""
    refs = references(site)
    if not refs:
        return ""
    r = next((x for x in refs if x.get("home")), refs[0])
    words = r.get("pull") or r["text"]
    return ('<section class="band" id="reference"><h2>References</h2>'
            f'<blockquote class="quote">{paras(words)}{who_html(r)}</blockquote>'
            '<p class="more-link"><a href="about/#references">About</a></p></section>')


def page_terrain(name):
    """Row S4 (13 Dec 2026, Pedro: the about and CV pages "look like afterthoughts. No illustrations or
    animations, no color highlights"): a page's own terrain band, the drawing a deep page has, seeded by the page's
    name. Not printed (theme.css)."""
    topo = hook("topo")
    return (f'<section class="band terrain-band case-terrain page-terrain"><div class="terrain">'
            f'{topo.case_terrain("page:" + name)}</div></section>') if topo else ""


# ---------------------------------------------------------------- method (row 113, 24 Dec 2026)

METHOD_ITEM = re.compile(r"(?:(fold|figure|drawing) )?(\S+?)(?: (\d+)| sentence (\d+))?")


def method_id(site):
    """The id of the case whose texts are /method/ (site.toml [method] `case`); "" with no [method]."""
    m = site.get("method")
    return m.get("case", "") if isinstance(m, dict) and isinstance(m.get("case"), str) else ""


def method_case(site, projects):
    """The project of [method] `case`; None with no [method]: the site then has no /method/. A `case` that is no
    project with a case.toml stops the build."""
    if "method" not in site:
        return None
    p = next((p for p in projects if p["page"] and p["id"] == method_id(site)), None)
    if not p:
        raise SystemExit("site.toml [method]: `case` names the project whose texts are /method/; "
                         f"{site['method'].get('case') if isinstance(site['method'], dict) else site['method']!r} is no project with a case.toml")
    return p


def moved_addresses(site, projects):
    """The addresses of before that lead to /method/: the two pages of its case, and [method] `moved`."""
    p = method_case(site, projects)
    if not p:
        return []
    more = site["method"].get("moved", [])
    if not isinstance(more, list) or not all(isinstance(x, str) and re.fullmatch(r"(?:[\w-]+/)+", x) for x in more):
        raise SystemExit('site.toml [method] moved: a list of addresses, each as "beliefs/"')
    return [f"work/{p['id']}/", f"work/{p['id']}/deep/", *more]


def moved_page(site, path):
    """The page at an address of before: it sends the browser on to /method/ at once, and shows the link for a
    reader whose browser does not."""
    root = "../" * path.count("/")
    base = base_of(site)
    return leading_page(site, path, "Method", f"{root}method/", f'<meta http-equiv="refresh" content="0; url={root}method/">\n<meta name="robots" content="noindex">'
                        + (f'\n<link rel="canonical" href="{esc(base)}method/">' if base else ""))


def leading_page(site, path, word, to, head, foot=None, about=""):
    """A page that leads to `to` and has nothing but the link, with `word`. `head`: what sends the browser on. `foot`: whether the site has
    /privacy.html, for a page made after build() (tools/library.py). `about`: the description, else the site's."""
    global HAS_PRIVACY
    root, keep = "../" * path.count("/"), HAS_PRIVACY
    HAS_PRIVACY = keep if foot is None else foot
    body = (f'<section class="band hero page-head moved"><h1 class="display"><a href="{esc(to)}">{esc(word)}</a></h1>'
            '</section>')
    title = " · ".join(x for x in (word, site.get("title", "")) if x)
    try:
        return fill(template("base.html"), {
            "title": esc(title), "description": esc(plain(about or site.get("thesis", ""))), "root": root, "body": body,
            "share": head, "initials": esc(initials(site.get("title", ""))), "nav": nav_html(root, path),
            "foot": foot_html(root)})
    finally:
        HAS_PRIVACY = keep


def field(case, path):
    """The value at a field path of a case.toml (`decisions[2].text`, `outcome.use`); None if absent."""
    v = case
    for part in path.split("."):
        m = re.fullmatch(r"(\w+)(?:\[(\d+)\])?", part)
        if not m or not isinstance(v, dict) or m.group(1) not in v:
            return None
        v = v[m.group(1)]
        if m.group(2) is not None:
            k = int(m.group(2))
            if not isinstance(v, list) or k >= len(v):
                return None
            v = v[k]
    return v


def md_paragraphs(p):
    """The paragraphs of case.md's text, in order (its shots and its diagram blocks are not text)."""
    text = re.sub(r"(?ms)^```.*?^```\s*$", "", split_shots(p["md"])[1])
    return [" ".join(b.split()) for b in re.split(r"\n\s*\n", text) if b.strip() and not b.lstrip().startswith("#")]


def method_item(p, said, draw, where):
    """One entry of a part's `body` (site.toml [[method.part]]) as HTML. An entry names what the case's folder holds
    and never a text of its own:
      "<field>"               a text field of case.toml, as a paragraph ("why", "outcome.use", "decisions[2].text")
      "<field> sentence N"    its Nth sentence alone
      "case.md N"             the Nth paragraph of case.md
      "<table>"               a call or a change ("decisions[0]", "changes[1]"): its title over its text
      "fold <table>"          the same, closed until a tap, its title in sight
      "early.results[N]"      an early result, as on a deep page: closed unless it has open = true
      "figure <name>"         a diagram of diagrams/, with its caption
      "drawing <name>"        the diagram alone: the text beside it says what its caption says
    An entry that names nothing stops the build."""
    c = p["case"]
    m = METHOD_ITEM.fullmatch(said.strip()) if isinstance(said, str) else None
    if not m:
        raise SystemExit(f"{where}: {said!r} is no entry (tools/build.py, method_item)")
    how, path, para, sentence = m.groups()
    if how in ("figure", "drawing"):
        if not (p["dir"] / "diagrams" / f"{path}.json").exists():
            raise SystemExit(f"{where}: {said!r}: content/{p['id']}/diagrams/{path}.json does not exist")
        return draw(path, bare=how == "drawing")
    if path == "case.md":
        ps = md_paragraphs(p)
        if not para or not 1 <= int(para) <= len(ps):
            raise SystemExit(f"{where}: {said!r}: case.md has {len(ps)} paragraphs")
        return f"<p>{inline(ps[int(para) - 1])}</p>"
    v = field(c, path)
    if isinstance(v, str) and v.strip() and not how and not para:
        if sentence:
            parts = sentences(v)
            if not 1 <= int(sentence) <= len(parts):
                raise SystemExit(f"{where}: {said!r}: the field has {len(parts)} sentences")
            v = parts[int(sentence) - 1]
        return f"<p>{inline(v)}</p>"
    if isinstance(v, dict) and isinstance(v.get("title"), str) and not para and not sentence:
        anchor = slug(plain(v["title"]))
        if path.startswith("early.results[") and not how:
            return early_one("early-" + anchor, v, draw)
        if isinstance(v.get("text"), str):
            if how == "fold":
                return (f'<details class="early call" id="{esc(anchor)}"><summary><h3 class="cap">{inline(v["title"])}</h3>'
                        f'</summary><p>{inline(v["text"])}</p></details>')
            return (f'<article class="decision call" id="{esc(anchor)}"><h3>{inline(v["title"])}</h3>'
                    f'<p>{inline(v["text"])}</p></article>')
    raise SystemExit(f"{where}: {said!r} names no text, call, result or diagram of content/{p['id']}/")


def method_page(site, projects, viz):
    """/method/ (row 113; Pedro, 24 Dec 2026: one story, how he works with AI and how that feeds the pipeline that all
    projects share; no list of lessons, habits or beliefs). Its body is the texts of one case, word for word:
    site.toml [method] names the case and gives the order (`opening`, then each [[method.part]]: its `title`, a field
    of the case, or its `label`, one of the fixed words, and its `body`, entries as method_item reads them). What the
    table leaves out is on no page. [[method.note]]: at most five remarks, each a `text`, the project it is `from`
    (shown with its name and its kind) and the entry it stands `beside`. The page ends on the case's links and the way to Systems."""
    root = "../"
    p = method_case(site, projects)
    conf, c = site["method"], p["case"]
    by_id = {q["id"]: q for q in projects}
    check_https(p)
    check_fences(p["md"], source=f"content/{p['id']}/case.md")
    draw = diagram_html(p, viz)
    parts = conf.get("part", [])
    if not isinstance(parts, list) or not parts:
        raise SystemExit("site.toml [method]: at least one [[method.part]]")
    notes = conf.get("note", [])
    if not isinstance(notes, list) or len(notes) > 5:
        raise SystemExit("site.toml [[method.note]]: at most five notes")
    entries = [e for part in parts for e in part.get("body", [])]
    for n, x in enumerate(notes):
        where = f"site.toml: method.note[{n}]"
        for key in ("text", "from", "beside"):
            if not isinstance(x.get(key), str) or not x[key].strip():
                raise SystemExit(f"{where} has no {key}")
        if x["from"] not in by_id or not by_id[x["from"]]["page"]:
            raise SystemExit(f"{where}: from = {x['from']!r} is not a project with a case study")
        if entries.count(x["beside"]) != 1:
            raise SystemExit(f"{where}: beside = {x['beside']!r} is not one entry of a part's body")

    def note(x):
        q = by_id[x["from"]]
        return (f'<aside class="note"><p>{inline(x["text"])}</p><p class="from"><span class="label">From</span> '
                f'<a href="{root}{esc(q["href"])}" data-from="{esc(q["id"])}">{esc(name_of(q))}</a>'
                + (f' <span class="kind">{esc(q["case"]["kind"])}</span>' if q["case"].get("kind") else "") + '</p></aside>')

    bands = []
    for n, part in enumerate(parts):
        where = f"site.toml: method.part[{n}]"
        pid = part.get("id")
        if not isinstance(pid, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", pid):
            raise SystemExit(f"{where}: id is a short name in small letters")
        if "label" in part:
            if part["label"] not in UI:
                raise SystemExit(f"{where}: label {part['label']!r} is none of the fixed words (build.UI)")
            title = esc(part["label"])
        else:
            title = field(c, str(part.get("title", "")))
            if not isinstance(title, str) or not title.strip():
                raise SystemExit(f"{where}: title names a text field of content/{p['id']}/case.toml")
            title = inline(title)
        inner = []
        for said in part.get("body", []):
            html_ = method_item(p, said, draw, where)
            beside = "".join(note(x) for x in notes if x["beside"] == said)
            inner.append(f'<div class="beside">{html_}{beside}</div>' if beside else html_)
        bands.append(f'<section class="band story part" id="{esc(pid)}"><h2 class="say">{title}</h2>'
                     f'{"".join(inner)}</section>')

    sheets = hook("route").sheets(conf["route"]) if conf.get("route") and hook("route") else []
    if sheets:   # row METHOD-2: one map, a sheet before each part and one after the last
        if len(sheets) != len(bands) + 1:
            raise SystemExit(f"site.toml [method] route: {len(sheets)} sheets for {len(bands)} parts; one more than the parts (tools/route.py)")
        bands = [sheets[0], *(x for pair in zip(bands, sheets[1:]) for x in pair)]

    opening = method_item(p, conf["opening"], draw, "site.toml: method.opening") if conf.get("opening") else ""
    links = (links_html(c.get("links", {})) + (f'<li><a href="{root}stack/">Stack</a></li>' if HAS_STACK else "")
             + (f"<li>{library_link(site, root)}</li>" if HAS_LIBRARY else "")
             + (f'<li><a href="{root}systems/">Design systems</a></li>' if HAS_SYSTEMS else ""))
    body = fill(template("method.html"), {
        "opening": opening.replace("<p>", '<p class="argument">', 1),
        "parts": "".join(bands),
        "links": f'<nav class="band ways" aria-label="{esc(name_of(p))}"><ul class="links">{links}</ul></nav>' if links else "",
    })
    title = " · ".join(x for x in ("Method", site.get("title", "")) if x)
    return page(site, title, c.get("summary") or site.get("thesis", ""), root, body, path="method/",
                share=site_share(site, projects))


# ---------------------------------------------------------------- stack (row STACK, 24 Dec 2026)

SITE_REPO = "https://github.com/apcanario/portfolio"


def stack_record(content):
    """content/stack/ as method_page's case is: a folder whose diagrams can be drawn; None with no page.toml (then the
    site has no /stack/, and no page links it)."""
    d = content / "stack"
    if not (d / "page.toml").is_file():
        return None
    return {"id": "stack", "dir": d, "case": load_toml(d / "page.toml"), "md": "", "facts": {}}


def stack_page(site, projects, viz, rec):
    """/stack/ (row STACK; Pedro, 24 Dec 2026: how the tech stacks work and how they are kept lean, "the other side of the
    coin of the pipeline"). All of its texts are content/stack/page.toml's (docs/CONTRACT.md, "The record of a page"): the
    opening, then each [[part]]: `stages` (the line of the work: the map of tools/ridge.py over it, then each stage with what
    it does, its tools, each closed until a tap, and what it hands over), `lead`, `drawing`, `facts` (a label beside a text or projects), `numbers`, `folds`. A
    project is shown with its name and its kind and links its page; one that the site does not have now is left out, so a
    folder that fails its check stops no build. The drawing's slider is in the page only when a script runs."""
    root, c = "../", rec["case"]
    by_id = {q["id"]: q for q in projects if q["page"]}
    check_https(rec)
    draw = diagram_html(rec, viz)

    def among(ids):
        out = []
        for pid in ids:
            if pid == "site":
                out.append(f'<li><a href="{SITE_REPO}">this site</a></li>')
            elif pid in by_id:
                q = by_id[pid]
                out.append(f'<li><a href="{root}{esc(q["href"])}">{esc(name_of(q))}</a> <span class="kind">{esc(q["case"].get("kind", ""))}</span></li>')
        return f'<ul class="among">{"".join(out)}</ul>' if out else ""

    def tool(x):
        said = [(word, inline(x[key])) for word, key in (("Does", "use"), ("Where", "where"), ("Why", "why"), ("Not chosen", "lost"), ("Before", "before"), ("To maintain", "keep")) if x.get(key)]
        return f'<details class="tool"><summary>{esc(x["name"])}</summary>{dl(said, "facts")}</details>'

    def stage(x):
        return (f'<li id="stage-{esc(x["id"])}"><h3>{inline(x["title"])}</h3><p>{inline(x["does"])}</p><div class="tools">{"".join(map(tool, x["tools"]))}</div>'
                f'<p class="hands"><span class="label">Hands over</span> {inline(x["hands"])}</p></li>')

    bands = []
    for part in c["part"]:
        inner = f'<p>{inline(part[key])}</p>' if (key := next((k for k in ("lead", "note") if part.get(k)), "")) else ""
        if part.get("stages"):
            land = hook("ridge")
            if land:
                bands.append('<section class="band terrain-band ridge-band"><div class="terrain">'
                             + land.ridge([(s["id"], s["title"], len(s["tools"])) for s in part["stages"]]) + '</div></section>')
            inner += f'<ol class="stages">{"".join(map(stage, part["stages"]))}</ol>'
        if part.get("drawing"):
            inner += draw(part["drawing"]).replace("<figcaption>", '<div class="pull" hidden><span>Together</span><input type="range" '
                                                   'min="0" max="100" value="100" aria-label="Apart"><span>Apart</span></div><figcaption>', 1)
        if part.get("numbers"):
            inner += '<ul class="weights">' + "".join(f'<li><p class="value">{esc(x["value"])}</p><p>{inline(x["text"])}</p></li>'
                                                      for x in part["numbers"]) + "</ul>"
        if part.get("facts"):
            inner += dl([(esc(x["label"]), (f'<p>{inline(x["text"])}</p>' if x.get("text") else "") + among(x.get("projects", [])))
                         for x in part["facts"]], "facts")
        inner += "".join(f'<details class="early call" id="{esc(slug(plain(x["title"])))}"><summary><h3 class="cap">{inline(x["title"])}</h3></summary>'
                         f'<p>{inline(x["text"])}</p></details>' for x in part.get("folds", []))
        bands.append(f'<section class="band story part" id="{esc(part["id"])}"><h2 class="say">{inline(part["title"])}</h2>{inner}</section>')
    links = (links_html(c.get("links", {})) + (f'<li><a href="{root}method/">Method</a></li>' if method_id(site) else "")
             + (f"<li>{library_link(site, root)}</li>" if HAS_LIBRARY else "")
             + (f'<li><a href="{root}systems/">Design systems</a></li>' if HAS_SYSTEMS else ""))
    body = fill(template("stack.html"), {
        "title": esc(c["title"]), "opening": f'<p class="argument">{inline(c["opening"])}</p>', "parts": "".join(bands),
        "links": f'<nav class="band ways" aria-label="{esc(c["title"])}"><ul class="links">{links}</ul></nav>',
        "script": template("stack.js").strip()})
    return page(site, " · ".join(x for x in (c["title"], site.get("title", "")) if x), c["summary"], root, body, path="stack/",
                share=site_share(site, projects))


# ---------------------------------------------------------------- blog (row PF-BLOG, 26 Dec 2026)

def blog_of(content):
    """content/blog/ as {"title", "summary", "dir", "posts"}, the newest post first; None with no blog.toml (then the site has no
    /blog/ and the bar no word for it)."""
    d = content / "blog"
    if not (d / "blog.toml").is_file():
        return None
    conf = load_toml(d / "blog.toml")
    return {**conf, "dir": d, "posts": sorted(conf.get("post", []), key=lambda x: str(x["date"]), reverse=True)}


def blog_page(site, projects, blog):
    """/blog/: a tile for each post, its date, its title and what it is about."""
    posts = blog["posts"]
    rows = "".join(f'<li class="project follow {cls}" id="post-{esc(x["id"])}"><a href="{esc(x["id"])}/"><span class="kind">{day(x["date"])}</span>'
                   f'<h3>{esc(x["title"])}</h3><p class="line">{inline(x["summary"])}</p></a></li>' for x, cls in zip(posts, tile_classes(len(posts))))
    body = (f'<section class="band hero page-head"><h1 class="display">{esc(blog["title"])}</h1></section>\n'
            f'<section class="band group" id="posts"><h2>Posts</h2><ul class="projects small">{rows}</ul></section>')
    return page(site, f'{blog["title"]} · {site.get("title", "")}', blog["summary"], "../", body, path="blog/", share=site_share(site, projects))


def post_page(site, projects, blog, x):
    """/blog/<id>/: the title, the date, then the text of <id>.md. What stands before its first `## ` is the opening; each `## ` is a
    part with its head. A picture is a file of content/blog/shots/, copied beside the page."""
    source = f"content/blog/{x['id']}.md"
    md = clean((blog["dir"] / f"{x['id']}.md").read_text(encoding="utf-8"))
    check_fences(md, source=source)
    opening, *parts = re.split(r"(?m)^## (?=\S)", md)
    bands = []
    for part in parts:
        head, _, text = part.partition("\n")
        bands.append(f'<section class="band story part" id="{slug(plain(head.strip()))}"><h2 class="say">{inline(head.strip())}</h2>'
                     f'{mark_landscape(render(text, source=source), blog["dir"])}</section>')
    first = render(opening, source=source).replace("<p>", '<p class="argument">', 1)
    body = (f'<article class="post"><section class="band hero page-head method-head"><p class="kind">{day(x["date"])}</p>'
            f'<h1 class="display">{esc(x["title"])}</h1>{first}</section>{"".join(bands)}</article>'
            f'<nav class="band ways" aria-label="{esc(blog["title"])}"><ul class="links"><li><a href="../">{esc(blog["title"])}</a></li></ul></nav>')
    found = re.search(r"\]\(\s*(shots/[^\s)\"]+)", md)
    share = (link_picture(f"link-{x['id']}.jpg", f'{x["title"]}: {plain(x["summary"])}')
             or ((f"blog/{x['id']}/{found.group(1)}", "") if found else site_share(site, projects)))
    base, path = base_of(site), f"blog/{x['id']}/"
    data = {"@context": "https://schema.org", "@type": "BlogPosting", "url": base + path, "headline": x["title"], "description": plain(x["summary"]),
            "datePublished": str(x["date"]), "image": base + share[0], "author": {**person(site), "url": base}}
    return page(site, f'{x["title"]} · {site.get("title", "")}', x["summary"], "../../", body, path=path, share=share, kind="article", data=data)


def write_blog(out, site, projects, blog):
    """Write /blog/ and each post with its pictures. Returns the pages written."""
    (out / "blog").mkdir()
    (out / "blog" / "index.html").write_text(blog_page(site, projects, blog), encoding="utf-8")
    written = [out / "blog" / "index.html"]
    for x in blog["posts"]:
        d = out / "blog" / x["id"]
        d.mkdir()
        for src in sorted(set(re.findall(r"\]\(\s*shots/([^\s)\"]+)", (blog["dir"] / f"{x['id']}.md").read_text(encoding="utf-8")))):
            (d / "shots").mkdir(exist_ok=True)
            shutil.copyfile(blog["dir"] / "shots" / src, d / "shots" / src)
        (d / "index.html").write_text(post_page(site, projects, blog, x), encoding="utf-8")
        written.append(d / "index.html")
    return written


# ---------------------------------------------------------------- process (row HUB, 24 Dec 2026)

def process_of(site, has_systems, stack):
    """site.toml [process] with what the site has: {"ways", "words", "counts", "opening"}. A page that the site does not have
    is no way. None with no [process], or with no [method], whose case holds the opening."""
    conf = site.get("process")
    if not conf or not method_id(site) or not hook("process"):
        return None
    words, stages = conf.get("words", []), stack["case"]["part"][0].get("stages", []) if stack else []
    if len(words) != 6 or stack and len(stages) != 6:
        raise SystemExit("site.toml [process] words: six, one for each stage of content/stack/page.toml")
    line, ways = site.get("switchboard", {}).get("line", ""), []
    for w in conf.get("way", []):
        if w.get("id") not in ("method", "stack", "systems"):
            raise SystemExit(f"site.toml [[process.way]]: id is method, stack or systems, not {w.get('id')!r}")
        w = {"says": line, **w} if w["id"] == "systems" else w
        for key in ("name", "says", "caption"):
            if not isinstance(w.get(key), str) or not w[key].strip():
                raise SystemExit(f"site.toml [[process.way]] {w['id']}: no {key}")
        if {"method": True, "stack": bool(stack), "systems": has_systems}[w["id"]]:
            ways.append(w)
    return {"ways": ways, "words": words, "counts": [len(s["tools"]) for s in stages], "opening": conf.get("opening", "")}


def process_page(site, projects):
    """/process/: the opening, an entry of the case that [method] names, word for word, then the three rows."""
    p = method_case(site, projects)
    opening = method_item(p, PROCESS["opening"], None, "site.toml: process.opening")
    return page(site, " · ".join(x for x in ("Process", site.get("title", "")) if x), html.unescape(re.sub(r"<[^>]+>", "", opening)), "../",
                fill(template("process.html"), {
                    "opening": opening.replace("<p>", '<p class="argument">', 1),
                    "rows": hook("process").rows(PROCESS["ways"], PROCESS["words"], PROCESS["counts"], "says", "../", 2)}),
                path="process/", share=site_share(site, projects))


# ---------------------------------------------------------------- privacy (row PV-8, 27 Dec 2026)

def privacy_of(content):
    """content/privacy/page.toml; None without it (then the site has no /privacy.html and no foot leads to it)."""
    f = content / "privacy" / "page.toml"
    return load_toml(f) if f.is_file() else None


def privacy_page(site, projects, rec):
    """/privacy.html: the date, the title and the parts, set as a post is. Each word is of content/privacy/page.toml, and is Pedro's."""
    parts = "".join(f'<section class="band story part" id="{esc(x["id"])}"><h2 class="say">{esc(x["title"])}</h2><p>{esc(x["lead"])}</p></section>'
                    for x in rec["part"])
    body = (f'<article class="post"><section class="band hero page-head method-head"><p class="kind">{esc(rec["opening"])}</p>'
            f'<h1 class="display">{esc(rec["title"])}</h1></section>{parts}</article>')
    return page(site, " · ".join(x for x in (rec["title"], site.get("title", "")) if x), rec["summary"], "./", body, path="privacy.html",   # "./": an empty address in the bar would be this page
                share=site_share(site, projects))


# ---------------------------------------------------------------- about (row M1)

def employer(cv):
    """The employer, read from cv.toml: the company of the newest role whose `to` is "now"; "" if none."""
    r = next((r for r in cv.get("role", []) if r.get("to") == "now"), None)
    return r.get("company", "") if r else ""


def photo_html(site):
    """/about/, beside the bio (row PF-35): design/about/pedro.jpg, and up to 1023 px the lighter pedro-phone.jpg, both
    written by tools/photo.py. Each with its size, so nothing jumps while it loads. No file, no photo."""
    size = {name: image_size(ROOT / "design" / "about" / name) for name in ("pedro.jpg", "pedro-phone.jpg")}
    if not size["pedro.jpg"]:
        return ""
    to = lambda name: 'width="{}" height="{}"'.format(*size[name])
    phone = f'<source media="(max-width: 1023px)" srcset="pedro-phone.jpg" {to("pedro-phone.jpg")}>' if size["pedro-phone.jpg"] else ""
    return f'<picture class="portrait">{phone}<img src="pedro.jpg" alt="{esc(site.get("title", ""))}" {to("pedro.jpg")}></picture>'


def about_page(site, projects, cv, has_systems=False):
    root = "../"
    a = site.get("about", {})
    facts = [("Location", esc(a.get("location", ""))), ("Education", inline(a.get("education", "")))]
    if a.get("name_employer"):
        facts.append(("Employer", esc(employer(cv))))
    links = contact_links(a.get("linkedin", ""), a.get("contact", ""))
    repos = ""
    if a.get("link_repos"):
        items = [p["facts"].get("repo", "") for p in projects]
        lis = "".join(f'<li><a href="https://github.com/{esc(r)}">{esc(r)}</a></li>'
                      for r in items if re.fullmatch(r"[\w.-]+/[\w.-]+", r or ""))
        if lis:
            repos = f'<section class="band" id="repos"><h2>Repos</h2><ul class="links repos">{lis}</ul></section>'
    if has_systems:   # row G3: the one way into /systems/
        link = ((f'<p class="more-link">{library_link(site, root)}</p>' if HAS_LIBRARY else "")
                + f'<p class="more-link"><a href="{root}systems/">Design systems</a></p>'
                + (f'<p class="more-link"><a href="{root}stack/">Stack</a></p>' if HAS_STACK else ""))
        repos = (repos.replace("</section>", link + "</section>") if repos
                 else f'<section class="band" id="repos">{link}</section>')
    # row S3 (13 Dec 2026): "Outside work", site.toml [[outside]], each a title and a text; no rows, no band
    rows_out = site.get("outside", [])
    for n, x in enumerate(rows_out):
        for key in ("title", "text"):
            if not isinstance(x.get(key), str) or not x[key].strip():
                raise ValueError(f"site.toml: outside[{n}] has no {key}")
    outside = (f'<section class="band" id="outside"><h2>Outside work <span class="r">{len(rows_out):02d}</span></h2>'
               '<ol class="habits lessons outside">'
               + "".join(f'<li><span class="letter value">{n:02d}</span><div><h3>{inline(x["title"])}</h3>'
                         f'<p>{inline(x["text"])}</p></div></li>' for n, x in enumerate(rows_out, 1))
               + '</ol></section>') if rows_out else ""
    refs = references(site)
    band = ""
    if refs:
        arts = "".join(f'<article class="reference"><blockquote>{paras(r["text"])}{who_html(r)}</blockquote></article>'
                       for r in refs)
        band = f'<section class="band" id="references"><h2>References <span class="r">{len(refs):02d}</span></h2>{arts}</section>'
    body = fill(template("about.html"), {
        "name": thesis_html(site.get("title", "")), "terrain": page_terrain("about"),
        "headline": keep_short(inline(a.get("headline", ""))), "bio": bio_html(a, "bio"), "photo": photo_html(site),
        "facts": dl(facts), "links": links, "repos": repos, "references": band, "outside": outside})
    title = " · ".join(x for x in ("About", site.get("title", "")) if x)
    return page(site, title, a.get("headline", "") or site.get("thesis", ""), root, body, path="about/",
                share=site_share(site, projects), data=json.loads(template("about.ld.json")))


# ---------------------------------------------------------------- CV (row M1)

def span_of(a, b):
    """`Oct 2025 – now`: two data values and the dash between them, each its own element."""
    if a and b:
        return f'<span class="at"><span>{esc(a)}</span><span class="dash"> – </span><span>{esc(b)}</span></span>'
    return f'<span class="at">{esc(a or b)}</span>'


def cv_page(site, cv, projects):
    root = "../"
    facts = dl([("Location", esc(cv.get("location", "")))]) + contact_links(cv.get("linkedin", ""), site.get("about", {}).get("contact", ""))
    roles = "".join(
        f'<li>{span_of(r.get("from", ""), r.get("to", ""))}<div><h3>{inline(r.get("title", ""))}</h3>'
        f'<p class="org">{inline(r.get("company", ""))}</p>'
        + (f'<p class="note">{inline(r["note"])}</p>' if r.get("note") else "") + "</div></li>"
        for r in cv.get("role", []))
    education = "".join(
        f'<li><span class="at">{esc(e.get("years", ""))}</span><div><h3>{inline(e.get("what", ""))}</h3>'
        f'<p class="org">{inline(e.get("where", ""))}</p></div></li>' for e in cv.get("education", []))

    def col(word, items):
        if not items:
            return ""
        return f'<div class="cv-col"><h2>{word}</h2><ul>{"".join(f"<li>{inline(i)}</li>" for i in items)}</ul></div>'

    refs = references(site)
    referees = ""
    if refs:
        names = "".join(f'<li><a href="{root}about/#references">{esc(r["name"])}</a></li>' for r in refs)
        referees = f'<section class="band" id="referees"><h2>Referees</h2><ul class="referees">{names}</ul></section>'
    body = fill(template("cv.html"), {
        "name": thesis_html(cv.get("name", "")), "terrain": page_terrain("cv"),
        "headline": keep_short(inline(cv.get("headline", ""))), "facts": facts,
        "summary": inline(cv.get("summary", "")), "roles": roles, "education": education,
        "certificates": col("Certificates", [c.get("name", "") for c in cv.get("certificate", [])]),
        "skills": col("Skills", cv.get("skills", [])), "languages": col("Languages", cv.get("languages", [])),
        "referees": referees})
    title = " · ".join(x for x in ("CV", cv.get("name") or site.get("title", "")) if x)
    return page(site, title, cv.get("summary", "") or cv.get("headline", ""), root, body, path="cv/",
                share=site_share(site, projects))

# ---------------------------------------------------------------- build

STYLE_LINK = re.compile(r'<link\b[^>]*rel="stylesheet"[^>]*>', re.I)


def only_stylesheet(path):
    """Hard rule 3: a page links theme.css and nothing else, and carries no CSS of its own. Two named exceptions: the route
    /systems/ (tools/systems.py frame() and tools/switchboard.py held() hold those pages), and the folder of
    tools/library.py, whose pages are of this kind and whose old files are not of this site."""
    text = path.read_text(encoding="utf-8")
    links = STYLE_LINK.findall(text)
    bad = [l for l in links if not re.search(r'href="(?:\./|(?:\.\./)*)theme\.css"', l)]
    if len(links) != 1 or bad or re.search(r"<style\b|\sstyle=", text, re.I):
        raise ValueError(f"{path}: hard rule 3, theme.css must be the only stylesheet and no page has its own CSS")


def build(root=ROOT, out=None):
    """Write the site to `out` (default root/site). Returns the list of page paths written."""
    root = pathlib.Path(root)
    out = pathlib.Path(out) if out else root / "site"
    global ROOT, NAV, HAS_SYSTEMS, HAS_STACK, HAS_BLOG, HAS_LIBRARY, HAS_PRIVACY, INSIDE, PROCESS
    saved, ROOT = ROOT, root
    try:
        site = load_toml(root / "site.toml")
        projects = load_projects(root / "content", site)
        no_hidden_links(site, projects)
        topo, viz = hook("topo"), hook("viz")
        if str(TOOLS) not in sys.path:
            sys.path.insert(0, str(TOOLS))
        import systems   # not a hook: a site without token files gets no page from it
        entries = systems.load(root, site, projects)
        HAS_SYSTEMS = bool(entries) or bool(site.get("switchboard", {}).get("on"))   # row PF5
        blog = blog_of(root / "content")
        HAS_BLOG = bool(blog)
        lib = library_of(site)
        HAS_LIBRARY = lib["public"] and any(p["id"] == lib["name"] and p["page"] for p in projects)
        INSIDE = inside_of(site, projects)
        NAV = nav_of(site, HAS_SYSTEMS)
        stack = stack_record(root / "content")
        HAS_STACK = bool(stack)
        privacy = privacy_of(root / "content")
        HAS_PRIVACY = bool(privacy)
        PROCESS = process_of(site, HAS_SYSTEMS, stack)

        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        # Hard rule 3: site/theme.css is the one stylesheet (the token blocks, then design/theme.css), and
        # only_stylesheet() below stops the build if a page carries any other CSS.
        import contrast
        (out / "theme.css").write_text(contrast.theme_css(root, lead=wants_lead_css(site)), encoding="utf-8", newline="")
        if (root / "design" / "fonts").is_dir():
            shutil.copytree(root / "design" / "fonts", out / "fonts")
        (out / ".nojekyll").write_text("", encoding="utf-8")
        if (root / "design" / "root").is_dir():   # row WP-2: the icons, the manifest, the link pictures and robots.txt, as they are
            shutil.copytree(root / "design" / "root", out, dirs_exist_ok=True)

        written = [out / "index.html"]
        (out / "index.html").write_text(home(site, projects, topo, entries), encoding="utf-8")
        pages = [p for p in projects if p["page"]]   # previous and next run over the projects with a page
        method = method_case(site, projects)
        for n, p in enumerate(pages):
            prev = pages[n - 1] if n > 0 else None
            nxt = pages[n + 1] if n + 1 < len(pages) else None
            d = out / "work" / p["id"]
            d.mkdir(parents=True)
            if p is method:   # row 113: its two old addresses lead to /method/ (written below, with the other moved ones)
                continue
            if (p["dir"] / "shots").is_dir():
                shutil.copytree(p["dir"] / "shots", d / "shots")
            brief, deep = case_pages(p, prev, nxt, topo, viz, site)
            (d / "index.html").write_text(brief, encoding="utf-8")
            (d / "deep").mkdir()
            (d / "deep" / "index.html").write_text(deep, encoding="utf-8")
            written += [d / "index.html", d / "deep" / "index.html"]
        if site.get("work"):   # row HOME-HUB; its folder is there: each project's page is in it
            (out / "work").mkdir(exist_ok=True)
            (out / "work" / "index.html").write_text(work_page(site, projects, topo), encoding="utf-8")
            written.append(out / "work" / "index.html")
        cv = load_toml(root / "cv.toml") if (root / "cv.toml").exists() else {}
        for slug_, html_ in (*((("process", process_page(site, projects)),) if PROCESS else ()),
                             *((("method", method_page(site, projects, viz)),) if method else ()),
                             *((("stack", stack_page(site, projects, viz, stack)),) if stack else ()),
                             ("about", about_page(site, projects, cv, HAS_SYSTEMS)), ("cv", cv_page(site, cv, projects))):
            (out / slug_).mkdir()
            (out / slug_ / "index.html").write_text(html_, encoding="utf-8")
            written.append(out / slug_ / "index.html")
        for photo in sorted((root / "design" / "about").glob("*.jpg")):   # row PF-35: photo_html()
            shutil.copyfile(photo, out / "about" / photo.name)
        if privacy:
            (out / "privacy.html").write_text(privacy_page(site, projects, privacy), encoding="utf-8")
            written.append(out / "privacy.html")
        if blog:
            written += write_blog(out, site, projects, blog)
        for path in moved_addresses(site, projects):   # row 113: no address of before gives a dead page
            (out / path).mkdir(parents=True, exist_ok=True)
            (out / path / "index.html").write_text(moved_page(site, path), encoding="utf-8")
            written.append(out / path / "index.html")
        with (out / "theme.css").open("a", encoding="utf-8", newline="") as css:
            css.write(strip_css(w.read_text(encoding="utf-8") for w in written))
        for w in written:
            only_stylesheet(w)
        if entries or HAS_SYSTEMS:   # their own check: systems.py holds the pages' two stylesheets, switchboard.py its pages'
            written += systems.write(out, site, projects, entries, sys.modules[__name__])
        return written
    finally:
        ROOT, HAS_PRIVACY = saved, False   # a page that is made without the rest of the site has no /privacy.html to lead to


def sitemap(out, base):
    """site/sitemap.xml (row PF-10): each page of the built site at its address, but an address that moved and a page that says noindex. Returns its place; None without the address of the site."""
    out, base = pathlib.Path(out), base.strip().rstrip("/")
    if not base:
        return None
    at = []
    for p in sorted(out.rglob("*.html")):
        rel = p.relative_to(out).as_posix()
        if not re.search(r'http-equiv="refresh"|name="robots" content="noindex', p.read_text(encoding="utf-8")):
            at.append(re.sub(r"(^|/)index\.html$", r"\1", rel))
    path = out / "sitemap.xml"
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                    + "".join(f"<url><loc>{esc(f'{base}/{a}')}</loc></url>\n" for a in at) + "</urlset>\n", encoding="utf-8")
    return path


def main():
    written = build()
    import library   # build() put tools/ on the path
    import switchboard
    site = load_toml(ROOT / "site.toml")
    if library.conf(site)["public"]:   # row AM-12: the addresses that the library's documentation had here
        written.append(library.write(ROOT / "site", sys.modules[__name__]))
    written += filter(None, [sitemap(ROOT / "site", site.get("url", ""))])
    for w in written:
        print("built", w.relative_to(ROOT))


if __name__ == "__main__":
    main()
