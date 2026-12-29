#!/usr/bin/env python3
"""Fetch every source in sources.toml.

For each source: read its git facts (commit count, first and last commit, head)
into content/<id>/facts.json, and, when the repo has a portfolio/ folder whose
case.toml parses and carries the same id, replace content/<id>/ with it.
A repo without the folder leaves content/<id>/ as it is (local content).
A source that fails keeps what it had; the others carry on; exit code 1 at the end.
Standard library and git only. No token: every fetched source is public. A source with
`local = true` (row P1) is not fetched: its repos are private and content/<id>/ is kept in this repo.

Safety of a fetched folder: it is rejected if any entry in it is not a regular
file or a directory (a symlink, for one), if any file is over 10 MB, or if the
folder is over 50 MB in all. It is then checked by check_folder() (tools/check.py
when it exists). Only then does it replace content/<id>/, by rename on the same
filesystem: content/.<id>.new is staged, content/<id> moves to content/.<id>.old,
.new moves to content/<id>, .old is removed. Any failure puts .old back, so
content/<id>/ is never half-written or missing. Each git call times out after
GIT_TIMEOUT seconds and never prompts.

The source's design/tokens.json, when it has one, is kept as content/<id>/design-tokens.json (row G3: the
/systems/ pages). A missing file is no error. It is read from git's objects, never through a checkout.
A new one that the token tools refuse does not replace a good one (row SITE-REPAIR): the good one stays, facts.json
names its commit as `colours_from`, the rest of the folder comes in, and the source counts as failed.

The folder's ledger.jsonl comes with it (check.py reads it). Its proposed/ does not.

tools/vendor/ui/ (row PF5: the switchboard) is not a source: it is a copy pinned to one commit of the toolkit. A run
puts back what is missing or changed in it, against the sums of its PIN.toml, and makes no request when all is there.
`python3 tools/fetch.py --ui`, by the person who changed the pin's commit, takes the copy again and writes the sums.

Requires git 2.25 or later: `git sparse-checkout set --no-cone` (non-cone
patterns) is used to check out only the folder.
"""
import datetime
import fnmatch
import hashlib
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib

import systems

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE_URL = "https://github.com/"
GIT_TIMEOUT = 300                    # seconds, per git call
CHECK_TIMEOUT = 300                  # seconds, for tools/check.py
MAX_FILE = 10 * 1024 * 1024          # bytes, any one file of the folder
MAX_TOTAL = 50 * 1024 * 1024         # bytes, the whole folder
PROPOSED = "proposed"                # portfolio/proposed/: never copied (step E4)
TOKENS = "design/tokens.json"        # row G3
TOKENS_AS = "design-tokens.json"     # its name in content/<id>/; tools/systems.py reads it
MAX_TOKENS = 1024 * 1024             # bytes
UI = ROOT / "tools" / "vendor" / "ui"   # row PF5


class FetchError(Exception):
    """A source failed; the message is one line, or a line and an indented block."""


def git(*args, cwd=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                              text=True, env=env, timeout=GIT_TIMEOUT).stdout.strip()
    except subprocess.TimeoutExpired:
        raise FetchError(f"git {args[0]} timed out after {GIT_TIMEOUT} s") from None
    except subprocess.CalledProcessError as e:
        raise FetchError(f"git {args[0]} failed: {git_reason(e.stderr)}") from None


def git_reason(stderr):
    """The first `fatal:` line of git's stderr, or all of it indented."""
    lines = [ln for ln in (stderr or "").splitlines() if ln.strip()]
    for ln in lines:
        if ln.startswith("fatal:"):
            return ln[len("fatal:"):].strip()
    if not lines:
        return "no message"
    return "\n" + "\n".join("    " + ln for ln in lines)


