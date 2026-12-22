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
4. **The maker does not judge.** The checks in steps 6 and 7 run in fresh agents that did not see the draft being made.
5. **Never weaken a guard.** Do not edit `factgate.py`, `portfolio/denylist.txt`, `tools/check.py` or a limit to make a check pass. `portfolio/facts-allow.txt` is Pedro's file, like `why`: an agent never writes it. Put each line that you want in `portfolio/proposed/facts-allow.txt`, with the reason (E4 review and conductor, 22 Dec 2026).
6. **Nothing private goes out.** `ledger.jsonl` is published with the case, in a public repo. Screen it before the first commit (step 2). `proposed/` is never on the site, but it is in the project's repo: if that repo is public, so is the diff.

## What is a fact and what is story
| Fact: committed when the checks pass | Story: proposed only |
|---|---|
| `status`, `updated`, `[links]`, `[[stats]]` (value, label, source), shots, `ledger.jsonl`, `last_read` | `line`, `summary`, `[role].me`, `[outcome]` result, learned, next, `[[decisions]]`, `[[changes]]`, the text of `case.md`, a diagram's names |

A stat's `label` is a fact only when the label's words are in the ledger row. Otherwise it is story.
`reviewed` is neither: it is the day Pedro approved the text (`CONTRACT.md`). Set it only when he says yes. `facts.json` is written by the portfolio's fetch, not here.

## Tools
The ledger and the fact gate are in `apcanario/toolkit`, folder `narrative/`. Clone the toolkit's `main` into a scratch folder outside the project repo and run the scripts from there with `python3`. The site uses its own pinned copy of the gate (`tools/vendor/narrative/` in `apcanario/portfolio`), which can be older: `tools/check.py` there has the last word (step 8). Python 3.11 or later, standard library only. Below, `$TK` is that clone and `$REPO` is the project repo.

## Steps

**1. Read what is new, and mark.**
`python3 $TK/narrative/ledger.py build --repo $REPO --out portfolio/ledger.jsonl`
With no `--since`, it reads `last_read` in `portfolio/case.toml`. With no mark yet, pass `--since none`. If it prints `added: 0`, stop: nothing to do. Say so in one line.
Then, before you commit anything: `python3 $TK/narrative/ledger.py mark --repo $REPO`. A mark made after your own commit points at that commit, and the next run never reads the changelog entry in it.
Read `references/ledger.md` before you use a row. It also says when to pass `--files`.

**2. Screen the new rows.** Read every new row. Leave out each one that `references/ledger.md`, "Private rows", names. Report the source and line of each, never its text.

**3. Compose.** Read `references/compose.md`. On a later run, write only the fields that the new rows touch. On a first run every row is new, so audit instead: check each field against the ledger, and change only a field that a row contradicts, that no row holds, or that lacks what `compose.md` asks for. Every other field, and every other byte of `case.toml` and `case.md`, stays as it is. Work on copies in a scratch folder (the draft), not on the page files. Where a field needs a fact that the ledger does not have, write `[evidence needed: <what>]`.

**4. Voice.** Read `references/voice.md` and `about-me/voice-profile.md` in this vault (`voice.md` there is the base). Run the three passes on the story fields you changed, in order. Keep the editor's word count and its list of claims removed or softened.

**5. Fact gate.** On the draft:
`python3 $TK/narrative/factgate.py check --ledger $REPO/portfolio/ledger.jsonl --text <draft case.toml> <draft case.md>`
`PASS`, or one line per item not found. Then `grep -n 'evidence needed' <draft files>`: any line it prints is a failure too, which is intended (the gate does not read the marker; measured again 22 Dec 2026). Fix a failure by removing the claim or by finding the ledger row; never by rewording around it. An item that stands in text you did not change goes in `portfolio/proposed/facts-allow.txt`, with the reason. Note each `WARNING` (a number the old text had and the new one dropped) for the report.

**6. Fresh verifier.** Read `references/verify.md`. Start a fresh agent (a subagent, or a new conversation) that has not seen steps 3 and 4. Put the ledger, the draft files and the contract in a folder of their own and give it that folder only. It returns `PASS` or `BLOCKED` for each claim, with the ledger `id` or the reason. Then sort the `BLOCKED` list as `references/verify.md`, "What to do with a BLOCKED claim", says. If your place cannot start a fresh agent, stop with `BLOCKED: needs a place with subagents`.

**7. Fresh reader.** Start a second fresh agent. Give it the brief and the deep page as a reader would see them: build them with `apcanario/portfolio` `tools/build.py` over a scratch copy, and save the visible text of the two pages in a folder of their own. If you cannot build, give the draft fields in page order. Nothing else: no ledger, no repo, no draft history. It answers, from the page alone:
- What is it?
- What was his role?
- What was the hard decision?
- What did it achieve, and how is that known?
- What would he change?
An answer that is wrong, empty or "the page does not say" is a finding. Fix it in the draft when the ledger has the fact, and run steps 5 to 7 again, at most twice. After that, list the open findings in the report. A finding that only Pedro can answer (his use, his result) is a question for him, not a draft.

**8. Write and check.**
- Facts: copy the fact fields from the draft into `portfolio/case.toml` and the shots into `portfolio/shots/`.
- Story: write `portfolio/proposed/<YYYY-MM-DD>.md`. One numbered section per changed field: the field, the old text, the new text, why, the ledger ids behind each claim, and the editor's word count. He answers by number ("yes 1, 3"). Do not put it on the page. No story change: write no proposed file.
- Run the fact gate again, on the files that you commit: they hold the old story text, so the draft's result does not cover them. Then run the site's own judge: copy the folder, without `proposed/`, to `content/<id>/` in a clone of `apcanario/portfolio` and run `python3 tools/check.py content/<id>`. A `ledger.fact` error there stops the site from taking the folder: say in the report which lines of `proposed/facts-allow.txt` cure it.
- Commit the facts, the ledger, the mark, `proposed/` and the repo's changelog entry together.

**9. Hand-off.** End with one line for Pedro:
`Story diff waits: portfolio/proposed/<date>.md. Say yes to apply, or the numbers.`
With no story change: `Case refreshed: facts only. Nothing waits for you.`

## When Pedro answers the story diff
- **Yes (all, or the numbers he names):** copy those new texts into `case.toml` and `case.md`, set `reviewed` to the day of his yes, run step 5 and `tools/check.py` on the result, commit, and delete nothing from `proposed/` (it is the history).
- **Yes to a line of `proposed/facts-allow.txt`:** copy that line, as it is, into `portfolio/facts-allow.txt`.
- **He edits a text:** apply his text as he wrote it. Then add one row to "Edit pairs" in `about-me/voice-profile.md` of this vault: date, the agent draft, his text, the rule learned (or "none yet"). Add a rule above that table only when a quote of his supports it.
- **No:** leave the page as it is. Write one dated line in `portfolio/notes.md` with what he rejected and why, if he said why.

## Report
Say: ledger rows added, by kind and by label, and the places left out; what a visitor sees different after the merge (build before and after, `diff -r`); the fact gate output; the verifier's PASS and BLOCKED counts with each BLOCKED claim; the reader's five answers; the path of the story diff; and which checks were a script and which were a model's reading (`references/verify.md`).
