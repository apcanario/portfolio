---
id: 104-the-guard-ruleset-must-not-block-the-daily-snaps
type: code
size: S
state: waiting
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: ruleset.sh keeps the push of site.yml to main working, or the toolkit says how
claim:
waits_for: toolkit: guard/ruleset.sh stops the daily push of the snapshot commits from site.yml to main
---

# The guard ruleset must not block the daily snapshot push
