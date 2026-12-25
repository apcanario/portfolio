# HOME-HUB: the home as a hub (25 December 2026)

Drawings to pick from. Nothing here is on the site, and no template, text or setting has changed.

- `index.html`: the page to look at on a phone. The facts, the three directions, the recommendation, what the fresh reader said.
- `1-home.html`, `1-work.html` (Rooms), `2-…` (Numbers), `3-…` (Cover): the drawings. Each file is whole. Links to other pages go to the site that is online.
- `pictures/three.jpg`: the three homes beside each other.
- How they are made, in this order: `python3 tools/build.py`, then here `draw.py` (with `draw.css`), `pictures.cjs`, `overview.py`. The texts come from `site.toml` and `content/` through `tools/build.py`.

A new word is written with `new()` in `draw.py` and is marked on the drawing, except Work in the menu, which has the dashed line only. The heroes are a stand-in: the first three of today's order with a page of their own.
