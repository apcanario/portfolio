"""/systems/library/ (row DOCS-HOST): the documentation site of the component library. site.toml [library] says whether it is
public (row PF-10): then the folder is there, search engines may list it and /systems/ leads to it; else there is no folder.

The pages are the toolkit's, of the pin in tools/vendor/ui/PIN.toml: product() calls ui/product/build.py of that copy, and this file
writes no page of its own. `python3 tools/build.py` writes the folder after the site is built; build.build(), which the tests call, does not.

The hard rule "theme.css is the only stylesheet" has its second named exception here: this folder, whole. What holds it is
docs/check.py of the pin, and not held() of tools/switchboard.py. tools/check.py --site runs it, and named() with it.
"""
import importlib.util
import json
import pathlib
import re
import shutil
import sys
import tempfile
import tomllib
import urllib.parse

import switchboard

FOLDER = "systems/library"   # to move the site, change this path; verify.spec.ts has it too, and a test holds the two equal
TEXTS = {".html", ".css", ".js", ".json", ".txt", ".xml", ".md", ".svg", ".webmanifest", ".rss", ".atom"}
MARK = '<meta name="tdm-reservation" content="1">'   # row PV-8: as templates/base.html has it
KEYS = {"public": False, "name": "", "line": "", "repo": "", "releases": "", "version": "", "apps": []}   # site.toml [library]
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
    if not isinstance(c["apps"], list) or not all(isinstance(a, str) for a in c["apps"]):
        raise SystemExit("site.toml [library].apps: a list of project ids")
    for key in KEYS:
        if c["public"] and key not in ("public", "apps") and not (isinstance(c[key], str) and c[key].strip()):
            raise SystemExit(f"site.toml [library]: public = true, and no {key}")
    for key in ("repo", "releases"):
        if c["public"] and not c[key].startswith("https://"):
            raise SystemExit(f"site.toml [library].{key}: an https address")
    return c


def is_public(path=SITE):
    return conf(tomllib.loads(pathlib.Path(path).read_text(encoding="utf-8")))["public"]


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


def write(out, vendor=switchboard.VENDOR):
    """The folder in the built site `out`; returns its place. Only for a site that is public: else the folder is not there."""
    folder = pathlib.Path(out) / FOLDER
    if folder.exists():
        raise SystemExit(f"{FOLDER}/ is a page of the site already: the documentation needs another FOLDER (tools/library.py)")
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True   # it loads the board of the copy
    try:
        product(folder, pathlib.Path(vendor))
    finally:
        sys.dont_write_bytecode = keep
    at_home(folder, pathlib.Path(vendor))
    promised(folder, pathlib.Path(out))
    kept(folder)
    for path in (folder / "js").glob("*.js"):   # what the pages run. try/lib/ and make/ are there to be copied: they keep their comments
        path.write_text(switchboard.uncommented(path.read_text(encoding="utf-8")), encoding="utf-8")
    return folder


def at_home(folder, vendor):
    """Row DM-1: the pages, and the texts for an AI, say the whole address of this folder. The pin has it as SITE of docs/build.py, a file that is not
    edited here, so where the site stands elsewhere ours goes in its place."""
    base = tomllib.loads(SITE.read_text(encoding="utf-8")).get("url", "").strip().rstrip("/")
    said = re.search(r'^SITE = "(https://[^"]+/)"', (vendor / "docs" / "build.py").read_text(encoding="utf-8"), re.M)
    if not said:
        raise SystemExit(f"{vendor}/docs/build.py: no SITE, the address that the pages say (tools/library.py, at_home)")
    if not base or said[1] == f"{base}/{FOLDER}/":
        return
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in TEXTS:
            text = path.read_text(encoding="utf-8")
            if said[1] in text:
                path.write_text(text.replace(said[1], f"{base}/{FOLDER}/"), encoding="utf-8")


