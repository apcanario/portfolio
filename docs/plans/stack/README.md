# STACK: the page `/stack/` (24 December 2026)

- `page.html`: the page for Pedro's phone, which he read before the merge; made again when facts change. Pictures of the whole page, the sentences in his voice, the numbers and all other lines, each with its source. Made by `page.py` from the built site.
- `ledger.py`: writes `content/stack/ledger.jsonl` from clones of the public repos, at the commits that it names.
- `readers.md`: the six readers, and what was repaired after each.

The page is data: `content/stack/page.toml` and `content/stack/diagrams/layers.json`. To change a text, change those (`docs/CONTRACT.md`, "The record of a page").

## When a number is old
Each number is true at the commits in `ledger.py`. To read again: clone the repos into one folder, move the commits, run `ledger.py <folder>`, then `tools/check.py content/stack`. It names each number that the record no longer holds. Two are counted by hand, the first day of `fnt` and the built size of the handbook; the ledger says how. The size of the library is read at the pin of `tools/vendor/ui/PIN.toml`, from the copy that is here: a new pin makes it old.
