"""Tests for tools/fetch.py: fixture git repos in a temp dir, file:// URLs, no network.

Standard library only: python3 -m unittest tests.test_fetch
"""
import contextlib
import io
import json
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import fetch as F  # noqa: E402

REAL_CHECK = F.check_folder

DATE = "2026-01-01T00:00:00Z"


def sh(*args, cwd, date=DATE):
    env = dict(os.environ, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date,
               GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, env=env)


def make_repo(base, name, files=None, links=None, extra=None):
    """A bare repo base/o/<name>.git with one commit of `files` ({path: bytes}) and `links` ({path: target})."""
    work = base / "w" / name
    work.mkdir(parents=True)
    sh("init", "-q", "-b", "main", cwd=work)
    for p, data in (files or {}).items():
        f = work / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    for p, target in (links or {}).items():
        (work / p).parent.mkdir(parents=True, exist_ok=True)
        os.symlink(target, work / p)
    sh("add", "-A", cwd=work)
    sh("commit", "-qm", "1", cwd=work)
    if extra:
        extra(work)
    bare = base / "o" / f"{name}.git"
    sh("clone", "-q", "--bare", str(work), str(bare), cwd=base)
    sh("config", "uploadpack.allowFilter", "true", cwd=bare)


def two_roots(work):
    sh("checkout", "-q", "--orphan", "other", cwd=work)
    sh("rm", "-qrf", ".", cwd=work)
    (work / "b").write_text("b")
    sh("add", "b", cwd=work, date="2025-01-01T00:00:00Z")
    sh("commit", "-qm", "r2", cwd=work, date="2025-01-01T00:00:00Z")
    sh("checkout", "-q", "main", cwd=work)
    sh("merge", "-q", "--allow-unrelated-histories", "other", "-m", "m", cwd=work, date="2026-02-01T00:00:00Z")


class FetchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._d = tempfile.TemporaryDirectory()
        b = cls.base = pathlib.Path(cls._d.name)
        (b / "o").mkdir()
        case = lambda i: f'id = "{i}"\n'.encode()  # noqa: E731
        make_repo(b, "good", {"portfolio/case.toml": case("good"), "portfolio/case.md": b"new", "out.txt": b"x"})
        make_repo(b, "sym", {"portfolio/case.toml": case("sym"), "out.txt": b"SECRET"},
                  links={"portfolio/leak.txt": "../out.txt"})
        make_repo(b, "symdir", {"portfolio/case.toml": case("symdir")}, links={"portfolio/etc": "/etc"})
        make_repo(b, "symcase", {"real.toml": case("symcase")}, links={"portfolio/case.toml": "../real.toml"})
        make_repo(b, "big", {"portfolio/case.toml": case("big"), "portfolio/a.bin": b"a" * 3000})
        make_repo(b, "many", {"portfolio/case.toml": case("many"),
                              **{f"portfolio/{i}.bin": b"a" * 900 for i in range(5)}})
        make_repo(b, "wrongid", {"portfolio/case.toml": case("other")})
        make_repo(b, "none", {"a": b"a"})
        make_repo(b, "roots", {"a": b"a"}, extra=two_roots)

    @classmethod
    def tearDownClass(cls):
        cls._d.cleanup()

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        t = pathlib.Path(self._t.name)
        self.tmp, self.content = t / "tmp", t / "content"
        self.tmp.mkdir()
        self.content.mkdir()
        p = mock.patch.multiple(F, BASE_URL=f"file://{self.base}/", check_folder=lambda path: None)
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(self._t.cleanup)

    def old(self, sid):
        d = self.content / sid
        d.mkdir()
        (d / "case.toml").write_text(f'id = "{sid}"\n')
        (d / "stale.md").write_text("old")
        return d

    def run_fetch(self, sid, **kw):
        return F.fetch({"id": sid, "repo": f"o/{sid}", **kw}, self.tmp, self.content)

    def assert_kept(self, sid):
        d = self.content / sid
        self.assertEqual((d / "stale.md").read_text(), "old")
        self.assertEqual(sorted(p.name for p in self.content.iterdir()), [sid])

    # a refused token file (row SITE-REPAIR)
    def tokens(self, tier="primitive"):
        token = lambda h: {"$type": "color", "$value": {"colorSpace": "srgb", "components": [0, 0, 0], "hex": h}}  # noqa: E731
        return json.dumps({"sets": {"light": {"primitive": {"ink": token("#000000")}}, "dark": {tier: {"ink": token("#000000")}}}}) + "\n"

    def token_repo(self, name, first, then, folder=True):
        files = {"portfolio/case.toml": f'id = "{name}"\n'.encode()} if folder else {}

        def later(work):
            (work / F.TOKENS).write_text(then)
            sh("commit", "-qam", "2", cwd=work)
        make_repo(self.base, name, {F.TOKENS: first.encode(), **files}, extra=later)

    def test_a_refused_token_file_leaves_the_good_one_and_fails_the_source(self):
        good, bad = self.tokens(), self.tokens("semantic")
        for folder in (True, False):
            sid = f"tok{folder}".lower()
            self.token_repo(sid, good, bad, folder)
            (self.old(sid) / F.TOKENS_AS).write_text(good)
            for _ in range(2):   # the next daily run keeps it too
                with self.assertRaisesRegex(F.FetchError, "ink is defined twice"):
                    self.run_fetch(sid)
                d = self.content / sid
                self.assertEqual((d / F.TOKENS_AS).read_text(), good)
                self.assertEqual((d / "stale.md").exists(), not folder)   # the rest of the folder came in
                facts = json.loads((d / "facts.json").read_text())
                first = subprocess.run(["git", "rev-parse", "main~1"], cwd=self.base / "o" / f"{sid}.git", check=True,
                                       capture_output=True, text=True).stdout.strip()
                self.assertEqual(facts["colours_from"], first)

    def test_a_good_token_file_replaces_the_old_one(self):
        good, new = self.tokens(), self.tokens().replace("[0, 0, 0]", "[0, 0, 0.0]")
        self.token_repo("tokgood", good, new)
        (self.old("tokgood") / F.TOKENS_AS).write_text(good)
        self.assertNotIn("colours_from", self.run_fetch("tokgood"))
        self.assertEqual((self.content / "tokgood" / F.TOKENS_AS).read_text(), new)

    def test_a_refused_token_file_with_no_good_one_before_it_stops_nothing(self):
        self.token_repo("tokbad", self.tokens("semantic"), self.tokens("semantic") + "\n")
        self.assertNotIn("colours_from", self.run_fetch("tokbad"))

    # 1 symlinks
    def test_symlink_file_rejected_nothing_leaks(self):
        self.old("sym")
        with self.assertRaisesRegex(F.FetchError, r"^portfolio/leak\.txt is a symlink$"):
            self.run_fetch("sym")
        self.assert_kept("sym")
        self.assertFalse((self.content / "sym" / "leak.txt").exists())

    def test_symlink_dir_rejected(self):
        self.old("symdir")
        with self.assertRaisesRegex(F.FetchError, "portfolio/etc is a symlink"):
            self.run_fetch("symdir")
        self.assert_kept("symdir")

    def test_symlinked_case_toml_rejected_before_read(self):
        self.old("symcase")
        with self.assertRaisesRegex(F.FetchError, "portfolio/case.toml is a symlink"):
            self.run_fetch("symcase")
        self.assert_kept("symcase")

    # 2 atomic replacement
    def test_good_replaces_and_cleans_up(self):
        self.old("good")
        f = self.run_fetch("good")
        self.assertTrue(f["folder"])
        d = self.content / "good"
        self.assertEqual(sorted(p.name for p in d.iterdir()), ["case.md", "case.toml", "facts.json"])
        self.assertTrue(json.loads((d / "facts.json").read_text())["folder"])
        self.assertEqual(sorted(p.name for p in self.content.iterdir()), ["good"])

    def test_interrupted_swap_restores_old(self):
        self.old("good")
        real, calls = os.rename, []

        def rename(a, b):
            calls.append(b)
            if len(calls) == 2:
                raise KeyboardInterrupt("killed between renames")
            return real(a, b)
        with mock.patch.object(F.os, "rename", rename), self.assertRaises(KeyboardInterrupt):
            self.run_fetch("good")
        self.assert_kept("good")

    def test_stale_new_and_lone_old_recovered(self):
        (self.content / ".good.new").mkdir()
        old = self.content / ".good.old"
        old.mkdir()
        (old / "stale.md").write_text("old")
        F.recover(self.content, "good")
        self.assert_kept("good")
        (self.content / ".good.new").mkdir()
        (self.content / ".good.old").mkdir()
        F.recover(self.content, "good")
        self.assert_kept("good")

    # 3 timeout and no prompt
    def test_git_timeout_reported(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.listen(5)
        s.settimeout(0.1)
        conns, done = [], threading.Event()

        def serve():  # accept and never answer
            while not done.is_set():
                with contextlib.suppress(TimeoutError):
                    conns.append(s.accept()[0])
        server = threading.Thread(target=serve, daemon=True)
        server.start()

        def stop():  # nothing of this server may outlive the test: a warning would land in another test's stderr
            done.set()
            server.join()
            for c in (*conns, s):
                c.close()
        self.addCleanup(stop)
        with mock.patch.multiple(F, GIT_TIMEOUT=1, BASE_URL=f"http://127.0.0.1:{s.getsockname()[1]}/"):
            with self.assertRaisesRegex(F.FetchError, "git clone timed out after 1 s"):
                self.run_fetch("hang")

    def test_git_never_prompts(self):
        with mock.patch.object(F.subprocess, "run") as run:
            run.return_value.stdout = ""
            F.git("status")
        kw = run.call_args.kwargs
        self.assertEqual(kw["env"]["GIT_TERMINAL_PROMPT"], "0")
        self.assertEqual(kw["timeout"], F.GIT_TIMEOUT)

    # 4 size caps
    def test_file_over_cap_rejected(self):
        self.old("big")
        with mock.patch.object(F, "MAX_FILE", 2000), \
                self.assertRaisesRegex(F.FetchError, "portfolio/a.bin is 3000 bytes, over the 2000 byte limit"):
            self.run_fetch("big")
        self.assert_kept("big")

    def test_folder_over_cap_rejected(self):
        self.old("many")
        with mock.patch.object(F, "MAX_TOTAL", 4000), \
                self.assertRaisesRegex(F.FetchError, "portfolio is over the 4000 byte limit"):
            self.run_fetch("many")
        self.assert_kept("many")

    # 5 messages
    def test_git_reason(self):
        self.assertEqual(F.git_reason("warning: x\nfatal: no such ref\nfatal: second"), "no such ref")
        self.assertEqual(F.git_reason("error: a\nerror: b"), "\n    error: a\n    error: b")

    def test_main_fail_lines_on_stderr_without_quotes(self):
        root = pathlib.Path(self._t.name) / "root"
        (root / "content").mkdir(parents=True)
        (root / "sources.toml").write_text('[[source]]\nid = "wrongid"\nrepo = "o/wrongid"\n'
                                           '[[source]]\nid = "none"\nrepo = "o/none"\n')
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(F, "ROOT", root), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as e:
            F.main()
        self.assertEqual(e.exception.code, 1)
        self.assertIn("FAIL  wrongid    portfolio/case.toml has id other, expected wrongid\n", err.getvalue())
        self.assertIn("kept as they were: wrongid", err.getvalue())
        self.assertIn("ok    none", out.getvalue())
        self.assertNotIn("FAIL", out.getvalue())
        self.assertNotIn("'", err.getvalue())

    # row P1: a source with `local = true` is not fetched and does not fail the run
    def test_main_skips_a_local_source(self):
        root = pathlib.Path(self._t.name) / "root-local"
        (root / "content" / "mine").mkdir(parents=True)
        (root / "content" / "mine" / "case.toml").write_text('id = "mine"\n')
        (root / "sources.toml").write_text('[[source]]\nid = "mine"\nlocal = true\n')
        out = io.StringIO()
        with mock.patch.object(F, "ROOT", root), contextlib.redirect_stdout(out):
            F.main()
        self.assertIn("local mine", out.getvalue())
        self.assertEqual((root / "content" / "mine" / "case.toml").read_text(), 'id = "mine"\n')
        self.assertFalse((root / "content" / "mine" / "facts.json").exists())

    # 6 facts before the folder, only when changed
    def test_rejected_folder_still_refreshes_facts(self):
        d = self.old("wrongid")
        with self.assertRaises(F.FetchError):
            self.run_fetch("wrongid")
        facts = json.loads((d / "facts.json").read_text())
        self.assertEqual(facts["commits"], 1)
        self.assertFalse(facts["folder"])
        self.assert_kept("wrongid")

    def test_facts_not_rewritten_when_unchanged(self):
        self.run_fetch("none")
        p = self.content / "none" / "facts.json"
        os.utime(p, (1, 1))
        self.run_fetch("none")
        self.assertEqual(p.stat().st_mtime, 1)

    # 7 first commit across roots
    def test_first_commit_is_earliest_root(self):
        f = self.run_fetch("roots")
        self.assertEqual(f["first_commit"], "2025-01-01T00:00:00Z")
        self.assertEqual(f["commits"], 3)

    # 8 git version note
    def test_docstring_notes_no_cone(self):
        self.assertIn("--no-cone", F.__doc__)

    # check_folder seam
    def test_failing_check_keeps_old(self):
        self.old("good")

        def reject(path):
            self.assertEqual(path, self.content / ".good.new")
            self.assertTrue((path / "case.md").exists())
            raise F.FetchError("tools/check.py rejected the folder")
        with mock.patch.object(F, "check_folder", reject), self.assertRaisesRegex(F.FetchError, "rejected"):
            self.run_fetch("good")
        self.assert_kept("good")

    def test_default_check_skips_without_script(self):
        err = io.StringIO()
        with mock.patch.object(F, "ROOT", pathlib.Path(self._t.name)), contextlib.redirect_stderr(err):
            REAL_CHECK(self.content)
        self.assertIn("tools/check.py not found", err.getvalue())

    def test_default_check_runs_script_and_rejects(self):
        root = pathlib.Path(self._t.name)
        (root / "tools").mkdir()
        (root / "tools" / "check.py").write_text("import sys; print('bad', sys.argv[1]); sys.exit(1)\n")
        with mock.patch.object(F, "ROOT", root), \
                self.assertRaisesRegex(F.FetchError, r"rejected the folder\n    bad "):
            REAL_CHECK(self.content)


class PinTest(unittest.TestCase):
    """take_ui(): which commit of the library the pin may name (row AM-8)."""

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base = pathlib.Path(d.name)
        (self.base / "o").mkdir()
        p = mock.patch.object(F, "BASE_URL", f"file://{self.base}/")
        p.start()
        self.addCleanup(p.stop)
        make_repo(self.base, "kit", {"ui/lib/a.js": b"1"}, extra=two_roots)   # main: the first commit, and a merge
        out = lambda *a: subprocess.run(["git", *a], cwd=self.base / "o" / "kit.git", check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
        self.merge, self.plain = out("rev-parse", "main"), out("rev-parse", "main^1")

    def release(self, name, says):
        def tagged(work):
            sh("commit", "-q", "--allow-empty", "-m", f"kit 1\n\n{says}\n", cwd=work)
            sh("tag", "v1", cwd=work)
        make_repo(self.base, name, {"a": b"a"}, extra=tagged)

    def take(self, commit, **pin):
        with tempfile.TemporaryDirectory() as tmp:
            return F.take_ui(tmp, {"repo": "o/kit", "commit": commit, "take": ["ui/lib/*"], **pin})

    def test_a_merge_commit_needs_no_release(self):
        self.assertEqual(self.take(self.merge), ({"lib/a.js": b"1"}, self.merge))

    def test_another_commit_is_taken_only_when_a_release_was_built_from_it(self):
        with self.assertRaisesRegex(F.FetchError, "is not a merge commit"):
            self.take(self.plain)
        self.release("free", f"Built from ui/ of o/kit at {self.plain[:7]}.")
        self.assertEqual(self.take(self.plain, release="o/free v1"), ({"lib/a.js": b"1"}, self.plain))
        self.release("else", f"Built from ui/ of o/kit at {self.merge[:7]}.")
        with self.assertRaisesRegex(F.FetchError, "was not built from"):
            self.take(self.plain, release="o/else v1")
        with self.assertRaises(F.FetchError):
            self.take(self.plain, release="o/free v2")


if __name__ == "__main__":
    unittest.main()
