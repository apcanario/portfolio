# PF-10: the mail address, and the documentation of Armory with "Make your kit" (25 and 26 December 2026)

**Since row AM-12 (30 December 2026) the documentation stands at https://armory-kit.com/ and none of this is made here any more: `docs/CONTRACT.md`, "The documentation of armory". What follows is history.**

The documentation of the component library stands at `/systems/library/`. It is public since the second part of this row. Pedro, 25 December 2026: "make it public and accessible and free", and on the place of the link: "its linked in the portoflio as part of the systems work". So `/systems/` leads to it, and not the home or the bar.

## How it is made
- `tools/library.py`, `product()`, calls `ui/product/build.py` of the pin: the script that makes the public repo of Armory. The site takes its `docs/`. So the pages say Armory and its version, and "Make your kit" does not give away what must not go into a kit.
- That script reads a commit with git. Here it gets the pinned files and the commit of `PIN.toml` in place of that. The copy in `tools/vendor/ui/` has the files that the script needs since then (`take`).
- `site.toml` `[library]` has the name, the repo, the releases and the version. `tools/check.py --site` stops when the version there is not the one that the pages say.
- `public = false`: the folder is not there, and nothing names it.

## The next release of Armory (0.3.0)
"Make your kit" is newer than the release 0.2.0. A kit works, and its lock names the commit of the toolkit beside the tag, but the page Changes has the page under Unreleased. After Pedro has published 0.3.0:
1. `tools/vendor/ui/PIN.toml`: `commit` is the merge commit on the toolkit's `main` that has `ui/product/VERSION` 0.3.0. When the release was built from a commit that is no merge, that commit, and `release` names the release (row AM-8). Then `python3 tools/fetch.py --ui`.
2. `site.toml` `[library].version = "0.3.0"`.
3. The checks of `docs/RUN.md`, with the browser tests and the rule pack.

The order counts: the release first, then the site, because each kit and each command on the page Install names the tag.

## Texts that are placeholders
- `line`: "It's called Armory and it's free to use. The documentation, the code and the releases are all public."
- The words of the links: Documentation, Code, Version 0.2.0

## Not solved here
- A project site on GitHub Pages has no `robots.txt` of its own that a search engine reads, so nothing announces `sitemap.xml`. A person gives its address to the search engine, or it finds the pages by the links.
- The pages of the documentation have no link back to this site: their frame is the toolkit's.
- One more part added to a kit from the tag over the network: not tried.
