# Compose

How a draft is built from the ledger. The shape, the fields and the limits are in `apcanario/portfolio`: `docs/CONTRACT.md` (fields, limits), `docs/TONE.md` (rules, list of words, length table), `docs/NARRATIVE.md` (the opening passage). This file does not restate their numbers. Look each limit up there when you write the field.

## Order of a story
1. **What it does for him now** comes first (TONE rule 1).
2. **The decision that turned the project** comes next, before any account of what happened when. A reader who stops after the first screen must have met it.
3. Chronology only where an order of events is the point, and then short.

## A call
Each call that the page shows names:
- what he chose;
- the option he did not choose;
- why, with what was known at the time of the call, not what was learned later.
The option may stand in the title or in another call of the same page; do not say it twice. If the ledger holds the call but not the option that lost, write `[evidence needed: the alternative to <call>]`. Do not supply one.

## A limit
Every case names one limit, or one thing he would do another way. It goes in `[[changes]]` (a change of course, ending in what changed) or in `[outcome].next` (said once, as a plan). It is never a verdict and never a heading (TONE rules 4 and 5).

## His work and the tools' work
Say what he did and what the models or tools did as separate things. `[role].me` is his part alone. A sentence where the subject is "I" must be a thing the ledger says he did, decided or asked for. Where the ledger gives the work to an agent, the agent is the subject or the sentence names it.

## No evidence
Where a field needs a fact and the ledger has none, the draft holds `[evidence needed: <what is missing>]`. Step 5 of the skill then fails (its `grep` for the marker; the fact gate script alone does not catch it). This is intended: the gap is visible, and Pedro or the next session finds the record, or the claim is cut.

## Formats from the same ledger
Each uses only the rows that back it. The limits are in the files named.

| Output | Reader | Where its shape is set |
|---|---|---|
| Brief | A busy reader, one minute | `CONTRACT.md`, "The brief"; `TONE.md`, length table |
| Deep dive | A reader who stays, five minutes | `CONTRACT.md`, "The deep dive"; `TONE.md`, length table |
| Release note | A user of the app | the repo's own changelog rule; one change per line, what it does for the user |
| README status | The next agent or a visitor of the repo | the repo's `README.md`: state, last change, live link |
| CV line | `/cv/` on the portfolio | one line: the result and his part; the story bank of step E8 when it exists |
| Post | Social, when Pedro asks | the post's own template; never without his request |

## What not to touch
- `why` and `[outcome].use`. See the skill's rule 2.
- Any field that no new ledger row touches. Leave it byte-equal. On a first run, any field that the audit of step 3 finds true: a better sentence is not a reason to change it.
- A field that no page shows (`[role].ai`, `stack`, `[shows]`): change it only when a row contradicts it.
- `case.md` shots and diagrams, unless a new row changes what they show.
