#!/usr/bin/env python3
"""Check a project folder against docs/CONTRACT.md and PLAN §4, and a built site against the denylist.

    python3 tools/check.py                       every folder of content/
    python3 tools/check.py content/rlx [...]     the folders named
    python3 tools/check.py --site site/          the built site: no denylisted term anywhere in it
    options: --json (one JSON object on stdout), --denylist PATH, --sources PATH, --id ID (the project id of the
    one folder named, when its name is not the id; content/.<id>.new, fetch.py's staging name, is read as <id>)

Every finding is printed as `file:line: rule: message` (a warning as `file:line: warning: rule: message`).
Errors exit 1; warnings never fail.

One shape (docs/CONTRACT.md): at most four calls (`[[decisions]]`, each title, key and `text`), two or three
`[[changes]]`, `[outcome]` result (required), learned, use and next; no fixed headings in case.md (it is the text of
How it was built, and its shots); the loop is its one required diagram. The shape before 10 Dec 2026 (row T2a) is no
longer read (row LR1): a folder still in it fails on one finding, shape.old. The rules, by id:

  shape.old                   case.toml has neither `[[changes]]` nor `[outcome].learned`: the old shape. The folder
                              fails on this line alone, which says what to write; no other rule but encoding and
                              denylist reads it

  toml.parse toml.required toml.type toml.unknown   case.toml parses; every required key with its type
  id.folder id.source         id equals the folder name, and the folder is a source of sources.toml
  status accent kind          status is live|building|closed; accent one of the accents; kind one word (warning:
                              content/academy's kind is two words today)
  summary.words summary.under-method    the summary sits at the top level (X3) and has at most 25 words, the result
                              only (row N1): a warning above 25, an error above 40, so a fetched folder whose N3
                              row has not landed keeps publishing
  why.words                   `why`, the opening passage (docs/NARRATIVE.md), has at most 65 words (warning)
  why.pending                 `why` is a new folder's placeholder (starts "Not written yet"): no page shows it
                              until the passage is written (warning; row A5)
  role.words decisions.words outcome.words
                              the other fields of a folder within their limits in words (docs/CONTRACT.md, row
                              R5), counted as summary.words counts: [role].me 25; a call's `text` 45; [outcome].result
                              35 and learned 50 (warning: a fetched folder over a limit still publishes; row
                              PF-37: no page shows them now). A word is a run
                              of letters, digits, apostrophes and hyphens (`words()`), so "1,500" and "3.5" are two
  stats.count stats.source    exactly four stats, each with a source
  notes.count early.shape     the four texts in place of the stats, and the optional [early] (row PF9)
  decisions.count decisions.key decisions.verdict
                              more than four is a warning (the page shows the three key calls and the first other one);
                              exactly three key = true; a verdict, where a folder keeps one, is held|needs work
  changes.count changes.words two or three [[changes]], each `text` at most 65 words, ending in what changed
                              (warnings)
  tone.words                  no word of docs/TONE.md's list (TONE_WORDS: held, verdict, verified, not measured, needs
                              work, the record, row, bundle, evidence trail, failure ...) in a field a page shows or in
                              case.md (warning; a pointer: "held the phone" is fine, the folder decides)
  orchestration.count checks.count      at least two, at least one, in a folder that keeps them
  shows.sentence              each [shows] value is one sentence (warning: most real folders have two or more)
  cleared.type cleared.quote cleared.unused cleared.cited
                              [cleared].people a list of names; every quote attribution (`-- who`) other than
                              Pedro's is in it; a cleared name that appears nowhere (warning); a cited author
                              ("X and colleagues", "X et al.") not in it (warning: names in running text cannot be
                              found by a script, so this is a pointer, not the rule)
  md.missing md.html md.words md.shots md.diagram
                              case.md exists; no HTML (a tag left open at the end of a line, `<img` then `src=x>` on
                              the next, is HTML too); at most 1500 words, a warning above 250 (row T2a); at most six
                              shots, each file counted once (warning, row T2a); a ```diagram block names a file of
                              diagrams/
  image.exists image.format image.width image.size image.alt image.title
                              every image referenced exists in the folder, is PNG or JPG, at most 1440 px wide and
                              300 KB, has alt text and a `label | caption` title; every file of shots/ meets the
                              format, width and size rules too
  image.mockup image.version image.phone
                              a shot named `m-*` says "mockup" in its alt text or title, and one that says so is
                              named `m-*`; a shot named for a version is `v<N>-*`, and one captioned as no longer
                              live, retired, archived or an old/previous version is named so; a phone screen
                              (taller than wide) is 720 px wide (warning)
  diagram.parse diagram.kind diagram.caption diagram.source diagram.shape diagram.draw
  diagram.ia diagram.loop diagram.place
                              every diagrams/*.json parses, is a CONTRACT kind with a caption and a source and the
                              kind's shape, and is drawn by tools/viz.py; there is a `loop`, a loop; `ia`, if there is
                              one, is a sitemap; `lead_figure` names a file of diagrams/
  diagram.chain               the names of diagrams/loop.json drawn as a chain (tools/viz.py chain_draw) BRIEF_W = 288
                              units wide are at most CHAIN_MAX_H (260) units tall, so the loop stays short (row R6)
  link.https                  every link in case.toml, case.md and diagrams/ is https
  encoding                    a text file (by extension: .md .toml .json .txt .svg ...) is UTF-8 without a BOM and
                              without a NUL byte; the finding names the byte offset and the line
  denylist                    no term of denylist.txt in any file or file name of the folder (text files line by
                              line, whatever their bytes: UTF-8, UTF-16 by BOM, NULs dropped; PNG and JPG metadata:
                              text chunks, comments, EXIF and XMP; other binaries as Latin-1). Whole word, after
                              NFKC, format characters (zero-width space, soft hyphen) removed, accents dropped,
                              Cyrillic and Greek look-alikes of Latin letters folded, and case folded; `_` is a
                              word boundary.

The record (restructure step E4). A project with an evidence ledger (ledger.jsonl) has every number, date, name,
quote and URL of case.toml, case.md and diagrams/ checked against it by the toolkit's fact gate, the pinned copy in
tools/vendor/narrative/ (PIN.toml). facts-allow.txt beside the ledger holds what the gate may also accept. Left out:
`reviewed` and `updated` (the folder's own dates) and what the gate itself skips (ids, `last_read`, stats' source).
  ledger.missing              no ledger.jsonl: nothing is checked against a record (warning)
  ledger.fact                 an item that is neither in the ledger nor in facts-allow.txt (error); a number of the
                              ledger that the text it replaces had and the new text dropped (warning)
  ledger.gate                 the gate cannot run: a copy differs from PIN.toml, or the ledger does not parse

The record of a page (row STACK): a folder with page.toml and no case.toml holds the texts of one page that is no project.
  page.shape page.project     the texts, facts, folds and numbers it needs, each but the opening and a lead with its
                              source; a project it names is an id of sources.toml, or "site"
  (diagram.*, link.https, tone.words and ledger.* as for a case; no loop is asked for, and a missing ledger is an error)

The pages of the projects (row PF-37): content/pages/, a <id>.toml for each page and shots/ with their screens. tools/project.py has the
shape (SHAPE, faults()), and the build stops on the same faults.
  project.shape               a key that is missing, unknown, empty or of the wrong type; a colour, a glyph, a drawing, a link or a next page that
                              is not there; a screen without its file or its small one
  project.shots               a file of shots/ that no page shows, that is no JPG, over 300 KB, or not as wide as its folder says (640 px at the
                              most, and 360 in small/, in the same shape)
  project.contrast            the text on the ground of a page (the captions of the screens and the last word) has less than 4.5:1 with each colour of that
                              ground. A page of PROJECT_CONTRAST is a warning down to the number there: it was so when the rule came
  project.source              sources.toml has a source `pages`, so a fetch would write over the pages
  (toml.parse, link.https, tone.words, encoding and denylist as for a case)

Across the folders checked (two or more; the default run checks every folder of content/):
  why.opening                 no two projects' `why` begin with the same two words, case and the apostrophe's form
                              ignored (warning, on the later folder's `why`, naming the earlier one: NARRATIVE.md
                              rule 5, no two passages open the same way)

A denylist finding names the file, the line and the line of denylist.txt that matched, never the term: the repo and
its Actions logs are public. A message or path that would quote a term is withheld or masked, in the printed lines,
in --json and in tools/gate.py's annotations and step summary alike.

denylist.txt: one term per line; blank lines and lines starting with # are ignored; an empty list passes. A term
written `employer: Name` is an employer entry (PLAN §7): it applies everywhere except the CV page, site/cv/, which
names employers by design. Content folders are never exempt.

--site also checks every page's folds (row R8), each finding with the page and line:
  site.figures                a section (<section>) shows at most one figure.diagram open; its others fold under it,
                              each a <details class="fold"> whose first child is its <summary>, "FIG. NN" and the
                              caption's first sentence
  site.target                 every link inside the site whose address has a #fragment lands on an element that
                              exists and that a reader sees: not a folded figure (details.fold), nothing inside a
                              closed <details> but its summary (a <details> itself is fine: its summary shows), nothing
                              under `hidden`

--site also checks the addresses that the documentation of armory had here (row AM-12; tools/library.py):
  site.library                one of them is gone, leads to another page or gives other bytes; or no page leads to the new site
  site.hidden                 another file of the site names its address, in a link or in any other text

--site also fails on `site.employer`: site.toml [about] name_employer = true while denylist.txt holds an employer
entry. /about/ would then name the employer, which the entry forbids outside /cv/, so the deploy would always stop;
the finding says so in one line. Set name_employer = false, or drop the entry.

A folder that makes this script stop with an exception is reported as `check.crash` and fails (tools/gate.py leaves
it out of the build).

Standard library only. No network.
"""
import argparse
import html
import html.parser
import importlib
import json
import pathlib
import re
import struct
import sys
import tomllib
import datetime
import hashlib
import unicodedata
import urllib.parse
from collections import namedtuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = pathlib.Path(__file__).resolve().parent

# row T2a (docs/TONE.md, its length table): case.md has at most 250 words and six shots, above either a warning; above
# 1,500 words it still fails
MAX_WORDS, WARN_WORDS = 1500, 250
MAX_SHOTS = 6
SUMMARY_WORDS, SUMMARY_FAIL_WORDS = 25, 40   # row N1: a warning above 25, an error above 40 until every N3 lands
# row PF9 (23 Dec 2026): the limits below were raised to fit the texts Pedro approved for `pipeline`, once: the shorter
# ones (60, 25, 30, 40, 45, 50) cut his sentences until they sounded like a machine.
WHY_WORDS = 65   # docs/CONTRACT.md: the opening passage; above it is a warning
WHY_PENDING = "Not written yet"   # row A5: a `why` that starts so is a placeholder; no page shows it


def why_pending(why):
    """Row A5: True when `why` is the placeholder a new folder carries until Pedro's passage is in NARRATIVE.md."""
    return isinstance(why, str) and why.strip().startswith(WHY_PENDING)
# docs/CONTRACT.md: the limit in words of each other field (row R5); above one is a warning.
FIELD_WORDS = {"role.me": 45, "outcome.result": 35, "outcome.learned": 50}
CALL_WORDS = 60      # row T2a: a call's `text`
CHANGE_WORDS = 65    # row T2a: a change of course's `text`
MAX_CALLS = 4        # row T2a: a case shows at most four calls
CHANGES = (2, 3)     # row T2a: two or three changes of course


def old_shape(case):
    """Row LR1: a case.toml with neither `[[changes]]` nor `[outcome].learned` is in the shape before 10 Dec 2026, which
    nothing reads any more."""
    out = case.get("outcome")
    return "changes" not in case and not (isinstance(out, dict) and "learned" in out)


OLD_SHAPE = ("the folder is in the old shape, which the site no longer reads: write two or three [[changes]] and "
             "[outcome].learned in case.toml, and give each of at most four [[decisions]] a `text` (docs/CONTRACT.md)")


# docs/TONE.md, "Words that do not appear on a page" (row T2a: tone.words). "failure" is listed there "as a label"
# and "negligence words in general" is no word: the first is warned on wherever it stands (a pointer, as cleared.cited
# is), the second cannot be matched. tests/test_check.py holds this list to TONE.md's.
TONE_WORDS = ("held", "verdict", "verified", "unverified", "not verified", "not measured", "needs work", "the record",
              "row", "bundle", "evidence trail", "failure")
