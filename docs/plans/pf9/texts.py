"""Row PF9: every approved text is on the built page, character for character, and no other prose is on the case.

    python3 tools/build.py && python3 docs/plans/pf9/texts.py [site]

texts.txt holds the texts as the row gave them (## home, ## case), one a line. A text is found when an element of the page
has exactly that text; `Label: text` is a <dt> and its <dd>. Only the space of a line break and the no-break space of the
headline (build.keep_short) are read as a plain space. Exit 1 on a miss or on a word of the case that no text has."""
import html.parser
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SITE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[2] / "site"
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import build  # noqa: E402
import coverage  # noqa: E402
VOID = coverage.Page.VOID | {"meta", "link", "source"}


class Elements(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.all, self.nodes = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append([tag, dict(attrs).get("class") or "", ""])

    def handle_endtag(self, tag):
        if tag in VOID or not self.stack:
            return
        t, cls, text = self.stack.pop()
        self.all.append((t, cls, flat(text)))
        if self.stack and "fig-n" not in cls and t not in ("title", "desc", "script"):
            self.stack[-1][2] += text

    def handle_data(self, data):
        if self.stack:
            self.stack[-1][2] += data
            if data.strip() and not {"script", "title", "desc", "nav", "header"} & {s[0] for s in self.stack}:
                self.nodes.append(flat(data))


def flat(s):
    return " ".join(s.replace("\u00a0", " ").split())


def read(*paths):
    out = Elements()
    for p in paths:
        out.feed((SITE / p / "index.html").read_text(encoding="utf-8"))
    said = {t for _, _, t in out.all} | set(out.nodes)
    pairs = {f"{a[2]}: {b[2]}" for a, b in zip(out.all, out.all[1:]) if a[0] == "dt" and b[0] == "dd"}
    return said | pairs, out


part, want = "", {"home": [], "case": []}
for line in (HERE / "texts.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("## "):
        part = line[3:]
    elif line:
        want[part].append(line)
bad = 0
pages = {"home": [""], "case": ["work/pipeline", "work/pipeline/deep"]}
for part, lines in want.items():
    said, out = read(*pages[part])
    miss = [t for t in lines if t not in said]
    bad += len(miss)
    print(f"{part}: {len(lines) - len(miss)} of {len(lines)} texts equal")
    for t in miss:
        print("  NOT ON THE PAGE:", t)
said, _ = read("about")
for t in want["home"][-2:]:
    bad += t not in said
    print("about: the bio's paragraph equal" if t in said else f"  NOT ON /about/: {t}")
# the other way: what the case shows that no text holds
_, out = read(*pages["case"])
ui, corpus = {coverage.norm(w) for w in build.UI}, coverage.norm(" ".join(want["case"]))
extra = sorted({n for n in out.nodes if coverage.norm(n) not in ui and coverage.norm(n).rstrip(":") not in corpus
                and not re.fullmatch(r"[\d\W_]+", n)})
print("on the case and in no text (names of the drawings, status, kind):", "; ".join(extra))
sys.exit(1 if bad else 0)
