# STACK: the page `/stack/` (24 December 2026)

- `page.html`: the page for Pedro's phone, which he reads before the merge. Pictures of the whole page, the sentences in his voice, the numbers and all other lines, each with its source. Made by `page.py` from the built site.
- `ledger.py`: writes `content/stack/ledger.jsonl` from clones of the public repos, at the commits that it names.
- `readers.md`: the three readers, and what was repaired after each.

The page is data: `content/stack/page.toml` and `content/stack/diagrams/layers.json`. To change a text, change those (`docs/CONTRACT.md`, "The record of a page").

## When a number is old
Each number is true at the commits in `ledger.py`. To read again: clone the repos into one folder, move the commits, run `ledger.py <folder>`, then `tools/check.py content/stack`. It names each number that the record no longer holds. One line is counted by hand, the lines of a new app; the ledger says how.
