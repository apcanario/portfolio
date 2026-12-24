---
id: 105-a-changed-quote-in-one-project-must-not-stop-the
type: code
size: S
state: done
blocked_by: []
touches: tools/build.py
needs_pedro:
place: C-cloud
model:
done_when: a habit or lesson whose source changed is left out with a warning and the site still deploys; a test proves it
claim:
closed: 2026-12-24
---

# A changed quote in one project must not stop the whole deploy

On 22 Dec 2026 a new sentence in wado-ryu's case.toml stopped the build of the whole site: tools/build.py raises an error when a habit is not word for word in its source. Rule 5 of README.md says that a project that fails keeps its last good snapshot and the others still update.

Closed by row 113 (24 Dec 2026): the habits and the lessons are gone, so no page quotes a project's folder under a check. `tests/test_pages.py`, `test_a_changed_sentence_in_a_project_does_not_stop_the_build`, builds the site with the three folders of `docs/plans/pf9b/` whose sentences changed.
