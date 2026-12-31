#!/usr/bin/env python3
"""Leave out of the build every content folder that fails tools/check.py (README hard rule 5).

tools/fetch.py checks each fetched folder before it replaces content/<id>/ (its check_folder seam), so a fetched
folder that fails never lands: the old snapshot stays. What that cannot catch is a committed snapshot that itself
fails, for instance one committed before a rule existed, or pushed by hand. This script runs after the snapshots
are committed and before the build: each failing folder is moved out of content/ (to --to, default a new temporary
directory), so the build never sees it, and the run says which folder and which rule. The others are built.
content/pages/ has the page of every project, so there a failing file goes alone, not the folder.
Nothing is committed after this step, so the move never reaches main.

    python3 tools/gate.py [--content content/] [--to DIR] [--json]

A folder that makes check.py raise (bad bytes it did not foresee, say) is left out the same way, as `check.crash`:
one bad folder never stops the run. The annotations and the summary carry check.py's findings as they are, so they
name the file, the line and the denylist line of a hit, never the term (the Actions log is public).

Exit 1 when a folder was left out, so the workflow can mark the run failed after the deploy.
Writes a short summary to $GITHUB_STEP_SUMMARY when it is set. Standard library only.
"""
import argparse
import json
import os
import pathlib
import shutil
import sys
import tempfile

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import check  # noqa: E402
import project  # noqa: E402


def gate(content, to=None, denylist=None, sources=None):
    """[(id, [finding, ...], moved_to)] for every folder left out."""
    content = pathlib.Path(content)
    sources = check.source_ids(sources or ROOT / "sources.toml")
    out = []
    for folder in sorted(p for p in content.iterdir() if p.is_dir() and not p.name.startswith(".")):
        try:
            errs = check.check_folder(folder, denylist=denylist, sources=sources).errors()
        except Exception as e:  # check.py catches its own; this is the last guard: a crash leaves the folder out
            errs = [{"level": "error", "file": str(folder), "line": 1, "rule": "check.crash", "folder": str(folder),
                     "message": f"tools/check.py stopped on this folder ({type(e).__name__}); left out"}]
        if not errs:
            continue
        to = pathlib.Path(to or tempfile.mkdtemp(prefix="gate-"))
        if folder.name == project.FOLDER and (bad := pages_of(folder, errs)):
            for f in bad:
                (to / folder.name / f.relative_to(folder)).parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), to / folder.name / f.relative_to(folder))
            said = [f for f in bad if f.suffix == ".toml"] or bad   # the pages; their screens go with them
            out.append((", ".join(f"{folder.name}/{f.relative_to(folder)}" for f in said), errs, to / folder.name))
            continue
        to.mkdir(parents=True, exist_ok=True)
        dest = to / folder.name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.move(str(folder), dest)
        out.append((folder.name, errs, dest))
    return out


def pages_of(folder, errs):
    """content/pages/ holds the page of every project (row PF-37): the files to leave out, so one bad page takes no other with it. A page goes
    with a screen of its own that fails. [] when a finding is of the folder itself: then all of it goes."""
    files = {str(p): p for p in folder.rglob("*") if p.is_file()}
    if not all(e["file"] in files for e in errs):
        return []
    bad = {files[e["file"]] for e in errs}
    for shot in [p for p in bad if p.suffix != ".toml"]:
        bad |= {f for f in folder.glob("*.toml") if f'"{shot.stem}"' in f.read_text(encoding="utf-8", errors="replace")}
    return sorted(bad)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--content", default=str(ROOT / "content"))
    ap.add_argument("--to", help="where a failing folder is moved (default: a new temporary directory)")
    ap.add_argument("--denylist")
    ap.add_argument("--sources")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    left = gate(args.content, args.to, args.denylist, args.sources)
    if args.json:
        print(json.dumps([{"id": i, "moved_to": str(d), "findings": e} for i, e, d in left], indent=2))
    else:
        for fid, errs, dest in left:
            for e in errs:
                print(f"::error file={check.shown(e['file'])},line={e['line']}::{fid}: {e['rule']}: {e['message']}")
            rules = ", ".join(sorted({e["rule"] for e in errs}))
            print(f"left out of the build: {fid} (its committed snapshot fails check.py: {rules}); moved to {dest}")
        if not left:
            print("every folder passes check.py")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary and left:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("### Left out of the build\n\n")
            for fid, errs, _ in left:
                f.write(f"- **{fid}**: " + "; ".join(f"`{check.shown(e['file'])}:{e['line']}` {e['rule']}"
                                                    for e in errs) + "\n")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
