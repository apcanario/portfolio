# The evidence ledger

`portfolio/ledger.jsonl` in the project repo. One JSON object per line, written by `ledger.py build` in `apcanario/toolkit` (`narrative/`). The script appends; it never rewrites a row and never writes a row twice. Do not edit, add or reorder a row. The one change that is allowed is to leave out a private row (below), by a script, before the first commit.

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

## What it reads, and `--files`
By default: the changelog, the backlog, `portfolio/notes.md`, `docs/decisions/*.md` and the commit log. Pass `--files` only for a file that a stat's `source` names, or that holds the project's rules (a spec), and only when a fact on the page is in no default source. Such a file says what the thing must do, not what happened: a row from it can back what the product is, never an outcome. Never pass an older copy of the case itself (`docs/archive/`): a page is no evidence for itself.

## Private rows
The ledger is published with the case, in a public repo. A line that is already public in the project's repo is still left out. Read each new row, and leave out each one that holds:
- an e-mail address, a phone number, a real name that `[cleared].people` does not list, or a pointer to where real names are (a file and line, "still in the git history");
- health, money of his, a place he is at or travels to, his family, his employer's matters;
- an account, its state or its set-up (a store account, an API account, a signing key, its name or alias);
- a path or a rule of a private repo.

The "For Pedro" blocks of a backlog hold most of these. A quote has its own row beside the sentence that holds it: leave out both. Leave the row out of `ledger.jsonl`; do not blank its text. After the cut, search the file once more for each word that made you cut. A row that is left out stays out while its line does not change; `--since none` brings all of them back, so screen again.
Report the source, the line and the kind of thing, never the text. If the line itself should not be in the public repo, say so to Pedro: the skill does not edit the source.

## Rules
- **A Proposed row never becomes an outcome.** It cannot back `result`, `learned`, a stat, a call or a change of course. It can back `next` only.
- A claim needs one row that holds it in full. Two rows joined to make a third claim ("A was faster" plus "B came after A" into "B made it faster") is a new claim, and it has no row.
- "Came after" is not "caused". A row that says two things happened in order does not say one caused the other.
- A number is used as its row writes it: same value, same unit, no rounding, no "about".
- A quote is used word for word and only with the name the row gives it. A person other than Pedro who is named or quoted must be in `[cleared].people`.
- A row that the record later contradicts: use the newer row and cite both ids in the proposed diff.
