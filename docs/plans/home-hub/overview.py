#!/usr/bin/env python3
"""index.html, the page to look at on a phone: python3 docs/plans/home-hub/overview.py, after draw.py and pictures.cjs."""
import base64, pathlib

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "design" / "fonts"
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
font = lambda fam, w, f: f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff2;base64,{b64(FONTS / f)}) format("woff2")}}'
pic = lambda name, alt: f'<img src="data:image/jpeg;base64,{b64(HERE / "pictures" / name)}" alt="{alt}">'

CSS = (font("DM Sans", "100 1000", "systems/dm-sans-latin-wght-normal.woff2") + font("Space Mono", 400, "space-mono-latin-400-normal.woff2")
       + font("Space Mono", 700, "space-mono-latin-700-normal.woff2") + """
*{box-sizing:border-box}body{margin:0;background:#0a0a0c;color:#f2f0ea;font:400 17px/1.5 "DM Sans",sans-serif}
main{max-width:860px;margin:0 auto;padding:28px 16px 64px}h1{font-size:34px;line-height:1.1;margin:0 0 12px}h2{font-size:26px;line-height:1.15;margin:0 0 10px}
h3{font:700 13px/1.4 "Space Mono",monospace;text-transform:uppercase;letter-spacing:.06em;margin:22px 0 6px;color:var(--c,#ff6b6b)}
p{margin:0 0 12px}ul,ol{margin:0 0 12px;padding-left:20px}li{margin:0 0 6px}a{color:inherit}
section{background:#131316;border-radius:14px;padding:20px 16px;margin:18px 0;border-top:4px solid var(--c,#ff6b6b)}
img{display:block;width:100%;height:auto;border-radius:8px;margin:12px 0}
.go{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}.go a{display:grid;place-content:center;min-height:52px;padding:6px;border-radius:10px;background:var(--c);color:#0a0a0c;font-weight:700;text-decoration:none;text-align:center}
table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.35}th,td{text-align:left;vertical-align:top;padding:8px 6px 8px 0;border-top:1px solid #34343c}
th{font:700 12px/1.35 "Space Mono",monospace}td.n{font:700 14px/1.35 "Space Mono",monospace;white-space:nowrap}
.gl{border-left:3px solid var(--c);padding-left:12px}""")

FACTS = [("Name, role and headline", "0.4", "0.3"), ("Opening and the three numbers", "0.7", "0.4"), ("Work: three large projects", "1.4", "0.6"), ("Process", "0.7", "0.3"),
         ("One reference", "0.3", "0.6 *"), ("The tools line and the terrain", "0.5", "beside it"), ("Seven small projects", "0.9", "0.3"), ("Suite", "0.6", "0.3"), ("About", "1.1", "0.7")]
WHERE = [("Name, role, headline", "home", "home", "home"), ("Opening", "home", "home", "About"), ("Three numbers", "Work", "home, as the chapters", "Work"),
         ("Hero projects", "home", "home, one in a chapter", "home, small"), ("Process", "home, large", "home, all three ways", "home, a door"),
         ("All ten projects", "Work", "Work", "Work"), ("Tools line, terrain", "Work", "Work", "Work"), ("Suite", "Work", "Work", "Work"),
         ("Reference", "home", "About", "About"), ("About text", "About", "About", "About")]

DIRECTIONS = [
    (1, "Rooms", "#ff6b6b", "Three parts under the intro: work, process, about. Each part has one door to its own home.",
     "Work is one list of all ten projects in today's order, then the terrain.",
     "3.0", "3.5", "The process gets as much weight as the projects.",
     "The three numbers leave the home."),
    (2, "Numbers", "#2a9d8f", "Your three numbers are the page. 1 second brain, 1 process, 6 apps: each number opens on the thing it counts.",
     "Work is in groups: the two systems, the suite with its text under its apps, then the rest.",
     "3.0", "3.2", "The home tells one story: how the second brain, the process and the apps hang together.",
     "The heroes must match the numbers. Academy, a school, has no place on this home. Two parts in a row start with a large 1."),
    (3, "Cover", "#e9c46a", "One screen and no scroll. The intro, then three doors.",
     "Work is a wall of pictures, two across on the phone.",
     "1.0", "4.1", "Everything is in sight at once.",
     "Your opening text goes to the About page, and the home says nothing about each hero project but its name."),
]


def direction(n, name, c, what, work, h, w, gain, lose):
    return f"""<section style="--c:{c}" id="d{n}"><h2>{n}. {name}</h2><p>{what} {work}</p>
<p class="gl"><b>Gains:</b> {gain}<br><b>Loses:</b> {lose}</p>
<div class="go"><a href="{n}-home.html">Open the home</a><a href="{n}-work.html">Open all projects</a></div>
{pic(f"{n}-phone.jpg", f"{name} on a phone: the home and all projects")}
<p>On the phone: home {h} screens, all projects {w}.</p>
{pic(f"{n}-wide.jpg", f"{name} at 1440 px: the home in light, all projects in dark")}</section>"""


