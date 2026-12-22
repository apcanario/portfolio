---
name: case-refresh
description: Refresh a project's portfolio folder from its record. Runs at a bundle close, or when Pedro says 'refresh the case'.
---
<!-- GENERATED from personal-assistant-vault system/skills/case-refresh. Do not edit here. -->

# Case refresh

Refreshes the `portfolio/` folder of one project repo from that repo's record. Facts go live when the checks pass. Story text waits for Pedro's yes.

It replaces pasting `portfolio/docs/CASE-PROMPT.md` (in `apcanario/portfolio`). That file stays the law for the shape and the limits of the folder. `docs/CONTRACT.md` and `docs/TONE.md` there give the fields and the word limits. If this skill and those files disagree, those files win.

## When to run
- At a bundle close, inside the session that closed it, when the repo's `.agent/profile.toml` lists `case-refresh` in `modules` (`system/pipeline/manifest.toml`, `close_modules`).
- When Pedro says "refresh the case" for a project.
- Not on a row that is not a bundle close. Not on `rstr` or `groovebox` while the restructure gate `G-APPS` is closed for that repo.

## Rules that win over every step
1. **Nothing invented.** Every number, date, name, quote and link on the page comes from the ledger. What the ledger does not hold is left out.
2. **His words stay his.** `why` (the opening passage) and `[outcome].use` are never written, reworded or moved by an agent. `why` is copied byte for byte from `portfolio/docs/NARRATIVE.md`; a project with no passage there keeps its `why` as it is.
3. **Story waits.** A changed story field is never committed to the page. It goes to `portfolio/proposed/<date>.md`.
4. **The maker does not judge.** The checks in steps 5 and 6 run in fresh agents that did not see the draft being made.
5. **Never weaken a guard.** Do not edit `factgate.py`, `portfolio/denylist.txt`, `tools/check.py` or a limit to make a check pass. Do not add a fact to `portfolio/facts-allow.txt` to make it pass; that file holds only fixed words (the project's name, Pedro's name, product names that the case does not claim anything about).

## What is a fact and what is story
| Fact: committed when the checks pass | Story: proposed only |
|---|---|
| `status`, `updated`, `[links]`, `[[stats]]` (value, label, source), shots, `facts.json`, the `reviewed` date, `last_read` | `line`, `summary`, `[role].me`, `[outcome]` result, learned, next, `[[decisions]]`, `[[changes]]`, the text of `case.md`, a diagram's names |

A stat's `label` is a fact only when the label's words are in the ledger row. Otherwise it is story.

## Tools
The ledger and the fact gate are in `apcanario/toolkit`, folder `narrative/` (step E1, release `v0.4.0` or later). Clone the toolkit at its newest release tag into a scratch folder outside the project repo and run the scripts from there with `python3`. Python 3.11 or later, standard library only. Below, `$TK` is that clone and `$REPO` is the project repo.

## Steps

**1. Read what is new.**
`python3 $TK/narrative/ledger.py build --repo $REPO --out portfolio/ledger.jsonl`
With no `--since`, it reads `last_read` in `portfolio/case.toml`. With no mark yet, pass `--since none`. If it prints `added: 0`, stop: nothing to do. Say so in one line. Read `references/ledger.md` before you use a row.

**2. Compose.** Read `references/compose.md`. Write only the fields that the new rows touch. Every other field, and every other byte of `case.toml` and `case.md`, stays as it is. Work on copies in a scratch folder, not on the page files. Where a field needs a fact that the ledger does not have, write `[evidence needed: <what>]`.

**3. Voice.** Read `references/voice.md` and `about-me/voice-profile.md` in this vault (`voice.md` there is the base). Run the three passes on the story fields you changed, in order. Keep the editor's word count and its list of claims removed or softened.

**4. Fact gate.**
`python3 $TK/narrative/factgate.py check --ledger $REPO/portfolio/ledger.jsonl --text <draft case.toml> <draft case.md>`
`PASS`, or one line per item not found. Then `grep -n 'evidence needed' <draft files>`: any line it prints is a failure too, which is intended. (`factgate.py` v0.5.0 does not read the marker; measured 2026-12-21.) Fix a failure by removing the claim or by finding the ledger row; never by rewording around it. Note each `WARNING` (a number the old text had and the new one dropped) for the report.

**5. Fresh verifier.** Read `references/verify.md`. Start a fresh agent (a subagent, or a new conversation) that has not seen steps 2 and 3. Give it the ledger and the draft files only, and the contract in `references/verify.md`. It returns `PASS` or `BLOCKED` for each claim, with the ledger `id` or the reason. A `BLOCKED` claim leaves the draft. If your place cannot start a fresh agent, stop with `BLOCKED: needs a place with subagents`.

**6. Fresh reader.** Start a second fresh agent. Give it the brief and the deep page as a reader would see them: build them with `apcanario/portfolio` `tools/build.py` over a scratch copy, or, if you cannot build, the draft fields in page order. Nothing else: no ledger, no repo, no draft history. It answers, from the page alone:
- What is it?
- What was his role?
- What was the hard decision?
- What did it achieve, and how is that known?
- What would he change?
An answer that is wrong, empty or "the page does not say" is a finding. Fix it in the draft and run steps 4 to 6 again, at most twice. After that, list the open findings in the report.

**7. Write.**
- Facts: copy the fact fields from the draft into `portfolio/case.toml`, the shots into `portfolio/shots/`, and set `reviewed` to today. Commit them with `portfolio/ledger.jsonl`.
- Story: write `portfolio/proposed/<YYYY-MM-DD>.md`. One section per changed field: the field, the old text, the new text, the ledger ids behind each claim, and the editor's word count. Do not put it on the page.
- No story change: write no proposed file.

**8. Mark.** `python3 $TK/narrative/ledger.py mark --repo $REPO`, then commit `case.toml` with the mark. Then run the portfolio repo's own judge if the folder reaches it: `python3 tools/check.py content/<id>` in a clone of `apcanario/portfolio` with the folder copied in.

**9. Hand-off.** End with one line for Pedro:
`Story diff waits: portfolio/proposed/<date>.md. Say yes to apply.`
With no story change: `Case refreshed: facts only. Nothing waits for you.`

## When Pedro answers the story diff
- **Yes:** copy the new texts into `case.toml` and `case.md`, run step 4 on the result, commit, and delete nothing from `proposed/` (it is the history).
- **He edits a text:** apply his text as he wrote it. Then add one row to "Edit pairs" in `about-me/voice-profile.md` of this vault: date, the agent draft, his text, the rule learned (or "none yet"). Add a rule above that table only when a quote of his supports it.
- **No:** leave the page as it is. Write one dated line in `portfolio/notes.md` with what he rejected and why, if he said why.

## Report
Say: ledger rows added, by kind and by label; the fact gate output; the verifier's PASS and BLOCKED counts with each BLOCKED claim; the reader's five answers; the path of the story diff; and which checks were a script and which were a model's reading (`references/verify.md`).
