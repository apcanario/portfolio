# The voice

Decided by Pedro on 29 Nov 2026 in a design chat (Fable 5.2). It binds every first-person text the site publishes. The rows that build it are N1 to N3 in `docs/BACKLOG.md`.

## The rule

The work leads. No page, band or paragraph of the site is about who Pedro is, beyond the plain facts of `/about/` and `/cv/`. His experience appears once per project, in passing, in the opening passage (`why` in `case.toml`), at the point where it explains how he could ask for the thing.

1. **Once per project.** The opening passage carries it. Elsewhere on a case page, experience is named only beside a decision it explains, in a clause.
2. **What he has been doing, and for how long.** Not the field, not the school, not the title. "All those years when I was writing and producing music", "practicing traditional and competitive karate for almost 30 years". Degrees and titles are on `/cv/`.
3. **Experience to draw from, not answers.** It let him know what to ask for and where to look. A passage does not run on "I knew" and "I did".
4. **No adjectives about himself.** Nothing about how he thinks or learns, no traits, no labels. Only what he has done.
5. **No shared skeleton.** Fluent sentences. No two passages open the same way or have the same shape. Read the five in a row: if a template shows, one is rewritten.
6. **It says what the AI's part was.**
7. **His words.** A passage is written by Pedro or agreed by him word for word. A build agent never writes or rewords one; it copies it from this file.

Year counts are Pedro's own: karate "almost 30 years", interface design "over 15 years".

## The passages (five of 29 Nov 2026; ram and rdr added on 11 Dec 2026, row T4; brain on 12 Dec 2026, row P1)

As agreed on 29 Nov 2026. Each goes into its project's `portfolio/case.toml` as `why`, verbatim (rows N3a to N3e).

**rstr** (Pedro's words)

> I wanted to create a tool to generate posters easily without looking like AI slop, so I leaned on my experience as a graphic and type designer to specify the requirements of the tool I needed, and used AI to build the tool, not the result.

**groovebox** (the middle clause is Pedro's words; the rest a draft he agreed)

> There's no good way to jam on an Android phone, and I was tired of scrolling, so I asked for the tool I wish I had during all those years when I was writing and producing music. AI wrote every line of the code.

**wado-ryu** (opening from Pedro's words; the rest a draft he agreed)

> I've been practicing traditional and competitive karate for almost 30 years, which gave me a fair idea of what a student and a coach look for in a reference, and where to check the parts I wasn't sure of. AI built the site.

**rlx** (a draft he agreed)

> My phone had nothing on it that wasn't a feed. Over 15 years of designing interfaces gave me a place to start, and the research on what helps a busy head wind down shaped the rest. Out went scores, saves and anything to chase.

**academy** (a draft he agreed)

> Most of what I want to learn isn't sold as a course in the shape I need. I don't know these subjects yet, which is the point, so I set the questions and the sourcing rules, and AI drafts and checks each unit.

**ram** (Pedro's words, dictated 11 Dec 2026 and cleaned of voice-to-text noise; the opening is his own)

> I built it because I wanted something that made me limit myself when I plan my days, so that I didn't overschedule and overextend my mental capacity. I was taking on more in a day than a day can hold.

**rdr** (Pedro's words, dictated 11 Dec 2026 and cleaned of voice-to-text noise; he approved the text)

> After making grv I found it a bit too tied to genre. I wanted something more experimental: pure sound waves, blooming chords and sound driven by maths, with no genre and no song structure to fit into. Sound for the sake of sound.

**brain** (the second brain. Pedro's words, dictated 12 Dec 2026 in the Personal Assistant chat and cleaned of voice-to-text noise: "gathering this massive database of myself", "dump some of my secondary executive function", "free my brain space to focus on some things that I really want", "If I plug this into any AI, it will know me exactly as I am". The opening is turned round so that it does not begin as the wado-ryu passage does (rule 5). The last sentence is a draft. It replaces the passage a chat put together earlier that day. Not yet agreed word for word: his to change)

> For a while now I've been gathering this database of myself, on purpose: a second brain I could hand some of my secondary executive function to, so my head is free for what I really want. Plug it into any AI and it knows me exactly as I am. AI built it; I fed it the answers.

**esc** (Pedro's words of 20 Dec 2026, 16:21 and 21:48, cut and joined by the Learning Project chat on his order, "you can try to extract it from this"; changed only: "anxiety attacks or panic attacks" to "anxiety or panic attacks", "usually are" to "are usually". He read it on 20 Dec 2026, 22:04: "That's fine." It does not say what the AI's part was, rule 6)

> I listen to a lot of handpan music when I'm having anxiety or panic attacks. I wanted something free and always available that I could use for those moments. Apps like these are usually expensive, and they shouldn't be.

**pipeline** (the product pipeline. Pedro approved it word for word on 23 Dec 2026, row PF9. It does not say what the AI's part was, rule 6: `[role].me` does)

> I run most of my projects at the same time. Things I thought worked in the first don't work in the fifth or sixth, and a smoke test that would take 30 seconds in the first will take 5 hours in the eighth. This is my attempt to take the lessons learned and create one process that can manage the whole system.

**The home's Suite band** (row W1; `site.toml` `[suite]`. Pedro's words of 20 Dec 2026, 21:48 and 21:52, cut and joined by the text pipeline; he agreed it word for word on 20 Dec 2026, 23:43, with the second paragraph dropped and ram left out of the suite. Anxiety is not in it: it is said once, in esc)

> grv, rstr, rlx, rdr and esc are one creative suite. They're useful apps with their own purposes, and they're also built as tools for decompression and relaxation, because they're meant to be tools of creativity without a specific goal, made for you to be present in the moment.
>
> They're all free, to level out the playing field on decompression and relaxation, which is currently dominated by pay-to-play apps that are very good and very scientifically driven, and still very expensive for a lot of people. And because not everybody is like me, hopefully if I make enough apps that are different enough in their approach, at least one can reach somebody.

## What it changes

- `why` was one sentence, the problem, shown on the deep page. It becomes the opening passage and leads both case pages (rows N1, N2).
- `summary` said what Pedro did and what came of it. The passage now says the first half, so `summary` narrows to the result (row N1).
- `/about/` and `/cv/` stay plain: roles, dates, degrees. No paragraph about how he works.
- The home keeps its thesis, "I build the tools I can't find.", and its stance. Whether a project's row also shows its passage is Pedro's call (X51).

## Not done here

No page was rendered for this: it was specified as text, at Pedro's request. No passage has been checked against its project's record; row N3 does that in each repo.
