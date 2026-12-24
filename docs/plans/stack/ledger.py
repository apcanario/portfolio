#!/usr/bin/env python3
"""Writes content/stack/ledger.jsonl: the lines that /stack/ is held to, each word for word from a file of a public repo
at the commit named here, and what was measured on those files, with how.

    python3 docs/plans/stack/ledger.py <folder with a clone of each repo>

A line that is not in the file at that commit stops the script. To refresh the page: move the commits, run it, repair what
tools/check.py content/stack then names. Standard library and git."""
import gzip
import hashlib
import json
import pathlib
import re
import subprocess
import sys

AT = {
    "toolkit": "dfc03b64b79723741acc22853647214eebed6eef", "esc": "070c8f4f66d0bae6b2f1522121329b854da16ec0",
    "rdr": "e4bb2af45bfb4c6a6632e9f17fc5ae531ba11271", "ram": "43c04fc8b167547f848e550932a31d17f08ccd2e",
    "groovebox": "762b969ada3b9705ae4d0f9d84266d56e28f35d5", "rstr": "652497fc23a98bef79840ddc5f158407baed62aa",
    "4rk4d3": "08ea394aa69d5d7c75dc204ff916582129dc8af4", "wado-ryu": "5b5b03a7be6d7bd61f2477cafe17dc9df9fad533",
    "learning": "9daef92fcc3b67c4e252292aa9aaf2428e6627dd", "portfolio": "c4f70db41a82f074e91a27b1f2de7736529dc231",
}
APPS = ("esc", "rdr", "ram", "groovebox", "rstr", "4rk4d3", "wado-ryu")
ALL = (*APPS, "learning", "portfolio")
# what the page says of every project, or of some: (what, the paths that prove it, the repos)
HAS = [
    ("a task board, one file for each task", ("backlog/README.md", "backlog/"), ALL),
    ("the lock of Copier, .copier-answers.yml", (".copier-answers.yml",), ALL),
    ("the gate and GitHub Actions to run it", (".agent/gate.toml", ".github/workflows/gate.yml"), ALL),
    ("Tokens: one file, design/tokens.json", ("design/tokens.json",), [r for r in ALL if r != "rstr"]),
    ("a monthly update by Dependabot", (".github/dependabot.yml",), ALL),
    ("all of the tests at night", (".github/workflows/full-nightly.yml",), ("ram", "groovebox", "rstr", "learning")),
    ("a written spec", ("docs/SPEC.md", "docs/V2.md"), ("esc", "rdr", "ram", "4rk4d3", "groovebox", "rstr")),
    ("a lean report", ("docs/lean-report.md",), [r for r in ALL if r != "wado-ryu"]),
    ("a type check with TypeScript", ("tsconfig.json", "tsconfig.check.json"), [r for r in APPS if r != "wado-ryu"]),
    ("Capacitor, for Android", ("capacitor.config.json", "capacitor.config.ts", "android-app/capacitor.config.json"), ("esc", "rdr", "ram", "groovebox", "4rk4d3")),
]
PLAN = "docs/plans/2026-12-23-stacks.md"
# (repo, file, the start of a line's words or a piece of it): the whole line goes in, or the piece alone with "|" before it
LINES = [
    ("toolkit", PLAN, "| **Site** | Pages to read."),
    ("toolkit", PLAN, "| **App** | State on the device"),
    ("toolkit", PLAN, "| Language | Python 3.11+"),
    ("toolkit", PLAN, "| Framework | none; `ui/lib/`"),
    ("toolkit", PLAN, "| Build | many pages: own generator"),
    ("toolkit", PLAN, "| Android | no | Capacitor 8"),
    ("toolkit", PLAN, "**Site. Lost: Astro and Eleventy.**"),
    ("toolkit", PLAN, "**App. Lost: Preact with TypeScript"),
    ("toolkit", PLAN, "- Preact is small"),
    ("toolkit", PLAN, "- Plain modules with no build live longest."),
    ("toolkit", PLAN, "| Plain modules | esc, rdr, ram, 4rk4d3 |"),
    ("toolkit", PLAN, "| React screens | wado-ryu |"),
    ("toolkit", PLAN, "| learning, portfolio | **stay**"),
    ("toolkit", PLAN, "| 167 JPEG pictures as base64 text"),
    ("toolkit", PLAN, "Addresses stay because the router"),
    ("toolkit", PLAN, "3. **App, for each new one"),
    ("toolkit", PLAN, "7. **wado-ryu: refactor"),
    ("toolkit", PLAN, "| Deploy | GitHub Pages by Actions"),
    ("toolkit", PLAN, "**Android: stay on Capacitor"),
    ("toolkit", "board/README.md", "|One Markdown file per item in a repo's `backlog/`, a generated view"),
    ("toolkit", "board/README.md", "- `add` writes only the item file"),
    ("toolkit", "design/README.md", "There is no shared look"),
    ("toolkit", "portfolio/notes.md", "- **Decision:** it judges pixels, not only styles"),
    ("toolkit", "portfolio/notes.md", "- **Changed:** a program opens each part of a look"),
    ("toolkit", "guard/README.md", "The same rules in every repo, in three layers."),
    ("toolkit", "guard/README.md", "- Tools: `sh scripts/guard/tools.sh`"),
    ("toolkit", "guard/README.md", "- Over 10 minutes of wait"),
    ("toolkit", "guard/README.md", "- Dependabot (monthly"),
    ("toolkit", PLAN, "**Tests. Lost: `node:test`"),
    ("portfolio", "content/ram/case.md", "One design chat produced"),
    ("portfolio", "content/groovebox/case.md", "|Four files in the repo carry the product from one chat to the next"),
    ("toolkit", "guard/README.md", "|The rules stop drift and accidents, not an attacker."),
    ("toolkit", "workflows/README.md", "- `full-nightly.yml`"),
    ("toolkit", "docs/plans/2026-12-23-split-gate.md", "|They are free in a public repo."),
    ("toolkit", "drift/README.md", "How far is each repo from the standard?"),
    ("toolkit", "lean/README.md", "Shows the code a repo could lose"),
    ("toolkit", "lean/README.md", "Versions are pinned at the top"),
    ("toolkit", "lean/README.md", '- "Unused" is a claim to check'),
    ("toolkit", "engines/README.md", "4. **Version.**"),
    ("toolkit", "template/README.md", "**In an app** an update brings"),
    ("4rk4d3", "README.md", "GitHub Pages serves `main`"),
    ("portfolio", "docs/PLAN.md", "The shared rule pack ("),
    ("portfolio", "content/brain/case.toml", "line = "),
    ("portfolio", "content/brain/case.toml", "use = "),
    ("portfolio", "content/brain/case.toml", 'text = "The rules live in the repo'),
    ("portfolio", "content/brain/case.toml", 'text = "After a change, the agent updates'),
    ("portfolio", "content/brain/case.toml", 'text = "My first try was an API on a home server'),
    ("portfolio", "content/brain/case.toml", "|Claude: one chat to plan the six steps"),
    ("portfolio", "content/pipeline/case.md", "So I planned it with AI first"),
    ("portfolio", "content/pipeline/case.toml", 'text = "I plan the scope of the work'),
    ("portfolio", "content/pipeline/case.toml", 'line = "One process manages'),
    ("portfolio", "content/esc/case.toml", "|Gemini wrote two briefs for the melody"),
    ("portfolio", "content/esc/case.toml", "|research cut features before they were built"),
    ("portfolio", "docs/plans/pf9b/texts.txt", "ram | outcome.learned | Dictation"),
    ("portfolio", "docs/plans/pf9b/texts.txt", "ram | case.md | The agent that reviews"),
    ("portfolio", "docs/CONTRACT.md", "**The switchboard (rows PF5 and PF10"),
    ("toolkit", "README.md", "Always pin a full commit id"),
    ("toolkit", "docs/plans/2026-12-22-ui-library.md", "3. **The base is our own `kit.js`,**"),
    ("toolkit", "docs/plans/2026-12-22-ui-library.md", "**1. The base: our own `kit.js`"),
    ("toolkit", PLAN, "2. **Site: your own Python generator stays**"),
    ("toolkit", PLAN, "6. **Outside packages only where the work is large**"),
    ("toolkit", PLAN, "1. **Each new app on TypeScript and Vite"),
    ("toolkit", PLAN, "| Preact screens | groovebox, rstr |"),
    ("toolkit", PLAN, "**Offline today is by luck.**"),
    ("toolkit", "CHANGELOG.md", "- `engines/random/`, the first one:"),
    ("toolkit", "engines/README.md", "2. **When it may enter.**"),
    ("toolkit", "engines/README.md", "5. **Into an app** only with"),
    ("toolkit", "engines/README.md", "| `clock` | windows of audio time"),
    ("toolkit", "engines/README.md", "| `stage` | a canvas"),
    ("toolkit", "engines/README.md", "| `haptics` | one short vibration"),
    ("toolkit", "engines/README.md", "| `wake-lock` | keeps the screen on"),
    ("toolkit", "gate/README.md", "Lean test gate: from the files changed"),
    ("toolkit", "gate/README.md", "`adopt/taken.mjs` finds a file"),
    ("toolkit", "guard/README.md", "| GitHub | `gate.yml`, job `gate`"),
    ("toolkit", "guard/README.md", "| Repo | `scripts/guard/verify.sh`"),
    ("toolkit", "template/README.md", "You get, for a page: a first page"),
    ("toolkit", "tokens/README.md", "One way to manage design values"),
    ("toolkit", "tokens/README.md", "| `node tools/tokens.mjs [design/tokens.json]"),
    ("toolkit", "ui/lib/README.md", "One library that knows what a part does"),
    ("toolkit", "release/README.md", "One release path for every repo."),
    ("toolkit", "release/README.md", "|`release.yml` builds, tags `vX.Y.Z`, publishes the GitHub Release."),
    ("esc", "AGENTS.md", "|No framework, no runtime dependency, no build step."),
    ("ram", "README.md", "|Stack: plain HTML, CSS and ES modules in `www/` (no framework, no bundler)"),
    ("ram", "docs/CHANGELOG.md", "- **Proofs.** `npm run front`: 318 states"),
    ("4rk4d3", "README.md", "- Android only, portrait, one thumb."),
    ("wado-ryu", "docs/CHANGELOG.md", "- Done: `index.html` and `tokens.css` are in `site/`"),
    ("wado-ryu", "docs/CHANGELOG.md", "- Gone from the web, by plan:"),
    ("groovebox", "portfolio/notes.md", "- 2026-12-23: the check of a change that touches everything"),
    ("learning", "requirements.txt", "markdown==3.11"),
]
MICROSOFT = "https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/"


