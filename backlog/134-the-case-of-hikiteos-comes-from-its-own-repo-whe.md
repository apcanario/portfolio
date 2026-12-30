---
id: 134-the-case-of-hikiteos-comes-from-its-own-repo-whe
type: code
size: S
state: ready
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: apcanario/hikite is public, sources.toml fetches its portfolio/ and content/hikite/ has no line that was written by hand; each app that has a page of its own on hikite.org has that address in [inside].homes of site.toml
claim:
---

# The case of hikiteOS comes from its own repo when that is public

Found by row PF-34. `content/hikite/` is a copy that is made by hand, and so are the commits in its `facts.json`, because the repo is private. Its `summary` differs there: it is not one of the 16 approved texts, so the site has the text of `line`. Its `notes.md` and `proposed/` were not copied.
