"""tools/check.py: every rule fails on its fixture, naming the file and line, and passes on a passing one.

tests/fixtures/check/good/ is a folder that meets every rule. Each fixture under fail/<case>/ and pass/<case>/ is an
overlay: its files replace or add to a copy of good/ (expect.toml is not copied; its `delete` list removes files).
`base = "pages"` in expect.toml takes pages/ in the place of good/: two pages of projects (content/pages/, row PF-37).
A fail fixture's expect.toml names the rule, the file and the line the finding must carry.
fixtures/check/site/ holds small built sites for `check.py --site`.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "check"
sys.path.insert(0, str(ROOT / "tools"))
import check  # noqa: E402


def build(overlay, tmp, name="good"):
    expect = tomllib.loads((overlay / "expect.toml").read_text(encoding="utf-8"))
    base = expect.get("base", "good")
    dst = pathlib.Path(tmp) / (base if name == "good" else name)
    shutil.copytree(FIX / base, dst)
    for p in sorted(overlay.rglob("*")):
        if p.is_file() and p.name != "expect.toml":
            t = dst / p.relative_to(overlay)
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, t)
    for rel in expect.get("delete", []):
        (dst / rel).unlink()
    return dst, expect


def run(folder, expect):
    return check.check_folder(folder, denylist=FIX / expect.get("denylist", "denylist.txt"),
                              sources=check.source_ids(FIX / expect.get("sources", "sources.toml")))


class Fails(unittest.TestCase):
    def test_every_fail_fixture(self):
        cases = sorted((FIX / "fail").iterdir())
        self.assertGreater(len(cases), 40)
        for case in cases:
            with self.subTest(case=case.name), tempfile.TemporaryDirectory() as tmp:
                folder, expect = build(case, tmp)
                rep = run(folder, expect)
                want = (str(folder / expect["file"]), expect["line"], expect["rule"], expect["level"])
                got = [(i["file"], i["line"], i["rule"], i["level"]) for i in rep.items]
                self.assertIn(want, got, f"{case.name}: expected {want[2]} at {expect['file']}:{expect['line']}; "
                              f"got {[check.fmt(i) for i in rep.items]}")
                printed = [check.fmt(i) for i in rep.items if i["rule"] == expect["rule"]]
                self.assertTrue(any(f"{expect['file']}:{expect['line']}: " in p for p in printed), printed)
                if expect["level"] == "error":
                    self.assertTrue(rep.errors(), case.name)

    def test_every_rule_has_a_fail_fixture(self):
        rules = {tomllib.loads((c / "expect.toml").read_text())["rule"] for c in (FIX / "fail").iterdir()}
        self.assertEqual(set(check.RULES) - rules, set(), "a documented rule with no failing fixture")


class Passes(unittest.TestCase):
    def test_rule_ids_are_documented(self):
        for r in check.RULES:
            self.assertIn(r, check.__doc__, r)

    def test_every_pass_fixture(self):
        cases = sorted((FIX / "pass").iterdir())
        for case in cases:
            with self.subTest(case=case.name), tempfile.TemporaryDirectory() as tmp:
                folder, expect = build(case, tmp, expect_name(case))
                rep = run(folder, expect)
                self.assertEqual([check.fmt(i) for i in rep.errors()], [], case.name)
                warned = sorted({i["rule"] for i in rep.items if i["level"] == "warning"})
                unrecorded = [] if (folder / "ledger.jsonl").exists() or not (folder / "case.toml").exists() else ["ledger.missing"]   # step E4
                self.assertEqual(warned, sorted(expect.get("warn", []) + unrecorded), case.name)

    def test_the_cli_exit_codes_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            good, _ = build(FIX / "pass" / "base", tmp)
            args = ["--denylist", str(FIX / "denylist.txt"), "--sources", str(FIX / "sources.toml")]
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), str(good), *args, "--json"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue(json.loads(r.stdout)["ok"])
        with tempfile.TemporaryDirectory() as tmp:
            bad, _ = build(FIX / "fail" / "denylist", tmp)
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), str(bad), *args],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("notes.md:4: denylist:", r.stdout)
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), str(bad), *args, "--json"],
                               capture_output=True, text=True)
            out = json.loads(r.stdout)
            self.assertFalse(out["ok"])
            self.assertEqual(out["checked"][str(bad)]["rules"], ["denylist"])


def expect_name(case):
    return tomllib.loads((case / "expect.toml").read_text()).get("folder", "good")


class Words(unittest.TestCase):
    def test_how_a_word_is_counted(self):
        # Pinned, not endorsed: a word is a run of letters, digits, apostrophes and hyphens (docs/CONTRACT.md), so a
        # number with a comma or point counts as two. Changing the pattern moves every field's count.
        cases = {"end-to-end": 1, "A3": 1, "24 vibes": 2, "1,500": 2, "3.5": 2, "foo - bar": 3, "e.g.": 2,
                 "it’s": 1}
        for s, n in cases.items():
            with self.subTest(s=s):
                self.assertEqual(len(check.words(s)), n)


class Openings(unittest.TestCase):
    """Row N1, why.opening: across the folders checked, no two `why` begin with the same two words (case and the
    apostrophe's form ignored); a warning on the later folder's `why` line, naming the earlier folder."""

    def openings(self, case):
        folders = sorted(p for p in (FIX / "opening" / case).iterdir() if p.is_dir())
        return folders, check.check_openings(folders, check.Report())

    def test_fail(self):
        for case in ("fail", "fail-apostrophe"):
            with self.subTest(case=case):
                folders, rep = self.openings(case)
                expect = tomllib.loads((FIX / "opening" / case / "expect.toml").read_text(encoding="utf-8"))
                got = [(i["file"], i["line"], i["rule"], i["level"]) for i in rep.items]
                self.assertEqual(got, [(str(FIX / "opening" / case / expect["file"]), expect["line"], expect["rule"],
                                        expect["level"])], [check.fmt(i) for i in rep.items])
                self.assertIn(f"as {expect['names']}'s does", rep.items[0]["message"])
                self.assertEqual(rep.errors(), [])

    def test_pass(self):
        # "I wanted", "I needed", "I’ve been": the same first word is not the same opening
        _, rep = self.openings("pass")
        self.assertEqual([check.fmt(i) for i in rep.items], [])

    def test_pass_missing(self):
        # three has no `why`, four's case.toml does not parse (its `why` would repeat one's): both skipped, beside
        # two distinct passages; no finding, no crash
        _, rep = self.openings("pass-missing")
        self.assertEqual([check.fmt(i) for i in rep.items], [])

    def test_a_folder_named_twice_is_not_its_own_twin(self):
        one = FIX / "opening" / "pass" / "one"
        for folders in ([one, one], [one, pathlib.Path(str(one) + "/.")], [one, one / ".." / "one"]):
            with self.subTest(folders=folders):
                self.assertEqual([check.fmt(i) for i in check.check_openings(folders, check.Report()).items], [])
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), str(one), str(one), "--json"],
                           capture_output=True, text=True)
        self.assertNotIn("why.opening", r.stdout)

    def test_a_composed_and_a_decomposed_accent_are_the_same_opening(self):
        with tempfile.TemporaryDirectory() as tmp:
            folders = []
            for name, why in (("one", "É assim que começa."), ("two", "É assim, de novo.")):
                d = pathlib.Path(tmp) / name
                d.mkdir()
                (d / "case.toml").write_text(f'id = "{name}"\nwhy = {json.dumps(why)}\n', encoding="utf-8")
                folders.append(d)
            rep = check.check_openings(folders, check.Report())
            self.assertEqual([(pathlib.Path(i["file"]).parent.name, i["rule"], i["level"]) for i in rep.items],
                             [("two", "why.opening", "warning")])

    def test_documented(self):
        self.assertIn("why.opening", check.__doc__)

    def test_the_cli_runs_it_across_the_folders_it_checks(self):
        folders = sorted(str(p) for p in (FIX / "opening" / "fail").iterdir() if p.is_dir())
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), *folders, "--json"],
                           capture_output=True, text=True)
        found = [i for i in json.loads(r.stdout)["findings"] if i["rule"] == "why.opening"]
        self.assertEqual([(pathlib.Path(i["file"]).parent.name, i["level"]) for i in found], [("three", "warning")])
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), folders[0], "--json"],
                           capture_output=True, text=True)
        self.assertNotIn("why.opening", r.stdout, "one folder named: nothing to compare it with")

    def test_the_five_passages_of_narrative_md(self):
        """The passages agreed on 29 Nov 2026 pass why.words and why.opening, and have at most three sentences."""
        import re
        text = (ROOT / "docs" / "NARRATIVE.md").read_text(encoding="utf-8")
        passages = re.findall(r"^> (.+)$", text, re.M)
        self.assertGreaterEqual(len(passages), 5)   # five on 29 Nov 2026; one more per project since (row T4)
        with tempfile.TemporaryDirectory() as tmp:
            folders = []
            for n, why in enumerate(passages):
                d = pathlib.Path(tmp) / f"p{n}"
                d.mkdir()
                (d / "case.toml").write_text(f"why = {json.dumps(why, ensure_ascii=False)}\n", encoding="utf-8")
                folders.append(d)
                self.assertLessEqual(len(check.words(why)), 64, why)
                self.assertLessEqual(len(check.sentences(why)), 3, why)
            self.assertEqual([check.fmt(i) for i in check.check_openings(folders, check.Report()).items], [])


class Site(unittest.TestCase):
    """A denylisted term in a built site fails --site; employer entries are exempt under cv/ only."""

    def site(self, name):
        # the fixture site.toml with the switch off: the repo's own names the employer since 13 Dec 2026, and the
        # fixture denylist holds an employer entry (test_name_employer_conflict covers the two together)
        return check.check_site(FIX / "site" / name, denylist=FIX / "denylist.txt",
                                site_toml=FIX / "site-toml" / "name-employer-false.toml")

    def test_pass(self):
        self.assertEqual([check.fmt(i) for i in self.site("pass").errors()], [])

    def test_plain(self):
        got = [(pathlib.Path(i["file"]).name, i["line"]) for i in self.site("fail-plain").errors()]
        self.assertIn(("index.html", 2), got)

    def test_split_by_a_tag_and_an_entity(self):
        # the finding names the denylist line (3: zorblax, 4: quux corp), never the term
        terms = {i["message"] for i in self.site("fail-split").errors()}
        self.assertTrue(any("denylist.txt line 3" in t for t in terms) and any("denylist.txt line 4" in t
                                                                              for t in terms), terms)
        self.assertFalse(any("zorblax" in t.lower() or "quux" in t.lower() for t in terms), terms)
        self.assertTrue(self.site("fail-entity").errors())

    def test_employer_outside_cv(self):
        errs = self.site("fail-employer").errors()
        self.assertEqual([(pathlib.Path(i["file"]).parts[-3:], i["line"]) for i in errs],
                         [(("work", "x", "index.html"), 2)])

    def test_cli(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), "--site",
                            str(FIX / "site" / "fail-plain"), "--denylist", str(FIX / "denylist.txt")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("index.html:2: denylist:", r.stdout)
        self.assertNotIn("zorblax", r.stdout.lower())

    def test_file_name(self):
        errs = self.site("fail-filename").errors()
        self.assertEqual([(i["rule"], pathlib.Path(i["file"]).name) for i in errs],
                         [("denylist", check.WITHHELD_NAME)], errs)

    def test_utf16_and_soft_hyphen(self):
        got = [(pathlib.Path(i["file"]).name, i["line"], i["rule"]) for i in self.site("fail-utf16").errors()]
        self.assertIn(("index.html", 2, "denylist"), got)
        # the built site is not held to the encoding rule (it is the build's output, not a contract file)
        self.assertNotIn("encoding", {r for _, _, r in got})

    def test_folds(self):
        """Row R8, each failing fixture breaks one rule of the folds, at its page and line: two figures open in one
        section, a folded figure's summary without its number, a link to a folded figure, to content inside a closed
        <details>, to no element. The passing site has a figure open and one folded, a link to a closed <details> (its
        summary shows) and to an open figure."""
        self.assertEqual([check.fmt(i) for i in self.site("pass").errors()], [])
        want = {"fail-figures": ("site.figures", 4, "shows 2 figures open"),
                "fail-fold-summary": ("site.figures", 4, "figure number"),
                "fail-target-fold": ("site.target", 12, "targets a folded figure"),
                "fail-target-hidden": ("site.target", 12, "hidden inside a closed <details>"),
                "fail-target-dead": ("site.target", 12, "no element has the id")}
        for name, (rule, line, words) in want.items():
            with self.subTest(name=name):
                errs = self.site(name).errors()
                self.assertEqual([(i["rule"], i["line"]) for i in errs], [(rule, line)], [check.fmt(i) for i in errs])
                self.assertIn(words, errs[0]["message"])
        for rule in ("site.figures", "site.target"):
            self.assertIn(rule, check.__doc__)

    def test_name_employer_conflict(self):
        """name_employer = true with an employer entry: one finding that says why, besides any hit."""
        rep = check.check_site(FIX / "site" / "pass", denylist=FIX / "denylist.txt",
                               site_toml=FIX / "site-toml" / "name-employer-true.toml")
        errs = [i for i in rep.errors() if i["rule"] == "site.employer"]
        self.assertEqual(len(errs), 1, [check.fmt(i) for i in rep.items])
        self.assertEqual((pathlib.Path(errs[0]["file"]).name, errs[0]["line"]), ("name-employer-true.toml", 3))
        self.assertIn("denylist.txt line 5 is an employer entry", errs[0]["message"])
        self.assertNotIn("acmeco", errs[0]["message"].lower())
        rep = check.check_site(FIX / "site" / "pass", denylist=FIX / "denylist.txt",
                               site_toml=FIX / "site-toml" / "name-employer-false.toml")
        self.assertEqual([check.fmt(i) for i in rep.errors()], [])
        rep = check.check_site(FIX / "site" / "pass", denylist=FIX / "denylist-empty.txt",
                               site_toml=FIX / "site-toml" / "name-employer-true.toml")
        self.assertEqual([check.fmt(i) for i in rep.errors()], [], "no employer entry: no conflict")
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), "--site", str(FIX / "site" / "pass"),
                            "--denylist", str(FIX / "denylist.txt"), "--site-toml",
                            str(FIX / "site-toml" / "name-employer-true.toml")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("name-employer-true.toml:3: site.employer: name_employer = true", r.stdout)


TERMS = ("zorblax", "quux", "acmeco")


class NoTermIsPrinted(unittest.TestCase):
    """The repo and its Actions logs are public: no output of check.py carries a denylisted term (finding 3)."""

    def test_every_fail_fixture_text_and_json(self):
        args = ["--denylist", str(FIX / "denylist.txt"), "--sources", str(FIX / "sources.toml")]
        with tempfile.TemporaryDirectory() as tmp:
            folders = []
            for case in sorted((FIX / "fail").iterdir()):
                folder, _ = build(case, pathlib.Path(tmp) / case.name)
                folders.append(str(folder))
            for extra in ([], ["--json"]):
                r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), *folders, *args, *extra],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 1)
                self.assertIn("denylist", r.stdout)
                out = check.fold(r.stdout + r.stderr)
                for t in TERMS:
                    self.assertNotIn(t, out, f"{t!r} printed with {extra}")

    def test_a_message_that_would_quote_a_term_is_withheld(self):
        rep = check.Report(check.load_denylist(FIX / "denylist.txt"))
        rep.error("/x/zorblax/notes.md", 2, "cleared.quote", "a quote is attributed to 'Quux Corp'", "/x/zorblax")
        self.assertEqual(rep.items[0]["file"], f"/x/{check.WITHHELD_NAME}/notes.md")
        self.assertNotIn("quux", rep.items[0]["message"].lower())
        # a masked folder still counts its own errors, so main() never prints `ok` for it
        self.assertEqual(len(rep.errors("/x/zorblax")), 1)


class Robust(unittest.TestCase):
    """A folder the script cannot read fails; it never stops the run (finding 6)."""

    def test_a_crash_is_a_failing_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, _ = build(FIX / "pass" / "base", tmp)
            real = check._check_folder
            check._check_folder = lambda *a, **k: 1 / 0
            try:
                rep = check.check_folder(folder, denylist=FIX / "denylist.txt")
            finally:
                check._check_folder = real
            self.assertEqual([i["rule"] for i in rep.errors()], ["check.crash"])
            self.assertIn("ZeroDivisionError", rep.errors()[0]["message"])

    def test_invalid_utf8_in_every_file_kind_does_not_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, _ = build(FIX / "pass" / "base", tmp)
            for rel in ("case.toml", "case.md", "diagrams/ia.json", "notes.md", "facts.json"):
                p = folder / rel
                p.write_bytes(p.read_bytes() + b"\n\xff\xfe\n")
            rep = check.check_folder(folder, denylist=FIX / "denylist.txt",
                                     sources=check.source_ids(FIX / "sources.toml"))
            bad = {pathlib.Path(i["file"]).relative_to(folder).as_posix() for i in rep.errors()
                   if i["rule"] == "encoding"}
            self.assertEqual(bad, {"case.toml", "case.md", "diagrams/ia.json", "notes.md", "facts.json"})
            self.assertNotIn("check.crash", {i["rule"] for i in rep.items})
            msg = next(i["message"] for i in rep.errors() if i["file"].endswith("notes.md"))
            self.assertRegex(msg, r"byte \d+ \(0xff\), line \d+")

    def test_fold(self):
        self.assertEqual(check.fold("Zоrblаx"), "zorblax")
        self.assertEqual(check.fold("Zor​bl­ax"), "zorblax")
        self.assertEqual(check.fold("Ｚorblax"), "zorblax")
        self.assertEqual(check.fold("my_zorblax"), "my zorblax")
        self.assertEqual(check.fold("Canário\nx"), "canario\nx")


class Gate(unittest.TestCase):
    """tools/gate.py moves a failing folder out of content/ before the build and names it and its rule."""

    def test_failing_folder_is_left_out(self):
        import gate
        with tempfile.TemporaryDirectory() as tmp:
            content = pathlib.Path(tmp) / "content"
            content.mkdir()
            build(FIX / "pass" / "base", content)
            bad, _ = build(FIX / "fail" / "denylist", tmp + "/x")
            shutil.copytree(bad, content / "bad")
            (content / "bad" / "case.toml").write_text(
                (content / "bad" / "case.toml").read_text().replace('id = "good"', 'id = "bad"'))
            (content / "facts-only").mkdir()
            (content / "facts-only" / "facts.json").write_text("{}\n")
            srcs = pathlib.Path(tmp) / "sources.toml"
            srcs.write_text("".join(f'[[source]]\nid = "{i}"\nrepo = "x/{i}"\n' for i in ("good", "bad", "facts-only")))
            to = pathlib.Path(tmp) / "out"
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "gate.py"), "--content", str(content),
                                "--to", str(to), "--denylist", str(FIX / "denylist.txt"), "--sources", str(srcs)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("left out of the build: bad", r.stdout)
            self.assertIn("bad: denylist:", r.stdout)
            self.assertIn("notes.md,line=4::", r.stdout)
            self.assertEqual(sorted(p.name for p in content.iterdir()), ["facts-only", "good"])
            self.assertTrue((to / "bad" / "case.toml").exists())
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "gate.py"), "--content", str(content),
                                "--to", str(to), "--denylist", str(FIX / "denylist.txt"), "--sources", str(srcs)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_a_folder_over_a_length_limit_still_publishes(self):
        """R5: the field limits warn; a fetched folder over every one of them stays in the build. N1: so does one
        whose summary is over 25 words but not over 40, and whose why is over 65."""
        import gate
        with tempfile.TemporaryDirectory() as tmp:
            content = pathlib.Path(tmp) / "content"
            content.mkdir()
            folder = build(FIX / "pass" / "base", content)[0]
            text = (folder / "case.toml").read_text(encoding="utf-8")
            long = lambda n: '"' + " ".join(["word"] * n) + '"'
            for old, new in (('me = "Owner of the fixture."', f"me = {long(46)}"),
                             ('result = "The checker has a passing folder."', f"result = {long(36)}"),
                             ('text = "A second call."', f"text = {long(61)}"),
                             ('summary = "I wrote one folder that passes every rule, so each failing fixture changes '
                              'exactly one thing."', f"summary = {long(40)}"),
                             ('why = "The checker needs one folder that passes."', f"why = {long(66)}")):
                self.assertIn(old, text)
                text = text.replace(old, new)
            (folder / "case.toml").write_text(text, encoding="utf-8")
            rep = check.check_folder(folder, denylist=FIX / "denylist.txt",
                                     sources=check.source_ids(FIX / "sources.toml"))
            self.assertEqual(rep.errors(), [])
            self.assertEqual({"role.words", "decisions.words", "outcome.words", "summary.words", "why.words",
                              "ledger.missing"},
                             {i["rule"] for i in rep.items if i["level"] == "warning"})
            srcs = pathlib.Path(tmp) / "sources.toml"
            srcs.write_text('[[source]]\nid = "good"\nrepo = "x/good"\n')
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "gate.py"), "--content", str(content),
                                "--to", str(pathlib.Path(tmp) / "out"), "--denylist", str(FIX / "denylist.txt"),
                                "--sources", str(srcs)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual([p.name for p in content.iterdir()], ["good"])


class Learned(unittest.TestCase):
    """Row PF-WORK, Pedro, 26 Dec 2026: "Not everything needs a learning, sometimes it's just to be used"."""

    def rules(self, new):
        with tempfile.TemporaryDirectory() as tmp:
            folder = build(FIX / "pass" / "base", tmp)[0]
            f = folder / "case.toml"
            text, n = re.subn(r'(?m)^learned = .*\n', new, f.read_text(encoding="utf-8"))
            self.assertEqual(n, 1)
            f.write_text(text, encoding="utf-8")
            rep = check.check_folder(folder, denylist=FIX / "denylist.txt", sources=check.source_ids(FIX / "sources.toml"))
            return [(i["rule"], "outcome.learned" in i["message"]) for i in rep.errors()]

    def test_a_case_may_have_no_learning_but_not_an_empty_one(self):
        self.assertEqual(self.rules(""), [])
        for empty in ('learned = ""\n', 'learned = "  "\n'):
            self.assertEqual(self.rules(empty), [("toml.type", True)])


class Shape(unittest.TestCase):
    """Row LR1: one shape, a folder in the older one fails on one line; docs/TONE.md's list of words."""

    def test_an_old_folder_fails_on_one_line_that_says_what_to_do(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, expect = build(FIX / "fail" / "shape-old", tmp)
            rep = run(folder, expect)
            self.assertEqual([(i["level"], i["rule"]) for i in rep.items], [("error", "shape.old")])
            line, = [check.fmt(i) for i in rep.items]
            self.assertNotIn("\n", line)
            for said in ("old shape", "[[changes]]", "[outcome].learned", "`text`", "docs/CONTRACT.md"):
                self.assertIn(said, line)

    def test_the_gate_leaves_an_old_folder_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            content = pathlib.Path(tmp) / "content"
            content.mkdir()
            build(FIX / "fail" / "shape-old", content)
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "gate.py"), "--content", str(content),
                                "--to", str(pathlib.Path(tmp) / "out"), "--denylist", str(FIX / "denylist.txt"),
                                "--sources", str(FIX / "sources.toml")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("left out of the build: good", r.stdout)
            self.assertIn("good: shape.old: the folder is in the old shape", r.stdout)

    def test_what_makes_a_folder_old(self):
        for case, old in (({}, True), ({"outcome": {"result": "x", "not_measured": "y"}}, True), ({"outcome": "x"}, True),
                          ({"changes": []}, False), ({"outcome": {"learned": "x"}}, False)):
            with self.subTest(case=case):
                self.assertEqual(check.old_shape(case), old)

    def test_the_tone_list_is_tone_md(self):
        md = (ROOT / "docs" / "TONE.md").read_text(encoding="utf-8")
        listed = md.split("## Words that do not appear on a page", 1)[1].split("\n\n", 2)[1]
        said = [w.strip() for w in listed.split(".")[0].split(",")]
        said = [re.sub(r"\s*\(.*?\)", "", w) for w in said if w and "in general" not in w]
        self.assertEqual(sorted(said), sorted(check.TONE_WORDS))

    def test_the_tone_words_match_whole_words(self):
        for text, hit in (("Every call held.", True), ("Not measured yet", True), ("the recording", False),
                          ("throw a row of squares", True), ("a holder", False), ("upheld", False),
                          ("Needs work", True), ("verdicts", True), ("arrows", False)):
            with self.subTest(text=text):
                self.assertEqual(bool(check.TONE.search(text)), hit)

class Content(unittest.TestCase):
    """The folders of content/ that hold a case study pass (C3's folders are skipped while they are being written)."""

    def test_existing_folders(self):
        for fid in sorted(d.name for d in (ROOT / "content").iterdir() if (d / "case.toml").exists()):
            if not (ROOT / "content" / fid).is_dir():
                continue  # left out of this build by tools/gate.py, which already said why
            with self.subTest(fid=fid):
                rep = check.check_folder(ROOT / "content" / fid, sources=check.source_ids(ROOT / "sources.toml"))
                self.assertEqual([check.fmt(i) for i in rep.errors()], [])

    def test_every_folder_builds_with_warnings_only(self):
        """Row T2a: every folder of content/ passes with warnings only: the length, tone and count rules warn and never
        fail. (R5's "no folder over a limit" pinned the
        folders' words, which move with content; RUN.md: no test pins a figure that moves with content. Bundle 14
        replaced it with this.)"""
        soft = {"role.words", "decisions.words", "outcome.words", "why.words", "summary.words", "md.words",
                "md.shots", "tone.words", "changes.count", "changes.words"}
        folders = sorted(d for d in (ROOT / "content").iterdir() if (d / "case.toml").exists())
        self.assertTrue(folders)
        for folder in folders:
            with self.subTest(fid=folder.name):
                rep = check.check_folder(folder, sources=check.source_ids(ROOT / "sources.toml"))
                self.assertEqual([check.fmt(i) for i in rep.errors()], [])
                self.assertEqual({i["level"] for i in rep.items if i["rule"] in soft} - {"warning"}, set())

    def test_a_pending_why_warns_and_is_skipped_by_openings(self):
        """Row A5: a new folder's placeholder `why` gives one why.pending warning, no why.words, and is not compared
        by why.opening (two placeholders do not "open the same way")."""
        with tempfile.TemporaryDirectory() as tmp:
            folders = []
            for name in ("one", "two"):
                d = pathlib.Path(tmp) / name
                d.mkdir()
                (d / "case.toml").write_text('why = "Not written yet: Pedro writes this passage."\n', encoding="utf-8")
                folders.append(d)
            self.assertEqual([i["rule"] for i in check.check_openings(folders, check.Report()).items], [])
        self.assertTrue(check.why_pending("  Not written yet."))
        self.assertFalse(check.why_pending("I wanted a planner. Not written yet."))
        self.assertFalse(check.why_pending(None))
        if not (ROOT / "content" / "ram").is_dir():
            return   # ram is not a source yet (row A5)
        rep = check.Report()
        check.check_folder(ROOT / "content" / "ram", rep, sources=check.source_ids(ROOT / "sources.toml"))
        got = [i["rule"] for i in rep.items if i["rule"].startswith("why.")]
        if check.why_pending(tomllib.loads((ROOT / "content" / "ram" / "case.toml").read_text())["why"]):
            self.assertEqual(got, ["why.pending"])

    def test_the_only_why_finding_on_the_five_folders(self):
        """Row N1: across today's five folders there is no `why` finding. It was why.opening on rlx, naming
        groovebox (both opened "I wanted"), until Bundle 10 (N3e) landed rlx's passage, 30 Nov 2026."""
        folders = [ROOT / "content" / fid for fid in sorted(("rlx", "academy", "wado-ryu", "rstr", "groovebox"))]
        if not all(f.is_dir() for f in folders):
            self.skipTest("a folder is left out of this build by tools/gate.py")
        rep = check.Report()
        for f in folders:
            check.check_folder(f, rep, sources=check.source_ids(ROOT / "sources.toml"))
        check.check_openings(folders, rep)
        got = [(pathlib.Path(i["file"]).parent.name, i["rule"], i["level"]) for i in rep.items
               if i["rule"].startswith("why.")]
        self.assertEqual(got, [])

    def test_every_chain_within_its_ceiling(self):
        """Row R6 fix: diagram.chain passes on the five folders, each loop's chain measured at its height, and the
        rule is the same measure the rule pack's `diagram` rule applies (viz.chain_draw at viz.BRIEF_W, viz.CHAIN_MAX_H)."""
        import json
        viz = check.viz_module()
        self.assertIsNotNone(viz)
        for fid in ("rlx", "academy", "wado-ryu", "rstr", "groovebox"):
            if not (ROOT / "content" / fid).is_dir():
                continue
            with self.subTest(fid=fid):
                rep = check.check_folder(ROOT / "content" / fid, sources=check.source_ids(ROOT / "sources.toml"))
                self.assertEqual([check.fmt(i) for i in rep.items if i["rule"] == "diagram.chain"], [])
                loop = json.loads((ROOT / "content" / fid / "diagrams" / "loop.json").read_text(encoding="utf-8"))
                _, h, _ = viz.chain_draw([r["who"] for r in loop["roles"]], viz.BRIEF_W)
                self.assertLessEqual(h, viz.CHAIN_MAX_H)

    def test_check_imports_viz_without_a_cycle(self):
        """tools/check.py loads tools/viz.py, which imports only the standard library: no cycle, in either order."""
        for code in ("import check, viz; check.viz_module()", "import viz, check; check.viz_module()"):
            r = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, 'tools'); {code}"], cwd=ROOT,
                               capture_output=True, text=True)
            with self.subTest(code=code):
                self.assertEqual(r.returncode, 0, r.stderr)
        src = (ROOT / "tools" / "viz.py").read_text(encoding="utf-8")
        self.assertNotRegex(src, r"(?m)^\s*(import|from)\s+(check|build|coverage|verify|gate|fetch)\b")