TONE = re.compile(r"(?<![\w'’-])(?:" + "|".join(re.escape(w).replace(r"\ ", r"\s+") + r"s?" for w in
                                                 sorted(TONE_WORDS, key=len, reverse=True)) + r")(?![\w'’-])", re.I)
# fields no page shows, so a word of the list in them is not published (tone.words skips them): the schema value
# `verdict`, sources, the cleared names, and what row T2a took off the pages (evidence, trade-offs, insights and
# not_measured, the evidence trail), which a folder may keep
TONE_SKIP = re.compile(r"^(?:id|accent|status|cleared\..*|stats\[\d+\]\.source|decisions\[\d+\]\."
                       r"(?:verdict|evidence|section|tradeoff|insight)|outcome\.(?:evidence|not_measured)|"
                       r"evidence\[\d+\]\..*)$")
MAX_WIDTH, MAX_BYTES = 1440, 300 * 1024
PHONE_WIDTH = 720
STATUSES = ("live", "building", "closed")
VERDICTS = ("held", "needs work")
# docs/CONTRACT.md, case.toml: `accent = "pink"  # coral orange teal blue violet yellow pink`. design/tokens.json has no
# accent tokens of its own today (PLAN §6: orange is the one accent); when it declares `--accent-<name>` tokens, those
# names are the list instead.
CONTRACT_ACCENTS = ("coral", "orange", "teal", "blue", "violet", "yellow", "pink")
KINDS = ("sitemap", "decision", "loop", "flow", "system", "states", "timeline", "compare", "layers")
PEDRO = {"pedro", "pedro canário", "pedro canario", "me", "i", "myself"}

RULES = ("shape.old", "toml.parse", "toml.required", "toml.type", "toml.unknown", "id.folder", "id.source", "status", "accent",
         "kind", "summary.words", "summary.under-method", "why.words", "role.words", "decisions.words",
         "outcome.words", "stats.count", "stats.source", "notes.count", "early.shape", "decisions.count", "decisions.key",
         "decisions.verdict", "orchestration.count", "checks.count", "shows.sentence", "cleared.type",
         "cleared.quote", "cleared.unused", "cleared.cited", "md.missing", "md.html", "md.words", "md.diagram", "image.exists", "image.format",
         "image.width", "image.size", "image.alt", "image.title", "image.mockup", "image.version", "image.phone",
         "diagram.parse", "diagram.kind", "diagram.caption", "diagram.source", "diagram.shape", "diagram.draw",
         "diagram.ia", "diagram.loop", "diagram.place", "diagram.chain", "link.https", "encoding",
         "denylist", "changes.count", "changes.words", "md.shots", "tone.words", "ledger.missing", "ledger.fact",
         "ledger.gate", "project.shape", "project.shots", "project.contrast", "project.source")

S, B, L, D = str, bool, list, dict
DATE = "date"
REQUIRED = {  # path: type. A table's keys are required when the table is.
    "id": S, "name": S, "kind": S, "accent": S, "line": S, "why": S, "status": S,
    "started": DATE, "updated": DATE,
    "links": D, "links.live": S,
    "role": D, "role.me": S,
    "outcome": D, "outcome.result": S,
    "stats": L, "decisions": L,
    "method": D, "method.started_as": S, "method.first_working": S, "method.biggest_cut": S, "method.memory": S,
    "method.review": S, "method.judge": S, "method.my_test": S,
    "cleared": D, "cleared.people": L,
}
ITEMS = {  # array of tables: required keys of each item
    "stats": {"value": S, "label": S, "source": S},
    "timeline": {"at": S, "text": S},
    "orchestration": {"role": S, "model": S, "why": S},
    "checks": {"name": S, "what": S},
    "decisions": {"title": S, "key": B, "text": S},
    "evidence": {"label": S, "url": S},
    "changes": {"title": S, "text": S},
}
# Keys a folder may carry: typed when present, never unknown. The summary (the page's description tag), `use`, `next`;
# step E4's `last_read` (the commit up to which the record was read) and `reviewed` (the day Pedro approved the text);
# and what the pages stopped showing with row T2a, which a folder may keep.
OPTIONAL = {"outcome.use": S, "outcome.learned": S, "changes": L, "private": B, "lead_figure": S, "show_started": B, "last_read": S, "reviewed": DATE,
            "summary": S, "role.ai": S, "role.stack": S, "role.state": S,
            "outcome.evidence": S, "outcome.not_measured": S, "outcome.next": S,
            "timeline": L, "orchestration": L, "checks": L, "evidence": L,
            "notes": L, "early": D, "early.lead": S, "early.close": S, "early.results": L,
            "shows": D, "shows.strategy": S, "shows.product": S, "shows.design": S, "shows.ai": S, "shows.planning": S,
            "shows.delivery": S}
# Row P1 (12 Dec 2026): `private = true` says the project's repos are private and it has no public address. Such a
# folder is local content (sources.toml, `local = true`) and needs no `links.live`; a link it does give is still https.
PRIVATE_FREE = {"links.live"}
NOTES = 4   # row PF9: a case with no [[stats]] may have `notes`, this many short texts, in their place
EARLY = {"title": S, "number": S, "figure": S, "text": S, "open": B, "steps": L, "points": L}   # an item of early.results
# what a call may keep beside its title, key and text (row T2a): read, shown on no page
CALL_KEPT = {"verdict", "section", "what", "tradeoff", "evidence", "insight"}