def utc(seconds):
    """A commit time as UTC text, the same on every git version."""
    return datetime.datetime.fromtimestamp(int(seconds), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def scan(folder, rel):
    """Fail on any entry that is not a regular file or directory, or on size; never follows a link."""
    total = 0
    st = os.lstat(folder)
    if not stat.S_ISDIR(st.st_mode):
        raise FetchError(f"{rel} is not a directory")
    stack = [(folder, rel)]
    while stack:
        d, r = stack.pop()
        with os.scandir(d) as it:
            entries = sorted(it, key=lambda e: e.name)
        for e in entries:
            er = f"{r}/{e.name}"
            st = os.lstat(e.path)
            if stat.S_ISDIR(st.st_mode):
                stack.append((e.path, er))
            elif stat.S_ISREG(st.st_mode):
                if st.st_size > MAX_FILE:
                    raise FetchError(f"{er} is {st.st_size} bytes, over the {MAX_FILE} byte limit per file")
                total += st.st_size
                if total > MAX_TOTAL:
                    raise FetchError(f"{rel} is over the {MAX_TOTAL} byte limit for the folder")
            else:
                kind = "a symlink" if stat.S_ISLNK(st.st_mode) else "not a regular file or directory"
                raise FetchError(f"{er} is {kind}")
    return total


def check_folder(staged_path):
    """Check a staged folder before it replaces content/<id>/. Raises FetchError to reject it.

    Runs tools/check.py <path> when that file exists; otherwise says so and passes."""
    script = ROOT / "tools" / "check.py"
    if not script.exists():
        print("note  tools/check.py not found: staged folder not checked", file=sys.stderr)
        return
    try:
        r = subprocess.run([sys.executable, str(script), str(staged_path)], capture_output=True,
                           text=True, timeout=CHECK_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise FetchError(f"tools/check.py timed out after {CHECK_TIMEOUT} s") from None
    for ln in r.stdout.splitlines():   # an accepted folder's warnings about its record are seen in the run
        if ": warning: ledger." in ln:
            print(ln)
    if r.returncode != 0:
        out = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip()]
        raise FetchError("tools/check.py rejected the folder" +
                         ("".join("\n    " + ln for ln in out) if out else ""))


def allow_lines(folder):
    """The entries of a folder's facts-allow.txt (what the fact gate lets past); absent = none."""
    try:
        text = (folder / "facts-allow.txt").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set()
    return {ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")}


def note_allowed(sid, new, old):
    """facts-allow.txt is Pedro's file: say in the run, and in its summary, when a fetched one holds new lines."""
    n = len(allow_lines(new) - allow_lines(old))
    if not n:
        return
    line = f"note  {sid}  facts-allow.txt: {n} new line(s) let past the fact gate"
    print(line)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def write_if_changed(path, text):
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def recover(content, sid):
    """Clear what an interrupted run left: put a lone .old back, remove stale .new and .old."""
    dest, new, old = content / sid, content / f".{sid}.new", content / f".{sid}.old"
    if old.exists() and not dest.exists():
        os.rename(old, dest)
    for p in (new, old):
        if p.exists():
            shutil.rmtree(p)


def tokens_text(sid, clone):
    """The text of the source's token file, or None: none there, or not a plain file of a fair size."""
    entry = git("ls-tree", "HEAD", "--", TOKENS, cwd=clone).split()
    if not entry:
        return None
    if entry[0] not in ("100644", "100755") or entry[1] != "blob" or int(git("cat-file", "-s", entry[2], cwd=clone)) > MAX_TOKENS:
        print(f"note  {sid}  {TOKENS} is not a plain file of at most {MAX_TOKENS} bytes: left out")
        return None
    return git("cat-file", "blob", entry[2], cwd=clone) + "\n"


def keep_tokens(folder, text):
    """content/<id>/design-tokens.json is the source's token file, or is not there."""
    path = folder / TOKENS_AS
    if text is None:
        path.unlink(missing_ok=True)
    else:
        write_if_changed(path, text)


def good_tokens(text, dest, clone):
    """(text to keep, commit it is from, why the new one is refused); the last two are None when the new one is kept.
    A refused file has no page, so it does not take the place of one that has. With no good one before it, it is kept
    as it is, and the build says that it has no page."""
    why = systems.refused(text) if text is not None else None
    path = dest / TOKENS_AS
    if not why or not path.is_file():
        return text, None, None
    old = path.read_text(encoding="utf-8")
    if systems.refused(old):
        return text, None, None
    for commit in git("log", "--format=%H", "HEAD", "--", TOKENS, cwd=clone).split():
        if git("ls-tree", commit, "--", TOKENS, cwd=clone) and git("cat-file", "blob", f"{commit}:{TOKENS}", cwd=clone) + "\n" == old:
            return old, commit, why
    return old, "", why   # not in the history any more: the page then links no file


def tokens_failed(why):
    if why:
        raise FetchError(f"{TOKENS} is refused, so the last good one stays; the rest is new: {why}")


def unpublished(folder):
    """A copytree ignore: the folder's proposed/ (story text that waits for Pedro) never enters content/, which is
    committed to this public repo and built from. Its ledger.jsonl and the rest are copied."""
    top = os.fspath(folder)
    return lambda d, names: [n for n in names if d == top and n.casefold() == PROPOSED]


def fetch(src, tmp, content):
    sid, repo, ref, path = src["id"], src["repo"], src.get("ref", "main"), src.get("path", "portfolio")
    recover(content, sid)
    clone = pathlib.Path(tempfile.mkdtemp(prefix=f"{sid}-", dir=tmp)) / "clone"
    git("clone", "--quiet", "--filter=blob:none", "--no-checkout", "--single-branch",
        "--branch", ref, f"{BASE_URL}{repo}.git", str(clone))
    roots = git("log", "--max-parents=0", "--format=%ct", "HEAD", cwd=clone).split()
    facts = {
        "repo": repo,
        "ref": ref,
        "head": git("rev-parse", "HEAD", cwd=clone),
        "commits": int(git("rev-list", "--count", "HEAD", cwd=clone)),
        "first_commit": utc(min(int(s) for s in roots)),
        "last_commit": utc(git("show", "-s", "--format=%ct", "HEAD", cwd=clone)),
    }
    dest = content / sid

    # Facts first, so a rejected folder still refreshes them. `folder` says what content/<id>/ is
    # now: a fetched snapshot or local content; it is kept from the last run until a swap.
    old_facts = {}
    try:
        old_facts = json.loads((dest / "facts.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    facts["folder"] = bool(old_facts.get("folder", False))
    dest.mkdir(parents=True, exist_ok=True)
    tokens, colours_from, why = good_tokens(tokens_text(sid, clone), dest, clone)
    if why:
        facts["colours_from"] = colours_from
    write_if_changed(dest / "facts.json", json.dumps(facts, indent=2) + "\n")

    if not git("ls-tree", "-d", "HEAD", path, cwd=clone):
        keep_tokens(dest, tokens)
        tokens_failed(why)
        return dict(facts, folder=False)
    git("sparse-checkout", "set", "--no-cone", f"/{path}/", cwd=clone)
    git("checkout", "--quiet", ref, cwd=clone)
    folder = clone / path
    scan(folder, path)
    case_file = folder / "case.toml"
    if not case_file.exists():
        raise FetchError(f"{path}/case.toml is missing")
    try:
        case = tomllib.loads(case_file.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise FetchError(f"{path}/case.toml does not parse: {e}") from None
    if case.get("id") != sid:
        raise FetchError(f"{path}/case.toml has id {case.get('id')}, expected {sid}")

    new, old = content / f".{sid}.new", content / f".{sid}.old"
    try:
        shutil.copytree(folder, new, symlinks=True, ignore=unpublished(folder))
        facts["folder"] = True
        (new / "facts.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
        keep_tokens(new, tokens)   # before the check, so the denylist reads it too
        check_folder(new)
        note_allowed(sid, new, dest)
        swap(new, dest, old)
    except BaseException:
        if new.exists():
            shutil.rmtree(new, ignore_errors=True)
        raise
    shutil.rmtree(old, ignore_errors=True)
    tokens_failed(why)
    return facts


def swap(new, dest, old):
    """content/<id> becomes new by two renames; on any failure the old one is put back."""
    moved = False
    try:
        if dest.exists():
            os.rename(dest, old)
            moved = True
        os.rename(new, dest)
    except BaseException:
        if moved and not dest.exists():
            os.rename(old, dest)
        raise


def ui_sums(ui):
    """{name: sha256} of PIN.toml. One text of `sum  name` lines: as `name = sum` the secret scan of the gate takes the
    sum of a tokens.json for a key."""
    text = tomllib.loads((ui / "PIN.toml").read_text(encoding="utf-8")).get("sha256", "")
    return {name: found for found, name in (line.split("  ", 1) for line in text.split("\n") if line)}


def ui_differs(ui):
    """The files of the pinned copy that are missing, changed, or there with no sum in PIN.toml."""
    sums = ui_sums(ui)
    there = {p.relative_to(ui).as_posix(): p for p in ui.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    there.pop("PIN.toml", None)
    return sorted(n for n in sums.keys() | there.keys()
                  if n not in sums or n not in there or hashlib.sha256(there[n].read_bytes()).hexdigest() != sums[n])


def built_from(tmp, pin, commit):
    """Row AM-8: a commit of main that is no merge is taken only when a public release was built from it. `release` of the pin is "<owner>/<repo> <tag>";
    the commit that the tag names says what it was built from."""
    repo, tag = pin["release"].split()
    clone = pathlib.Path(tmp) / "release"
    git("clone", "--quiet", "--no-checkout", "--depth", "1", "--branch", tag, f"{BASE_URL}{repo}.git", str(clone))
    said = re.search(rf"^Built from ui/ of {re.escape(pin['repo'])} at ([0-9a-f]{{7,40}})\.$", git("log", "-1", "--format=%B", cwd=clone), re.M)
    if not said or not commit.startswith(said[1]):
        raise FetchError(f"{commit} is not a merge commit, and {tag} of {repo} was not built from it")


def take_ui(tmp, pin):
    """({name in the copy: bytes}, commit) from the pinned commit. Read from git's objects, never through a checkout."""
    clone = pathlib.Path(tmp) / "toolkit"
    git("clone", "--quiet", "--no-checkout", "--single-branch", "--branch", "main",
        f"{BASE_URL}{pin['repo']}.git", str(clone))
    commit = git("rev-parse", "--verify", f"{pin['commit']}^{{commit}}", cwd=clone)
    git("merge-base", "--is-ancestor", commit, "HEAD", cwd=clone)   # fails when it is not on main
    if len(git("rev-list", "--parents", "-n1", commit, cwd=clone).split()) < 3:
        if not pin.get("release"):
            raise FetchError(f"{commit} is not a merge commit")
        built_from(tmp, pin, commit)

    def blobs(patterns):
        out = {}
        for line in git("ls-tree", "-r", "-l", commit, cwd=clone).splitlines():
            meta, name = line.split("\t", 1)
            mode, _, sha, size = meta.split()
            if not any(fnmatch.fnmatchcase(name, p) for p in patterns) or any(fnmatch.fnmatchcase(name, p) for p in pin.get("leave", [])):
                continue
            if mode not in ("100644", "100755") or int(size) > MAX_FILE:
                raise FetchError(f"{name} is not a plain file of at most {MAX_FILE} bytes")
            out[name] = subprocess.run(["git", "cat-file", "blob", sha], cwd=clone, check=True, capture_output=True,
                                       timeout=GIT_TIMEOUT).stdout
        return out
    files = {n.removeprefix("ui/"): data for n, data in blobs(pin["take"]).items()}
    return files, commit


def fetch_ui(ui=None, renew=False):
    """Bring tools/vendor/ui/ in line with its PIN.toml. renew: the commit was changed, so its sums are written again."""
    ui = ui or UI
    if not renew and not ui_differs(ui):
        return "as pinned"
    text = (ui / "PIN.toml").read_text(encoding="utf-8")
    pin = tomllib.loads(text)
    with tempfile.TemporaryDirectory() as tmp:
        files, commit = take_ui(tmp, pin)
    sums = {n: hashlib.sha256(files[n]).hexdigest() for n in sorted(files)}
    if not renew and sums != ui_sums(ui):
        raise FetchError(f"the files at {commit} are not those of the sums in {ui.name}/PIN.toml: run tools/fetch.py --ui")
    for old in [p for p in ui.iterdir() if p.name != "PIN.toml"]:
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    for name, data in files.items():
        (ui / name).parent.mkdir(parents=True, exist_ok=True)
        (ui / name).write_bytes(data)
    if renew:
        head = text.split("sha256 = ")[0].rstrip().replace(f'commit = "{pin["commit"]}"', f'commit = "{commit}"')
        rows = "".join(f"{s}  {n}\n" for n, s in sums.items())
        (ui / "PIN.toml").write_text(f'{head}\n\nsha256 = """\n{rows}"""\n', encoding="utf-8")
    return f"{len(files)} files from {commit[:7]}"


def main():
    if sys.argv[1:] == ["--ui"]:
        print("ok    ui        ", fetch_ui(renew=True))
        return
    sources = tomllib.loads((ROOT / "sources.toml").read_text(encoding="utf-8"))["source"]
    content = ROOT / "content"
    for p in content.glob(".*.old"):         # stale ones of sources no longer listed
        if not (content / p.name[1:-4]).exists():
            os.rename(p, content / p.name[1:-4])
        else:
            shutil.rmtree(p, ignore_errors=True)
    for p in content.glob(".*.new"):
        shutil.rmtree(p, ignore_errors=True)
    failed = []
    with tempfile.TemporaryDirectory() as t:
        for src in sources:
            if src.get("local") is True:   # row P1: a private project; content/<id>/ is kept here by hand
                print(f"local {src['id']:<10} not fetched: content/{src['id']}/ is local content")
                continue
            try:
                f = fetch(src, pathlib.Path(t), content)
                print(f"ok    {src['id']:<10} {f['commits']:>4} commits  head {f['head'][:7]}  "
                      f"{'folder fetched' if f['folder'] else 'no portfolio/ folder yet: local content kept'}")
            except Exception as e:  # one bad source must not stop the rest
                detail = str(e).strip() or type(e).__name__
                print(f"FAIL  {src['id']:<10} {detail}", file=sys.stderr)
                failed.append(src["id"])
    try:
        if UI.is_dir():
            print("ok    ui        ", fetch_ui())
    except Exception as e:
        print(f"FAIL  ui         {e}", file=sys.stderr)
        failed.append("ui")
    if failed:
        print("kept as they were: " + ", ".join(failed), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
