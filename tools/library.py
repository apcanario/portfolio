"""/systems/library/ (row DOCS-HOST): the documentation site of the component library. site.toml [library] says whether it is
public (row PF-10): then search engines may list it and the site leads to it; else nothing names the address.

The pages are the toolkit's, ui/docs/ of the pin in tools/vendor/ui/PIN.toml: this file calls write_site() of that copy and
writes no page of its own. `python3 tools/build.py` writes the folder after the site is built, while site.toml has
[switchboard] on = true; build.build(), which the tests call, does not.

The hard rule "theme.css is the only stylesheet" has its second named exception here: this folder, whole. What holds it is
docs/check.py of the pin, and not held() of tools/switchboard.py. tools/check.py --site runs it, and named() with it.
"""
import importlib.util
import pathlib
import re
import sys
import tomllib
import urllib.parse

import switchboard

FOLDER = "systems/library"   # to move the site, change this path; verify.spec.ts has it too, and a test holds the two equal
TEXTS = {".html", ".css", ".js", ".json", ".txt", ".xml", ".md", ".svg", ".webmanifest", ".rss", ".atom"}
KEYS = {"public": False, "name": "", "line": "", "home": "", "repo": "", "releases": "", "version": ""}   # site.toml [library]
SITE = pathlib.Path(__file__).resolve().parent.parent / "site.toml"


def conf(site):
    """site.toml [library] over the defaults. Public, each key has a text, for each stands on a page. The switchboard off: there is no
    folder, so nothing is public."""
    table = site.get("library", {})
    if set(table) - set(KEYS):
        raise SystemExit(f"site.toml [library]: unknown key {', '.join(sorted(set(table) - set(KEYS)))}")
    c = {**KEYS, **table}
    if type(c["public"]) is not bool:
        raise SystemExit("site.toml [library].public: true or false")
    c["public"] = c["public"] and switchboard.conf(site)["on"]
    for key in KEYS:
        if c["public"] and key != "public" and not (isinstance(c[key], str) and c[key].strip()):
            raise SystemExit(f"site.toml [library]: public = true, and no {key}")
    for key in ("repo", "releases"):
        if c["public"] and not c[key].startswith("https://"):
            raise SystemExit(f"site.toml [library].{key}: an https address")
    return c


def is_public(path=SITE):
    return conf(tomllib.loads(pathlib.Path(path).read_text(encoding="utf-8")))["public"]


# An example keeps its state in localStorage, and here that is the storage of the whole site: the button of "theme" turned every page dark.
# So each key that an example uses has a name in front. The code that a person reads and copies stays as it is.
APART = """for (const does of ['getItem', 'setItem', 'removeItem']) {
  const real = Storage.prototype[does];
  Storage.prototype[does] = function (key, ...more) { return real.call(this, `example ${key}`, ...more); };
}
"""


def docs(name, vendor=switchboard.VENDOR):
    """docs/<name>.py of the copy. It leaves no name and no path behind."""
    switchboard.check_copy(vendor)
    names, path, keep = (f"library_{name}", "blocks"), list(sys.path), sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(names[0], pathlib.Path(vendor) / "docs" / f"{name}.py")
        module = sys.modules[names[0]] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        sys.path[:], sys.dont_write_bytecode = path, keep
        for n in names:
            sys.modules.pop(n, None)
    return module


def write(out, vendor=switchboard.VENDOR, public=False):
    """The folder in the built site `out`; returns its place. public: no page says noindex. write_site() empties a folder that is there: no look may have this name."""
    folder = pathlib.Path(out) / FOLDER
    if folder.exists():
        raise SystemExit(f"{FOLDER}/ is a page of the site already: the documentation needs another FOLDER (tools/library.py)")
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True   # it loads the board of the copy
    try:
        docs("build", vendor).write_site(pathlib.Path(vendor), folder, found=public)
    finally:
        sys.dont_write_bytecode = keep
    for path in (folder / "js").glob("*.js"):   # what the pages run. try/lib/ is there to be read and copied: it keeps its comments
        path.write_text(switchboard.uncommented(path.read_text(encoding="utf-8")), encoding="utf-8")
    tries = folder / "js" / "try.js"   # the first script of each page in try/
    tries.write_text(APART + tries.read_text(encoding="utf-8"), encoding="utf-8")
    return folder


def faults(site, vendor=switchboard.VENDOR, public=False):
    """What docs/check.py of the pin says of the folder: a line for each fault."""
    return docs("check", vendor).faults((pathlib.Path(site) / FOLDER).resolve(), pathlib.Path(vendor), found=public)


def named(site):
    """[(file, line)]: where the rest of the built site says the address, in a link or in any other text of a page, a script,
    a feed, a sitemap or robots.txt."""
    site, found = pathlib.Path(site), []
    said = re.compile(rf"{re.escape(FOLDER)}\b")
    short = re.compile(rf"""["'`(](?:\.{{0,2}}/)*{re.escape(FOLDER.rsplit("/", 1)[-1])}/""")   # from a page beside it
    for p in sorted(site.rglob("*")):
        rel = p.relative_to(site).as_posix()
        if p.suffix.lower() not in TEXTS or rel.startswith(FOLDER + "/") or not p.is_file():
            continue
        base = "/" + re.sub(r"(^|/)index\.html$", r"\1", rel)
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
            links = re.findall(r"""\b(?:href|src|action|content)=["']([^"']+)["']""", line) if p.suffix == ".html" else ()
            if said.search(line) or short.search(line) or any(
                    urllib.parse.urljoin(base, to).split("#")[0].split("?")[0].strip("/") == FOLDER for to in links):
                found.append((p, n))
    return found
