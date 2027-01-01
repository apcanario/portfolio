---
id: 132-the-files-of-armory-name-the-new-address-of-the
type: code
size: S
state: ready
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: no file of a release of armory names apcanario.github.io/portfolio: `live` of the front portfolio says https://pedrocanario.info/
claim:
---

# The files of armory name the new address of the site

Found by row DM-1. The portfolio stands at https://pedrocanario.info/ since 30 December 2026. Six files of the copy in `tools/vendor/ui/` still name the address of before; they are never edited here. The source is `apcanario/toolkit`: `ui/docs/build.py` (`SITE`, the address that a person gives to an AI), `ui/docs/README.md`, `ui/docs/pages/build-with-ai.md`, `ui/fronts/portfolio/app.toml` (`live`), `ui/product/README.md` (the README of the public repo armory) and `design/md/portfolio/DESIGN.md`, which is made from the front. The built site is right already: `at_home()` in `tools/library.py` puts the address of `site.toml` in the place of `SITE`. The old address leads to the new one (301), so nothing is broken meanwhile. The repair comes here with a pin.

Row AM-12, 30 December 2026: the documentation stands at https://armory-kit.com/, and `at_home()` is gone. The sentence "Read ... llms.txt and use armory to build" there still names the address of before. It works: that address leads to the file here, which stays and says the new one. Of the six files only `fronts/portfolio/app.toml` is still in the pin.

1 January 2027: https://armory-kit.com/ says https://armory-kit.com/llms.txt now. Left, both in the toolkit: `live` in `ui/fronts/portfolio/app.toml`, and `design/md/portfolio/DESIGN.md`, which is made from it. Then a new pin here.
