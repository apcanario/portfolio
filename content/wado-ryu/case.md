## Problem

Wado-Ryū in the Suzuki lineage is taught through people. The written record is a Dutch-language federation handbook, a few DVDs, scanned PDFs, dojo notebooks and whatever a sensei remembers on the day. **A coach preparing a class or a student preparing a grading has to assemble the syllabus from six places**, often in a language that is not theirs.

I am one of those students, and I was working towards my coaching certification. I wanted the whole canon in one place that opens on a phone in a sports hall. It did not exist, so I built it.

## Strategy

I started with an AI session builder for kumite coaches, dictated as a voice note. Stress-testing it raised three objections: content acquisition, taxonomy consensus, a tiny market. Two dissolved when I reframed it. The content was already in hand through coaches I train with, and it was never a business.

A session generator is only as good as its tagged library. So I designed the library first: a seven-dimension exercise taxonomy, a standard exercise template and three reference sessions to validate against. **Then I made the call that defines the project: ship the library as the product.** The handbook became the deliverable. The generator became a later layer on the same data.

### Four constraints, set before any real build

- **One HTML file.** A karate association will not maintain a build pipeline. A file that opens in a browser will still open in ten years.
- **Offline after first load.** Dojos are sports halls with bad signal. Images are embedded, not fetched.
- **Bilingual from the start.** Portuguese students should not read machine-translated English, and Japanese terms stay untouched in both.
- **Lineage intact.** Who taught whom is content. Sources and teachers are credited inside the app.

The audience shaped the cuts. The handbook travels by link between coaches, so **I dropped SEO and print stylesheets** and spent the time on navigation depth and accuracy.

```diagram
scope-gate
```

## Product

![Handbook home](shots/home.jpg "Home | Mobile-first tiles. The syllabus comes first.")
![Exam syllabus](shots/exams.jpg "Exam syllabus | Every grade links to the techniques it requires.")
![Kata library](shots/kata.jpg "Kata library | Photo sequences and video.")
![Sport kumite](shots/sport-kumite.jpg "Sport kumite | 88 drills in five tactical categories, five full sessions.")
![Strength and mobility](shots/strength.jpg "Strength and mobility | Movement patterns and body zones at three levels.")

```diagram
ia
```

### The hierarchy was backwards

The first prototype led with the exercise compendium, because that was the data I had. On my phone it was the wrong way round for a Wado-Ryū karateka. I reordered it: **syllabus first, sport kumite second, strength third, generic material last.** A student now goes from "what is on my 3rd kyu exam" to the photo sequence in two taps.

![Version 7 home](shots/v7-home.jpg "v7 | An exercise database with a search box.")
![Version 47 home](shots/v47-home.jpg "v47 | Live. Bilingual, syllabus first.")
![Version 60 home](shots/v60-home.jpg "v60 | After the design system rebuild.")
![Version 73 home](shots/home.jpg "v73 | Today.")

## Leadership

Speed leaves a mess, and I audited it. At v57 the count was **510 inline style objects, 65 CSS classes that were mostly unused, and the same card style pasted 45 times.**

Phase 12 was a deliberate stop. Rebuild from design tokens. Collapse everything into five components: NavTile, ContentCard, ExpandableCard, Badge, FilterPill. Tie a gradient system to belt colours. Pass WCAG AA contrast in dark and light. Three versions, no new features.

It is the least visible work in the project and the reason the next fifteen versions were cheap.

## Orchestration

The file is full of embedded images and outgrew the model's context window early. Letting the AI read it whole would truncate and corrupt it. **So I wrote the operating model down.** The newer projects reuse the same idea.

| File | What it holds |
|---|---|
| PLAN.md | Every phase, its target version and its status. |
| PROMPTS.md | The full prompt for each phase, written before the phase runs. Phase 13 was planned and prompted while Phase 12 was still shipping. |
| CLAUDE.md | The rules that cannot be broken: never load the full file, one script per change, exact string anchors only, stop and flag when a source conflicts with existing content, archive every shipped version. |

**One phase, one deliverable, one version bump.** Kata, kumite forms, weapons defence, glossary, translation, video. Each landed, was tested on a phone, then the next started. I decided what to build, in what order, and what done meant.

```diagram
edit-rule
```

```diagram
loop
```

```diagram
system
```

## Where it went wrong

- **The design system came at v58. It should have come at v10.** I knew the tile and card patterns by then. Formalising them late cost a full refactor phase.
- **There is no usage measurement,** so its success is anecdotal.
- **I shipped the wrong hierarchy first.** It took a phone in my hand to see it.
- **Offline is only half true.** The images are inside the file, but the layer that would keep it on the phone was planned and never built.
