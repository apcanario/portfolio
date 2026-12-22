# Verify

Two kinds of check: a script that reads strings, and fresh agents that read meaning. Neither replaces the other.

## 1. The fact gate (a script)
`factgate.py check` in `apcanario/toolkit` (`narrative/`). It reads every number with its unit, date, proper name, quoted string and link in the draft, and looks for each one in the ledger or in `portfolio/facts-allow.txt`. Exit 0 prints `PASS`. Exit 1 prints one line per item not found. It does not see an `[evidence needed: …]` marker (v0.5.0), so step 4 of `SKILL.md` adds a `grep` for it; a hit is a failure. A `WARNING` names a ledger number that the old text had and the new one dropped; it does not fail, but it goes in the report.

## 2. The fresh verifier (a model)
An agent that did not write the draft and did not see it being written. It gets three things: the ledger, the draft files, and this section.

Its contract:
- Split the draft into claims: one claim is one thing that could be true or false.
- For each claim, find a ledger row that holds it in full. Return `PASS <id>` or `BLOCKED <reason>`.
- The claim is no stronger than its row's label (`references/ledger.md`). A Proposed row backing an outcome is `BLOCKED`.
- **A hedge does not repair a claim.** "About", "roughly", "it seems", "may have" in front of a claim with no row does not make it pass. It is still `BLOCKED`.
- An order of events stated as a cause is `BLOCKED` unless a row states the cause.
- It does not rewrite the draft. It returns the list only.

## 3. The fresh reader (a model)
A second fresh agent. It gets the page only, as a reader sees it, and answers the five questions of step 6 of `SKILL.md`. It does not get the ledger or the repo. Its answers show what the page says, not what is true; the verifier checks truth.

## The report says which is which
The report of a refresh has a line for each check:
- `script:` the fact gate, its command and its output.
- `model:` the verifier, with its PASS and BLOCKED counts and each BLOCKED claim.
- `model:` the reader, with its five answers.
A model's reading is never reported as a script's result.
