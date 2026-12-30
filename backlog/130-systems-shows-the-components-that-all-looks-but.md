---
id: 130-systems-shows-the-components-that-all-looks-but
type: code
size: M
state: ready
blocked_by: []
touches:
needs_pedro:
place:
model:
done_when: /systems/ shows a component that a look does not draw without an empty tile, or a line in docs/CONTRACT.md says that it stays with those that every look draws
claim:
---

# /systems/ shows the components that all looks but rstr draw

Found by row AM-10. Since 0.6.0 14 themes draw 115 components with one markup, but lib/undrawn.json of the pin still names 90 in eleven looks and in starter, and rstr has none of them. So the rule of row AM-5 (only what every look draws) keeps /systems/ at 24 tiles. When `comments` comes there, held() of tools/switchboard.py stops the build: it reads the shadow root up to the first </template>, and this component has one of its own. With 0.7.0 it is the same: 24 tiles (row AM-14).
