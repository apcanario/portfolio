---
name: text-pipeline
description: Pedro's text pipeline - dictation or notes to page text in his voice, with a fresh review. Use ONLY when Pedro says "activate the text pipeline", "text pipeline" or "/text-pipeline". Never on your own, never for chat replies, emails or messages.
---
<!-- GENERATED from personal-assistant-vault system/skills/text-pipeline. Do not edit here. -->

# Text pipeline

On command only. Do not run any step, load any reference or name this pipeline unless Pedro asked for it in this chat. It ends when the texts are agreed or he says stop.

Input: a dictation, his notes, or texts already on a page, plus where they go (a site field, a case, a course page). If he gives no target, ask that one question.

Rules that win over every reference file: his words are his or marked as mine (portfolio `docs/NARRATIVE.md` rule 7); no fact is added that he did not say or the project record does not hold; the project's own tone files (for example `docs/TONE.md`) apply; reviewers flag, they do not rewrite.

## Steps

**0. Voice.** Read `about-me/voice.md` of `apcanario/personal-assistant-vault`, section "Prose on a page", `about-me/voice-profile.md`, sections "Working order for a page text" and "How he builds an argument", and `about-me/voice-phrases.md` (his real words, counted, and ten model passages). Then find by grep in `about-me/voice-dictations.md` what he said about this subject: a text is cut out of those sentences, never written and then checked. Nothing else from the vault.

**1. Clean (only for a raw dictation).** Read `references/spoken-draft-cleanup.md` and follow it: mechanical only, `[?: ...]` flags, a log. Save the raw text and the cleaned text, dated, where the project keeps source text (portfolio: `docs/reference/`).

**2. Cut and join.** First choose the register from the target: read `references/registers.md` (portfolio, store page, or page text in an app or a course) and say which one each text is in. Then write each text from his words. Keep his words and order. You may cut, join two of his sentences, change a tense or a pronoun, and drop fillers. Every word that is not his is yours: keep it to what the page needs (a name, a link word) and write it in the voice of step 0. Output, per text: target field, final text, the words it came from (quoted), and the words that are yours.

**3. Fresh review, one batch.** One fresh agent (Opus) that did not draft reviews all texts together. Give it: the texts with their sources, `about-me/voice.md`, the project tone files, and `references/humanizer.md`, `references/slop-detector.md`, `references/voice-check.md`, and `references/registers.md` with the register of each text (it answers that register's check list with yes or no). Its orders: review only (humanizer's "Review only" row; never its step 2 that adds facts); report each flag as text, place, pattern, one suggestion; mark a check it could not run as unassessed. Also run `python3 scripts/check_text.py <texts file> <the vault clone>/about-me/voice.md`. With no agent tool: do the review in this chat from the same files, and say so.

**4. Apply and show.** Apply the flags you agree with; for each one you reject, one line why. Show Pedro, for each text: final text, source words, your words, flags and what you did. Nothing is published before he agrees each text word for word.

**5. Learn.** For each change Pedro makes to a text, add or correct one line in `about-me/voice.md` "Prose on a page" (his words as the example), and a regex to its `dont-list` block if he banned a phrase. One log line in `log/YYYY-MM.md`.

## Record
The project's own rules for records apply (portfolio: a `docs/CHANGELOG.md` entry and the drafts dated under `docs/archive/`).

## Sources
Vendored, MIT, pinned 20 Dec 2026: `references/humanizer.md` (blader/humanizer @772ddef), `references/spoken-draft-cleanup.md`, `slop-detector.md`, `slop-detector-first-person.md`, `voice-check.md` (lyndonkl/claude @65bcfaa). Licences in `licenses/`. The voice section was built with the Generate method of joshferrara/ghostwriter (@619e43d, MIT), not vendored. The plan and the rejected options: `docs/archive/2026-12-20-W1-text-pipeline-plan.html` in `apcanario/portfolio`.
