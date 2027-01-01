---
id: 104-the-guard-ruleset-must-not-block-the-daily-snaps
type: code
size: S
state: done
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: ruleset.sh keeps the push of site.yml to main working, or the toolkit says how
claim:
closed: 2027-01-01
---

# The guard ruleset must not block the daily snapshot push

Closed 1 January 2027: `guard/ruleset.sh` of the toolkit has `--no-ruleset`, "for a repo with a workflow that pushes to main". Use it with that option here.
