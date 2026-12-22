"""Restructure step E4: the fact gate over a folder's ledger, proposed/ stays unpublished, the reviewed date.

tests/fixtures/check/pass/ledger/ledger.jsonl holds every line of the good fixture folder.
Standard library only: python3 -m unittest tests.test_ledger
"""
import hashlib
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

    def test_facts_allow_admits_an_item(self):
        self.edit("case.md", "one change per failing fixture.", "one change per failing fixture. It took 4173 runs.")
        (self.folder / "facts-allow.txt").write_text("4173 runs\n", encoding="utf-8")
        self.assertEqual(self.findings(), [])

    def test_the_folders_own_dates_need_no_record(self):
        self.edit("case.toml", "updated = 2026-11-27", "updated = 2031-01-02\nreviewed = 2031-01-03\n"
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
