"""The Chromium the browser tests run in, the same on every machine: Playwright's own Chromium (the one the workflow
installs with `python3 -m playwright install --with-deps chromium`, and the one tools/verify.py launches), so a page
is measured in one engine everywhere; /usr/bin/google-chrome only where that Chromium is not installed. CHROME is
None when neither is there (or Playwright is not installed): the browser tests are then skipped."""
import os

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


CHROME = _find()