READER = """<section style="--c:#2a9d8f"><h2>What the fresh reader said</h2>
<p>One agent that had never seen the site tried the three drawings at 390 px. In each one it found all projects, the process and the About page in one tap.</p>
<ul><li><b>It would keep 3:</b> the only home where it could reach everything without a scroll. It missed a sentence about you and one proof.</li>
<li><b>Best of 1:</b> the project card, one plain sentence and one number.</li><li><b>Best of 2:</b> the apps of the suite together.</li></ul>
<h3>Repaired after it</h3><ul><li><b>All:</b> no 01, 03, 04 on the heroes. The Academy picture is not a black box any more.</li>
<li><b>1:</b> "Process" stood there two times. The terrain stood before the first project. About was a small link.</li>
<li><b>2:</b> the large numbers can be tapped. In the list the apps come before the suite text, and the flow chart is out.</li>
<li><b>3:</b> "All projects" stood over three pictures and looked like the full set. Each picture in the list now has its line.</li></ul>
<p>No second reader tried the drawings after these repairs.</p>
<h3>Not repaired</h3><ul><li>A tap on a project, Process or About leaves the drawing and opens the site of today, with the menu of today. The built site would have the new menu on each page.</li>
<li>It skipped most of the opening text in 1 and 2, and found the suite text long. Those are your words.</li>
<li>Already on the site: the terrain says "groovebox" and the tile says "grv"; "6 apps" stands near eight projects with a Live link; the terrain shows nine of ten projects.</li></ul></section>"""
rows = lambda rs: "".join("<tr>" + "".join(f'<td{" class=n" if k and len(c) < 10 and c[:1].isdigit() else ""}>{c}</td>' for k, c in enumerate(r)) + "</tr>" for r in rs)

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>The home as a hub</title><style>{CSS}</style></head><body><main>
<h1>The home as a hub</h1>
<p>Three drawings to pick from. Nothing is online, and the site has not changed.</p>
<section><h2>I think 1, Rooms, is a good option for you</h2>
<ul><li>It is what you asked for: intro, hero projects, process.</li><li>You can change the hero projects at any time and nothing breaks.</li><li>The process is as large as the work, not a small link.</li></ul>
<p>The alternative is 3, Cover, if short is what matters most. The fresh reader would keep 3.</p>
<div class="go" style="--c:#ff6b6b;grid-template-columns:repeat(3,1fr)"><a href="#d1">1 Rooms</a><a href="#d2" style="background:#2a9d8f">2 Numbers</a><a href="#d3" style="background:#e9c46a">3 Cover</a></div>
{pic("lengths.jpg", "The home of today and the three drawings on a phone, side by side at one scale")}
<p>The four homes on a phone, at one scale.</p></section>

<section style="--c:#f4a261"><h2>The home today</h2>
<p>6.7 phone screens (390 × 844) and 3.5 desktop screens (1440 × 900), 706 words. The first project starts after 1.2 phone screens, the process after 2.6, the last seven projects after 4.2.</p>
<table><tr><th>Part, from the top</th><th>phone</th><th>desktop</th></tr>{rows(FACTS)}</table>
<p>* The reference stands beside the tools line and the terrain on the desktop.</p>
<h3>There two times</h3>
<ul><li>Nine of the ten projects: once as a tile, once as a peak on the terrain.</li>
<li>Product pipeline and Method: two tiles, one page (<code>/method/</code>).</li>
<li>The second brain line and the first number say the same thing. So do the pipeline line and the second number.</li>
<li>"From idea to release" is in the headline, the pipeline tile and the About headline. Your job title is in the first line and in About.</li>
<li>The whole About text, the place, the education and the link are on <code>/about/</code> too. The reference also.</li>
<li>The three process drawings are on <code>/process/</code> too.</li></ul></section>

{"".join(direction(*d) for d in DIRECTIONS)}

<section style="--c:#457b9d"><h2>Where each part goes</h2>
<table><tr><th>Part</th><th>1</th><th>2</th><th>3</th></tr>{rows(WHERE)}</table>
<h3>Addresses, the same in all three</h3>
<ul><li><b><code>/work/</code></b> is new: the home of all projects. Today that address gives an error page.</li>
<li><b><code>/process/</code></b> stays the home of the process, with Method, Stack and Systems under it. It does not change.</li>
<li>Each <code>/work/&lt;project&gt;/</code> stays where it is.</li>
<li>Old links into the home, such as <code>/#suite</code>, land on the door to the place where that part is now. The drawings already have this.</li></ul></section>

<section style="--c:#9b5de5"><h2>Hero projects: a stand-in</h2>
<p>Which projects are heroes is your choice. The drawings take the first three of today's order that have a page of their own: Second brain, grv, Academy. Product pipeline is second in your order, but its address leads to Method, so it is drawn as the Process part. In 2 there is room for two: Second brain and grv.</p>
<h3>New words, all proposals</h3>
<ul><li><b>Work</b> in the menu, first. The word is on the home today, as a heading.</li><li><b>All projects</b>, the door to <code>/work/</code>.</li>
<li><b>System</b> and <b>More work</b>, two headings in the list of drawing 2.</li></ul>
<p>All other words on the drawings are on your site today. Some project lines that the phone hides today are visible in the drawings, cut after the first sentence.</p></section>
{READER}
</main></body></html>"""
(HERE / "index.html").write_text(page, encoding="utf-8")
print("index.html", len(page) // 1024, "KB")
