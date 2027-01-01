---
id: 131-the-commit-of-a-release-of-armory-says-what-it-w
type: code
size: S
state: ready
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: the commit of the next tag of armory has the line Built from ui/ of apcanario/toolkit at <commit>., as 0.4.0 and 0.5.0 have it
claim:
---

# The commit of a release of armory says what it was built from

Found by row AM-10. The commit of ui-v0.6.0 does not have the line. It did no harm, because the release is from a merge commit; for another one built_from() of tools/fetch.py would refuse the pin. The commit of ui-v0.7.0 does not have it either (row AM-14): the pin was found by the bytes of the files.

1 January 2027: 0.7.0 is still the newest release, so nothing has changed.
