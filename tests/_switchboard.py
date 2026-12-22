"""The pages of /systems/ with the switchboard on (row PF5), without the rest of the site: its terrains take minutes.

    python3 tests/_switchboard.py <folder>     builds them into <folder> (VERIFY_SITE=<folder> npm run verify, pictures)
"""
import contextlib
import io
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import contrast  # noqa: E402
import switchboard  # noqa: E402
import systems  # noqa: E402


def many(vendor, n=9):
    """A copy of the pin with `n` looks: ram again under the names of the apps to come. The sums are of no use to it: check_copy is not asked."""
    shutil.copytree(switchboard.VENDOR, vendor, ignore=shutil.ignore_patterns("__pycache__"))
    names = {"groovebox": "grv", "rdr": "rdr", "rlx": "rlx", "rstr": "rstr", "wado-ryu": "wado-ryu", "academy": "academy", "brain": "handbook"}
    for i, (pid, word) in enumerate(list(names.items())[:n - 2]):
        name = f"look{i}"
        shutil.copytree(vendor / "fronts" / "ram", vendor / "fronts" / name)
        shutil.copyfile(vendor / "built" / "ram.css", vendor / "built" / f"{name}.css")
        app = vendor / "fronts" / name / "app.toml"
        app.write_text(f'case = "{pid}"\n' + re.sub(r'(?m)^name = .*', f'name = "{word}"', app.read_text(encoding="utf-8")), encoding="utf-8")
    return vendor


def make(out, vendor=None, library=()):
    """Write theme.css, the fonts, the shots and the pages of /systems/ into `out`; returns the pages' paths."""
    out = pathlib.Path(out).resolve()
    site = build.load_toml(ROOT / "site.toml")
    site["switchboard"] = {"on": True, "library": list(library)}
    projects = build.load_projects(ROOT / "content", site)
    out.mkdir(parents=True, exist_ok=True)
    (out / "theme.css").write_text(contrast.theme_css(ROOT), encoding="utf-8")
    shutil.copytree(ROOT / "design" / "fonts", out / "fonts")
    for p in projects:
        if p["page"] and (p["dir"] / "shots").is_dir():
            shutil.copytree(p["dir"] / "shots", out / "work" / p["id"] / "shots")
    saved = build.NAV
    build.NAV = build.nav_of(site, True)
    try:
        with contextlib.redirect_stderr(io.StringIO()):   # a token file that has no page says so in the build
            entries = systems.load(ROOT, site, projects)
        return switchboard.write(out, ROOT, site, projects, entries, build, systems, **({"vendor": vendor} if vendor else {}))
    finally:
        build.NAV = saved


if __name__ == "__main__":
    for path in make(sys.argv[1]):
        print(path)
