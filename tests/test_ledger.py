"""Restructure step E4: the fact gate over a folder's ledger, proposed/ stays unpublished, the reviewed date.

tests/fixtures/check/pass/ledger/ledger.jsonl holds every line of the good fixture folder.
Standard library only: python3 -m unittest tests.test_ledger
"""
import contextlib
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

TESTS = pathlib.Path(__file__).resolve().parent
ROOT = TESTS.parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import check  # noqa: E402
import fetch as F  # noqa: E402
from test_fetch import make_repo  # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "check"
LEDGER = FIX / "pass" / "ledger" / "ledger.jsonl"


class Gate(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = pathlib.Path(t.name)
        self.folder = self.tmp / "good"
        shutil.copytree(FIX / "good", self.folder)
        shutil.copyfile(LEDGER, self.folder / "ledger.jsonl")

    def findings(self):
        rep = check.check_folder(self.folder, denylist=FIX / "denylist.txt",
                                 sources=check.source_ids(FIX / "sources.toml"))
        return [(pathlib.Path(i["file"]).name, i["level"], i["rule"], i["message"]) for i in rep.items]

    def edit(self, rel, old, new):
        p = self.folder / rel
        text = p.read_text(encoding="utf-8")
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1), encoding="utf-8")

    def assert_planted(self, name, item):
        found = [f for f in self.findings() if f[2] == "ledger.fact"]
        self.assertEqual([(f[0], f[1]) for f in found], [(name, "error")], found)
        self.assertIn(item, found[0][3])

    def test_a_good_ledger_passes(self):
        self.assertEqual(self.findings(), [])

    def test_no_ledger_warns_and_passes(self):
        (self.folder / "ledger.jsonl").unlink()
        self.assertEqual([(f[1], f[2]) for f in self.findings()], [("warning", "ledger.missing")])

    def test_a_planted_number_fails_in_case_md(self):
        self.edit("case.md", "one change per failing fixture.", "one change per failing fixture. It took 4173 runs.")
        self.assert_planted("case.md", "number not found: 4173")

    def test_a_planted_number_fails_in_case_toml(self):
        self.edit("case.toml", 'label = "folder"', 'label = "folder, 4173 times"')
        self.assert_planted("case.toml", "4173")

    def test_a_planted_number_fails_in_a_diagram(self):
        self.edit("diagrams/loop.json", '"caption": "', '"caption": "Run 4173 times. ')
        self.assert_planted("loop.json", "4173")

    def plant_toml(self, old, new):
        self.edit("case.toml", old, new)
        tomllib.loads((self.folder / "case.toml").read_text(encoding="utf-8"))   # the form is valid TOML
        found = [f for f in self.findings() if f[2] == "ledger.fact"]
        self.assertTrue(any(f[0] == "case.toml" and "4173" in f[3] for f in found), found)

    def test_a_planted_number_in_an_inline_table(self):
        self.plant_toml('[links]\nlive = "https://example.org/good/"',
                        'links = {live = "https://example.org/good/", more = "4173 fixtures"}')

    def test_a_planted_number_in_an_array_over_several_lines(self):
        self.plant_toml('[links]', 'extra = [\n  {at = "4173 fixtures"},\n]\n\n[links]')

    def test_a_planted_number_in_a_literal_multiline_string(self):
        self.plant_toml('[links]', "extra = '''\nIt took 4173 runs.\n'''\n\n[links]")

    def test_a_planted_number_under_a_quoted_key(self):
        self.plant_toml('[links]', '"extra" = "4173 runs"\n\n[links]')

    def test_a_denylisted_term_written_as_a_json_escape(self):
        term = check.load_denylist(FIX / "denylist.txt")[0].text
        escaped = "".join(f"\\u{ord(ch):04x}" for ch in term)
        with (self.folder / "ledger.jsonl").open("a", encoding="utf-8") as fh:
            fh.write('{"text": "' + escaped + '"}\n')
        self.assertIn(("ledger.jsonl", "error", "denylist"), [f[:3] for f in self.findings()])

    def test_a_staged_folder_warns_of_a_dropped_number(self):
        self.folder.rename(self.tmp / ".good.new")
        self.folder = self.tmp / ".good.new"
        shutil.copytree(self.folder, self.tmp / "good")
        self.edit("case.toml", 'value = "8"', 'value = "1"')
        found = self.findings()
        self.assertTrue(any(f[2] == "ledger.fact" and f[1] == "warning" and "'8'" in f[3] for f in found), found)

    def test_facts_allow_admits_an_item(self):
        self.edit("case.md", "one change per failing fixture.", "one change per failing fixture. It took 4173 runs.")
        (self.folder / "facts-allow.txt").write_text("4173 runs\n", encoding="utf-8")
        self.assertEqual(self.findings(), [])

    def test_the_folders_own_dates_need_no_record(self):
        self.edit("case.toml", "updated = 2026-12-10", "updated = 2031-01-02\nreviewed = 2031-01-03\n"
                  'last_read = "0123456789abcdef0123456789abcdef01234567"')
        self.assertEqual(self.findings(), [])

    def test_a_changed_copy_of_the_gate_fails_the_folder(self):
        copy = self.tmp / "gate"
        shutil.copytree(check.GATE_DIR, copy, ignore=shutil.ignore_patterns("__pycache__"))
        with (copy / "factgate.py").open("a", encoding="utf-8") as fh:
            fh.write("\n# changed\n")
        with mock.patch.object(check, "GATE_DIR", copy):
            found = self.findings()
        self.assertEqual([(f[1], f[2]) for f in found], [("error", "ledger.gate")], found)

    def test_the_copy_matches_its_pin(self):
        pin = tomllib.loads((check.GATE_DIR / "PIN.toml").read_text(encoding="utf-8"))
        self.assertRegex(pin["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(set(pin["sha256"]), {"factgate.py", "extract.py", "LICENSE"})
        for name, want in pin["sha256"].items():
            self.assertEqual(hashlib.sha256((check.GATE_DIR / name).read_bytes()).hexdigest(), want, name)


class Pins(unittest.TestCase):
    def test_the_two_pins_of_the_toolkit_are_one_commit(self):
        pin = tomllib.loads((check.GATE_DIR / "PIN.toml").read_text(encoding="utf-8"))
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["devDependencies"]["toolkit"].rpartition("#")[2], pin["commit"])

    @unittest.skipUnless(os.environ.get("BROWSER_TESTS") == "1" and
                         (ROOT / "node_modules" / "toolkit" / "narrative").is_dir(), "browser tier, after npm ci")
    def test_the_copy_equals_the_installed_toolkit(self):
        for name in ("factgate.py", "extract.py"):
            self.assertEqual((check.GATE_DIR / name).read_bytes(),
                             (ROOT / "node_modules" / "toolkit" / "narrative" / name).read_bytes(), name)


class Fetch(unittest.TestCase):
    def test_the_ledger_is_fetched_and_proposed_is_not(self):
        with tempfile.TemporaryDirectory() as t:
            base = pathlib.Path(t)
            (base / "o").mkdir()
            make_repo(base, "p", {"portfolio/case.toml": b'id = "p"\n', "portfolio/ledger.jsonl": b"{}\n",
                                  "portfolio/proposed/case.md": b"WAITS", "portfolio/shots/proposed": b"kept"})
            content, tmp = base / "content", base / "tmp"
            content.mkdir()
            tmp.mkdir()
            with mock.patch.multiple(F, BASE_URL=f"file://{base}/", check_folder=lambda path: None):
                F.fetch({"id": "p", "repo": "o/p"}, tmp, content)
            self.assertEqual(sorted(x.relative_to(content / "p").as_posix() for x in (content / "p").rglob("*")),
                             ["case.toml", "facts.json", "ledger.jsonl", "shots", "shots/proposed"])


class AllowNote(unittest.TestCase):
    def test_new_lines_of_facts_allow_are_said_in_the_run_and_its_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            (base / "o").mkdir()
            make_repo(base, "p", {"portfolio/case.toml": b'id = "p"\n',
                                  "portfolio/facts-allow.txt": b"# why\n4173 runs\nold line\n"})
            content, work, summary = base / "content", base / "tmp", base / "summary.md"
            (content / "p").mkdir(parents=True)
            work.mkdir()
            (content / "p" / "facts-allow.txt").write_text("old line\n", encoding="utf-8")
            out = io.StringIO()
            with mock.patch.multiple(F, BASE_URL=f"file://{base}/", check_folder=lambda path: None), \
                    mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}), contextlib.redirect_stdout(out):
                F.fetch({"id": "p", "repo": "o/p"}, work, content)
            line = "note  p  facts-allow.txt: 1 new line(s) let past the fact gate\n"
            self.assertEqual(out.getvalue(), line)
            self.assertEqual(summary.read_text(encoding="utf-8"), line)


