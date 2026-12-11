"""The site as it stood at commit b1034be (11 Dec 2026), before rows T3a to T3g rewrote every project's folder to the
new shape: seven old-shape folders (tests/fixtures/old/content/) and the site.toml whose habits quote them. Row T4:
the tests of what an old folder renders (the verdict-free old brief, the folded figures, the old coverage rows, the
system and sitemap drawings) run on OLD, a whole copy of the repo with that content and site.toml in place of today's.
build.py still reads an old folder (docs/CONTRACT.md, "The old shape"); these tests are what holds that.

OLD is made once per test process, in a temporary directory removed at exit. The repo's content/ is not touched.
"""
import atexit
import pathlib
import shutil
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "old"
_tmp = tempfile.mkdtemp(prefix="portfolio-old-")
atexit.register(shutil.rmtree, _tmp, True)
OLD = pathlib.Path(_tmp) / "repo"


def _ignore(directory, names):
    d = pathlib.Path(directory)
    skip = {".git", "site", "__pycache__", "node_modules"}
    if d == ROOT:
        skip |= {"content", "site.toml"}
    if d == ROOT / "docs":
        skip.add("archive")
    if d == ROOT / "tests":   # the fixtures only: a second copy of a test module would be imported in its place
        skip |= {n for n in names if n != "fixtures"}
    if d == ROOT / "tests" / "fixtures":
        skip.add("old")
    return [n for n in names if n in skip]


shutil.copytree(ROOT, OLD, ignore=_ignore)
shutil.copytree(FIX / "content", OLD / "content")
shutil.copyfile(FIX / "site.toml", OLD / "site.toml")
shutil.copyfile(FIX / "docs" / "NARRATIVE.md", OLD / "docs" / "NARRATIVE.md")   # the five passages of 29 Nov 2026
OLD_CASES = sorted(d.name for d in (OLD / "content").iterdir() if (d / "case.toml").exists())
OLD_SITE = tomllib.loads((OLD / "site.toml").read_text(encoding="utf-8"))
