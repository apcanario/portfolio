# Voice pass

The voice is Pedro's prose on a page. Rules and quotes: `about-me/voice-profile.md` in the vault, with `about-me/voice.md` as the base. The portfolio's `docs/TONE.md` lists the words that never appear on a page. This file is the pass that applies them to a draft.

## Never add
The voice pass removes; it does not invent. It never adds:
- **A view he did not state.** An opinion, a feeling or a lesson that no ledger row and no text of his holds.
- **Staged candour.** Lines that perform honesty ("To be honest", "I'll admit", "Here is the truth"). If a fact is plain, state it plainly.
- **A clipped rhythm.** Runs of very short sentences or fragments for effect. His sentences vary in length and are complete.
- **A detail that is not in the record.** A colour, a time of day, a place, a reaction. Even a small one.

## Protect
These pass through every edit exactly as they are:
- numbers and their units;
- names of people, products and places;
- quotes, word for word;
- hedges that the record has ("about", "almost", "so far", "in my tests"): a hedge from the source stays; a hedge you add is not allowed;
- the difference between "caused" and "came after". Do not turn an order of events into a cause.

## Three passes, in this order
1. **Accuracy.** Each claim against its ledger row. Remove what has no row. Restore any protected item that drifted.
2. **Clarity.** One idea a sentence. The subject does the verb. Remove process words, file names and row codes (TONE rule 7). Check each rule of `voice-profile.md`.
3. **Brevity.** Cut to the field's limit in `CONTRACT.md` or `TONE.md`. Cut words before facts. If a fact must go to fit, it goes whole; it is not blurred.

## What the editor returns
- The final text of each field.
- The word count of each field, counted as `tools/check.py` counts (a run of letters, digits, apostrophes and hyphens).
- A list of every claim removed or softened, with its ledger `id`, and why.
