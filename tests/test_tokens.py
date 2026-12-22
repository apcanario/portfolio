"""design/tokens.css is what design/tokens.json gives, and no custom property is declared by hand in theme.css."""
import pathlib
import re
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Tokens(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_committed_css_is_built_from_the_token_file(self):
        r = subprocess.run(["node", "tools/tokens.mjs", "design/tokens.json", "design/tokens.css"], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_theme_declares_no_custom_property(self):
        css = re.sub(r"/\*.*?\*/", "", (ROOT / "design" / "theme.css").read_text(encoding="utf-8"), flags=re.S)
        self.assertEqual(re.findall(r"(?<![\w(-])--[\w-]+\s*:", css), [])


if __name__ == "__main__":
    unittest.main()