class Built(unittest.TestCase):
    """One project of this repo's content, built with and without the new things."""

    def build(self, change=None):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        root = pathlib.Path(t.name) / "repo"
        root.mkdir()
        shutil.copyfile(ROOT / "site.toml", root / "site.toml")
        for d in ("content", "templates", "design"):
            shutil.copytree(ROOT / d, root / d)
        if (ROOT / "cv.toml").exists():
            shutil.copyfile(ROOT / "cv.toml", root / "cv.toml")
        if change:
            change(root / "content" / "groovebox")
        build.build(root)
        return {p.relative_to(root / "site").as_posix(): p.read_bytes()
                for p in sorted((root / "site").rglob("*")) if p.is_file()}

    def test_proposed_and_the_ledger_are_not_shown(self):
        def change(folder):
            (folder / "proposed" / "diagrams").mkdir(parents=True)
            (folder / "proposed" / "case.md").write_text("WAITSFORPEDRO", encoding="utf-8")
            (folder / "proposed" / "case.toml").write_text('line = "WAITSFORPEDRO"\n', encoding="utf-8")
            (folder / "ledger.jsonl").write_text('{"text": "WAITSFORPEDRO"}\n', encoding="utf-8")
        plain, with_it = self.build(), self.build(change)
        self.assertEqual(sorted(with_it), sorted(plain))
        self.assertEqual([n for n in plain if plain[n] != with_it[n]], [])

    def test_a_reviewed_date_is_shown_and_its_absence_changes_nothing(self):
        def change(folder):
            p = folder / "case.toml"
            text = p.read_text(encoding="utf-8")
            p.write_text("reviewed = 2031-01-03\n" + text, encoding="utf-8")
        self.assertNotIn("reviewed", tomllib.loads((ROOT / "content/groovebox/case.toml").read_text("utf-8")))
        plain, with_it = self.build(), self.build(change)
        deep = "work/groovebox/deep/index.html"
        # the brief prints the deep page's word count, which the new row raises; nothing else of any page moves
        count = lambda b: re.sub(rb'<span class="n">[\d,]+</span> words', b"N words", b)
        self.assertEqual([n for n in plain if count(plain[n]) != count(with_it[n])], [deep])
        self.assertNotIn(b"<dt>Reviewed</dt>", plain[deep])
        self.assertIn(b"<dt>Reviewed</dt><dd>2031-01-03</dd>", with_it[deep])


if __name__ == "__main__":
    unittest.main()