IMAGE = re.compile(r'!\[([^\]]*)\]\(\s*([^\s)"]+)(?:\s+"((?:[^"\\]|\\.)*)")?\s*\)')
LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^```\s*(\w*)\s*$")
HTML = re.compile(r"<!--|<\s*/?\s*[A-Za-z][A-Za-z0-9-]*(\s[^<>]*)?/?\s*>")
OPEN_TAG = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(\s[^<>]*)?$")  # `<img` with its `>` on a later line
URL = re.compile(r"\b(https?)://[^\s\"'<>)\]]*", re.I)
CITED = re.compile(r"\b([A-Z][\w'\-]+)(?:\s+and\s+(?:colleagues|co-workers|coworkers)|\s+et\s+al\b)")


# ---------------------------------------------------------------- findings

class Report:
    """The findings. `terms` (the denylist) is never quoted: a message that would quote a term is withheld, and a
    path component that holds one is masked, so nothing printed, in --json or by tools/gate.py, carries it."""

    def __init__(self, terms=None):
        self.items = []
        self.terms = list(terms or [])

    def _masked(self, path):
        if not self.terms:
            return str(path)
        p = pathlib.PurePath(str(path))
        parts = [WITHHELD_NAME if find_terms(name_text(part), self.terms) else part for part in p.parts]
        return str(pathlib.PurePath(*parts)) if parts else str(path)

    def add(self, level, path, line, rule, message, folder=None):
        if self.terms and find_terms(message, self.terms):
            message = f"{rule}: the message is withheld, because it would quote a term of the denylist"
        self.items.append({"level": level, "file": self._masked(path), "line": int(line or 1), "rule": rule,
                           "message": message, "folder": self._masked(folder) if folder else None})

    def error(self, path, line, rule, message, folder=None):
        self.add("error", path, line, rule, message, folder)

    def warn(self, path, line, rule, message, folder=None):
        self.add("warning", path, line, rule, message, folder)

    def errors(self, folder=None):
        f = None if folder is None else self._masked(folder)
        return [i for i in self.items if i["level"] == "error" and (f is None or i["folder"] == f)]

    def of(self, folder):
        f = self._masked(folder)
        return [i for i in self.items if i["folder"] == f]


def shown(path):
    p = pathlib.Path(path)
    try:
        return str(p.resolve().relative_to(pathlib.Path.cwd().resolve()))
    except ValueError:
        return str(p)


def fmt(i):
    warn = "warning: " if i["level"] == "warning" else ""
    return f"{shown(i['file'])}:{i['line']}: {warn}{i['rule']}: {i['message']}"


# ---------------------------------------------------------------- where a TOML key is

def toml_lines(text):
    """{'id': 1, 'links': 12, 'links.live': 13, 'decisions[2]': 140, 'decisions[2].section': 144, ...}.
    Headers, keys of tables and of arrays of tables; multi-line strings and arrays are stepped over."""
    out, table, counts, open_ml = {}, "", {}, None
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if open_ml:
            if open_ml in line:
                open_ml = None
            continue
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^\[\[\s*([\w.\-\"]+)\s*\]\]", line)
        if m:
            name = m.group(1).replace('"', "")
            counts[name] = counts.get(name, -1) + 1
            table = f"{name}[{counts[name]}]"
            out.setdefault(table, n)
            continue
        m = re.match(r"^\[\s*([\w.\-\"]+)\s*\]", line)
        if m:
            table = m.group(1).replace('"', "")
            out.setdefault(table, n)
            continue
        m = re.match(r"^([\w\-\"]+(?:\s*\.\s*[\w\-\"]+)*)\s*=\s*(.*)$", line)
        if m:
            key = re.sub(r"\s*\.\s*", ".", m.group(1)).replace('"', "")
            out.setdefault(f"{table}.{key}" if table else key, n)
            rest = m.group(2)
            for q in ('"""', "'''"):
                if rest.startswith(q) and rest.count(q) == 1:
                    open_ml = q
    return out


def line_of(lines, path):
    while path:
        if path in lines:
            return lines[path]
        if "." in path:
            path = path.rsplit(".", 1)[0]
        elif "[" in path:
            path = path.split("[", 1)[0]
        else:
            break
    return 1


# ---------------------------------------------------------------- JSON with line numbers

class JDict(dict):
    line = 1
    lines = None


class JList(list):
    line = 1
    lines = None


def jparse(text):
    """json.loads, except that every object is a JDict and every array a JList that knows its line and the line of
    each of its keys or items. Raises ValueError with the line on bad JSON."""
    dec = json.JSONDecoder()
    pos = 0

    def lineno(i):
        return text.count("\n", 0, i) + 1

    def ws(i):
        while i < len(text) and text[i] in " \t\r\n":
            i += 1
        return i

    def value(i):
        i = ws(i)
        if i >= len(text):
            raise ValueError(f"line {lineno(i)}: unexpected end of the file")
        c = text[i]
        if c == "{":
            d = JDict()
            d.line, d.lines = lineno(i), {}
            i = ws(i + 1)
            if text[i:i + 1] == "}":
                return d, i + 1
            while True:
                i = ws(i)
                if text[i:i + 1] != '"':
                    raise ValueError(f"line {lineno(i)}: expected a key in double quotes")
                key, i = json.decoder.scanstring(text, i + 1)
                kl = lineno(i)
                i = ws(i)
                if text[i:i + 1] != ":":
                    raise ValueError(f"line {lineno(i)}: expected ':'")
                v, i = value(i + 1)
                d[key], d.lines[key] = v, kl
                i = ws(i)
                if text[i:i + 1] == ",":
                    i += 1
                    continue
                if text[i:i + 1] == "}":
                    return d, i + 1
                raise ValueError(f"line {lineno(i)}: expected ',' or '}}'")
        if c == "[":
            a = JList()
            a.line, a.lines = lineno(i), []
            i = ws(i + 1)
            if text[i:i + 1] == "]":
                return a, i + 1
            while True:
                i = ws(i)
                a.lines.append(lineno(i))
                v, i = value(i)
                a.append(v)
                i = ws(i)
                if text[i:i + 1] == ",":
                    i += 1
                    continue
                if text[i:i + 1] == "]":
                    return a, i + 1
                raise ValueError(f"line {lineno(i)}: expected ',' or ']'")
        try:
            v, j = dec.raw_decode(text, i)
        except json.JSONDecodeError as e:
            raise ValueError(f"line {e.lineno}: {e.msg}") from None
        return v, j

    v, pos = value(pos)
    if ws(pos) != len(text):
        raise ValueError(f"line {lineno(ws(pos))}: extra data after the JSON value")
    return v


def jline(o, key=None):
    if key is not None and isinstance(o, JDict) and key in o.lines:
        return o.lines[key]
    if isinstance(key, int) and isinstance(o, JList) and key < len(o.lines):
        return o.lines[key]
    return getattr(o, "line", 1)


# ---------------------------------------------------------------- images

def image_info(path):
    """(format, width) from the file's header, or (None, None)."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return "png", struct.unpack(">I", data[16:20])[0]
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
                i += 1 if marker == 0xFF else 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                return "jpg", struct.unpack(">H", data[i + 7:i + 9])[0]
            i += 2 + seg
        return "jpg", None
    return None, None


def image_height(path):
    """The height from a PNG or JPG header, or None."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">I", data[20:24])[0]
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
                i += 1 if marker == 0xFF else 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                return struct.unpack(">H", data[i + 5:i + 7])[0]
            i += 2 + seg
    return None


def image_text(data):
    """The text an image carries besides its pixels: PNG tEXt/iTXt/zTXt chunks, JPEG COM and APPn segments."""
    import zlib
    out = []
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        i = 8
        while i + 8 <= len(data):
            n, kind = struct.unpack(">I", data[i:i + 4])[0], data[i + 4:i + 8]
            body = data[i + 8:i + 8 + n]
            if kind == b"tEXt":
                out.append(body.replace(b"\x00", b" ").decode("latin-1"))
            elif kind == b"zTXt":
                k, _, rest = body.partition(b"\x00")
                try:
                    out.append(k.decode("latin-1") + " " + zlib.decompress(rest[1:]).decode("latin-1"))
                except zlib.error:
                    out.append(k.decode("latin-1"))
            elif kind == b"iTXt":
                parts = body.split(b"\x00", 2)
                k, rest = parts[0], parts[2] if len(parts) > 2 else b""
                # compression flag, method, language tag, translated keyword, then the text
                flag = rest[:1]
                rest = rest[2:].split(b"\x00", 2)
                txt = rest[2] if len(rest) > 2 else b""
                if flag == b"\x01":
                    try:
                        txt = zlib.decompress(txt)
                    except zlib.error:
                        txt = b""
                out.append(k.decode("latin-1") + " " + " ".join(r.decode("utf-8", "replace") for r in rest[:2])
                           + " " + txt.decode("utf-8", "replace"))
            elif kind == b"eXIf":
                out.append(body.decode("latin-1"))
            i += 12 + n
    elif data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                break
            marker = data[i + 1]
            if marker == 0xDA:  # start of scan: pixels from here on
                break
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker == 0xFE or 0xE0 <= marker <= 0xEF:
                out.append(data[i + 4:i + 2 + seg].decode("latin-1"))
            i += 2 + seg
    return "\n".join(out)


# ---------------------------------------------------------------- denylist

Term = namedtuple("Term", "text employer line source")  # line: its line in denylist.txt; source: that file's name
WITHHELD_NAME = "[name withheld: denylisted]"


def load_denylist(path):
    """[Term(text, employer, line, source)] from denylist.txt."""
    path = pathlib.Path(path)
    if not path.exists():
        return []
    out = []
    for n, raw in enumerate(decode(path.read_bytes())[0].split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        employer = False
        m = re.match(r"(?i)^employer\s*:\s*(.+)$", line)
        if m:
            line, employer = m.group(1).strip(), True
        if line:
            out.append(Term(line, employer, n, path.name))
    return out


# Look-alikes of Latin letters, folded before the case is: upper and lower case apart, since Greek Ν is N and ν is v.
HOMOGLYPHS = str.maketrans({
    # Cyrillic
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X",
    "У": "Y", "І": "I", "Ї": "I", "Ј": "J", "Ѕ": "S", "Ԁ": "D", "Һ": "H", "Ӏ": "I", "Ԛ": "Q", "Ԝ": "W", "Ү": "Y",
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ї": "i", "ј": "j", "ѕ": "s",
    "ԁ": "d", "һ": "h", "ӏ": "l", "ԛ": "q", "ԝ": "w", "ү": "y", "ɡ": "g",
    # Greek
    "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H", "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P",
    "Τ": "T", "Υ": "Y", "Χ": "X",
    "α": "a", "ο": "o", "ρ": "p", "ν": "v", "ι": "i", "κ": "k", "τ": "t", "υ": "u", "χ": "x", "ε": "e",
})


def fold(s):
    """The form a term is matched in: NFKC; format characters (category Cf: zero-width space, soft hyphen, BOM)
    removed; Cyrillic and Greek look-alikes made Latin; accents dropped; case folded; `_` a space. Newlines are kept,
    so a match's line is its line in the original text."""
    s = unicodedata.normalize("NFKC", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Cf")
    s = s.translate(HOMOGLYPHS)
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return unicodedata.normalize("NFKC", s).casefold().replace("_", " ")


def term_re(term):
    body = r"\s+".join(re.escape(w) for w in fold(term).split())
    return re.compile(r"(?<!\w)" + body + r"(?!\w)", re.I)


def find_terms(text, terms):
    """The terms (Term or plain text) that occur in text, whole word, after fold()."""
    f = fold(text or "")
    return [t for t in terms if term_re(t.text if isinstance(t, Term) else t).search(f)]


def scan_text(text, terms):
    """[(line, Term)] for every whole-word match, after fold()."""
    f = fold(text)
    hits = []
    for t in terms:
        for m in term_re(t.text).finditer(f):
            hits.append((f.count("\n", 0, m.start()) + 1, t))
    return sorted(set(hits), key=lambda h: (h[0], h[1].line))


INLINE = "a|abbr|b|bdi|bdo|cite|code|data|dfn|em|i|kbd|mark|q|s|samp|small|span|strong|sub|sup|time|u|var|wbr|tspan"
INLINE_TAG = re.compile(r"</?(?:" + INLINE + r")\b[^>]*>", re.I)
BLOCK_TAG = re.compile(r"<(?!/?(?:" + INLINE + r")\b)[^>]*>", re.I)

# Files read as text whatever their bytes: a NUL or a bad byte in one is an `encoding` error, never a reason to skip it.
TEXT_EXT = {".md", ".markdown", ".toml", ".json", ".jsonl", ".txt", ".html", ".htm", ".css", ".js", ".mjs", ".svg", ".xml",
            ".csv", ".tsv", ".yml", ".yaml", ".py", ".sh", ".ini", ".cfg", ".webmanifest", ".map", ".rst", ".tex"}
IMAGE_EXT = {".png", ".jpg", ".jpeg"}
BOMS = ((b"\x00\x00\xfe\xff", "utf-32-be", "UTF-32"), (b"\xff\xfe\x00\x00", "utf-32-le", "UTF-32"),
        (b"\xef\xbb\xbf", "utf-8", "UTF-8 with a BOM"), (b"\xfe\xff", "utf-16-be", "UTF-16"),
        (b"\xff\xfe", "utf-16-le", "UTF-16"))


def decode(data):
    """(text, [(byte offset, line, problem)]) for bytes meant as text. Never raises: a BOM picks the codec (and is a
    problem, since every text file is plain UTF-8); bad UTF-8 is replaced and its first byte named; a NUL is named."""
    problems = []
    for bom, codec, name in BOMS:
        if data.startswith(bom):
            text = data[len(bom):].decode(codec, "replace")
            problems.append((0, 1, f"starts with a {name} byte-order mark; text files are UTF-8 without one"))
            break
    else:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as e:
            text = data.decode("utf-8", "replace")
            line = data.count(b"\n", 0, e.start) + 1
            problems.append((e.start, line, f"is not valid UTF-8: byte {e.start} (0x{data[e.start]:02x}), line {line}"))
    if "\x00" in text:
        at = data.find(b"\x00")
        line = text.count("\n", 0, text.find("\x00")) + 1
        problems.append((at, line, f"has a NUL byte (byte {at}, line {line}); a text file has none"))
    return text, problems


def read_text(path):
    """A folder file as text; never raises on its bytes (decode() and the `encoding` rule say what was wrong)."""
    return decode(pathlib.Path(path).read_bytes())[0]


def variants(text):
    """The text, and the text with NULs dropped and with NULs as spaces (UTF-16 without a BOM, a NUL inside a term)."""
    return [text] if "\x00" not in text else [text.replace("\x00", ""), text.replace("\x00", " ")]


def scan_file(path, terms, rep, folder=None, html_too=False, strict=True):
    """Report every denylist hit in the file, and in strict mode (content folders) its `encoding` problems.
    The finding names the file, the line and the line of the denylist; never the term."""
    path = pathlib.Path(path)
    data = path.read_bytes()
    ext = path.suffix.lower()
    texts = []
    if ext in TEXT_EXT or ext not in IMAGE_EXT:
        text, problems = decode(data)
        if ext not in TEXT_EXT and problems:
            # not a text file by name, and not clean text: a binary. Its strings: NULs dropped (UTF-16), every byte
            # that is not printable ASCII a space; and the bytes as UTF-8, bad ones replaced.
            strings = re.sub(rb"[^\x20-\x7e\n]", b" ", data.replace(b"\x00", b"")).decode("ascii")
            texts = [(strings, False), (text.replace("\x00", ""), False)]
        else:
            if strict:
                for _, line, msg in problems:
                    rep.error(path, line, "encoding", f"the file {msg}", folder)
            texts = [(t, True) for t in variants(text)]
    else:
        texts = [(t, False) for t in variants(image_text(data))]
    hits = set()
    for t, lined in texts:
        found = scan_text(t, terms)
        if html_too and lined:
            # a term split by a tag or written as an entity: strip tags line by line and unescape
            plain = "\n".join(html.unescape(INLINE_TAG.sub("", BLOCK_TAG.sub(" ", ln))) for ln in t.split("\n"))
            found += scan_text(plain, terms)
        hits |= {(line if lined else 1, term) for line, term in found}
    hits = sorted(hits, key=lambda h: (h[0], h[1].line))
    for line, term in hits:
        rep.error(path, line, "denylist", f"holds a term of the denylist ({term.source} line {term.line})", folder)
    return hits


def name_text(name):
    """A file name as text: its dots and dashes as spaces, so `zorblax.png`, `quux-corp.md` hold whole words."""
    return re.sub(r"[.\-]", " ", name)


def scan_names(base, terms, rep, folder=None, exempt=None):
    """Every file and folder name under base: no denylisted term. exempt(rel_parts, term) -> True skips a term."""
    hits = []
    for p in sorted(pathlib.Path(base).rglob("*")):
        rel = p.relative_to(base).parts
        use = [t for t in terms if not (exempt and exempt(rel, t))]
        for _, term in scan_text(name_text(p.name), use):
            hits.append((p, term))
            rep.error(p, 1, "denylist", f"its {'folder' if p.is_dir() else 'file'} name holds a term of the denylist "
                      f"({term.source} line {term.line})", folder)
    return hits


# ---------------------------------------------------------------- the folder

def accents(root):
    theme = pathlib.Path(root) / "design" / "tokens.css"
    if theme.exists():
        found = re.findall(r"--accent-([a-z]+)\s*:", theme.read_text(encoding="utf-8"))
        if found:
            return tuple(dict.fromkeys(found))
    return CONTRACT_ACCENTS


def words(s):
    return re.findall(r"[\w’'\-]+", s or "")


def sentences(s):
    """The sentences of s: a split after . ! or ? followed by a space and a capital, digit or quote (so "e.g. x",
    "v1.2" and "22 h 25 min" do not split)."""
    parts = re.split(r"(?<=[.!?])[\"”’)]?\s+(?=[A-Z0-9\"“‘(])", (s or "").strip())
    return [p for p in parts if p.strip()]


def type_ok(v, t):
    if t == DATE:
        return isinstance(v, datetime.date) and not isinstance(v, datetime.datetime)
    if t is S:
        return isinstance(v, str) and bool(v.strip())
    return isinstance(v, t)


TYPE_NAME = {S: "non-empty text", B: "true or false", L: "a list", D: "a table", DATE: "a date (YYYY-MM-DD)"}


def get(case, path):
    o = case
    for k in path.split("."):
        if not isinstance(o, dict) or k not in o:
            return KeyError
        o = o[k]
    return o


def check_toml(folder, case, lines, rep, sources, accent_names, fid):
    f = folder / "case.toml"
    E = lambda path, rule, msg: rep.error(f, line_of(lines, path), rule, msg, folder)
    W = lambda path, rule, msg: rep.warn(f, line_of(lines, path), rule, msg, folder)

    # X3: a key written after [method] belongs to [method]; `summary` there is the case summary misplaced
    if isinstance(case.get("method"), dict) and "summary" in case["method"]:
        E("method.summary", "summary.under-method",
          "`summary` is under [method] (TOML files every key after a [table] header in that table); move it above "
          "the first [table] of case.toml")

    for path, t in REQUIRED.items():
        parent = path.rsplit(".", 1)[0] if "." in path else None
        if parent and not isinstance(get(case, parent), dict):
            continue  # reported on the table
        v = get(case, path)
        if path in PRIVATE_FREE and case.get("private") is True and v in (KeyError, ""):
            continue  # row P1: a private project has no live address
        if path == "stats" and v is KeyError and "notes" in case:
            continue  # row PF9: the four texts stand in the place of the four numbers
        if v is KeyError:
            E(path if not parent else parent, "toml.required", f"required key `{path}` is missing")
        elif not type_ok(v, t):
            E(path, "toml.type", f"`{path}` must be {TYPE_NAME[t]}, not {type(v).__name__} {v!r:.60}")
    for path, t in OPTIONAL.items():
        v = get(case, path)
        if v is not KeyError and not type_ok(v, t):
            E(path, "toml.type", f"`{path}` must be {TYPE_NAME[t]}, not {type(v).__name__} {v!r:.60}")

    known = set(REQUIRED) | set(OPTIONAL)
    known_top = {p.split(".")[0] for p in known}
    for k in case:
        if k not in known_top:
            W(k, "toml.unknown", f"key `{k}` is not in docs/CONTRACT.md; the page does not read it")
    for table in ("links", "role", "outcome", "shows", "method", "cleared", "early"):
        t = case.get(table)
        if not isinstance(t, dict) or table == "links":
            continue
        for k in t:
            if f"{table}.{k}" not in known and not (table == "method" and k == "summary"):
                W(f"{table}.{k}", "toml.unknown", f"key `{table}.{k}` is not in docs/CONTRACT.md")

    for name, keys in ITEMS.items():
        items = case.get(name)
        if not isinstance(items, list):
            continue
        allowed = set(keys) | (CALL_KEPT if name == "decisions" else set())
        for n, it in enumerate(items):
            where = f"{name}[{n}]"
            if not isinstance(it, dict):
                E(where, "toml.type", f"each item of `{name}` must be a table ([[{name}]])")
                continue
            for k in allowed - set(keys):
                if k in it and not type_ok(it[k], S):
                    E(f"{where}.{k}", "toml.type", f"{where}.{k} must be {TYPE_NAME[S]}")
            for k, t in keys.items():
                if k not in it:
                    if name == "stats" and k == "source":
                        E(where, "stats.source", f"{where} has no `source`: every stat names where it is recorded")
                    else:
                        E(where, "toml.required", f"{where} has no `{k}`")
                elif not type_ok(it[k], t):
                    rule = "stats.source" if (name == "stats" and k == "source") else "toml.type"
                    E(f"{where}.{k}", rule, f"{where}.{k} must be {TYPE_NAME[t]}")
            for k in it:
                if k not in allowed:
                    W(f"{where}.{k}", "toml.unknown", f"key `{where}.{k}` is not in docs/CONTRACT.md")

    # identity
    cid = case.get("id")
    if isinstance(cid, str) and cid != fid:
        E("id", "id.folder", f"id is {cid!r}; the folder is {fid!r}: they must be equal")
    if sources is not None and fid not in sources:
        E("id", "id.source", f"{fid!r} is not the id of any [[source]] in sources.toml")

    lead = case.get("lead_figure")   # row P2: the diagram that shows open in How it was built, in place of the loop
    if isinstance(lead, str) and not (pathlib.Path(folder) / "diagrams" / f"{lead}.json").exists():
        E("lead_figure", "diagram.place", f"lead_figure is {lead!r}; diagrams/{lead}.json does not exist")
    if isinstance(case.get("status"), str) and case["status"] not in STATUSES:
        E("status", "status", f"status is {case['status']!r}; it is one of {', '.join(STATUSES)}")
    if isinstance(case.get("accent"), str) and case["accent"] not in accent_names:
        E("accent", "accent", f"accent {case['accent']!r} is not one of the accents: {', '.join(accent_names)}")
    if isinstance(case.get("kind"), str) and len(case["kind"].split()) > 1:
        W("kind", "kind", f"kind {case['kind']!r} is more than one word (docs/CONTRACT.md: one word)")
    if isinstance(case.get("summary"), str):
        at, said = "summary", case["summary"]
    elif isinstance(case.get("method"), dict) and isinstance(case["method"].get("summary"), str):
        at, said = "method.summary", case["method"]["summary"]
    else:
        at = said = None
    n = len(words(said)) if said is not None else 0
    if n > SUMMARY_FAIL_WORDS:
        E(at, "summary.words", f"summary has {n} words; at most {SUMMARY_WORDS}, the result only, and above "
          f"{SUMMARY_FAIL_WORDS} it fails (docs/CONTRACT.md)")
    elif n > SUMMARY_WORDS:
        W(at, "summary.words", f"summary has {n} words; at most {SUMMARY_WORDS}, the result only "
          "(docs/CONTRACT.md, row N1)")
    if why_pending(case.get("why")):
        W("why", "why.pending", "the opening passage is not written yet; the pages show none until it is "
          "(docs/CONTRACT.md, row A5)")
    elif isinstance(case.get("why"), str) and len(words(case["why"])) > WHY_WORDS:
        W("why", "why.words", f"why has {len(words(case['why']))} words; the opening passage has at most "
          f"{WHY_WORDS} (docs/CONTRACT.md)")

    for path, most in FIELD_WORDS.items():
        v = get(case, path)
        if isinstance(v, str) and len(words(v)) > most:
            W(path, path.split(".")[0] + ".words", f"{path} has {len(words(v))} words; at most {most} "
              "(docs/CONTRACT.md)")
    for n, d in enumerate(case.get("decisions") if isinstance(case.get("decisions"), list) else []):
        if isinstance(d, dict) and isinstance(d.get("text"), str) and len(words(d["text"])) > CALL_WORDS:
            W(f"decisions[{n}].text", "decisions.words", f"decisions[{n}].text has {len(words(d['text']))} "
              f"words; a call is at most {CALL_WORDS} (docs/CONTRACT.md)")

    ch = case.get("changes")
    if ch is None or isinstance(ch, list):
        items = ch or []
        if not CHANGES[0] <= len(items) <= CHANGES[1]:
            W(f"changes[{len(items) - 1}]" if items else "outcome.learned", "changes.count",
              f"{len(items)} [[changes]]; two or three changes of course (docs/TONE.md)")
        for n, c in enumerate(items):
            if isinstance(c, dict) and isinstance(c.get("text"), str) and len(words(c["text"])) > CHANGE_WORDS:
                W(f"changes[{n}].text", "changes.words", f"changes[{n}].text has {len(words(c['text']))} words; at "
                  f"most {CHANGE_WORDS}, ending in what changed (docs/CONTRACT.md)")

    stats = case.get("stats")
    if isinstance(stats, list) and len(stats) != 4:
        E("stats" if not stats else f"stats[{min(len(stats), 5) - 1}]", "stats.count",
          f"{len(stats)} [[stats]]; exactly four")

    notes = case.get("notes")
    if isinstance(notes, list) and (len(notes) != NOTES or not all(type_ok(t, S) for t in notes)):
        E("notes", "notes.count", f"`notes` is a list of exactly {NOTES} texts")
    if notes is not None and stats is not None:
        E("notes", "notes.count", "a case has [[stats]] or `notes`, not both")
    check_early(folder, case, E)

    ds = case.get("decisions")
    if isinstance(ds, list):
        at = f"decisions[{len(ds) - 1}]" if ds else "decisions"
        if len(ds) > MAX_CALLS:   # row T2a: the page shows the three key calls and the first other one
            W(at, "decisions.count", f"{len(ds)} [[decisions]]; a case shows at most {MAX_CALLS} calls, the three "
              "key ones and the first other one")
        keys = [n for n, d in enumerate(ds) if isinstance(d, dict) and d.get("key") is True]
        if len(keys) != 3:
            E(f"decisions[{keys[3]}].key" if len(keys) > 3 else at, "decisions.key",
              f"{len(keys)} decisions with key = true; exactly three")
        for n, d in enumerate(ds):
            if isinstance(d, dict) and isinstance(d.get("verdict"), str) and d["verdict"] not in VERDICTS:
                E(f"decisions[{n}].verdict", "decisions.verdict",
                  f"verdict {d['verdict']!r}; it is \"held\" or \"needs work\"")

    for name, least in (("orchestration", 2), ("checks", 1)):
        v = case.get(name)
        if isinstance(v, list) and len(v) < least:
            E(name if not v else f"{name}[0]", f"{name}.count", f"{len(v)} [[{name}]]; at least {least}")

    shows = case.get("shows")
    for k, v in (shows.items() if isinstance(shows, dict) else []):
        if isinstance(v, str) and len(sentences(v)) > 1:
            W(f"shows.{k}", "shows.sentence", f"shows.{k} has {len(sentences(v))} sentences; one each "
              "(docs/CONTRACT.md)")

    # row T2a: docs/TONE.md's words, in any field a page shows (TONE_SKIP: those no page shows)
    for path, v in all_strings(case):
        if TONE_SKIP.match(path):
            continue
        found = [m.group(0) for m in TONE.finditer(v)]
        if found:
            W(path, "tone.words", f"`{path}` says {', '.join(repr(w) for w in dict.fromkeys(found))}: a word "
              "docs/TONE.md keeps off the pages")


def check_early(folder, case, E):
    """Row PF9: [early], the first results, a part of /method/: `lead`, `close` and `results`, each result a title and
    at least one of its figure (a file of diagrams/), text, steps ({label, text}) and points (texts)."""
    e = case.get("early")
    if not isinstance(e, dict):
        return
    for k in ("lead", "close", "results"):
        if not e.get(k):
            E("early", "early.shape", f"[early] has no `{k}`")
    for n, r in enumerate(e["results"] if isinstance(e.get("results"), list) else []):
        where = f"early.results[{n}]"
        if not isinstance(r, dict):
            E("early", "early.shape", f"{where} must be a table ([[early.results]])")
            continue
        bad = [k for k, v in r.items() if k not in EARLY or not type_ok(v, EARLY[k])]
        steps, points = (r.get(k) if isinstance(r.get(k), list) else [] for k in ("steps", "points"))
        ok = (all(isinstance(s, dict) and set(s) == {"label", "text"} and all(type_ok(v, S) for v in s.values()) for s in steps)
              and all(type_ok(x, S) for x in points))
        if bad or not ok or not r.get("title") or not any(r.get(k) for k in ("figure", "text", "steps", "points")):
            E("early", "early.shape", f"{where} is a title and at least one of figure, text, steps ({{label, text}}) and "
              f"points{': ' + ', '.join(bad) + ' is wrong' if bad else ''}")
        elif r.get("figure") and not (folder / "diagrams" / f"{r['figure']}.json").exists():
            E("early", "diagram.place", f"{where}.figure is {r['figure']!r}; diagrams/{r['figure']}.json does not exist")


def all_strings(o, path=""):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from all_strings(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for n, v in enumerate(o):
            yield from all_strings(v, f"{path}[{n}]")


def check_links_toml(folder, case, lines, rep):
    f = folder / "case.toml"
    for path, s in all_strings(case):
        for m in URL.finditer(s):
            if m.group(1).lower() != "https":
                rep.error(f, line_of(lines, path), "link.https", f"`{path}` links {m.group(0)!r}; every link is https",
                          folder)
    for k, url in (case.get("links") or {}).items() if isinstance(case.get("links"), dict) else []:
        if isinstance(url, str) and not url.lower().startswith(("https://", "http://")):
            rep.error(f, line_of(lines, f"links.{k}"), "link.https", f"links.{k} is {url!r}; a link is https://",
                      folder)
    for n, e in enumerate(case.get("evidence") or []) if isinstance(case.get("evidence"), list) else []:
        url = e.get("url") if isinstance(e, dict) else None
        if isinstance(url, str) and not url.lower().startswith(("https://", "http://")):
            rep.error(f, line_of(lines, f"evidence[{n}].url"), "link.https", f"evidence[{n}].url is {url!r}; a link "
                      "is https://", folder)


def md_lines(text):
    """[(n, line, in_fence, fence_info)]; the fence lines themselves count as in a fence."""
    out, fence = [], None
    for n, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        m = FENCE.match(line.strip())
        if fence is None and m:
            fence = m.group(1) or ""
            out.append((n, line, True, fence))
            continue
        if fence is not None:
            out.append((n, line, True, fence))
            if m:
                fence = None
            continue
        out.append((n, line, False, None))
    return out


def check_md(folder, rep):
    f = folder / "case.md"
    text = read_text(f)
    lines = md_lines(text)
    E = lambda n, rule, msg: rep.error(f, n, rule, msg, folder)

    for n, line, fenced, _ in lines:
        if fenced:
            continue
        bare = re.sub(r"`[^`]*`", "", line)
        m = HTML.search(bare)
        if m:
            E(n, "md.html", f"HTML in case.md ({m.group(0)[:40]!r}); markdown only")
        elif OPEN_TAG.search(bare):
            E(n, "md.html", f"an HTML tag opens at the end of the line ({OPEN_TAG.search(bare).group(0)[:40]!r}) "
              "and closes on a later one; markdown only")
        for lm in LINK.finditer(bare):
            url = lm.group(2)
            if not url.lower().startswith("https://"):
                E(n, "link.https", f"link to {url!r}; every link is https")
        for um in URL.finditer(re.sub(LINK, "", bare)):
            if um.group(1).lower() != "https":
                E(n, "link.https", f"{um.group(0)!r}; every link is https")

    # words: prose and captions, not markup, fenced blocks or image paths
    count = 0
    for n, line, fenced, _ in lines:
        if fenced:
            continue
        s = IMAGE.sub(lambda m: " ".join(p for p in (m.group(1), m.group(3) or "")), line)
        s = LINK.sub(lambda m: m.group(1), s)
        count += len([w for w in words(s) if re.search(r"[^\W_]", w)])
    if count > MAX_WORDS:
        E(1, "md.words", f"case.md has {count} words; at most {MAX_WORDS}")
    elif count > WARN_WORDS:
        rep.warn(f, 1, "md.words", f"case.md has {count} words; at most {WARN_WORDS} (docs/TONE.md)", folder)

    # row T2a: at most six shots (each file once, however often case.md shows it), and docs/TONE.md's words
    shots_at = {}
    for n, line, fenced, _ in lines:
        if not fenced:
            for m in IMAGE.finditer(line):
                shots_at.setdefault(m.group(2), n)
    if len(shots_at) > MAX_SHOTS:
        rep.warn(f, sorted(shots_at.values())[MAX_SHOTS], "md.shots", f"case.md shows {len(shots_at)} shots; at most "
                 f"{MAX_SHOTS} (docs/TONE.md)", folder)
    for n, line, fenced, _ in lines:
        if fenced:
            continue
        s = IMAGE.sub(lambda m: " ".join(p for p in (m.group(1), m.group(3) or "")), line)
        found = [m.group(0) for m in TONE.finditer(LINK.sub(lambda m: m.group(1), s))]
        if found:
            rep.warn(f, n, "tone.words", f"case.md says {', '.join(repr(w) for w in dict.fromkeys(found))}: a word "
                     "docs/TONE.md keeps off the pages", folder)

    # diagram blocks
    for k, (n, line, fenced, info) in enumerate(lines):
        if fenced and info == "diagram" and FENCE.match(line.strip()) and FENCE.match(line.strip()).group(1):
            j = k + 1
            while j < len(lines) and not FENCE.match(lines[j][1].strip()):
                name = lines[j][1].strip()
                if name and not (folder / "diagrams" / f"{name}.json").exists():
                    E(lines[j][0], "md.diagram", f"```diagram names {name!r}; diagrams/{name}.json does not exist")
                j += 1

    # images
    for n, line, fenced, _ in lines:
        if fenced:
            continue
        for m in IMAGE.finditer(line):
            alt, src, title = m.group(1), m.group(2), (m.group(3) or "").replace('\\"', '"')
            if not alt.strip():
                E(n, "image.alt", f"image {src!r} has no alt text")
            label, bar, caption = title.partition("|")
            if not (bar and label.strip() and caption.strip()):
                E(n, "image.title", f"image {src!r} has the title {title!r}; it is \"label | caption\"")
            target = (folder / src)
            inside = re.fullmatch(r"[\w./\-]+", src) and ".." not in src.split("/") and not src.startswith("/")
            if not inside or not target.is_file():
                E(n, "image.exists", f"image {src!r} is not a file of the folder")
                continue
            image_rules(target, rep, folder, f, n)
            naming_rules(target.name, alt + " " + title, rep, folder, f, n)

    return text


MOCKUP = re.compile(r"\bmock-?ups?\b", re.I)
OLD = re.compile(r"\b(no longer live|retired|archived|old version|previous version|former version)\b", re.I)
VERSIONED = re.compile(r"^v\d+-[\w.\-]+$")


def naming_rules(name, says, rep, folder, where, n):
    """docs/CONTRACT.md, shots/: a mockup is named m-* and captioned as one; an old version's screen is v<N>-*."""
    if name.startswith("m-") and not MOCKUP.search(says):
        rep.error(where, n, "image.mockup", f"{name} is named as a mockup (m-*); its alt text or title says "
                  "\"mockup\"", folder)
    elif MOCKUP.search(says) and not name.startswith("m-"):
        rep.error(where, n, "image.mockup", f"{name} is captioned as a mockup; a mockup is named m-*", folder)
    if OLD.search(says) and not VERSIONED.match(name):
        rep.error(where, n, "image.version", f"{name} is captioned as a version no longer live; it is named with "
                  "the version (v1-*)", folder)
    version_name(name, rep, folder, where, n)


def version_name(name, rep, folder, where, n):
    if re.match(r"^v\d", name, re.I) and not VERSIONED.match(name):
        rep.error(where, n, "image.version", f"{name} starts with a version but is not named v<N>-<name> "
                  "(v1-hub.png)", folder)


def image_rules(target, rep, folder, where=None, n=1):
    where = where or target
    fmt_, width = image_info(target)
    height = image_height(target) if fmt_ else None
    if width and height and height > width and width != PHONE_WIDTH:
        rep.warn(where, n, "image.phone", f"{target.name} is a phone screen (taller than wide) {width} px wide; "
                 f"phone screens are {PHONE_WIDTH} px", folder)
    if fmt_ is None:
        rep.error(where, n, "image.format", f"{target.name} is not a PNG or JPG", folder)
        return
    if width is None:
        rep.error(where, n, "image.format", f"{target.name}: cannot read its width", folder)
    elif width > MAX_WIDTH:
        rep.error(where, n, "image.width", f"{target.name} is {width} px wide; at most {MAX_WIDTH}", folder)
    size = target.stat().st_size
    if size > MAX_BYTES:
        rep.error(where, n, "image.size", f"{target.name} is {size // 1024} KB; at most {MAX_BYTES // 1024} KB", folder)


def check_shots(folder, rep, referenced):
    d = folder / "shots"
    if not d.is_dir():
        return
    for p in sorted(d.rglob("*")):
        if p.is_file() and p.resolve() not in referenced:
            image_rules(p, rep, folder)
            version_name(p.name, rep, folder, p, 1)


# ---------------------------------------------------------------- diagrams

def _txt(o, k):
    return isinstance(o.get(k), str) and bool(o[k].strip())


def shape(kind, d, err):
    """The kind's data, per docs/CONTRACT.md. err(obj, key, message)."""
    def need(o, k, where, opt=False):
        if k not in o:
            if not opt:
                err(o, None, f"{where} needs \"{k}\"")
            return False
        if not _txt(o, k):
            err(o, k, f"{where}: \"{k}\" must be non-empty text")
            return False
        return True

    def lst(o, k, where, nonempty=True):
        v = o.get(k)
        if not isinstance(v, list) or (nonempty and not v):
            err(o, k if k in o else None, f"{where} needs \"{k}\": a non-empty list")
            return []
        return v

    def obj(v, parent, idx, where):
        if not isinstance(v, dict):
            err(parent, idx, f"{where} must be an object")
            return False
        return True

    if kind == "sitemap":
        def node(t, parent, key, where):
            if not obj(t, parent, key, where):
                return
            need(t, "label", where)
            need(t, "note", where, opt=True)
            if "state" in t and t["state"] not in ("live", "planned", "cut"):
                err(t, "state", f"{where}: state {t['state']!r} is not live, planned or cut")
            if "children" in t:
                if not isinstance(t["children"], list):
                    err(t, "children", f"{where}: children must be a list")
                else:
                    for n, c in enumerate(t["children"]):
                        node(c, t["children"], n, f"{where} > {t.get('label', '?')}[{n}]")
        if "root" not in d:
            err(d, None, "a sitemap needs \"root\"")
        else:
            node(d["root"], d, "root", "root")
    elif kind == "decision":
        def node(t, parent, key, where):
            if not obj(t, parent, key, where):
                return
            if "end" in t:
                need(t, "end", where)
                need(t, "note", where, opt=True)
                return
            if not need(t, "ask", where):
                return
            for k in ("yes", "no"):
                if k not in t:
                    err(t, None, f"{where}: the question needs a \"{k}\" branch")
                else:
                    node(t[k], t, k, f"{where}.{k}")
        if "tree" not in d:
            err(d, None, "a decision needs \"tree\"")
        else:
            node(d["tree"], d, "tree", "tree")
    elif kind == "loop":
        for n, r in enumerate(lst(d, "roles", "a loop")):
            if obj(r, d["roles"], n, f"roles[{n}]"):
                need(r, "who", f"roles[{n}]")
                need(r, "job", f"roles[{n}]")
    elif kind == "flow":
        for n, s in enumerate(lst(d, "steps", "a flow")):
            if obj(s, d["steps"], n, f"steps[{n}]"):
                need(s, "label", f"steps[{n}]")
                need(s, "note", f"steps[{n}]", opt=True)
                if "branches" in s:
                    for m, b in enumerate(lst(s, "branches", f"steps[{n}]")):
                        if obj(b, s["branches"], m, f"steps[{n}].branches[{m}]"):
                            need(b, "label", f"steps[{n}].branches[{m}]")
    elif kind == "system":
        ids = set()
        for n, lane in enumerate(lst(d, "lanes", "a system")):
            if obj(lane, d["lanes"], n, f"lanes[{n}]"):
                need(lane, "name", f"lanes[{n}]")
                for m, nd in enumerate(lst(lane, "nodes", f"lanes[{n}]")):
                    if obj(nd, lane["nodes"], m, f"lanes[{n}].nodes[{m}]"):
                        need(nd, "id", f"lanes[{n}].nodes[{m}]") and ids.add(nd["id"])
                        need(nd, "label", f"lanes[{n}].nodes[{m}]")
        for n, e in enumerate(lst(d, "edges", "a system", nonempty=False)):
            if obj(e, d["edges"], n, f"edges[{n}]"):
                for k in ("from", "to"):
                    if need(e, k, f"edges[{n}]") and e[k] not in ids:
                        err(e, k, f"edges[{n}].{k} names {e[k]!r}, which is no node id")
    elif kind == "states":
        ids = set()
        for n, s in enumerate(lst(d, "states", "a states diagram")):
            if obj(s, d["states"], n, f"states[{n}]"):
                need(s, "id", f"states[{n}]") and ids.add(s["id"])
                need(s, "label", f"states[{n}]")
        for n, mv in enumerate(lst(d, "moves", "a states diagram", nonempty=False)):
            if obj(mv, d["moves"], n, f"moves[{n}]"):
                for k in ("from", "to"):
                    if need(mv, k, f"moves[{n}]") and mv[k] not in ids:
                        err(mv, k, f"moves[{n}].{k} names {mv[k]!r}, which is no state id")
                need(mv, "on", f"moves[{n}]")
    elif kind == "timeline":
        for n, ev in enumerate(lst(d, "events", "a timeline")):
            if obj(ev, d["events"], n, f"events[{n}]"):
                need(ev, "at", f"events[{n}]")
                need(ev, "text", f"events[{n}]")
    elif kind == "compare":
        for n, r in enumerate(lst(d, "rows", "a compare")):
            if obj(r, d["rows"], n, f"rows[{n}]"):
                need(r, "label", f"rows[{n}]")
                v = r.get("value")
                if isinstance(v, bool) or not isinstance(v, (int, float, str)) or (isinstance(v, str) and not v.strip()):
                    err(r, "value" if "value" in r else None, f"rows[{n}] needs a \"value\": a number or text")
    elif kind == "layers":
        for n, g in enumerate(lst(d, "groups", "a layers diagram")):
            if obj(g, d["groups"], n, f"groups[{n}]"):
                need(g, "name", f"groups[{n}]")
                for m, x in enumerate(lst(g, "layers", f"groups[{n}]")):
                    obj(x, g["layers"], m, f"groups[{n}].layers[{m}]") and need(x, "label", f"groups[{n}].layers[{m}]")


def viz_module():
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    try:
        return importlib.import_module("viz")
    except Exception:
        return None


def check_diagrams(folder, rep, viz, case=True):
    d = folder / "diagrams"
    files = sorted(d.glob("*.json")) if d.is_dir() else []
    kinds = {}
    for f in files:
        text = read_text(f)
        try:
            data = jparse(text)
        except ValueError as e:
            m = re.match(r"line (\d+): (.*)", str(e))
            rep.error(f, int(m.group(1)) if m else 1, "diagram.parse", f"not valid JSON: {m.group(2) if m else e}",
                      folder)
            kinds[f.stem] = None  # reported above; not reported again as missing
            continue
        if not isinstance(data, dict):
            rep.error(f, 1, "diagram.parse", "a diagram is a JSON object", folder)
            continue
        kind = data.get("kind")
        kinds[f.stem] = kind
        ok = True
        for key, rule in (("caption", "diagram.caption"), ("source", "diagram.source")):
            if not _txt(data, key):
                rep.error(f, jline(data, key), rule, f"no {key}: every diagram has a caption and a source line",
                          folder)
                ok = False
        if kind not in KINDS:
            rep.error(f, jline(data, "kind"), "diagram.kind", f"kind {kind!r} is not one of {', '.join(KINDS)}",
                      folder)
            continue
        before = len(rep.errors(folder))
        shape(kind, data, lambda o, k, msg: rep.error(f, jline(o, k), "diagram.shape", msg, folder))
        for path, s in all_strings(data):
            for m in URL.finditer(s):
                if m.group(1).lower() != "https":
                    rep.error(f, 1 + text[:max(text.find(m.group(0)), 0)].count("\n"), "link.https",
                              f"{m.group(0)!r}; every link is https", folder)
        if ok and len(rep.errors(folder)) == before and viz is not None:
            try:
                viz.render(f.stem, json.loads(text))
            except ValueError as e:
                rep.error(f, 1, "diagram.draw", f"tools/viz.py cannot draw it: {e}", folder)
            else:
                if f.stem == "loop" and kind == "loop":
                    check_chain(f, data, rep, folder, viz)
    if not case:   # the record of a page (row STACK): no loop is asked of it
        return
    unread = {k for k, v in kinds.items() if v is None}
    # row T2a: the loop is the one required diagram
    if kinds.get("loop") != "loop" and "loop" not in unread:
        rep.error(d / "loop.json", 1, "diagram.loop", "every folder has a loop named loop (diagrams/loop.json)"
                  if "loop" not in kinds else f"diagrams/loop.json is a {kinds['loop']!r}; it must be a loop", folder)
    if "ia" in kinds and kinds["ia"] not in ("sitemap", None):
        rep.error(d / "ia.json", 1, "diagram.ia", f"diagrams/ia.json is a {kinds['ia']!r}; it must be a sitemap",
                  folder)


def check_chain(f, data, rep, folder, viz):
    """Row R6: the loop's names as a chain (viz.chain_draw) viz.BRIEF_W units wide are at most viz.CHAIN_MAX_H units
    tall, measured against the folder, so a folder whose roles are too long or too many fails its own check."""
    names = [r["who"] for r in data["roles"]]
    _, h, _ = viz.chain_draw(names, viz.BRIEF_W)
    if h > viz.CHAIN_MAX_H + 0.05:
        rep.error(f, jline(data, "roles"), "diagram.chain",
                  f"the chain of the loop's {len(names)} roles is {h:.1f} units tall at {viz.BRIEF_W} wide, "
                  f"over {viz.CHAIN_MAX_H}: shorten the roles' who or draw fewer roles", folder)


# ---------------------------------------------------------------- cleared

def check_cleared(folder, case, lines, md, rep):
    f = folder / "case.toml"
    cleared = case.get("cleared")
    people = cleared.get("people") if isinstance(cleared, dict) else None
    if not isinstance(people, list):
        return
    if not all(isinstance(p, str) and p.strip() for p in people):
        rep.error(f, line_of(lines, "cleared.people"), "cleared.type", "[cleared].people is a list of names (text)",
                  folder)
        return
    names = {p.strip().lower() for p in people}

    def cleared_name(who):
        w = who.strip().lower()
        return w in PEDRO or w in names or any(w.startswith(n) or n.startswith(w) for n in names)

    mdf = folder / "case.md"
    for n, line, fenced, _ in md_lines(md):
        m = None if fenced else re.match(r"^\s*>\s*(?:--|—|–)\s*([^,]+)", line)
        if m and not cleared_name(m.group(1)):
            rep.error(mdf, n, "cleared.quote", f"a quote is attributed to {m.group(1).strip()!r}, who is not in "
                      "[cleared].people", folder)
        for cm in ([] if fenced else CITED.finditer(line)):
            if not cleared_name(cm.group(1)):
                rep.warn(mdf, n, "cleared.cited", f"{cm.group(0)!r} names a person not in [cleared].people", folder)
    corpus = (md + "\n" + "\n".join(s for p, s in all_strings(case) if not p.startswith("cleared"))).lower()
    for p in people:
        if not term_re(p).search(corpus):
            rep.warn(f, line_of(lines, "cleared.people"), "cleared.unused",
                     f"{p!r} is cleared but named nowhere in the folder", folder)


# ---------------------------------------------------------------- entry points

def folder_id(folder):
    """The project id a folder stands for: its name, or <id> for the staging name tools/fetch.py uses
    (content/.<id>.new) while it checks a fetched folder before the swap."""
    m = re.fullmatch(r"\.(.+)\.new", folder.name)
    return m.group(1) if m else folder.name


# ---------------------------------------------------------------- the record (step E4)

GATE_DIR = TOOLS / "vendor" / "narrative"
# keys of case.toml that are the folder's own dates, not claims of the project's record
GATE_OWN_KEYS = {"reviewed", "updated"}
# keys of a diagram that are not words of the case: the type, and ids that join boxes (`source` is printed on pages)
GATE_DIAGRAM_SKIP = {"kind", "id", "from", "to", "state"}
GATE_FINDING = re.compile(r"^(.*?):(\d+): ((?:url|date|quote|number|name) not found: .*)$", re.S)


def fact_gate(gate_dir=None):
    """The pinned fact gate as a module. Raises when a copy differs from PIN.toml: a changed gate checks nothing."""
    gate_dir = pathlib.Path(gate_dir or GATE_DIR)
    pin = tomllib.loads((gate_dir / "PIN.toml").read_text(encoding="utf-8"))
    for name, want in pin["sha256"].items():
        if hashlib.sha256((gate_dir / name).read_bytes()).hexdigest() != want:
            raise RuntimeError(f"{name} of the fact gate differs from its sha256 in PIN.toml")
    if str(gate_dir) not in sys.path:
        sys.path.insert(0, str(gate_dir))
    gate = importlib.import_module("factgate")
    gate.TOML_META_KEYS.update(GATE_OWN_KEYS)
    return gate


def parsed_texts(value, skip):
    """Every line of text, number and date of a parsed diagram or ledger row, keys in `skip` left out."""
    if isinstance(value, dict):
        for k, v in value.items():
            if k not in skip:
                yield from parsed_texts(v, skip)
    elif isinstance(value, list):
        for v in value:
            yield from parsed_texts(v, skip)
    elif isinstance(value, str):
        yield from value.splitlines()   # one line at a time, as the gate reads a file
    elif isinstance(value, (int, float, datetime.date, datetime.time)) and not isinstance(value, bool):
        yield str(value)


def check_ledger_denylist(folder, rep):
    """The denylist reads ledger.jsonl's bytes; a term written with a JSON escape is plain only once a row is parsed."""
    ledger = folder / "ledger.jsonl"
    if not ledger.is_file():
        return
    for n, row in enumerate(read_text(ledger).split("\n"), 1):
        try:
            plain = " ".join(parsed_texts(json.loads(row), skip=()))
        except ValueError:
            continue   # ledger.gate says so
        for _, term in scan_text(plain, rep.terms):
            if not scan_text(row, [term]):   # the bytes' own scan has already named it otherwise
                rep.error(ledger, n, "denylist", f"holds a term of the denylist ({term.source} line {term.line})",
                          folder)


def check_ledger(folder, rep):
    ledger, allow_f = folder / "ledger.jsonl", folder / "facts-allow.txt"
    if not ledger.is_file():
        rep.warn(folder / "case.toml", 1, "ledger.missing",
                 "no ledger.jsonl: no number, date, name or quote is checked against a record", folder)
        return
    try:
        gate = fact_gate()
        allow_path = allow_f if allow_f.is_file() else None
        texts = [p for p in (folder / "case.toml", folder / "case.md", folder / PAGE_FILE, folder / BLOG_FILE) if p.is_file()]
        if (folder / BLOG_FILE).is_file():
            texts += sorted(folder.glob("*.md"))
        # a staged .<id>.new is in no commit: the text it replaces is content/<id>/'s, for the dropped-number warning
        old = folder.parent / folder_id(folder)
        previous = [old / p.name for p in texts if (old / p.name).is_file()] if old.name != folder.name else []
        failures, warnings = gate.check_texts(ledger, texts, allow_path, previous)
        index, allow = gate.load_ledger(ledger), gate.load_allowlist(allow_path)
        # (file, its bytes as text, its values): the diagrams are JSON, which the gate does not read by itself
        parsed = []
        for f in sorted((folder / "diagrams").glob("*.json")) if (folder / "diagrams").is_dir() else []:
            raw = read_text(f)
            try:
                parsed.append((f, raw, parsed_texts(json.loads(raw), GATE_DIAGRAM_SKIP)))
            except ValueError:
                continue   # diagram.parse says so
        said = {(m.group(1), m.group(3)) for m in map(GATE_FINDING.match, failures) if m}
        for f, raw, values in parsed:
            for text in values:
                found = gate.extract.extract_all(text)
                for kind in ("url", "date", "quote", "number", "name"):
                    for item in found[kind]:
                        message = f"{kind} not found: {item.raw}"
                        if (str(f), message) in said or gate.item_in_ledger(item, index, allow):
                            continue
                        at = raw.find(json.dumps(text, ensure_ascii=False)[1:-1])
                        if at < 0:
                            at = raw.find(item.raw)
                        line = raw.count("\n", 0, at) + 1 if at >= 0 else 1
                        said.add((str(f), message))
                        failures.append(f"{f}:{line}: {message}")
    except Exception as e:  # no gate, no pass
        rep.error(ledger, 1, "ledger.gate", f"the fact gate could not run ({type(e).__name__}: {e})", folder)
        return
    for finding in failures:
        m = GATE_FINDING.match(finding)
        path, line, message = (m.group(1), int(m.group(2)), m.group(3)) if m else (folder, 1, finding)
        rep.error(path, line, "ledger.fact", f"{message} (not in ledger.jsonl or facts-allow.txt)", folder)
    for w in warnings:
        rep.warn(texts[0], 1, "ledger.fact", w.removeprefix("WARNING: "), folder)


PAGE_FILE = "page.toml"   # row STACK: the record of a page that is no project (docs/CONTRACT.md, "The record of a page")


def check_page(folder, rep, sources, viz):
    """A folder with page.toml and no case.toml: the texts of one page, each held to its ledger as a case's are."""
    f = folder / PAGE_FILE
    text = read_text(f)
    lines = toml_lines(text)
    try:
        page = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        m = re.search(r"line (\d+)", str(e))
        rep.error(f, int(m.group(1)) if m else 1, "toml.parse", f"{PAGE_FILE} does not parse: {e}", folder)
        return rep

    def ask(o, key, path):
        if not _txt(o, key):
            rep.error(f, line_of(lines, path), "page.shape", f"`{path}` needs `{key}`: non-empty text", folder)

    for key in ("title", "summary", "opening"):
        ask(page, key, key)
    parts = page.get("part")
    if not isinstance(parts, list) or not parts:
        rep.error(f, 1, "page.shape", "at least one [[part]]", folder)
        parts = []
    for n, part in enumerate(parts):
        at = f"part[{n}]"
        ask(part, "id", at), ask(part, "title", at)
        for list_, keys in (("facts", ("label", "source")), ("folds", ("title", "text", "source")), ("numbers", ("value", "text", "source"))):
            for k, x in enumerate(part.get(list_, [])):
                for key in keys:
                    ask(x, key, f"{at}.{list_}[{k}]")
                if list_ == "facts" and not _txt(x, "text") and not x.get("projects"):
                    rep.error(f, line_of(lines, f"{at}.facts[{k}]"), "page.shape", f"`{at}.facts[{k}]` has a text, projects or both", folder)
                for pid in x.get("projects", []):
                    if sources is not None and pid not in sources | {"site"}:
                        rep.error(f, line_of(lines, f"{at}.facts[{k}]"), "page.project", f"{pid!r} is no id of sources.toml", folder)
        for key in ("lead", "note"):
            if key in part:
                ask(part, key, at)
        for k, stage in enumerate(part.get("stages", [])):   # the line of the work: each stage with its tools
            for key in ("id", "title", "does", "hands", "source"):
                ask(stage, key, f"{at}.stages[{k}]")
            if not stage.get("tools"):
                rep.error(f, line_of(lines, f"{at}.stages[{k}]"), "page.shape", f"`{at}.stages[{k}]` has no tools", folder)
            for m, tool in enumerate(stage.get("tools", [])):
                for key in ("name", "use", "where", "why", "source"):
                    ask(tool, key, f"{at}.stages[{k}].tools[{m}]")
        if "drawing" in part and not (folder / "diagrams" / f"{part['drawing']}.json").is_file():
            rep.error(f, line_of(lines, at), "page.shape", f"diagrams/{part['drawing']}.json does not exist", folder)
    for path, s in all_strings(page):
        words_ = [m.group(0) for m in TONE.finditer(s)] if not path.endswith(".source") else []
        if words_:
            rep.warn(f, line_of(lines, path), "tone.words", f"`{path}` says {', '.join(words_)} (docs/TONE.md)", folder)
        for m in URL.finditer(s):
            if m.group(1).lower() != "https":
                rep.error(f, line_of(lines, path), "link.https", f"`{path}` links {m.group(0)!r}; every link is https", folder)
    check_diagrams(folder, rep, viz, case=False)
    if not (folder / "ledger.jsonl").is_file():
        rep.error(f, 1, "ledger.missing", "no ledger.jsonl: a page's texts are held to one", folder)
        return rep
    check_ledger_denylist(folder, rep)
    check_ledger(folder, rep)
    return rep


BLOG_FILE = "blog.toml"   # row PF-BLOG: the posts of /blog/ (docs/CONTRACT.md, "The blog")


def check_blog(folder, rep):
    """A folder with blog.toml: each post has its keys and its text, each text has its post, and all of it is held to ledger.jsonl."""
    f = folder / BLOG_FILE
    text = read_text(f)
    lines = toml_lines(text)
    try:
        blog = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        m = re.search(r"line (\d+)", str(e))
        rep.error(f, int(m.group(1)) if m else 1, "toml.parse", f"{BLOG_FILE} does not parse: {e}", folder)
        return rep
    for key in ("title", "summary"):
        if not _txt(blog, key):
            rep.error(f, line_of(lines, key), "blog.shape", f"`{key}` is missing: non-empty text", folder)
    posts = blog.get("post")
    if not isinstance(posts, list) or not posts:
        rep.error(f, 1, "blog.shape", "at least one [[post]]", folder)
        posts = []
    ids, referenced = [], set()
    for n, x in enumerate(posts):
        at = f"post[{n}]"
        for key in ("id", "title", "summary"):
            if not _txt(x, key):
                rep.error(f, line_of(lines, at), "blog.shape", f"`{at}` needs `{key}`: non-empty text", folder)
        if not type_ok(x.get("date"), DATE):
            rep.error(f, line_of(lines, at), "blog.shape", f"`{at}` needs `date`: a date", folder)
        pid = str(x.get("id", ""))
        ids.append(pid)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", pid) or ids.count(pid) > 1:
            rep.error(f, line_of(lines, at), "blog.shape", f"`{at}.id` is {pid!r}: small letters, digits and hyphens, and each id once", folder)
        elif not (folder / f"{pid}.md").is_file():
            rep.error(f, line_of(lines, at), "blog.shape", f"{pid}.md does not exist", folder)
    for md in sorted(folder.glob("*.md")):
        if md.stem not in ids:
            rep.error(md, 1, "blog.shape", "no [[post]] has this text", folder)
        for n, line, fenced, _ in md_lines(read_text(md)):
            if fenced:
                continue
            referenced.update((folder / m.group(2)).resolve() for m in IMAGE.finditer(line))
            if words_ := [m.group(0) for m in TONE.finditer(line)]:
                rep.warn(md, n, "tone.words", f"says {', '.join(words_)} (docs/TONE.md)", folder)
            for m in URL.finditer(line):
                if m.group(1).lower() != "https":
                    rep.error(md, n, "link.https", f"links {m.group(0)!r}; every link is https", folder)
    for shot in sorted(referenced):
        if not shot.is_file():
            rep.error(f, 1, "shots.missing", f"a post shows {shot.name}, which is not in shots/", folder)
    check_shots(folder, rep, referenced)
    if not (folder / "ledger.jsonl").is_file():
        rep.error(f, 1, "ledger.missing", "no ledger.jsonl: a post is held to one", folder)
        return rep
    check_ledger_denylist(folder, rep)
    check_ledger(folder, rep)
    return rep


PROJECT_TEXT = 4.5   # to one: the captions of the screens and the last word on their ground. The last word is large, so 3 is the least it may ever have
PROJECT_CONTRAST = {"esc": 2.6, "wado-ryu": 4.0}   # white on the lightest colour of a gradient: 2.67 and 4.03 on 31 December 2026, in the drawing that
#                                                    Pedro said yes to. It is a warning at each run; no other page and no lower number gets in


def check_pages(folder, rep, sources):
    """content/pages/ (row PF-37): each page has its shape, each screen its page, and what stands on a colour can be read."""
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import contrast
    import project
    files, shown_ = sorted(folder.glob("*.toml")), set()
    if project.FOLDER in (sources or ()):
        rep.error(files[0] if files else folder, 1, "project.source", f"sources.toml has a source {project.FOLDER!r}: a fetch would write over the pages of the projects", folder)
    if not files:
        rep.error(folder, 1, "project.shape", "no page: at least one <id>.toml", folder)
    for f in files:
        text = read_text(f)
        lines = toml_lines(text)
        try:
            page = tomllib.loads(text)
        except tomllib.TOMLDecodeError as e:
            m = re.search(r"line (\d+)", str(e))
            rep.error(f, int(m.group(1)) if m else 1, "toml.parse", f"{f.name} does not parse: {e}", folder)
            continue
        for path, s in all_strings(page):
            if words_ := [m.group(0) for m in TONE.finditer(s)]:
                rep.warn(f, line_of(lines, path), "tone.words", f"`{path}` says {', '.join(words_)} (docs/TONE.md)", folder)
            for m in URL.finditer(s):
                if m.group(1).lower() != "https":
                    rep.error(f, line_of(lines, path), "link.https", f"`{path}` links {m.group(0)!r}; every link is https", folder)
        bad = project.faults(page, folder, {x.stem for x in files})
        for fault in bad:
            rep.error(f, line_of(lines, re.match(r"[\w.\[\]]*", fault).group(0)), "project.shape", fault, folder)
        if bad and not any("does not exist" in x or x.startswith("no page") for x in bad):
            continue   # its shape is wrong: what follows cannot be read
        shown_ |= set(project.shots_of(page))
        ink = {"dark": "#161614", "light": "#ffffff"}[page["ink"]]
        least, colour = min((contrast.ratio(ink, c), c) for c in project.grounds({**page, "id": f.stem}))
        if least < PROJECT_TEXT:
            known = PROJECT_CONTRAST.get(f.stem)
            (rep.warn if known and least >= known else rep.error)(f, line_of(lines, "ink"), "project.contrast",
                                                                  f"{page['ink']} letters on {colour} have {least:.2f} to 1; at least {PROJECT_TEXT}", folder)
    for p in sorted((folder / "shots").rglob("*")) if (folder / "shots").is_dir() else []:
        if not p.is_file():
            continue
        small, (kind, width) = p.parent.name == "small", image_info(p)
        if p.stem not in shown_:
            rep.error(p, 1, "project.shots", f"no page shows {p.name}", folder)
        elif kind != "jpg" or p.suffix != ".jpg" or not width or p.stat().st_size > MAX_BYTES:
            rep.error(p, 1, "project.shots", f"{p.name} is not a .jpg of at most {MAX_BYTES // 1024} KB", folder)
        elif width != project.SMALL if small else width > PROJECT_WIDTH:
            rep.error(p, 1, "project.shots", f"{p.name} is {width} px wide, not {project.SMALL if small else PROJECT_WIDTH}", folder)
        elif small and (big := p.parent.parent / p.name).is_file() and abs(image_height(p) - image_height(big) * width / image_info(big)[1]) > 1:
            rep.error(p, 1, "project.shots", f"{p.name} has another shape than its large one: python3 tools/project.py --shots", folder)
    return rep


PROJECT_WIDTH = 640   # px: the most that a screen of a page is wide


def check_folder(folder, rep=None, denylist=None, sources=None, root=ROOT, viz=True, fid=None):
    """Check one folder. Returns the report. sources: a set of ids, or None to skip the id.source rule.
    fid: the project id, when the folder's name is not it (default folder_id(folder))."""
    folder = pathlib.Path(folder)
    fid = fid or folder_id(folder)
    terms = load_denylist(denylist or (pathlib.Path(root) / "denylist.txt"))
    rep = rep or Report(terms)
    rep.terms = list(dict.fromkeys(rep.terms + terms))
    try:
        return _check_folder(folder, rep, terms, sources, root, viz, fid)
    except Exception as e:  # a folder this script cannot read is a failing folder, never a stopped run
        rep.error(folder, 1, "check.crash", f"tools/check.py stopped on this folder ({type(e).__name__}); "
                  "it fails until the cause is fixed", folder)
        return rep


def _check_folder(folder, rep, terms, sources, root, viz, fid):
    viz = viz_module() if viz is True else (viz or None)
    toml_f, md_f = folder / "case.toml", folder / "case.md"

    for p in sorted(folder.rglob("*")):
        if p.is_file():
            scan_file(p, terms, rep, folder)
    scan_names(folder, terms, rep, folder)

    if (folder / PAGE_FILE).is_file() and not toml_f.exists():
        return check_page(folder, rep, sources, viz)
    if (folder / BLOG_FILE).is_file() and not toml_f.exists():
        return check_blog(folder, rep)
    if fid == "pages" and not toml_f.exists():   # project.FOLDER
        return check_pages(folder, rep, sources)
    if not toml_f.exists():
        if md_f.exists() or (folder / "diagrams").exists() or (folder / "shots").exists():
            rep.error(toml_f, 1, "toml.required", "the folder has a case study but no case.toml", folder)
        return rep  # facts only (no case study yet): nothing else to check
    text = read_text(toml_f)
    lines = toml_lines(text)
    try:
        case = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        m = re.search(r"line (\d+)", str(e))
        rep.error(toml_f, int(m.group(1)) if m else 1, "toml.parse", f"case.toml does not parse: {e}", folder)
        return rep
    if old_shape(case):   # row LR1: one line that says what to do, not a finding for every rule it breaks
        rep.error(toml_f, 1, "shape.old", OLD_SHAPE, folder)
        return rep
    check_toml(folder, case, lines, rep, sources, accents(root), fid)
    check_links_toml(folder, case, lines, rep)

    md = ""
    if md_f.exists():
        md = check_md(folder, rep)
    else:
        rep.error(md_f, 1, "md.missing", "case.md is missing", folder)
    referenced = set()
    for _, line, fenced, _ in md_lines(md):
        if not fenced:
            for m in IMAGE.finditer(line):
                referenced.add((folder / m.group(2)).resolve())
    check_shots(folder, rep, referenced)
    check_diagrams(folder, rep, viz)
    check_cleared(folder, case, lines, md, rep)
    check_ledger_denylist(folder, rep)
    check_ledger(folder, rep)
    return rep


def opening(s):
    """The first two words of s, case folded and the apostrophe's form ignored ("I’ve" is "i've"); NFC first, so a
    composed and a decomposed accent are the same letter (before the split too: a lone combining mark is no word
    character, so "Cafe\u0301" would split in two)."""
    s = unicodedata.normalize("NFC", s)
    return tuple(unicodedata.normalize("NFC", w).replace("’", "'").casefold() for w in words(s)[:2])


def check_openings(folders, rep):
    """why.opening: across the folders, no two `why` begin with the same two words. The finding is a warning on the
    later folder's `why` line (folders in the order given), naming the earlier folder. A folder with no readable
    case.toml or no `why` is skipped: its own check reports that. A folder named twice is compared once, never
    with itself."""
    first, seen = {}, set()
    for folder in folders:
        folder = pathlib.Path(folder)
        if folder.resolve() in seen:
            continue
        seen.add(folder.resolve())
        f = folder / "case.toml"
        try:
            text = read_text(f)
            why = tomllib.loads(text).get("why")
        except (OSError, tomllib.TOMLDecodeError, UnicodeDecodeError):
            continue
        if not isinstance(why, str) or len(words(why)) < 2 or why_pending(why):
            continue
        key = opening(why)
        if key in first:
            rep.warn(f, line_of(toml_lines(text), "why"), "why.opening",
                     f"why begins with {' '.join(words(why)[:2])!r}, as {folder_id(first[key])}'s does: no two "
                     "passages open the same way (docs/NARRATIVE.md, rule 5)", folder)
        else:
            first[key] = folder
    return rep


def source_ids(path):
    path = pathlib.Path(path)
    if not path.exists():
        return set()
    return {s.get("id") for s in tomllib.loads(path.read_text(encoding="utf-8")).get("source", [])}


SITE_TEXT = {".html", ".htm", ".css", ".js", ".json", ".svg", ".txt", ".xml", ".md", ".webmanifest", ".map", ""}


def check_site(site, rep=None, denylist=None, root=ROOT, site_toml=None):
    """Every file of the built site: no denylisted term. Employer entries are not applied under site/cv/. Every page:
    the folds of row R8 (check_folds: site.figures, site.target)."""
    site = pathlib.Path(site)
    terms = load_denylist(denylist or (pathlib.Path(root) / "denylist.txt"))
    rep = rep or Report(terms)
    rep.terms = list(dict.fromkeys(rep.terms + terms))
    employer_conflict(site_toml or pathlib.Path(root) / "site.toml", terms, rep, site)
    if not site.is_dir():
        rep.error(site, 1, "site.missing", "the built site does not exist; run tools/build.py first", site)
        return rep
    cv = lambda rel, t: t.employer and rel and rel[0] == "cv"
    for p in sorted(site.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(site).parts
        use = [t for t in terms if not cv(rel, t)]
        if p.suffix.lower() in (".woff", ".woff2", ".ttf", ".otf"):
            continue  # font files: glyph names, not published text
        scan_file(p, use, rep, site, html_too=p.suffix.lower() in (".html", ".htm", ".svg", ".xml"), strict=False)
    scan_names(site, terms, rep, site, exempt=cv)
    check_folds(site, rep)
    check_library(site, rep)
    return rep


def check_library(site, rep, public=None):
    """site.library and site.hidden: the documentation of armory and the addresses that it had here (row AM-12; tools/library.py). `public`:
    site.toml [library] (row PF-10). Public, a page must lead to its site and each old address must be there; a file that names an old one is a warning, and an error when it is not public."""
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import library
    public = library.is_public() if public is None else public
    there, new = (site / library.FOLDER).is_dir(), tomllib.loads(library.SITE.read_text(encoding="utf-8")).get("library", {}).get("site", "")
    if there and not public:
        rep.error(site / library.FOLDER, 1, "site.library", "is there, and site.toml [library] says that it is not public", site)
    if public and not there and library.leads(site, new):   # a site that leads nowhere (a test's) needs no folder
        rep.error(site / library.FOLDER, 1, "site.library", "is not there: the old addresses of the documentation give a dead page", site)
    if there and public:
        for fault in library.faults(site):
            rep.error(site / library.FOLDER, 1, "site.library", fault, site)
        if not library.leads(site, new):
            rep.error(site / library.FOLDER, 1, "site.library", f"no page leads to {new}", site)
    for f, line in library.named(site):
        # public, the old address still leads on, so a project's text that names it must not stop the daily deploy; tests/test_library.py holds that none does
        (rep.warn if public else rep.error)(f, line, "site.hidden", f"names {library.FOLDER}/, an old address: a link goes to site.toml [library].site", site)


# ---------------------------------------------------------------- the built pages' folds (row R8)

class Node:
    __slots__ = ("tag", "attrs", "line", "parent", "kids", "text")

    def __init__(self, tag, attrs, line, parent):
        self.tag, self.attrs, self.line, self.parent, self.kids, self.text = tag, attrs, line, parent, [], []

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def ancestors(self):
        a = self.parent
        while a is not None:
            yield a
            a = a.parent

    def walk(self):
        yield self
        for k in self.kids:
            if isinstance(k, Node):
                yield from k.walk()

    def texts(self):
        """The text nodes under this node, in order, leaving out script, style and an SVG's title and desc."""
        out = []
        for k in self.kids:
            if isinstance(k, str):
                out.append(k)
            elif k.tag not in ("script", "style", "title", "desc"):
                out += k.texts()
        return out


class Tree(html.parser.HTMLParser):
    """A built page as a tree of Nodes, each with the line it starts on."""
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr",
            "path", "rect", "circle", "line", "polyline", "polygon", "stop", "use"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, 1, None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, dict(attrs), self.getpos()[0], self.cur)
        self.cur.kids.append(n)
        if tag not in self.VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, dict(attrs), self.getpos()[0], self.cur))

    def handle_endtag(self, tag):
        for a in [self.cur, *self.cur.ancestors()]:
            if a.tag == tag:
                self.cur = a.parent or self.root
                return

    def handle_data(self, data):
        self.cur.kids.append(data)


