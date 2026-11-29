# The case prompt

One prompt creates or refreshes a project's `portfolio/` folder, so every project is built and updated the same way. Run it in the project's own repo. Replace nothing but the first line.

    Clone apcanario/<repo> (shallow, push access). Also clone apcanario/portfolio (shallow, read only).

    Case study folder for the portfolio. Fable for the writing; no build agents needed. Read portfolio/docs/CONTRACT.md,
    portfolio/docs/RESEARCH.md and the reference folder portfolio/content/rlx/ first. Then, in this repo:

    1. Read the record: README, the plan or spec, the backlog, the changelog (all of it), the commit log, and
       portfolio/notes.md if it exists. If portfolio/case.md exists, it is the story as approved: keep its wording
       and change only what the record now contradicts, listing each change in the reply.
    2. Write or refresh portfolio/ to the contract: case.toml, case.md, diagrams, shots.
       - Every number, date, name and quote comes from the record, and every stat names where it is recorded.
         What the record does not hold is left out. Nothing is rounded up.
       - why is the opening passage, at most 60 words and three sentences. It is copied from
         portfolio/docs/NARRATIVE.md, byte for byte, and never written or reworded by an agent. A project with no
         passage there keeps its why as it is, and the reply says so.
       - The fields the brief shows keep to their limits in words: summary 25, the result only, [role].me 25, a
         key decision's what 25 and tradeoff 20, [outcome].result 30 and not_measured 30 (check.py warns above
         one, and fails a summary above 40). Pedro's rule, 28 Nov 2026: short phrases. Do not state what a
         reader assumes (that a phone app was tried on a phone); say a thing only where it is the exception.
       - Screens are captured from the app as it is today, with the repo's own screenshot script if it has one.
       - ia: every screen that exists, read from the code, with cut and planned ones marked.
       - At least one decision tree: a rule the project really applies, in the order it applies it.
       - loop: how a build chat runs here, from the process file, not from memory.
    3. Decisions in review: 6 to 12, at least two that need work, three marked key. For each: what was decided,
       what was given up, what the record shows happened, and the insight. A decision "held" only if the record
       shows it surviving a later test (a rewrite, a feel report, a review, a release). Go looking for the ones
       that did not: work that was thrown away, a rule dropped under pressure, a check that never ran, an
       outcome nobody measured. Say them plainly.
    4. [outcome]: what changed for the user, how that is known, and what is not measured.
    5. Add the run-rule line to this repo's process file if it is not there: "A row that changes anything stated
       in portfolio/ updates it in the same commit; a decision worth telling goes into portfolio/notes.md."
       If the repo's checks list its shipped files, add portfolio/ to what they leave out, and run them.
    6. Fetch and rebase before the push. Commit portfolio/ and the process line, push.
    7. Reply with: what changed in the story, the decisions with their verdicts, anything the record could not
       support, and what only Pedro can confirm.

The portfolio repo's daily fetch picks the folder up. `python3 tools/check.py content/<id>` there is the judge of the shape; Pedro is the judge of the story.
