## Problem

I had been building grv, a phone groovebox, for two weeks. It had grown: many engines, many layers, and a lead-melody generator that took several rewrites and still sounded either random or dull. Then I found Harmony Bloom, a music plugin where dots on turning rings play notes as they cross a line, and it was close to what I had wanted from grv in the first place.

The ask was not to copy it. It was to understand how it makes melodies and chords, and to turn that into a small instrument for the phone, something to play with and to listen to, to relax.

> "Groovebox became an unwielding app. It's too big, too cumbersome, too many layers, too many engines. This needs to be simple in its formula, modular in its construction."
> -- me, 8 Dec 2026

## Strategy

- **Understand, don't copy.** Research first, then the maths, as formulas and rules, before any code. rdr shares no code, name, look or presets with the plugin.
- **One formula for rhythm.** A dot crosses a bar at `T = (m + b - a) / v`. More dots on a ring play more often; a faster ring drifts against the others; a second bar replays the pattern later.
- **Pure engines.** Melody, harmony and drum are each a function of settings and time. No state, no sound, no screen. The same settings and the same time always give the same notes.
- **Chords drive, the melody stays free.** The chord only changes which notes a ring may play. Rings, dots, spread and drift stay mine to move.

```diagram
system
```

### Lean, as a rule

grv's lesson is written into the repo as a test for anything new: a new number in an existing formula goes in; a new formula becomes a new module, or it waits.

```diagram
lean-gate
```

### One model, by ear

The first engine followed the original closely: one dot per ring, a spiral. I asked for shapes, one per ring. They looked better and sounded worse. Claude proposed a mix as a default; it lasted two minutes. I proposed a third model: a few rings, one or two dots each, and one Spread control from clockwork to chimes. It replaced four controls and everything after was built on it.

## Product

![Melody](shots/melody.jpg "Melody | The app today. The radar on top, a pitch ruler of the pad below, then the tab.")
![Bloom](shots/bloom.jpg "Bloom | The flip side: written chords, one line per voice, gliding stage to stage past the playhead.")
![Harmony](shots/harmony.jpg "Harmony | Root, scale and progression. Changing them by hand glides, never jumps.")
![FX](shots/fx.jpg "FX | Every effect is one slider, from off to full.")
![Drum](shots/drum.jpg "Drum | A soft thump, at the melody's tempo or its own, through the song's effects or its own.")
![Bloom editor, mockup](shots/m-bloom-edit.jpg "Bloom editor | Mockup drawn on the real page before the build: a stage and a voice selected, the edit buttons lit.")
![v01 spiral](shots/v01-spiral.jpg "v01 | The first engine: one dot per ring, a spiral line through them.")
![v02 shapes](shots/v02-shapes.jpg "v02 | Shapes per ring. Better to look at, more chaotic to hear.")
![v04 one model](shots/v04-one-model.jpg "v04 | The model that stuck: dots on rings, Spread and Grid, a ring glows when it plays.")
![v09 before restyle](shots/v09-before-restyle.jpg "v09 | Every layer in place, before the restyle: rounded cards, a filled button, another font.")

Everything is on one screen. The view on top cycles Radar, Pad and Bloom; five tabs of controls, one colour each, sit beneath it. Eight pad voices bloom from a single note into the first chord, then glide from chord to chord, moving as little as possible.

At a chord change the rings do not switch together. Low rings take the new chord first and the top ring last, so the melody blurs for a moment and resolves as the pad lands. I asked for that dissonance. Changing the root or the progression by hand glides the same way: "otherwise that kills modulation."

### The bloom side

Two days later I wanted the chord glides of bpmcalc's Bloom page as the radar's flip side, one button away. There I write the chords, a note per pad voice, and each voice glides to the next in an order I choose. The one new sound came last: a saw layer that does not exist until switched on, measured on and off before it shipped.

```diagram
ia
```

```diagram
chord-switch
```

## Leadership

Most of my calls were removals, made by ear and eye between versions:

- **Shapes, then the mixed default.** Out within minutes of hearing them.
- **The status line.** It changed length as it played and pushed the controls up and down. "Forget about it, delete it, so that the interface stays still." Nothing on screen may now change height while it plays.
- **Controls by layer.** The range controls had started to become "an infinite scroll of dials". Tabs by layer, with the same three range controls on Melody and Harmony.
- **The look, in one brief.** Square corners, 1px outlines, Space Mono, my pastels, a faint tint for the selected thing, sliders that are just a line and a small square, and none of the thicker edge on one side of a button that models default to.

## Orchestration

The first version was one claude.ai chat, on my phone, on Claude Fable 5.2. It did the research, wrote the formulas and the code, tested the maths, and proposed options when I asked. I listened after each version and decided what came next.

The bloom side ran differently. Fable studied the reference and drew the mockups; I approved. One session then ran six rows in order, each by a fresh Claude Opus 5.5 agent, under a thin main chat that read no code. One push, one APK, no retries.

Rows after the first version follow the repo's process: one chat, one row, the current version archived before any change, `npm test` before the push, and a push that deploys the site and builds the APK.

```diagram
loop
```

```diagram
bloom-run
```

## Where it went wrong

- **A false premise, kept honest.** I assumed the plugin's chord progressions were mathematical. The research found no progression engine in it at all. rdr's progressions are its own addition.
- **A wrong choice offered.** Claude asked whether ring notes should change at once or wait until the ring next fires. A ring's note is only decided when it fires, so they were the same thing. It said so in the next reply.
- **Notes collapsing.** With evenly spaced rings, every ring landed on the same one or two note names. A test printing `G2 G3 G4 G5 G6` made it obvious; each ring now skips the note names of the two rings inside it.
- **No saved versions.** Each version overwrote the last. The archive was rebuilt afterwards by replaying the edit scripts; the later versions are proven byte for byte, the first ones only retyped.
- **The sound.** Claude cannot hear. Every sound is still a plain test tone, and four crackle fixes were made without hearing the phone. Only my listening closes them.
- **One click left open.** Flipping the saw on and off ten times gave no click in seven of nine runs and one in two. Whether that is the switch or a dropout in the test machine was not settled.
