"""Write content/suite/ledger.jsonl and content/blog/ledger.jsonl: what the case and the post rest on (row PF-BLOG).

    python3 docs/plans/pf-blog/ledger.py

Each row is a sentence of Pedro's, word for word, or a line of a public repo at the commit named, or a count with the way it was
made. A new post adds its rows here, and the script is run again. Standard library only.
"""
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]
SUITE = "apcanario/suite"
PEDRO = "Pedro, dictated or typed"

ROWS = {
    "suite": [
        # his words
        ("a connection between that, fnt, rstr, grv, rdr and esc as a suite to embed fonts into images, create animations that can be then generated in real time with one of the sound apps. A fully free digital creativity suite", PEDRO, "2026-12-24, 21:50 UTC"),
        ("For the overall backlog, to plan and research in the future: video visualizer generator", PEDRO, "2026-12-24, 21:50 UTC"),
        ("in the morning i want 5 different suggestions (1 page or 2 per app) of rstr, fnt and rdr sharing a design system for them to become a product suite. [...] Try different approaches, research competitors and trends", PEDRO, "2026-12-25, 01:58 UTC"),
        ("I like the fact that you simplified the controls as a strip on the bottom bar, and everything is focused on the main viewport. That's awesome. But then, because we don't have the simple and advanced views, we just have that more button on the top right. Accessing more advanced features becomes very confusing because it's just a list of things.", PEDRO, "2026-12-25, 10:49 UTC"),
        ("I don't like how the pad is mixed up with the rings, so it should still have the toggle as well. [...] even though I love the mixed or the more consistent approach to all, but certain things should remain the same. [...] the rings and the toggle for the pad and the bloom should still exist.", PEDRO, "2026-12-25, 10:49 UTC"),
        ("we are plug and play at this point with the design system. So let's try to figure out how the UX of it works before putting pen to paper on a theme", PEDRO, "2026-12-25, 10:49 UTC"),
        ("we lost the kind of like the sliding strip at the bottom, which was what was making it fun to use. Instead, we have the strip, but it opens up dialogues with more sliders in it, which is kind of boring. [...] if you're in simple mode, you have that slider of the options, and then you can swipe at the bottom on that colored strip that is the huge slider.", PEDRO, "2026-12-25, 11:57 UTC"),
        ("The strip, I love it. I just don't like the fact that it has a red background, because when it has colored items on top, they don't pop. [...] let's keep it a dark gray for a dark mode with slight white accents [...] and then keep the color for what is on the main screen.", PEDRO, "2026-12-25, 12:37 UTC"),
        ("this is not a replacement for those apps. We are creating a mirror version of those apps. [...] this is a test outside of that. [...] It's basically putting them together and theming them out to look like the same within the same wrapper. They can still exist on their own. That's the whole point of this.", PEDRO, "2026-12-25, 12:37 UTC"),
        ("Brutalist swiss design. [...] For the design keep mostly as is, just make it rectangular, think flat dark mode braun design. [...] big simple white numbers with a little colored pinpoint above the middle where the selected is", PEDRO, "2026-12-25, 12:48 UTC"),
        ("the multiple circles in the slider i dont love. Too much noise.", PEDRO, "2026-12-25, 12:48 UTC"),
        ("Swiss style of polka dots and gradients like that, like the halftone things [...] Windows Media Player circa Windows XP visualizer effects [...] if it's just a bunch of circles that are enlarging and they cover the screen in one color, they should then be able to go into and become triangles that move or rotate and then become other things.", PEDRO, "2026-12-25, 16:02 UTC"),
        ("the video app should function on its own and have its own presets", PEDRO, "2026-12-25, 16:02 UTC"),
        ("it seems like they last 2 seconds and move go the next one. They should evolve enough in themselves to be able to hold a beat for 4 or 5 minutes. [...] just evolving in its theme", PEDRO, "2026-12-25, 19:31 UTC"),
        ("we need a system to ensure that the standalone apps are always on sync with suite in terms of versions. Suite will load all at once as a single app, but needs to load the latest Version of each one.", PEDRO, "2026-12-25, 18:57 UTC"),
        ("lets add a simple icon beside the name, each icon in a different color, so people know what the app is for. Music, design, video, fonts, etc", PEDRO, "2026-12-25, 23:15 UTC"),
        ("The top right dropdown in suite opening the strip at the bottom makes no sense. If its going to open at the bottom, the app switch should be at the bottom with no chevron, just a menu icon, the 3x3 dot grid", PEDRO, "2026-12-25, 23:19 UTC"),
        ("this looks amateur", PEDRO, "2026-12-25, 23:31 UTC"),
        ("I want an apk for all the individual apps in suite and the apk for suite to test in my phone", PEDRO, "2026-12-26, 00:02 UTC"),
        # the repos
        ("One wrapper, one look, one strip under the thumb. Inside it are mirrors of six real apps on their own engines, and what is made in one can be used in the next.", f"{SUITE} docs/MVP.md", "0f22743"),
        ("Six apps: rdr (rings that play), grv (beats and layers), rstr (posters), esc (a place to listen to), fnt (your own typeface), vdo (pictures that move).", f"{SUITE} docs/MVP.md", "0f22743"),
        ("The chain, with no file moved by hand: font, poster, film, live sound.", f"{SUITE} docs/MVP.md", "0f22743"),
        ("0 files to move by hand and 0 accounts: the two lines of docs/MVP.md, \"with no file moved by hand\" and \"No account, no server, no network after the first load.\"", f"{SUITE} docs/MVP.md", "0f22743"),
        ("Initial commit: 25 December 2026, 12:43 UTC. The suite, first version: five apps in one wrapper: merged 25 December 2026, 18:11 UTC. From the first to the second: 5 h 28 min.", f"{SUITE}, commits aa1be18 and cbed540", "cbed540"),
        ("Simple with one strip, Advanced with sections and panels, the change of app, Undo, Keep, Full, Export, dark and light, the tablet on its side with the strip at the right or the left.", f"{SUITE} docs/NEXT.md", "758794c"),
        ("The sync takes the newest green version of an app, runs the whole check, and puts it into main, or says in one pull request what broke.", f"{SUITE} docs/CHANGELOG.md", "758794c"),
        ("The switch of apps stands at the bottom: a grid of nine points opens a field for each app, with a sign in its own colour, the name and what it is for", f"{SUITE} docs/CHANGELOG.md", "0f22743"),
        ("Agents build the suite: each pull request of the repo is the work of an agent session, and Me, the owner, says what stays. Shuffle gives another poster and leaves the letters.", f"{SUITE} docs/NEXT.md and docs/MVP.md", "0f22743"),
        ("The apk that he asked for is the suite as an Android app.", "note on the message of 26 December 2026", "2026-12-26"),
        ("The backlog line on the video visualiser is of 24 December 2026.", "note on the message of 24 December 2026", "2026-12-26"),
        ("Windows Media Player and Windows XP are named by Pedro as a reference; nothing of them is in vdo.", "note", "2026-12-26"),
        ("Evolve: how long a scene stays: 0 for good, 50 about four and a half minutes, 100 about 25 seconds.", "apcanario/vdo README.md", "862afc2"),
        ("https://apcanario.github.io/suite/ https://apcanario.github.io/vdo/ https://apcanario.github.io/portfolio/work/armory/", "the live addresses", "2026-12-26"),
        ("Updated 2026-12-26. Started 2026-12-25.", "this folder", "2026-12-26"),
    ],
    "blog": [
        ("I'm running most of these projects at the same time because I plan them at different points in time, but then each one takes days or weeks to build, and as they are building, I will start new projects. [...] what I've come to realize as I add new projects is that errors pop up. Things that I thought worked in the first project don't work in the 5th or 6th, and a smoke test that would take 30 seconds in the first project will take 5 hours in the 8th. So this is my attempt after a bunch of projects to go back, look at the lessons learned, and iterate on this process", PEDRO, "2026-12-22, 14:12 UTC"),
        ("the actual development, the quality assurance, the revision, the bug fixes, all the way through to release and then maintenance", PEDRO, "2026-12-22, 14:12 UTC"),
        ("writing it just did not match the speed of my thoughts. [...] dictation has been the way to match the speed of AI", PEDRO, "2026-12-22, 14:43 UTC"),
        ("my master's thesis was typeface design [...] one of the things that really captured my attention in college at that time [...] was the generative aspect of creating art and creating design through generative processes. [...] at the time I tried to do something with that, but typefaces are really hard to design as it is, let alone generatively.", PEDRO, "2026-12-22, 14:43 UTC"),
        ("I decided on a shared kit of buttons and other parts, and ended up dropping it, because each app has its own look. The new library shares how a button works and leaves the rest to the app.", "content/pipeline/case.toml, approved by Pedro", "2026-12-23"),
        ("The ux is the same always, the ui adapts", PEDRO, "2026-12-23, by 15:32 UTC"),
        ("This looks like fire with glow", f"{PEDRO}, on the sci-fi look", "2026-12-23, 07:05 UTC"),
        ("Lets go for a full latin typeface. [...] Everything should be sliders to set values within constraints. [...] no predefined choices, all sliders.", PEDRO, "2026-12-24, 13:50 UTC"),
        ("Letter shaped are still wonky.", PEDRO, "2026-12-24, 15:26 UTC"),
        ("the user should be able to decide the angle of the cut, both for a and similar letters like c, so they can customize the ending direction and cut", PEDRO, "2026-12-24, 21:29 UTC"),
        ("The letters look amazing, love these new options, YES", PEDRO, "2026-12-24, 21:48 UTC"),
        ("I want those as 2 separate themes cause they be great", f"{PEDRO}, on the new sci-fi looks", "2026-12-24, 17:00 UTC"),
        ("in the morning i want 5 different suggestions (1 page or 2 per app) of rstr, fnt and rdr sharing a design system for them to become a product suite", PEDRO, "2026-12-25, 01:58 UTC"),
        ("these are awesome! Especially the flat 3d-esque scenes, where geometry flat shapes mimic 3d environments like spheres and other shapes.", PEDRO, "2026-12-25, 16:38 UTC"),
        ("it seems like they last 2 seconds and move go the next one", PEDRO, "2026-12-25, 19:31 UTC"),
        ("Go with something more topographic to imitate fluids, like dropping ink in water solutions", PEDRO, "2026-12-25, 19:35 UTC"),
        ("It's a showcase for now, doesn't need to be installable. We can say open source access is coming soon", PEDRO, "2026-12-25, 20:31 UTC"),
        ("Then make it public and accessible and free [...] We need to version it and all that jazz, have a changelog and backlog public so we mean business", PEDRO, "2026-12-25, 20:58 UTC"),
        ("Why so many wait for me? Send me the questions in card format, let's chew through them", PEDRO, "2026-12-25, 21:17 UTC"),
        ("I answered 40 cards between 21:35 and 21:50 UTC: about 15 minutes.", "the log of the sprint", "2026-12-25"),
        ("Vdo is still not in the suite.", f"{PEDRO}, after he opened the live page", "2026-12-25, 23:14 UTC"),
        ("I want to keep them lean and few because it makes maintaining multiple projects at the same time sustainable and is a better way to keep the focus on what I really want to work on, which is ideation and generating new ideas and products.", PEDRO, "2026-12-24, 13:20 UTC"),
        ("I plan out the scope of the work I'm doing, and a team of agents sets out to do it", PEDRO, "2026-12-23, 12:00 UTC"),
        ("Liquid: ink on water, seen from above", "apcanario/vdo README.md", "862afc2"),
        ("For next week we close out the app mvps [...] and finish writing the in progress courses of the academy", PEDRO, "2026-12-25, 22:31 UTC"),
        # the record
        ("The process was started on 21 December 2026, and every project had it on 22 December at 16:03 UTC.", "the log of the sprint", "2026-12-22"),
        ("esc, the first app on the shared library: 388 recorded screens, the same before and after, 23 December 2026, 11:23 UTC.", "the log of the sprint", "2026-12-23"),
        ("The handpan: one round layout in 13 looks, 23 December 2026; he had played the first four, each with a layout of its own.", "the log of the sprint", "2026-12-23"),
        ("fnt: the idea about 13:35 UTC, live 14:34 UTC on 24 December 2026: about one hour.", "the log of the sprint", "2026-12-24"),
        ("vdo: the first commit 25 December 2026, 15:59 UTC; live 23:19 UTC.", "apcanario/vdo", "862afc2"),
        ("suite: the first commit 25 December 2026, 12:43 UTC; five apps in one wrapper merged 18:11 UTC; six apps in docs/MVP.md.", SUITE, "0f22743"),
        ("The page could hang when the tempo was set again to what it is (item 162)", "apcanario/groovebox docs/CHANGELOG.md, GRV-6", "2026-12-25"),
        ("A finished step waited 12 h 19 min for a release tag from his laptop, 23 December 2026, 00:20 to 12:39 UTC: more than 12 hours.", "the log of the sprint", "2026-12-23"),
        ("289 pull requests merged in the public repos of apcanario: 93 on 23 December, 106 on 24 December, 90 on 25 December 2026.", "GitHub search, user:apcanario is:pr is:merged is:public merged:<day>", "2026-12-26, 00:06 UTC"),
        ("https://apcanario.github.io/portfolio/systems/ https://apcanario.github.io/portfolio/work/suite/ https://apcanario.github.io/fnt/ https://apcanario.github.io/vdo/ https://apcanario.github.io/portfolio/work/armory/", "the live addresses", "2026-12-26"),
        ("Blog. Three days in December. 2026-12-26. The days it names: the 21st, 22nd, 23rd, 24th and 25th of December 2026.", "this folder", "2026-12-26"),
    ],
}

for name, rows in ROWS.items():
    out = "".join(json.dumps({"id": hashlib.sha256(f"{text}|{source}|{at}".encode()).hexdigest()[:16], "text": text, "source": source,
                              "locator": at, "kind": "event", "label": "Reported"}, ensure_ascii=False) + "\n" for text, source, at in rows)
    (ROOT / "content" / name / "ledger.jsonl").write_text(out, encoding="utf-8")
    print(name, len(rows))
