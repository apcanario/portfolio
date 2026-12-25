---
id: 116-docs-host-the-library-s-documentation-at-an-addr
type: code
size: M
state: done
blocked_by: []
touches: tools/library.py, tools/switchboard.py, tools/check.py, tools/build.py, tools/vendor/ui/, design/switchboard.css, verify.spec.ts, tests/, docs/plans/docs-host/
needs_pedro: What is wrong in the documentation of the library? Open it on the phone after the merge: ok, or the faults, page by page.
place: phone
model:
done_when: the folder systems/library/ is online, no page of the site names it, /systems/ has the 13 instruments, all tests and the rule pack pass, and Pedro has opened it
claim:
closed: 2026-12-25
---

# DOCS-HOST: the library's documentation at an address that nothing links to

Row of the restructure run (24 Dec 2026). What checks what, the new words on `/systems/` and the faults for the toolkit: `docs/plans/docs-host/README.md`.

## For Pedro
Device: phone
App: Chrome
Button: open the address after the merge, then reply in a new chat on apcanario/portfolio: ok, or the faults
Paste:
```
https://apcanario.github.io/portfolio/systems/library/
```
You see: the first page of the documentation, then a page for each part with the part live
Minutes: 15

## Answer
Pedro, 25 December 2026: "make it public and accessible and free [...] let's start offering it. We need to version it and all that jazz, have a changelog and backlog public". So the address does not have to stay hidden. Row PF-10 made the way to it; it opens with the next pin (`[library].public` in `site.toml`), and until then nothing links it.
