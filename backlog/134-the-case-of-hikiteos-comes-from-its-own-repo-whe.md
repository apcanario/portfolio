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
done_when: sources.toml fetches portfolio/ of apcanario/hikite, and content/hikite/ has no line that was written by hand
claim:
---

# The case of hikiteOS comes from its own repo when that is public

Found by row PF-34. `content/hikite/` is a copy that is made by hand, and so are the commits in its `facts.json`, because the repo is private. Its `summary` differs there: it is not one of the 16 approved texts, so the site has the text of `line`. Its `notes.md` and `proposed/` were not copied.

1 January 2027: apcanario/hikite is public since 30 December 2026 and has `portfolio/`, so this can start. `sources.toml` still says `local = true`, with a comment that the repo is private. The table `[inside]` of `site.toml` is gone since row PF-37, and its half of this item with it. The texts of the page stay in `content/pages/`.
