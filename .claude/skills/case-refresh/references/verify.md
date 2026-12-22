# Verify

Two kinds of check: a script that reads strings, and fresh agents that read meaning. Neither replaces the other.

## 1. The fact gate (a script)
`factgate.py check` in `apcanario/toolkit` (`narrative/`). It reads every number with its unit, date, proper name, quoted string and link in the draft, and looks for each one in the ledger or in `portfolio/facts-allow.txt`. Exit 0 prints `PASS`. Exit 1 prints one line per item not found. It does not see an `[evidence needed: …]` marker, so step 5 of `SKILL.md` adds a `grep` for it; a hit is a failure. Run it on the draft, and again on the files that are committed. A `WARNING` names a ledger number that the old text had and the new one dropped; it does not fail, but it goes in the report.

## 2. The fresh verifier (a model)
An agent that did not write the draft and did not see it being written. It gets three things: the ledger, the draft files, and this section.

Its contract:
- Split the draft into claims: one claim is one thing that could be true or false.
- For each claim, find a ledger row that holds it in full. Return `PASS <id>` or `BLOCKED <reason>`.
- The claim is no stronger than its row's label (`references/ledger.md`). A Proposed row backing an outcome is `BLOCKED`.
- **A hedge does not repair a claim.** "About", "roughly", "it seems", "may have" in front of a claim with no row does not make it pass. It is still `BLOCKED`.
- An order of events stated as a cause is `BLOCKED` unless a row states the cause.
- It does not judge `why` and `[outcome].use` (Pedro's words). It says only if a row contradicts them.
- For a claim that is arithmetic on two rows, or a join of two rows, the reason says so, with both ids.
- When a row says the opposite, the reason says `CONTRADICTED`.
- It does not rewrite the draft. It returns the list only.

### What to do with a BLOCKED claim
| The claim is | Do |
|---|---|
| In text that you wrote | Remove it, or write what the row says. It never goes to Pedro as it is. |
| In old text, `CONTRADICTED` | Propose a new text in `proposed/<date>.md`. |
| In old text, with no row, and a stranger would read it as a result, a number or a promise | Propose a cut or a new text, or ask Pedro for the fact. |
| In old text, a sum of two rows | Keep it. Give both ids in the report. |
| In old text, a figure of speech, a caption, or what a screen of the app shows | Keep it. List it in the report. |

A row that step 2 left out can be the one that proves a claim. When the verifier says `CONTRADICTED`, read the lines around the row in the repo before you act.
If you change a text after the last round, say in the diff that no fresh agent read the last wording.

The verifier is strict on purpose. The list is an input to a judgment, not an order to empty the page.

## 3. The fresh reader (a model)
A second fresh agent. It gets the page only, as a reader sees it, and answers the five questions of step 7 of `SKILL.md`. It does not get the ledger or the repo. Its answers show what the page says, not what is true; the verifier checks truth.

## The report says which is which
The report of a refresh has a line for each check:
- `script:` the fact gate, its command and its output.
- `model:` the verifier, with its PASS and BLOCKED counts and each BLOCKED claim.
- `model:` the reader, with its five answers.
A model's reading is never reported as a script's result.