def tree_of(path):
    t = Tree()
    t.feed(read_text(path))
    return t.root


def folded(n):
    """The closed <details> that hides `n`, or None: a <details> without `open` above it, `n` not in its summary."""
    child = n
    for a in n.ancestors():
        if a.tag == "details" and "open" not in a.attrs:
            first = next((k for k in a.kids if isinstance(k, Node)), None)
            if not (first is not None and first.tag == "summary" and (child is first)):
                return a
        child = a
    return None


def norm_text(parts):
    return " ".join(html.unescape(" ".join(parts)).split()).casefold()


def page_url(site, path):
    rel = path.relative_to(site).as_posix()
    return "/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)


def check_folds(site, rep, pages=None):
    """site.figures and site.target on every page of a built site (row R8), but the library's: check_library() has those."""
    import library
    site = pathlib.Path(site)
    files = [f for f in sorted(site.rglob("*.html")) if (site / library.FOLDER) not in f.parents]
    trees = {page_url(site, f): (f, tree_of(f)) for f in files}
    for url, (f, root) in trees.items():
        # what is in a <template> is a look of the switchboard, a pinned file (row PF10): its class names are its own
        nodes = [n for n in root.walk() if not any(a.tag == "template" for a in n.ancestors())]
        # site.figures: a section shows one figure open; the others fold, each summary its figure number
        for sec in (n for n in nodes if n.tag == "section"):
            open_figs = [n for n in sec.walk() if n.tag == "figure" and "diagram" in n.classes() and not folded(n)
                         and not any(a.tag == "svg" for a in n.ancestors())]
            if len(open_figs) > 1:
                names = ", ".join("#" + (x.attrs.get("id") or "?") for x in open_figs)
                rep.error(f, open_figs[1].line, "site.figures", f"section #{sec.attrs.get('id') or '?'} shows "
                          f"{len(open_figs)} figures open ({names}): one shows, the others fold under it in a "
                          "<details> (row R8)", site)
        for d in (n for n in nodes if n.tag == "details" and "fold" in n.classes()):
            first = next((k for k in d.kids if isinstance(k, Node)), None)
            said = norm_text(first.texts()) if first is not None and first.tag == "summary" else ""
            if not re.match(r"fig\. \d+ \S", said):
                rep.error(f, d.line, "site.figures", "a folded figure's summary is its figure number and its "
                          "caption's first sentence (row R8)", site)
        # site.target: every link inside the site lands on something a reader sees
        for a in (n for n in nodes if n.tag == "a" and n.attrs.get("href")):
            href = a.attrs["href"]
            u = urllib.parse.urlsplit(href)
            if u.scheme or u.netloc:
                continue
            target_url = urllib.parse.urljoin(url, u.path) if u.path else url
            if not u.fragment:
                continue
            if target_url not in trees:
                rep.error(f, a.line, "site.target", f"{href} links a page the site does not have", site)
                continue
            tf, troot = trees[target_url]
            hit = next((n for n in troot.walk() if n.attrs.get("id") == u.fragment), None)
            if hit is None:
                rep.error(f, a.line, "site.target", f"{href}: no element has the id {u.fragment!r}", site)
            elif hit.tag == "details" and "fold" in hit.classes():
                rep.error(f, a.line, "site.target", f"{href} targets a folded figure (row R8: a link lands on an "
                          "open figure, or on its section)", site)
            elif folded(hit) is not None or any("hidden" in x.attrs for x in [hit, *hit.ancestors()]):
                why = "a folded figure" if "fold" in (folded(hit) or hit).classes() else "a closed <details>"
                rep.error(f, a.line, "site.target", f"{href} targets {u.fragment!r}, hidden inside {why}: a link "
                          "lands on what a reader sees (row R8)", site)


