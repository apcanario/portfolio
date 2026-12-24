"""Row PF9b: every approved text stands word for word in its file, and on the built pages.

    python3 docs/plans/pf9b/texts.py [site]            the local texts on the site of this repo
    python3 docs/plans/pf9b/texts.py --all [site]      and the eight projects, on a site built with the folders beside this file

texts.txt: `project | field | text`. On a page only the space of a line break and the no-break space are read as a plain
space. It also asks that what left the home is not there. Exit 1 on a miss."""
import html
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
args = sys.argv[1:]
full = "--all" in args
site = pathlib.Path(next((a for a in args if a != "--all"), ROOT / "site"))
LOCAL = {"home": "index.html", "about": "about/index.html", "cv": "cv/index.html"}
GONE = ("Built for me", "holds my life", 'id="totals"', 'id="pace"', 'id="method"', "product executive")


def flat(s):
    return " ".join(s.replace("\u00a0", " ").split())


def page(name):
    t = (site / name).read_text(encoding="utf-8")
    t = re.sub(r"(?s)<(script|style)\b.*?</\1>", "", t)
    # a block's end is a break, an inline tag is nothing
    return t, flat(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<(?:/?(?:p|li|h\d|div|section|dd|dt)\b[^>]*|br ?/?)>", " ", t))))


def in_file(pid, where):
    d = ROOT / "content" / pid if pid == "brain" else HERE / pid
    if where == "case.md":
        return (d / "case.md").read_text(encoding="utf-8")
    c = tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))
    if where.startswith("decision "):
        return next(x["text"] for x in c["decisions"] if x["title"] == where[9:])
    for k in where.split("."):
        c = c[k]
    return c


bad = n = 0
for row in (HERE / "texts.txt").read_text(encoding="utf-8").splitlines():
    pid, where, text = row.split(" | ", 2)
    seen = []
    if pid not in LOCAL:
        held = in_file(pid, where)
        seen.append(text in held if where == "case.md" else text == held)
    if pid in LOCAL:
        seen.append(text in page(LOCAL[pid])[1])
    elif full or pid == "brain":
        seen.append(any(text in page(f"work/{pid}/{p}index.html")[1] for p in ("", "deep/")))
    n += 1
    if not all(seen):
        bad += 1
        print("MISS", pid, where, seen)
raw, words = page("index.html")
for g in GONE:
    if g in raw or g in words:
        bad += 1
        print("STILL ON THE HOME:", g)
print(f"{n} approved texts, {bad} fault(s)")
sys.exit(bool(bad))
