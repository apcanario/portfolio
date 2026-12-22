"""tools/gate.py: a folder that fails or crashes check.py is left out of the build, and nothing it prints, in the
annotations or the step summary, carries a denylisted term."""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "check"
sys.path.insert(0, str(ROOT / "tools"))
import check  # noqa: E402
import gate  # noqa: E402


def content_with(tmp, **bad):
    """content/ with a passing `good` and, for each name, a copy of good/ with notes.md replaced by those bytes."""
    content = pathlib.Path(tmp) / "content"
    content.mkdir()
    shutil.copytree(FIX / "good", content / "good")
    for name, notes in bad.items():
        shutil.copytree(FIX / "good", content / name)
        t = content / name / "case.toml"
        t.write_text(t.read_text().replace('id = "good"', f'id = "{name}"'))
        (content / name / "notes.md").write_bytes(notes)
    srcs = pathlib.Path(tmp) / "sources.toml"
    srcs.write_text("".join(f'[[source]]\nid = "{i}"\nrepo = "x/{i}"\n' for i in ("good", *bad)))
    return content, srcs


class Gate(unittest.TestCase):
    def run_gate(self, content, srcs, to, env=None):
        return subprocess.run([sys.executable, str(ROOT / "tools" / "gate.py"), "--content", str(content), "--to",
                               str(to), "--denylist", str(FIX / "denylist.txt"), "--sources", str(srcs)],
                              capture_output=True, text=True, env={**os.environ, **(env or {})})

    def test_invalid_utf8_is_left_out_not_a_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            content, srcs = content_with(tmp, badbytes=b"# Notes\n\n- \xff\xfe broken\n")
            r = self.run_gate(content, srcs, pathlib.Path(tmp) / "out")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertNotIn("Traceback", r.stderr)
            self.assertIn("left out of the build: badbytes (its committed snapshot fails check.py: encoding)", r.stdout)
            self.assertIn("notes.md,line=3::badbytes: encoding:", r.stdout)
            self.assertEqual(sorted(p.name for p in content.iterdir()), ["good"])

    def test_a_crash_leaves_the_folder_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            content, srcs = content_with(tmp, other=(FIX / "good" / "notes.md").read_bytes())
            real = check.check_folder

            def boom(folder, **k):
                if pathlib.Path(folder).name == "other":
                    raise RuntimeError("zorblax")  # an exception text is never printed: it may quote anything
                return real(folder, **k)
            check.check_folder = boom
            try:
                left = gate.gate(content, pathlib.Path(tmp) / "out", FIX / "denylist.txt", srcs)
            finally:
                check.check_folder = real
            self.assertEqual([(i, [e["rule"] for e in errs]) for i, errs, _ in left], [("other", ["check.crash"])])
            self.assertNotIn("zorblax", left[0][1][0]["message"])
            self.assertEqual(sorted(p.name for p in content.iterdir()), ["good"])

    def test_no_term_in_annotations_or_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            content, srcs = content_with(tmp, leak=b"# Notes\n\n- Called Zorblax.\n- Z\xd0\xberblax again.\n")
            (content / "leak" / "quux-corp.md").write_text("# x\n")
            summary = pathlib.Path(tmp) / "summary.md"
            r = self.run_gate(content, srcs, pathlib.Path(tmp) / "out", {"GITHUB_STEP_SUMMARY": str(summary)})
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("notes.md,line=3::leak: denylist: holds a term of the denylist (denylist.txt line 3)",
                          r.stdout)
            self.assertIn("notes.md,line=4::", r.stdout)
            out = check.fold(r.stdout + r.stderr + summary.read_text())
            for t in ("zorblax", "quux"):
                self.assertNotIn(t, out)


def steps(text):
    """{step name or uses: its block of text}, in order, from the workflow (no YAML library on the runner)."""
    import re
    out = {}
    for block in re.split(r"\n(?=      - )", text.split("\n    steps:\n", 1)[1]):
        m = re.match(r"\s*- (?:name|uses): (.+)", block)
        if m:
            out[m.group(1).strip()] = block
    return out


class Workflow(unittest.TestCase):
    """README hard rule 5: a failing folder is only left out. No step before the deploy that a content change can
    fail stops it, except the denylist check of site/ (finding 1)."""

    def setUp(self):
        self.steps = steps((ROOT / ".github" / "workflows" / "site.yml").read_text(encoding="utf-8"))
        self.names = list(self.steps)

    def find(self, start):
        return next(n for n in self.names if n.startswith(start))

    def test_order(self):
        # lean (6 Dec 2026): the gate, the build and the denylist check, then the deploy; the checks that only mark
        # the run (the rule pack, the tests) come after it, so they can never keep the site from going out
        at = {k: self.names.index(self.find(k)) for k in ("Leave out", "Test the builder", "Build", "No denylisted",
                                                         "Verify", "Deploy", "Mark the run")}
        self.assertLess(at["Leave out"], at["Build"])
        self.assertLess(at["Build"], at["No denylisted"])
        self.assertLess(at["No denylisted"], at["Deploy"])
        self.assertLess(at["Deploy"], at["Verify"])
        self.assertLess(at["Deploy"], at["Test the builder"])
        self.assertLess(at["Test the builder"], at["Mark the run"])

    def test_only_the_denylist_check_stops_the_deploy(self):
        for start in ("Fetch sources", "Commit what", "Leave out", "Install Playwright", "Test the builder", "Verify"):
            block = self.steps[self.find(start)]
            self.assertIn("continue-on-error: true", block, start)
            sid = __import__("re").search(r"\n\s+id: (\w+)", block).group(1)
            self.assertIn(f"steps.{sid}.outcome == 'failure'", self.steps[self.find("Mark the run")], start)
        self.assertNotIn("continue-on-error: true", self.steps[self.find("No denylisted")])


if __name__ == "__main__":
    unittest.main()
