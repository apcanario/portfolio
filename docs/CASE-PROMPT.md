Superseded by the skill `case-refresh`; kept as the law for shape and limits.

# The case prompt

One prompt creates or refreshes a project's `portfolio/` folder, so every project is built and updated the same way. Run it in the project's own repo. Replace nothing but the first line. Rewritten to `docs/TONE.md` by row T2c (10 Dec 2026); the version before is in git history at commit 2885436. Row T2e (10 Dec 2026, Pedro's picks): the loop is the one required diagram and is drawn with names only; `[role]` shows `me` alone; the brief shows the key calls' texts.

    Clone apcanario/<repo> (shallow, push access). Also clone apcanario/portfolio (shallow, read only).
    RULE: Record everything: every session and every change to this repo gets a docs/CHANGELOG.md entry (what was done, decided, rejected and why, models that ran), and every artifact a chat produces (spec pages, mockups, plans, reviews, prompts) is saved dated under docs/archive/. Nothing lives only in a chat.

    Case study folder for the portfolio. Fable for the writing; no build agents needed. Read first, in full:
    portfolio/docs/TONE.md (the rule for every text the case publishes, and its length table),
    portfolio/docs/CONTRACT.md (the new shape), portfolio/docs/NARRATIVE.md (the opening passage), and the worked
    example portfolio/docs/archive/2026-12-10-groovebox-pilot.md. Then, in this repo:

    1. Read the record: README, the plan or spec, the backlog, the changelog (all of it), the commit log, and
       portfolio/notes.md if it exists. If portfolio/case.toml and case.md exist, they are the story as approved:
       keep what still reads true and to TONE.md, and list each change in the reply.
    2. Write or refresh portfolio/ to the contract, in the new shape: case.toml, case.md, the loop, shots.
       - Every number, date, name and quote comes from the record, and every stat names where it is recorded.
         What the record does not hold is left out. Nothing is rounded up. Tone changes what is chosen and how it
         is said, never the facts.
       - why is the opening passage, at most 60 words and three sentences. It is copied from
         portfolio/docs/NARRATIVE.md, byte for byte, and never written or reworded by an agent. A project with no
         passage there keeps its why as it is, and the reply says so.
       - Talk, don't report: first person, active verbs, sentences of different lengths, no hedging, no hype. No
         row codes, file names, "the record" or process words on the page (TONE.md rule 7), and none of its list of
         words. Short phrases; do not state what a reader assumes (that a phone app was tried on a phone).
       - case.md is How it was built, at most 250 words, and at most six shots, captured from the app as it is
         today (with the repo's own screenshot script if it has one); mockups only where the before and after is
         the point.
       - loop: how a build chat runs here, from the process file, not from memory. It is the one diagram the
         contract requires; any other is optional. The page draws the roles' names only: write each name so it
         reads alone; each job stays in the file.
       - [role]: me, what I owned, at most 25 words, is the one field the page shows. ai and stack are optional
         and stay in the folder.
    3. The calls and the changes of course. Four calls at most, three marked key: each a title and two or three
       sentences, at most 45 words, the call and why it mattered, no label on it. The brief shows the three key
       calls with their text, inside about 300 words for the whole brief: keep them short. Then two or three changes of
       course, chosen because they changed the product: each a title and one or two sentences, at most 50 words,
       that end in what changed. A lesson about the build process itself (a loosened test, a late merge, a branch
       rule) is not a change of course: list it in the reply for /method/'s What the process learned.
    4. [outcome]: result, what it does for me now, at most 30 words; learned, what I took from it about the subject
       or about building with AI, at most 40 words; next, a thing not yet done, said once, as a plan. use is my own
       line on how I use it: leave it out unless I gave it to you, word for word.
    5. Add the run-rule line to this repo's process file if it is not there: "A row that changes anything stated
       in portfolio/ updates it in the same commit; a decision worth telling goes into portfolio/notes.md."
       If the repo's checks list its shipped files, add portfolio/ to what they leave out, and run them.
    6. Fetch and rebase before the push. Commit portfolio/ and the process line, push.
    7. Reply with: what changed in the story, the four calls and the changes of course, the process lessons for
       /method/, anything the record could not support, and what only Pedro can write or confirm (use, and any
       line in his voice).

The portfolio repo's daily fetch picks the folder up. `python3 tools/check.py content/<id>` there is the judge of the shape (its warnings name what is over a limit or off the tone); Pedro is the judge of the story.
