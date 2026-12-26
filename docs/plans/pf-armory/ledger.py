"""Write content/armory/ledger.jsonl: what the case of armory rests on (row PF-ARMORY).

    python3 docs/plans/pf-armory/ledger.py

Each row is a sentence of Pedro's, word for word, or a line of a public repo at the commit named. Standard library only.
"""
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
PEDRO, ARMORY, KIT, AT, TK = "Pedro, dictated or typed", "apcanario/armory", "apcanario/toolkit", "88afb8a", "29442dac"

ROWS = [
    ("The more we build, the more we need a very capable design system, and maybe even a full on documentation for that like ibm carbon or google material for each component so that you know when to use what and we can make that available to the public. Both the building blocks and the theming", PEDRO, "2026-12-24, 10:50 UTC"),
    ("The spelling of the two names is IBM's Carbon and Google's Material.", "their public sites", "2026-12-26"),
    ("One visual system, with every app theming it. Same concept different words", PEDRO, "2026-12-25, 12:47 UTC"),
    ("The ux is the same always, the ui adapts", PEDRO, "2026-12-23, by 15:32 UTC"),
    ("I decided on a shared component kit and agents built 10 components that ended up being dropped because each app has its own [look]. So the new library shares how a button works and leaves the look to the app so that one system can manage the look and feel of every app independently [...] so that one place is able to sustain every project. [...] every app is independent, but they share a system that is universal.", PEDRO, "2026-12-23, 12:00 UTC"),
    ("as we build them, we build each new component in all of the other languages so we reach the end able to write any of the apps in any of the visual styles", PEDRO, "2026-12-23, 06:35 UTC"),
    ("call them playground systems [...] It sends a more thoughtful message of experimentation and pushing boundaries.", PEDRO, "2026-12-23, 07:00 UTC"),
    ("It needs to read [like] something from minority report, or those screens from star wars or matrix, something like that. This looks like fire with glow. The films: Minority Report, Star Wars, The Matrix.", f"{PEDRO}, on the first sci-fi look", "2026-12-23, 07:05 UTC"),
    ("I want those as 2 separate themes cause they be great", f"{PEDRO}, on the new sci-fi looks", "2026-12-24, 17:00 UTC"),
    ("Make sure to keep adding new components to the system. Not just the ui part, but the actual components. [One app] has de world 3d viewer for example, the timeline [...] The handbook of karate must have others", PEDRO, "2026-12-24, 10:40 UTC"),
    ("Sometimes we're being too wild, sometimes we're being too repetitive. [...] in some places where we have toggles or snall things we have huge targets just to showcase the theme's defining characteristic. [...] We need to show simlle components as well like text areas, buttons, dropdowns, etc, which we are not.", PEDRO, "2026-12-24, 13:00 UTC"),
    ("the design system showcase just bundles a lot of things into the instruments category that just because they appear in instruments app are not necessarily instruments like sliders and stuff like that. So do a research on that and group the components according to industry standards.", PEDRO, "2026-12-25, 20:08 UTC"),
    ("they developed the Design MD standard for design systems. [...] what we're doing is not reinventing the wheel, we're just making the wheel more complete with everything that we're adding [...] And just then making it available for everyone else to use.", f"{PEDRO}, on Google's DESIGN.md", "2026-12-25, 20:15 UTC"),
    ("It's a showcase for now, doesn't need to be installable. We can say open source access is coming soon", PEDRO, "2026-12-25, 20:31 UTC"),
    ("Then make it public and accessible and free [...] let's start offering it. We need to version it and all that jazz, have a changelog and backlog public so we mean business", PEDRO, "2026-12-25, 20:58 UTC"),
    ("The design system will be called armory", PEDRO, "2026-12-25, 21:04 UTC"),
    ("publish all the looks. The app looks and the showcase looks and maybe a look generator that we could build to go in it, so that someone can go in there and customize their own armory kit", PEDRO, "2026-12-25, 21:24 UTC"),
    ("let them play around with effects like 3d, shadows", PEDRO, "2026-12-25, 21:58 UTC"),
    ("It should all be merged into a single thing no??? The generator and docs i mean", PEDRO, "2026-12-25, 22:25 UTC"),
    ("we are plug and play at this point with the design system", f"{PEDRO}, on the suite", "2026-12-25, 10:49 UTC"),
    # the repos
    ("There are 36 standard parts, such as tabs, slider, switch and sheet, and 30 parts that few kits have, such as a handpan, a dial, a step grid and a sphere of linked things. There are 15 looks to take, each in light and dark. [...] Ten are the looks of real apps", f"{ARMORY} README.md", AT),
    ("66 parts: 36 standard and 30 that few kits have.", f"{ARMORY} README.md, added up", AT),
    ("Plain JavaScript and CSS. No package, no build step, no account, no request to a server. MIT licence. 0 packages.", f"{ARMORY} README.md", AT),
    ("Make your kit, a page of the documentation: take one of the 15 looks, change its colours, corners, lines, spaces and typeface, put effects on it, and download it with the parts that you choose.", f"{ARMORY} CHANGELOG.md", AT),
    ("The parts are in eight groups by what a person does with them", f"{ARMORY} CHANGELOG.md", AT),
    ("Each look as one DESIGN.md, the open format for agents", f"{ARMORY} CHANGELOG.md", AT),
    ("armory 0.1.0: 2026-12-25. The repo and the release are of the evening of 25 December 2026.", f"{ARMORY} CHANGELOG.md", AT),
    ("2026-12-22. The first kit, ten components, was merged and taken back on the same day.", f"{KIT} portfolio/notes.md, G6 and G9", TK),
    ("Each look had a layout of its own. Pedro played four. The handpan: one layout for all looks. A look decides material, light, type and how a hit shows.", f"{KIT} portfolio/notes.md, I1 and I2", TK),
    ("esc is the first app on the library, 23 December 2026: 388 recorded screens, the same before and after.", f"{KIT} portfolio/notes.md, G11; content/pipeline/case.toml", TK),
    ("Agents build the parts and draw the looks, and Me, the owner, asks for them and tries them on the board. Apps take them. The check opens each part of a look in both modes. The Board, the Tube, the Kit, the Handpan, the Slider and the Documentation are pictures of the pages of this site.", f"{KIT} ui/README.md, ui/front-check.md", TK),
    ("esc, rdr, ram, grv, rstr, fnt, vdo, suite, Academy and the karate handbook take parts of the library.", "the lock file of the parts in each repo", "2026-12-26"),
    ("https://apcanario.github.io/portfolio/systems/library/ https://apcanario.github.io/portfolio/systems/library/make-your-kit.html https://apcanario.github.io/portfolio/systems/ https://github.com/apcanario/armory https://apcanario.github.io/portfolio/work/esc/", "the live addresses", "2026-12-26"),
    ("Started 2026-12-22. Updated 2026-12-26.", "this folder", "2026-12-26"),
]

out = "".join(json.dumps({"id": hashlib.sha256(f"{text}|{source}|{at}".encode()).hexdigest()[:16], "text": text, "source": source, "locator": at,
                          "kind": "event", "label": "Reported"}, ensure_ascii=False) + "\n" for text, source, at in ROWS)
(ROOT / "content" / "armory" / "ledger.jsonl").write_text(out, encoding="utf-8")
print("armory", len(ROWS))
