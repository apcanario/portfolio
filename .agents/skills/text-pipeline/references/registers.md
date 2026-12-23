# Registers

One voice, three registers. Step 2 of the pipeline chooses the register from the target before it writes a word. Pedro, 22 Dec 2026: his dictations are "my voice base, but not necessarily how I would speak in my portfolio, because the portfolio will be more formal. The Play Store page for Groove will be a little bit more bright and punchy and marketable."

His own rules win over this file: `about-me/voice.md` ("Prose on a page" and the don't-list), the portfolio's `docs/NARRATIVE.md` (rule 4: no trait or label about himself) and `docs/TONE.md`, and his limit of 20 Dec 2026: anxiety is named only where it is the reason, once.

## The table

| | (a) Portfolio | (b) Store page | (c) Page text in an app or a course |
|---|---|---|---|
| Targets | Case fields, the site, the CV | Play title, short and full description, a landing page | Screens, empty states, help, course pages |
| Who reads | A person who hires, or a peer. Not in the repo. | A stranger who scrolls a store | The person who uses the thing, in the middle of a task |
| What they decide | To read on, and to speak to him | To install or to pass, in seconds | What to do next |
| Person | "I". Never "we". | "you" and the imperative. No "I". | "you". "I" only where the text is his own account. |
| Sentence length | 12 to 25 words, then one of 10 or less. No sentence above 35. | 12 words at most. One promise in each. | 15 words at most. One instruction in each. |
| Formality | Full sentences, standard capitals. Contractions are allowed (`TONE.md` rule 3), not slang. | Plain and bright: present tense, a verb first. The energy is in the verb, never in an exclamation mark. | As today: `voice.md`, "Prose on a page" |
| Hard limits | The word limits of the portfolio's `docs/CONTRACT.md` | Title 30, short description 80, full description 4,000 characters | The limits of the project |

## What stays in every register
- The long joined sentence, then a short one. In (b) the long one is cut at its "and".
- Exact small facts from his use: "20 minutes", "2 minutes later", "4 is the number".
- The plain cause: "because", "so".
- His verbs: pick up, jam, shuffle, fidget, mess around, park, capture. In (a), "mess around" stays only inside a line about his own use.
- A hope stays a hope: "hopefully", "ideally", "right now".
- The end is a fact or an action.

## What goes in every register
- Spoken fillers: "basically", "really", "I mean", "you know", "right?", "kind of", "stuff like that", "or something like that", "Yeah", "Well", "So" at the start.
- A restart ("it's all about I had a problem"). Keep the landing.
- Swearing.
- A word that he says and never writes: "crucial" (`voice-profile.md`, Absences).
- In (a) and (b): a second "just" or "really" in one sentence.
- A health word, where it is not the reason. A name of a person.

## Store page: what Google forbids
Read on 22 Dec 2026 (Sources). In the title, the icon and the developer name: no emoji, no emoticon, no repeated special characters, no capitals unless the brand has them, no ranking or award words ("#1", "App of the year", "Popular"), no price or promotion words ("10% off", "free for limited time only", and on the best-practices page "Free" and "No Ads"), no Play programme words ("Editor's choice", "New"). In the short description: no price, no ranking, no promotional offer such as "free" or "discount". In the full description: no testimonial without a name, no list of keywords, and the short description is not repeated. The pages name no rule about "download now". This file bans a call to action in the title and the short description all the same, as our own rule: a promise says what the app does.

## Before and after, from his dictations
His words: `about-me/voice-dictations.md`, 22 Dec 2026. No word is added. A changed pronoun or tense is the only change.

| Register | Before (as he said it) | After |
|---|---|---|
| (a) | "So I took that idea, I used AI, and with AI, I built the app that I needed, not the apps that were available to me." | I took that idea, I used AI, and with AI I built the app that I needed, not the apps that were available to me. |
| (a) | "But really, it was a way to kind of take stock of what I have learned so far and create a process that works for all of the projects that I currently have in flight" | It was a way to take stock of what I have learned so far and create a process that works for all of the projects that I currently have in flight. |
| (a) | "Well, yes, because Claude pulls me into building things, and because not everything needs to be AI, right?" | Claude pulls me into building things, and not everything needs to be AI. |
| (b) | "Groove is the step further, where you are actually making music and being intentional about it." | Make music, and be intentional about it. |
| (b) | "people can just shuffle ideas until they find what they like and just use that" | Shuffle ideas until you find what you like. Use that. |
| (b) | "It's about having something to fidget with, you know" | Something to fidget with. |
| (c) | "The idea is that when you open the app, you focus on today. Or you dictate something for later, which then goes into the planning mode." | Open the app and focus on today. Dictate something for later, and it goes into planning mode. |
| (c) | "But another person could just simply open a text box and write the item to be parked." | Open a text box and write the item to be parked. |
| (c) | "Each person has a different amount of RAM slots, right? [...] For me right now, I think 4 is the number I'm working with." | Each person has a different amount of RAM slots. For me right now, I think 4 is the number. |

## Check lists
A reviewer answers each line with yes or no. A "no" is a flag.

**Every register**
1. Is every fact in his words or in the project's record?
2. Is every word that is not his listed as yours?
3. Does `scripts/check_text.py` print 0 matches for the final texts?
4. Is the text free of a trait, an adjective or a label about himself?
5. Is each health word absent, or present once, where it is the reason?
6. Is the text free of the name of a person?
7. Does it end on a fact or an action?

**(a) Portfolio**
1. Is it in the first person, with no "we"?
2. Is every sentence 35 words or less?
3. Are the fillers and the swearing gone?
4. Does it say what he did and what the AI did, as a split of work?
5. Is it within the word limit of its field?
6. Could only he have written it (one exact fact or one plain cause of his)?
7. Is it free of row codes, file names and process words (`TONE.md` rule 7)?
8. Is it free of every line that points at what is missing (no users, no reviews, not used yet, not tested, no number), unless his brief asks for that line? Is the claim still true without it? If not, make the claim smaller; never state the opposite.
9. Is it short and sweet? The reader is an executive with two minutes (Pedro, 23 Dec 2026: "aimed at executives hiring an executive … just to show that i'm still able to execute very well, and i'm on top of the game. it needs to be short and sweet, not super exhaustive"). One thought that shows judgement, then stop. The page never says who it is for. The detail stays in the repos, for anyone technical who wants to check ("the meat on the bones is in the repos"): the page links the repo and does not explain the machinery.
10. Is it free of a predictable beat (short clause, short clause, short clause), of counts for their own sake, and does it open with the problem?

**(b) Store page**
1. Is the title 30 characters or less, the short description 80 or less, the full description 4,000 or less?
2. Is every sentence 12 words or less, with one promise?
3. Does each promise name a thing that the app does today, and is that in the record?
4. Is it free of emoji, exclamation marks and words in capitals?
5. Is it free of ranking, award, price and promotion words ("free", "best", "#1", "no ads", "new")?
6. Is it free of "I", and of a call to action in the title and the short description?
7. Is the short description absent from the full description?
8. Could a competitor not put its name on the same line?

**(c) Page text in an app or a course**
1. Does it speak to "you"?
2. Does each sentence give one instruction or one fact?
3. Is every sentence 15 words or less?
4. Does it use the words that the screen uses?

## Rulings
- **"Formal" keeps contractions.** What: (a) allows them. Why: `TONE.md` rule 3 allows them and 11 of his 15 texts have them. Cost if wrong: one pass to open them.
- **"Punchy" has no exclamation mark.** What: (b) is bright by short verbs. Why: his don't-list bans "!" and he has 0 in 15 texts. Cost if wrong: he adds one to the don't-list exceptions.
- **"Free" stays out of the title and the short description.** What: it may stand once, as a plain fact, in the full description. Why: Google names it as a promotion word for those two fields. Cost if wrong: one sentence moves.

## Sources
Opened on 22 Dec 2026. None of the four pages shows a date of its own.
- Google Play, Metadata policy: https://support.google.com/googleplay/android-developer/answer/9898842
- Google Play, Create and set up your app (the limits 30, 80, 4,000): https://support.google.com/googleplay/android-developer/answer/9859152
- Google Play, Best practices for your store listing: https://support.google.com/googleplay/android-developer/answer/13393723
- Apple, Creating your product page ("The first sentence of your description is the most important"): https://developer.apple.com/app-store/product-page/

Not opened (the hosts are not on this session's network list). Read only as a search summary on 22 Dec 2026, so no rule above rests on them alone:
- Nielsen Norman Group, "5 Steps to Creating a UX-Design Portfolio" (a survey of 204 people who hire): https://www.nngroup.com/articles/ux-design-portfolios/ . The summary: they want the process, what was cut and why, and the value that the work produced.
- GOV.UK, "Writing for GOV.UK": https://www.gov.uk/guidance/content-design/writing-for-gov-uk . The summary: plain English and the active voice. No sentence length was confirmed.
- Not reached at all: m3.material.io, medium.com, lennysnewsletter.com, uxdesign.cc.

The portfolio register therefore rests on his own files (`TONE.md`, `NARRATIVE.md`, `CONTRACT.md`) and on the two summaries. The sentence lengths of (a) and (c) are our own, from his texts.