def promised(folder, out):
    """Row PV-8, on each page of the folder: the mark in its head and, when the site has /privacy.html, the way there in its foot. The address
    is whole, for the check of the pin follows no link out of the folder. The pages in try/ stand in a frame of another page: the mark alone."""
    base = tomllib.loads(SITE.read_text(encoding="utf-8")).get("url", "").strip().rstrip("/")
    link = f'<a href="{base}/privacy.html">Privacy</a>' if base and (out / "privacy.html").is_file() else ""
    for path in folder.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        text, heads = re.subn(r'(<meta charset="utf-8">)', rf"\1\n{MARK}", text, count=1, flags=re.I)
        feet = 1
        if link and (folder / "try") not in path.parents:
            text, feet = re.subn(r'(<footer><nav\b.*?)(</nav>)', rf"\1{link}\2", text, count=1, flags=re.S)
        if not heads or not feet:
            raise SystemExit(f"{path}: no place for the mark or for the way to /privacy.html (tools/library.py, promised)")
        path.write_text(text, encoding="utf-8")


MOVED = {"parts/*.html": {"examples": "the-part", "take-it": "install"}, "which.html": {"native-progress": "progress"}}   # {page: {the anchor of before: the one that has its text now}}


def kept(folder):
    """Row AM-5: an anchor of the pages of 0.3.0 that 0.4.0 calls by another name still leads to its text. It stands before the element of the new one, so it needs no script."""
    for pages, ways in MOVED.items():
        for path in folder.glob(pages):
            text = path.read_text(encoding="utf-8")
            for old, new in ways.items():
                if f'id="{old}"' in text:
                    continue
                text, n = re.subn(rf'(<[^>]*\sid="{new}"[^>]*>)', rf'<span id="{old}"></span>\1', text, count=1)
                if not n:
                    raise SystemExit(f"{path}: no #{new}, to which #{old} leads (tools/library.py, MOVED)")
            path.write_text(text, encoding="utf-8")


ROOT_OF_KIT = ("CHANGELOG.md", "LICENSE", "design", "engines", "package-lock.json", "package.json", "tokens")   # of the toolkit's root; all else in the copy is of its ui/


def product(folder, vendor):
    """docs/ of the product Armory, as ui/product/build.py of the pin makes it for the public repo: the name, the version, the ways to take a part, and what must not go into
    a kit. That script reads a commit with git; here it gets the files of the pinned copy, and the commit that PIN.toml names."""
    pin = tomllib.loads((vendor / "PIN.toml").read_text(encoding="utf-8"))

    def export(_, into):
        for p in vendor.rglob("*"):
            name = p.relative_to(vendor)
            if p.is_file() and name.name != "PIN.toml" and "__pycache__" not in name.parts:
                to = into / (name if name.parts[0] in ROOT_OF_KIT else "ui" / name)
                to.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, to)
        return pin["commit"], ""   # the day is asked for only by a version with no date of its own in its changelog
    switchboard.check_copy(vendor)
    spec = importlib.util.spec_from_file_location("library_product", vendor / "product" / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.export = export
    with tempfile.TemporaryDirectory() as tmp:
        module.build(pathlib.Path(tmp) / "product")
        shutil.copytree(pathlib.Path(tmp) / "product" / "docs", folder)


def faults(site, vendor=switchboard.VENDOR, c=None):
    """What docs/check.py of the pin says of the folder: a line for each fault. The repo and the version are those of site.toml [library] (or `c`), so
    a pin of another version is a fault until site.toml has it too."""
    c = c or conf(tomllib.loads(SITE.read_text(encoding="utf-8")))
    named_ = json.loads((pathlib.Path(vendor) / "product" / "name.json").read_text(encoding="utf-8"))
    home = f'https://github.com/{named_["owner"]}/{named_["name"]}'   # the check of the pin reads only the end of the address
    wrong = [f"site.toml [library].{key} is {c[key]}, and the pages say {to}" for key, to in (("repo", home), ("releases", f"{home}/releases")) if c[key] != to]
    taken = {"repo": c["repo"].removeprefix("https://github.com/"), "tag": f'ui-v{c["version"]}'}
    return wrong + docs("check", vendor).faults((pathlib.Path(site) / FOLDER).resolve(), pathlib.Path(vendor), found=True, taken=taken)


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