def main(src):
    here = pathlib.Path(__file__).resolve().parents[3]

    def git(repo, *args, raw=False):
        out = subprocess.run(["git", "-C", str(here if repo == "portfolio" else src / repo), *args], capture_output=True, check=True).stdout
        return out if raw else out.decode("utf-8")

    def show(repo, path, raw=False):
        return git(repo, "show", f"{AT[repo]}:{path}", raw=raw)

    rows = []

    def row(text, source, locator, commit="", label="Reported"):
        rows.append({"id": hashlib.sha256(f"{source}{locator}{text}".encode()).hexdigest()[:16], "text": text, "source": source,
                     "locator": locator, "commit": commit, "kind": "event", "label": label})

    for repo, path, start in LINES:
        piece, start = start.startswith("|") and not start.startswith("| "), start.removeprefix("|") if not start.startswith("| ") else start
        found = [(n, x) for n, x in enumerate(show(repo, path).splitlines(), 1) if (start in x if piece else x.startswith(start))]
        if not found:
            raise SystemExit(f"{repo} {path}: no line with {start!r} at {AT[repo][:7]}")
        n, line = found[0]
        row(start if piece else line, f"{repo}/{path}", f"line {n}", AT[repo])

    def measured(text, repo, how):
        row(text, f"measured on {repo}", how, AT[repo], "Measured")

    for repo, name in (("esc", "esc"), ("rdr", "rdr"), ("ram", "ram"), ("4rk4d3", "rlx"), ("rstr", "RSTR"), ("groovebox", "grv")):
        ships = sorted(json.loads(show(repo, "package.json")).get("dependencies", {}))
        measured(f"{name} ({repo}) ships {len(ships)} outside packages on the web" + (": " + ", ".join(ships) if ships else ""),
                 repo, "package.json, dependencies")
    names = [f[2:] for f in re.findall(r"'(\./[^']*)'", show("4rk4d3", "sw.js").split("FILES = [")[1].split("]")[0]) if not f.endswith("/")]
    size = sum(len(show("4rk4d3", f, raw=True)) for f in names)
    measured(f"rlx, every file that its service worker keeps for offline: {len(names)} files, {size} bytes, {round(size / 1000)} kB",
             "4rk4d3", "the sum of the files that FILES in sw.js names, not compressed")
    lib = [f for f in git("toolkit", "ls-tree", "--name-only", AT["toolkit"], "ui/lib/").split() if f.endswith(".js")]
    packed = len(gzip.compress(b"".join(show("toolkit", f, raw=True) for f in lib), 6, mtime=0))
    measured(f"The library, all of its basic parts together: {len(lib)} files, {packed} bytes, {round(packed / 1000)} kB compressed",
             "toolkit", "ui/lib/*.js in one gzip, level 6, without ui/lib/instruments")
    measured("The check of grv on several machines: 412 s, which is 6 min 52 s, about 7 min", "groovebox", "412 / 60")
    guards = {repo: json.loads(show(repo, ".agent/guard.lock"))["toolkit"] for repo in AT if repo != "toolkit"}
    if len(set(guards.values())) != 1:
        raise SystemExit(f"not one version of the guard: {guards}")
    for repo, version in guards.items():
        measured(f"{repo}: the shared checks of the toolkit at version {version}", repo, ".agent/guard.lock")
    for repo, path in (("esc", "lib/lock.json"), ("rdr", "lib/lock.json"), ("ram", "www/lib/lock.json"),
                       ("esc", "engines/lock.json"), ("4rk4d3", "engines/lock.json")):
        lock = json.loads(show(repo, path))
        measured(f"{repo} runs on files of the toolkit, {lock['path']}: {', '.join(sorted(lock['files']))}", repo, path)
    for repo in ("rdr", "4rk4d3"):
        m = json.loads(show(repo, "manifest.webmanifest"))
        measured(f"{m['name']} can be installed from the browser: a manifest with display {m['display']}", repo, "manifest.webmanifest")
    measured("Counted on 24 December 2026. A new app on its first day: 242 lines of code to make its own, about 240 (12 files), and 3,978 lines that come ready, about 4,000 "
             "(47 files): tools for checks, board and release 3,366, library 407, template 142, engines 63", "toolkit",
             "copier 9.19.1, kind=app, engines sound-start and stage, look none; lines that are not blank, of index.html, src/, public/ and "
             "tests/ against all others but documents, records, design notes and package-lock.json")
    for what, paths, repos in HAS:
        for repo in repos:
            there = [p for p in paths if git(repo, "ls-tree", "--name-only", AT[repo], p).strip()]
            if not there:
                raise SystemExit(f"{repo} has not {what}: none of {paths}")
        measured(f"{what[0].upper() + what[1:]}: {', '.join(repos)}", "toolkit", "the file is there at the commit of each repo: " + ", ".join(paths))
    for repo in ALL:
        if not any("playwright" in show(repo, p) for p in ("package.json", "requirements.txt", "kit/package.json") if git(repo, "ls-tree", "--name-only", AT[repo], p).strip()):
            raise SystemExit(f"{repo} does not name Playwright")
    measured(f"Playwright: {', '.join(ALL)}", "toolkit", "package.json, requirements.txt or kit/package.json of each repo names it")
    for page, text in (
            ("code-signing-options", "Individual developers are currently limited to the USA and Canada."),
            ("code-signing-options", "OV certificate: Typically $150–300/year depending on the CA and certificate tier"),
            ("smartscreen-reputation", "Even when signed, a newly created binary could still show a SmartScreen warning until its hash or "
                                       "publisher certificate accumulates sufficient evidence of positive reputation.")):
        row(text, MICROSOFT + page, "Microsoft Learn, on signing a Windows app; read 24 December 2026")
    row("The desktop today is an installable web app. A native shell is parked, because signing for a person in Europe costs $150 to $300 a "
        "year and gives no trust on the first day.", "the order for this page, 24 December 2026; the price is Microsoft's", "")
    row("The stages of the work: Ideation, Product strategy, Design, Development, Release, Upkeep. The parts of the page: Websites, Apps, Desktop, what they share. The layers of the drawing, its own: idea, look, sound, data. Shared: Library, Engines, Tokens, Template, "
        "Gate, Guard, Release. The products: Academy, Wado-Ryū Handbook, RSTR, grv, esc, rdr, ram, rlx.", "content/*/case.toml, name; toolkit, README.md", "")
    rule = "The build is Python standard library."
    if rule not in (here / "README.md").read_text(encoding="utf-8"):
        raise SystemExit("portfolio README.md: hard rule 2 is another one")
    row(rule, "portfolio/README.md", "hard rule 2")
    poster = here / "content" / "rstr" / "shots" / "poster-photocopy.jpg"
    row(f"The picture of a poster on the page of RSTR weighs {poster.stat().st_size} bytes", "measured on portfolio",
        str(poster.relative_to(here)), "", "Measured")
    out = here / "content" / "stack" / "ledger.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{len(rows)} rows")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
