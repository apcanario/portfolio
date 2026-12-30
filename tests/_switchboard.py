"""The pages of /systems/ (row PF5), without the rest of the site: its terrains take minutes.

    python3 tests/_switchboard.py <folder>     builds them into <folder> (VERIFY_SITE=<folder> npm run verify, pictures)
"""
import contextlib
import io
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import contrast  # noqa: E402
import switchboard  # noqa: E402
import systems  # noqa: E402


def make(out, vendor=None, library=None, public=None):
    """Write theme.css, the fonts, the files of the root, the shots and the pages of /systems/ into `out`; returns the pages' paths."""
    out = pathlib.Path(out).resolve()
    site = build.load_toml(ROOT / "site.toml")
    site["switchboard"] = {**site["switchboard"], "on": True, **({} if library is None else {"library": list(library)})}
    if public is not None:   # row PF-10: [library].public
        site["library"] = {**site["library"], "public": public}
    projects = build.load_projects(ROOT / "content", site)
    out.mkdir(parents=True, exist_ok=True)
    (out / "theme.css").write_text(contrast.theme_css(ROOT), encoding="utf-8")
    shutil.copytree(ROOT / "design" / "fonts", out / "fonts")
    shutil.copytree(ROOT / "design" / "root", out, dirs_exist_ok=True)   # the icons that every page names (row WP-2)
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
