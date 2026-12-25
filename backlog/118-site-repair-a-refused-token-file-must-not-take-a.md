---
id: 118-site-repair-a-refused-token-file-must-not-take-a
type: code
size: S
state: waiting
blocked_by: []
touches: tools/fetch.py, tools/systems.py, content/wado-ryu/, docs/plans/site-repair/
needs_pedro:
place: C-cloud
model:
done_when: /systems/wado-ryu/ is online with the colours of wado-ryu's newest token file, and content/wado-ryu/facts.json has no tokens_from
claim:
waits_for: wado-ryu: belt-white, belt-red-ink and neutral-gray stand in one tier of design/tokens.json
---

# SITE-REPAIR: a refused token file must not take a page away

On 25 December 2026 a snapshot of wado-ryu with a token file that the token tools refuse was pushed and deployed with a warning only, and /systems/wado-ryu/ was a 404.

What would have stopped it: tools/fetch.py asks the pinned token tools before it replaces a good token file, as it asks check.py before it replaces a folder. Built in row SITE-REPAIR, with tests. The other half is in the toolkit: its check.mjs, which wado-ryu runs, does not know the rule that a name stands in one tier. Both changes for the other repos, word for word: docs/plans/site-repair/README.md.
