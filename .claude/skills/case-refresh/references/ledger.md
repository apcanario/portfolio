# The evidence ledger

`portfolio/ledger.jsonl` in the project repo. One JSON object per line, written by `ledger.py build` in `apcanario/toolkit` (`narrative/`). The script appends; it never rewrites a row and never writes a row twice. Do not edit the file by hand.

## A row
| Field | What it holds |
|---|---|
| `id` | A stable 16-character hash. The id that a draft, a verifier and a proposed diff cite. |
| `text` | The span exactly as it stands in the source. Never a paraphrase. |
| `source` | The file it came from (`docs/CHANGELOG.md`, `docs/BACKLOG.md`, `portfolio/notes.md`, `docs/decisions/<file>.md`), or `git-log`. |
| `locator` | `L<line>` in the file, or the short commit hash for `git-log`. Line numbers move when a changelog grows; the `id` does not. |
| `commit` | The commit at which the span was read. |
| `kind` | `number`, `date`, `name`, `quote`, `decision`, `event`. |
| `label` | One of the four labels below. |

## The four labels
How sure the record is that a thing happened. A claim on the page can be no stronger than its label.

| Label | Where it comes from | What a page may say from it |
|---|---|---|
| **Executed** | A commit, or a recorded run of a script with its output. | That it was done, and the result the output shows. |
| **Observed** | A dated note of what someone saw (`portfolio/notes.md`), not a script's output. | That it was seen, by whom and when. |
| **Reported** | A sentence in the changelog. Someone wrote that it happened. | That it happened, in the words of the row. A number from it stays exactly as written. |
| **Proposed** | The backlog, or text under "next" or "plan". | Only that it is planned: the `next` field, said once. |

## Rules
- **A Proposed row never becomes an outcome.** It cannot back `result`, `learned`, a stat, a call or a change of course. It can back `next` only.
- A claim needs one row that holds it in full. Two rows joined to make a third claim ("A was faster" plus "B came after A" into "B made it faster") is a new claim, and it has no row.
- "Came after" is not "caused". A row that says two things happened in order does not say one caused the other.
- A number is used as its row writes it: same value, same unit, no rounding, no "about".
- A quote is used word for word and only with the name the row gives it. A person other than Pedro who is named or quoted must be in `[cleared].people`.
- A row that the record later contradicts: use the newer row and cite both ids in the proposed diff.