class ProjectPages(unittest.TestCase):
    """content/pages/ (row PF-37), the real one. Each rule fails on its fixture (fail/project-*), in Fails."""

    @classmethod
    def setUpClass(cls):
        cls.folder = ROOT / "content" / "pages"
        cls.sources = check.source_ids(ROOT / "sources.toml")
        cls.rep = check.check_folder(cls.folder, sources=cls.sources)

    def test_every_page_passes(self):
        self.assertEqual([check.fmt(i) for i in self.rep.errors()], [])
        self.assertNotIn("pages", self.sources)

    def test_the_letters_that_may_have_less_are_no_more_than_they_were(self):
        """PROJECT_CONTRAST lists what Pedro was told. A page that has its 4.5 to 1 leaves the list, and one that gets worse fails."""
        weak = {pathlib.Path(i["file"]).stem for i in self.rep.items if i["rule"] == "project.contrast"}
        self.assertEqual(weak, set(check.PROJECT_CONTRAST))
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "pages"
            shutil.copytree(self.folder, folder)
            f = folder / "esc.toml"
            text = re.sub(r'(?m)^ground = .*\n', "", f.read_text(encoding="utf-8"))
            f.write_text(re.sub(r'(?m)^colours = \["#[0-9a-f]{6}"', 'colours = ["#7fd0b0"', text), encoding="utf-8")
            errors = [(pathlib.Path(i["file"]).name, i["rule"]) for i in check.check_folder(folder, sources=self.sources).errors()]
            self.assertEqual(errors, [("esc.toml", "project.contrast")])


class PrivateProject(unittest.TestCase):
    """Row P1: `private = true` frees a folder from `links.live`; without it the key is still required."""

    def _errors(self, private):
        import shutil, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            dst = pathlib.Path(tmp) / "brain"
            shutil.copytree(ROOT / "content" / "brain", dst)
            f = dst / "case.toml"
            if not private:
                f.write_text(f.read_text(encoding="utf-8").replace("private = true", "private = false"),
                             encoding="utf-8")
            rep = check.check_folder(dst, sources=check.source_ids(ROOT / "sources.toml"))
            return [x for x in rep.errors()]

    def test_private_needs_no_live_link(self):
        self.assertEqual(self._errors(True), [])

    def test_not_private_still_needs_it(self):
        self.assertTrue(self._errors(False))


if __name__ == "__main__":
    unittest.main()
