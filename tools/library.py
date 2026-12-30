"""/systems/library/ (rows DOCS-HOST and AM-12): the addresses that the documentation of armory had here, until 30 December 2026. It has a site of
its own since then, `site` of site.toml [library], and every link goes there. Here each page of before leads to the same page there, and each file
that an app or an AI takes by its old address stays. No new page and no new version comes in here: tools/vendor/armory/ is closed.

    tools/vendor/armory/pages.txt      the 495 pages, one address a line
    tools/vendor/armory/files.tar.xz   the 4165 other files, byte for byte as the site gave them (armory 0.6.0)

`python3 tools/build.py` writes the folder after the site is built; build.build(), which the tests call, does not. [library] public = false: there
is no folder.
"""
import functools
import json
import pathlib
import re
import tarfile
import tomllib
import urllib.parse

import switchboard

FOLDER = "systems/library"   # verify.spec.ts has it too, and a test holds the two equal
OLD = pathlib.Path(__file__).resolve().parent / "vendor" / "armory"
TEXTS = {".html", ".css", ".js", ".json", ".txt", ".xml", ".md", ".svg", ".webmanifest", ".rss", ".atom"}
KEYS = {"public": False, "name": "", "line": "", "site": "", "repo": "", "releases": "", "version": "", "apps": []}   # site.toml [library]
SITE = pathlib.Path(__file__).resolve().parent.parent / "site.toml"
# {pages: {a place of before: the place there that has its text}}: this site gave these names to a visitor, and the new one does not know them (row AM-5)
MOVED = {"parts/": {"#examples": "#the-part", "#take-it": "#install"}, "which.html": {"#native-progress": "#progress"}}
MOVED_TEXT = "This file moved to {to}. This copy stays at 0.6.0."   # a text cannot lead on. Not in a file that is code or data: an app loads it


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
    for key in ("site", "repo", "releases"):
        if c["public"] and not c[key].startswith("https://"):
            raise SystemExit(f"site.toml [library].{key}: an https address")
    if c["public"] and not c["site"].endswith("/"):
        raise SystemExit("site.toml [library].site: an address that ends with /")
    return c


def is_public(path=SITE):
    return conf(tomllib.loads(pathlib.Path(path).read_text(encoding="utf-8")))["public"]


def old_pages():
    return (OLD / "pages.txt").read_text(encoding="utf-8").split()


@functools.cache
def old_files():
    """{name: bytes} of the files that are no page."""
    with tarfile.open(OLD / "files.tar.xz") as tar:
        return {m.name: tar.extractfile(m).read() for m in tar if m.isfile()}


def as_given(name, data, new):
    """What the old address of a file gives: the file; a text that an AI reads (llms.txt and the .md) also says its new address, under its title and the quote after it."""
    if name != "llms.txt" and not name.endswith(".md"):
        return data
    line = MOVED_TEXT.format(to=new + name)
    text, n = re.subn(r"(?m)^(# .+\n\n(?:> .+\n\n)?)", lambda m: f"{m[1]}{line}\n\n", data.decode("utf-8"), count=1)
    if not n:
        raise SystemExit(f"{name}: no title, under which its new address stands (tools/library.py)")
    return text.encode("utf-8")


def target(name, new):
    """The same page on the new site."""
    return new + re.sub(r"(^|/)index\.html$", r"\1", name)


def leads_on(name, new):
    """The head of an old page. The script takes the part after # and the state after ? along; with no script the browser goes to the page. The two
    never run together, for then the second would win and lose the place."""
    to = target(name, new)
    places = next((ways for start, ways in MOVED.items() if name.startswith(start)), None)
    place = f"({json.dumps(places, separators=(',', ':'))}[location.hash]||location.hash)" if places else "location.hash"
    return (f'<script>location.replace("{to}"+location.search+{place})</script>\n<noscript><meta http-equiv="refresh" content="0; url={to}"></noscript>\n'
            f'<link rel="canonical" href="{to}">')


def write(out, build):
    """Write out/systems/library/ and return its path. `build`: tools/build.py, which made the site in `out`."""
    folder, site = pathlib.Path(out) / FOLDER, tomllib.loads(SITE.read_text(encoding="utf-8"))
    if folder.exists():
        raise SystemExit(f"{FOLDER}/ is a page of the site already (tools/library.py)")
    c = conf(site)
    for name, data in old_files().items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(as_given(name, data, c["site"]))
    foot = (pathlib.Path(out) / "privacy.html").is_file()
    for name in old_pages():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(build.leading_page(site, f"{FOLDER}/{name}", c["name"], target(name, c["site"]), leads_on(name, c["site"]), foot=foot, about=c["line"]), encoding="utf-8")
    return folder


def faults(site, vendor=switchboard.VENDOR, c=None):
    """A line for each fault: an address of before that is gone, that leads elsewhere or that gives other bytes, a file that is none of them, and a repo
    or a version of site.toml [library] (or `c`) that is not the pin's."""
    c, folder = c or conf(tomllib.loads(SITE.read_text(encoding="utf-8"))), pathlib.Path(site) / FOLDER
    product = pathlib.Path(vendor) / "product"
    named_ = json.loads((product / "name.json").read_text(encoding="utf-8"))
    home, version = f'https://github.com/{named_["owner"]}/{named_["name"]}', (product / "VERSION").read_text(encoding="utf-8").strip()
    found = [f"site.toml [library].{key} is {c[key]}, and the pin says {to}" for key, to in (("repo", home), ("releases", f"{home}/releases"), ("version", version)) if c[key] != to]
    pages, files = set(old_pages()), old_files()
    there = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    found += [f"{name}: an address of before that is gone" for name in sorted({*pages, *files} - there)]
    found += [f"{name}: no address of before" for name in sorted(there - {*pages, *files})]
    found += [f"{name}: does not lead to {target(name, c['site'])}" for name in sorted(pages & there) if leads_on(name, c["site"]) not in (folder / name).read_text(encoding="utf-8")]
    return found + [f"{name}: not the file that it was" for name in sorted(files.keys() & there) if (folder / name).read_bytes() != as_given(name, files[name], c["site"])]


def leads(site, to):
    """The pages of the built site, but the old ones, with a link to `to`, the site of the documentation."""
    site = pathlib.Path(site)
    return [p for p in sorted(site.rglob("*.html")) if to and site / FOLDER not in p.parents and f'href="{to}' in p.read_text(encoding="utf-8", errors="replace")]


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
