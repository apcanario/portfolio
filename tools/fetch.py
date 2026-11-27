#!/usr/bin/env python3
"""Fetch every source in sources.toml.

For each source: read its git facts (commit count, first and last commit, head)
into content/<id>/facts.json, and, when the repo has a portfolio/ folder whose
case.toml parses and carries the same id, replace content/<id>/ with it.
A repo without the folder leaves content/<id>/ as it is (local content).
A source that fails keeps what it had; the others carry on; exit code 1 at the end.
Standard library and git only. No token: every source is public.
"""
import datetime
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout.strip()


def utc(seconds):
    """A commit time as UTC text, the same on every git version."""
    return datetime.datetime.fromtimestamp(int(seconds), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch(src, tmp, content):
    sid, repo, ref, path = src["id"], src["repo"], src.get("ref", "main"), src.get("path", "portfolio")
    clone = tmp / sid
    git("clone", "--quiet", "--filter=blob:none", "--no-checkout", "--single-branch",
        "--branch", ref, f"https://github.com/{repo}.git", str(clone))
    root = git("rev-list", "--max-parents=0", "HEAD", cwd=clone).splitlines()[-1]
    facts = {
        "repo": repo,
        "ref": ref,
        "head": git("rev-parse", "HEAD", cwd=clone),
        "commits": int(git("rev-list", "--count", "HEAD", cwd=clone)),
        "first_commit": utc(git("show", "-s", "--format=%ct", root, cwd=clone)),
        "last_commit": utc(git("show", "-s", "--format=%ct", "HEAD", cwd=clone)),
        "folder": False,
    }
    dest = content / sid
    has_folder = bool(git("ls-tree", "-d", "HEAD", path, cwd=clone))
    if has_folder:
        git("sparse-checkout", "set", "--no-cone", f"/{path}/", cwd=clone)
        git("checkout", "--quiet", ref, cwd=clone)
        folder = clone / path
        case = tomllib.loads((folder / "case.toml").read_text(encoding="utf-8"))
        if case.get("id") != sid:
            raise ValueError(f"{path}/case.toml has id {case.get('id')!r}, expected {sid!r}")
        staged = tmp / f"{sid}.new"
        shutil.copytree(folder, staged)
        if dest.exists():
            shutil.rmtree(dest)
        shutil.move(str(staged), dest)
        facts["folder"] = True
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
    return facts


def main():
    sources = tomllib.loads((ROOT / "sources.toml").read_text(encoding="utf-8"))["source"]
    content = ROOT / "content"
    failed = []
    with tempfile.TemporaryDirectory() as t:
        for src in sources:
            try:
                f = fetch(src, pathlib.Path(t), content)
                print(f"ok    {src['id']:<10} {f['commits']:>4} commits  head {f['head'][:7]}  "
                      f"{'folder fetched' if f['folder'] else 'no portfolio/ folder yet: local content kept'}")
            except Exception as e:  # one bad source must not stop the rest
                detail = getattr(e, "stderr", "") or str(e)
                print(f"FAIL  {src['id']:<10} {detail.strip().splitlines()[-1] if detail.strip() else e!r}")
                failed.append(src["id"])
    if failed:
        print("kept as they were: " + ", ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
