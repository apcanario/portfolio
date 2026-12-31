"""The Chromium the browser tests run in, the same on every machine: Playwright's own Chromium (the one the workflow
installs with `python3 -m playwright install --with-deps chromium`), so a page is measured in one engine everywhere; /usr/bin/google-chrome only where that Chromium is not installed. CHROME is
None when neither is there (or Playwright is not installed): the browser tests are then skipped.

Also here: what the tests share that is not the browser (WIDTHS, clamp_boxes). The built site itself is checked by the
rule pack (verify.spec.ts), not by these tests."""
import os
import pathlib
import re

SYSTEM = "/usr/bin/google-chrome"


def _find():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    try:
        with sync_playwright() as p:
            own = p.chromium.executable_path
    except Exception:
        own = None
    if own and os.path.exists(own):
        return own
    return SYSTEM if os.path.exists(SYSTEM) else None


# The lean default (Pedro, 6 Dec 2026: "change the process to be lean"): the browser tests run only when asked,
# BROWSER_TESTS=1, which the workflow sets when a push changes the code, the design or the templates. Otherwise
# CHROME is None and they are skipped like on a machine with no Chromium.
CHROME = _find() if os.environ.get("BROWSER_TESTS") == "1" else None

# Lean (Pedro, 6 Dec 2026): five widths, one per layout the theme has, not twelve: the narrowest phone, a phone, the
# tablet grid of three, the narrowest desktop of five, a wide desktop. The pack's default widths are the same five.
WIDTHS = (320, 412, 820, 1024, 1440)

NAMED_CLAMP = re.compile(r"@clamp\s+([^*\n]+?)\s*(?:\*/|$)", re.M)


NAMED_MIN = re.compile(r"@min\s+([\d.]+)px\s+([^*\n]+?)\s*(?:\*/|$)", re.M)


def smaller(site):
    """[[px, selector]]: the texts that may be under 11 px, named in the built theme.css in comment lines `@min <px>px <selector>` (the
    rule pack reads the same lines)."""
    css = pathlib.Path(site) / "theme.css"
    return [[float(px), s.strip()] for px, s in NAMED_MIN.findall(css.read_text(encoding="utf-8"))] if css.exists() else []


def clamp_boxes(site):
    """[selector]: the elements whose line clamp cuts their text by design (row R10), named in the built theme.css in
    comment lines `@clamp <selector>` (the rule pack reads the same lines)."""
    css = pathlib.Path(site) / "theme.css"
    return [s.strip() for s in NAMED_CLAMP.findall(css.read_text(encoding="utf-8"))] if css.exists() else []
