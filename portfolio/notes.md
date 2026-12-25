# Notes for the case study

One dated line per thing worth telling, with a pointer to a commit or a file.
- 2026-12-25: a page of the site was gone for part of a day because another repo had put three colours in the wrong drawer. Its own check passed, the site's check only warned, and the deploy went on. Now the last good file stays until the new one is right (`docs/plans/site-repair/README.md`).
- 2026-12-25: the newest library made the first view of `/systems/` 210 kB, over its own limit of 150. The limit stayed: the script went in two files, and the first view is lighter than before the 20 new parts, 112 kB for 125 (`docs/plans/docs-pin/README.md`).
- 2026-12-24: `/process/`, one word in the bar for Method, Stack and Systems. The first plan was the top of `/method/`. A reader who had never seen the site tapped Process, came to a page called Method and asked "Did I tap the wrong thing?", so it became a page of its own (`docs/plans/hub/README.md`).
- 2026-12-24: `/stack/`, the page beside `/method/`: the tools from ideation to upkeep, on a map with a peak for each stage, and what a website, an app and a desktop app end as. Two readers that build software found claims that the repos did not back, from "built this way" to "every project"; since then a script proves each "every project" (`docs/plans/stack/readers.md`, `ledger.py`).