def employer_conflict(site_toml, terms, rep, site):
    """site.employer: name_employer = true puts the employer on /about/, which an employer entry forbids outside
    /cv/, so --site could never pass. Say so in one line (it still fails)."""
    site_toml = pathlib.Path(site_toml)
    employers = [t for t in terms if t.employer]
    if not employers or not site_toml.is_file():
        return
    try:
        about = tomllib.loads(read_text(site_toml)).get("about", {})
    except tomllib.TOMLDecodeError:
        return  # the build reads site.toml and says what is wrong with it
    if isinstance(about, dict) and about.get("name_employer") is True:
        n = next((i for i, ln in enumerate(read_text(site_toml).split("\n"), 1)
                  if re.match(r"\s*name_employer\s*=", ln)), 1)
        rep.error(site_toml, n, "site.employer", f"name_employer = true, but {employers[0].source} line "
                  f"{employers[0].line} is an employer entry: /about/ names the employer, which that entry forbids "
                  "outside /cv/, so every deploy stops; set name_employer = false or remove the entry (PLAN §7)", site)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folders", nargs="*", help="content folders (default: every folder of content/)")
    ap.add_argument("--site", help="check a built site directory for denylisted terms instead")
    ap.add_argument("--json", action="store_true", help="print one JSON object instead of lines")
    ap.add_argument("--denylist", help="default: denylist.txt at the repo root")
    ap.add_argument("--sources", help="default: sources.toml at the repo root")
    ap.add_argument("--site-toml", help="with --site: the site.toml the build read (default: the repo's)")
    ap.add_argument("--id", help="the project id of the one folder named, when its name is not the id")
    args = ap.parse_args(argv)
    rep = Report()
    checked = []
    if args.site:
        check_site(args.site, rep, args.denylist, site_toml=args.site_toml)
        checked = [pathlib.Path(args.site)]
    else:
        folders = [pathlib.Path(f) for f in args.folders] or sorted(
            p for p in (ROOT / "content").iterdir() if p.is_dir())
        sources = source_ids(args.sources or ROOT / "sources.toml")
        for folder in folders:
            if not folder.is_dir():
                rep.error(folder, 1, "folder.missing", "no such folder", folder)
            else:
                check_folder(folder, rep, args.denylist, sources, fid=args.id if len(folders) == 1 else None)
            checked.append(folder)
        if len(folders) > 1:
            check_openings([f for f in folders if f.is_dir()], rep)
    errs = rep.errors()
    if args.json:
        summary = {}
        for c in checked:
            mine = rep.of(c)
            summary[rep._masked(c)] = {"ok": not any(i["level"] == "error" for i in mine),
                               "errors": sum(i["level"] == "error" for i in mine),
                               "warnings": sum(i["level"] == "warning" for i in mine),
                               "rules": sorted({i["rule"] for i in mine if i["level"] == "error"})}
        print(json.dumps({"ok": not errs, "checked": summary, "findings": rep.items}, indent=2, ensure_ascii=False))
    else:
        for i in rep.items:
            print(fmt(i))
        for c in checked:
            n = len(rep.errors(c))
            w = sum(1 for i in rep.of(c) if i["level"] == "warning")
            print(f"{'ok  ' if not n else 'FAIL'} {shown(rep._masked(c))}: {n} error(s), {w} warning(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
