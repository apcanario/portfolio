# PF-10: the mail address, and the documentation of Armory ready to go public (25 December 2026)

## To put the new pin in
1. `tools/vendor/ui/PIN.toml`: change `commit` to the new merge commit on `main` of the repo that `repo` names.
2. `python3 tools/fetch.py --ui`. It takes the files and writes their sums.
3. `site.toml` `[library].version`: the release that this commit belongs to (0.1.0 today). `repo` and `releases` stay.
4. `site.toml` `[library].public = true`. Nothing else opens the documentation.
5. The checks of `docs/RUN.md`, with the browser tests and the rule pack. New groups on the board can turn tests of `tests/test_switchboard.py` red: they name the groups Form and Instruments.

**Before that commit the documentation is not ready for the public:** its pages have the title "The library", their link "The code" leads to the toolkit, and the page Install says "There is no version yet". These words are the toolkit's and come with the pin. So `[library].public` is `false` today: nothing leads to it and each page says `noindex`, as before this row.

## What `[library].public = true` does
| what | where |
|---|---|
| no page of the documentation says `noindex` | `write_site(found=True)` of the pin; its own check runs with the same word |
| Armory in the bar, between Work and About | `nav` |
| a chapter on the home, before About | `[home].chapters`, `{to = "library"}` |
| a sentence and three links: Documentation, Code, Version | the band Library of `/systems/` and of the page of each look |
| `sitemap.xml` | `sitemap()` in `tools/build.py`: every page, but an address that moved, a page with `noindex` and the examples (`try/`) |

`tools/check.py --site` stops when it is public and no page leads to it, and when it is not public and a file names it.

## Texts that are placeholders
- `name`: "Armory" (the repo is written armory)
- `line`: "It's called Armory and it's free to use. The documentation, the code and the releases are all public."
- `home`: "The component library under my apps, free for anyone to use."
- The words of the links: Documentation, Code, Version 0.1.0

## Not solved here
- At 320 px the bar with five words is full: 4 px between two words. From 360 px it has its usual distance. Seen only when public.
- A project site on GitHub Pages has no `robots.txt` of its own that a search engine reads, so nothing announces `sitemap.xml`. A person gives its address to the search engine, or it finds the pages by the links.
- The pages of the documentation have no link back to this site: their frame is the toolkit's.
