# groovebox: pilot rewrite to docs/TONE.md

Draft for Pedro, 10 Dec 2026 (Fable 5.2 design chat). Not published: the live page changes only when groovebox's own `portfolio/` folder does (row T3a). Every fact is from `content/groovebox/` at snapshot 96e890d and later. Square brackets are lines only Pedro can write. About 430 words, against about 2,900 on the page today.

---

> There's no good way to jam on an Android phone, and I was tired of scrolling, so I asked for the tool I wish I had during all those years when I was writing and producing music. AI wrote every line of the code.

## What I got

A groovebox in my pocket. One tap starts a full groove. From there I switch sections, bring layers in and out, and turn knobs while it plays. 24 vibes across deep house, techno and drum and bass, a Drop, six punch effects, record to MP3, and a proper desk when it's on the tablet.

[One line from you on how and when you play it.]

*Shots: Play, the vibe picker, a layer in Simple, the same layer in Advanced, the Drop, the desk.*

## The calls that shaped it

**I steer, it plays.** Android is slow to answer a finger, so I stopped asking it to. The sequencer plays every note and my hands shape what it plays. Latency stopped mattering, and everything I added afterwards was easier for it.

**Changes land on the bar.** Queue three changes and they arrive together, in time. I wrote that rule the first night, right after hearing the first sound come out of the phone, and the whole engine is built on it.

**No samples.** Every sound is made in the app. Nothing to license, nothing to load, and every sound stays mine to shape. The install is about 4 MB.

**One switch between Simple and Advanced.** It changes what you see, never what you hear. The first minute stays easy and the depth is a tap away.

## How it was built

I designed with the most capable model and let cheaper ones build. Every feature went to one agent to build and to a second, which had not seen the build, to review. Four files in the repo carry the product from one chat to the next, so a build session starts from two lines of text.

Sixteen features were live in under two days. The reviewers caught 36 errors before they reached me.

## What changed along the way

**I played it, then rewrote the plan.** Four hours in there was a rough build. I played it at two in the morning and wrote down what annoyed me. Samey melodies became five lead styles. Chords that assumed music theory became chords by feel: Bright, Warm, Dark, Tense, 172 progressions and no note names. That list replaced the roadmap.

**Export records live.** The first idea, re-rendering a take offline, would have needed about 1.3 GB of memory for an hour of audio. Recording live costs nothing extra, and a ten-minute take stays flat.

**The build ran ahead of my ears.** Agents can't hear, and in five days they made more sound than I could judge. [Now I listen after every bundle before the next one starts. / Next time, I listen after every bundle. Pick the true one.]

## What I took from it

A weakness you can't fix can be designed out of the problem. AI finds its own mistakes when the process makes it look, and asking for that process was my part. The one thing no script does is listen, so listening sets the pace.

---

## What left the page, and where it went

- To `/method/`, as lessons about the process: plans waiting on a side branch, the known failure pushed for a day, the click check given three tries, the end-to-end run split so a restart loses one part.
- Dropped as out of date or as an audit line: "an APK no phone has run", "nothing to show it replaces the scroll", CPU measured on a server, the test count, the review totals beyond the one number.
- Kept in groovebox's own repo, unchanged: everything.
