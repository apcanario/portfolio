"""The site with every key of row PF4 on: a copy of what the build reads, site.toml with the keys of
fixtures/home/on.toml in the place of its own and without its [method], and the fixture case `pipeline`.

    python3 tests/_home.py <folder> [--quick]     builds it into <folder> (for npm run verify and for pictures)
"""
import pathlib
import re
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "home"
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402

KEYS = ("nav", "featured", "order", "counts")


def no_method(text):
    """site.toml without [method], its parts and its notes (row 113), and without [process], whose opening is a text of that
    case (row HUB): the site then has no /method/ and no /process/, and the case that table names is a case like the
    others, with its two pages."""
    return re.sub(r"(?ms)^\[\[?(?:method|process)(?:\.\w+)?\]\]?\n.*?(?=^\[(?!\[?(?:method|process))|\Z)", "", text)


def on_site(text, edit=None, keys="on.toml"):
    """site.toml's text with the fixture's keys in it (`keys`: on.toml, or off.toml, the home before row PF9). `edit` changes the fixture's own text first."""
    on = (FIX / keys).read_text(encoding="utf-8")
    on = edit(on) if edit else on
    top, table = on.split("[home]\n", 1)
    for k in KEYS:
        text = re.sub(rf"(?m)^{k} = .*\n", "", text)
    text = re.sub(r"(?ms)^\[home\]\n.*?(?=^\[|\Z)", "", text)
    text = no_method(text)
    text = re.sub(r"(?ms)^\[\[?work(?:\.\w+)?\]\]?\n.*?(?=^\[(?!\[?work)|\Z)", "", text)   # row HOME-HUB: these homes have no /work/
    return top + text + "\n[home]\n" + table


def off_site(text):
    return on_site(text, keys="off.toml")


def make_root(tmp, edit=None, pipeline=True):
    root = pathlib.Path(tmp) / "repo"
    for d in ("content", "templates", "design"):
        shutil.copytree(ROOT / d, root / d)
    for f in ("cv.toml", "sources.toml"):
        shutil.copyfile(ROOT / f, root / f)
    text = on_site((ROOT / "site.toml").read_text(encoding="utf-8"), edit)
    (root / "site.toml").write_text(text, encoding="utf-8")
    if pipeline:
        shutil.rmtree(root / "content" / "pipeline", ignore_errors=True)
        shutil.copytree(FIX / "content" / "pipeline", root / "content" / "pipeline")
    return root


def build_on(tmp, out=None, quick=True, **kw):
    """(root, site). `quick`: the home's terrain is the drawing of the repo's own projects. A drawing for one project
    more is a search of some minutes the first time (tools/topo.py), and no test of this row is about it."""
    root = make_root(tmp, **kw)
    out = pathlib.Path(out).resolve() if out else root / "site"
    topo = build.hook("topo")
    real = topo.home_terrain
    if quick:
        site = build.load_toml(ROOT / "site.toml")
        drawing = real(build.terrain_input(build.load_projects(ROOT / "content", site)))
        topo.home_terrain = lambda projects, base="": drawing
    try:
        build.build(root=root, out=out)
    finally:
        topo.home_terrain = real
    return root, out


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        build_on(t, out=sys.argv[1], quick="--quick" in sys.argv)
