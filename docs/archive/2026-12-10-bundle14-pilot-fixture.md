# Bundle 14: the groovebox pilot fixture, as built (10 Dec 2026)

The source of `tests/fixtures/pilot/content/groovebox/` (row T2b), saved under the RULE line. Made by the Bundle 14 builder (Opus 5.5) from `docs/archive/2026-12-10-groovebox-pilot.md` and `content/groovebox/` at snapshot 47e684f. Its six shots, `diagrams/loop.json` and `facts.json` are copies of the files of the same name in `content/groovebox/`. Not published.

## notes.md

    # Notes: the pilot fixture (row T2b, 10 Dec 2026)
    
    - 2026-12-10, Bundle 14 builder (Opus 5.5). Made from docs/archive/2026-12-10-groovebox-pilot.md, as a test fixture,
      not a published folder. Every text is the pilot's word for word, or content/groovebox/ at snapshot 47e684f:
      - `why`: the pilot's opening, which is the groovebox passage of docs/NARRATIVE.md.
      - `[outcome].result`: the pilot's What I got paragraph, whole (54 words: over the 30 of the contract; check.py warns).
      - `[outcome].learned`: the pilot's What I took from it, whole (44 words: over the 40; check.py warns).
      - `[outcome].use`: absent. The pilot's line "[One line from you on how and when you play it.]" is Pedro's to write.
      - `[outcome].next`: absent; the pilot has none.
      - The four calls: the pilot's, title and text. `key = true` on the first three is the builder's choice for the
        fixture (the pilot marks none); row T3a decides.
      - The three changes: the pilot's. The third ends where the pilot's bracket starts ("[Now I listen after every
        bundle ... / Next time, I listen after every bundle. Pick the true one.]" is Pedro's to choose), so it does not
        yet end in what changed.
      - The stats: values and labels from the pilot's sentences and content/groovebox/case.toml (each `source` says which).
      - `[role]`: me, ai and stack from content/groovebox/case.toml; `state` left out (the new shape does not need it; the
        old one says "no device has run it yet", which the pilot drops as out of date).
      - case.md: the six shots the pilot names, with their content/groovebox/case.md titles, then the pilot's How it was
        built, word for word. The shots, loop.json and facts.json are copies from content/groovebox/.
      - `[method]`: content/groovebox/case.toml's, unchanged.

## case.toml

    # Row T2b: the groovebox pilot of docs/archive/2026-12-10-groovebox-pilot.md, put into the new shape (docs/TONE.md,
    # docs/CONTRACT.md) as a test fixture. Not published: content/groovebox/ is the live folder, rewritten by row T3a.
    # Every text is the pilot's, word for word, or content/groovebox/ at snapshot 47e684f; notes.md says which and what
    # was left out (the pilot's square-bracket lines are Pedro's to write, so `use` is absent).
    id = "groovebox"
    name = "Groovebox"
    kind = "Instrument"
    accent = "coral"
    line = "A phone groovebox for deep house, techno, drum and bass and their neighbours, with every sound synthesized in the browser. Pick a vibe, switch sections, bring layers in and out, turn knobs while it plays."
    why = "There's no good way to jam on an Android phone, and I was tired of scrolling, so I asked for the tool I wish I had during all those years when I was writing and producing music. AI wrote every line of the code."
    status = "building"
    started = 2026-11-22
    updated = 2026-12-10
    
    [links]
    live = "https://apcanario.github.io/groovebox/"
    
    [role]
    me = "Product owner and designer. Every scope decision, every judgement of taste, and the only test that matters: listening on headphones."
    ai = "The most capable model for the spec, the plans and the mockups. A cheaper Sonnet 5.5 chat to run each work package. Fresh Opus 5.5 agents to build, review, fix and play each one."
    stack = "TypeScript, Vite, Preact and Tone.js. Vitest, and Python with Playwright, for the checks. GitHub Pages on every push; a Capacitor shell for Android."
    
    [outcome]
    result = "A groovebox in my pocket. One tap starts a full groove. From there I switch sections, bring layers in and out, and turn knobs while it plays. 24 vibes across deep house, techno and drum and bass, a Drop, six punch effects, record to MP3, and a proper desk when it's on the tablet."
    learned = "A weakness you can't fix can be designed out of the problem. AI finds its own mistakes when the process makes it look, and asking for that process was my part. The one thing no script does is listen, so listening sets the pace."
    
    [[stats]]
    value = "16"
    label = "features built and deployed in under two days"
    source = "content/groovebox/case.toml stats[0], at snapshot 47e684f; the pilot: Sixteen features were live in under two days"
    
    [[stats]]
    value = "36"
    label = "errors the reviewers caught before they reached me"
    source = "the pilot: The reviewers caught 36 errors before they reached me; content/groovebox/case.toml stats[2] (36 errors)"
    
    [[stats]]
    value = "24"
    label = "vibes across deep house, techno and drum and bass"
    source = "the pilot, What I got; content/groovebox/case.toml outcome.result (24 vibes)"
    
    [[stats]]
    value = "0"
    label = "samples. Every sound is synthesized in the app"
    source = "content/groovebox/case.toml stats[3], at snapshot 47e684f"
    
    [[decisions]]
    title = "I steer, it plays."
    key = true
    text = "Android is slow to answer a finger, so I stopped asking it to. The sequencer plays every note and my hands shape what it plays. Latency stopped mattering, and everything I added afterwards was easier for it."
    
    [[decisions]]
    title = "Changes land on the bar."
    key = true
    text = "Queue three changes and they arrive together, in time. I wrote that rule the first night, right after hearing the first sound come out of the phone, and the whole engine is built on it."
    
    [[decisions]]
    title = "No samples."
    key = true
    text = "Every sound is made in the app. Nothing to license, nothing to load, and every sound stays mine to shape. The install is about 4 MB."
    
    [[decisions]]
    title = "One switch between Simple and Advanced."
    key = false
    text = "It changes what you see, never what you hear. The first minute stays easy and the depth is a tap away."
    
    [[changes]]
    title = "I played it, then rewrote the plan."
    text = "Four hours in there was a rough build. I played it at two in the morning and wrote down what annoyed me. Samey melodies became five lead styles. Chords that assumed music theory became chords by feel: Bright, Warm, Dark, Tense, 172 progressions and no note names. That list replaced the roadmap."
    
    [[changes]]
    title = "Export records live."
    text = "The first idea, re-rendering a take offline, would have needed about 1.3 GB of memory for an hour of audio. Recording live costs nothing extra, and a ten-minute take stays flat."
    
    [[changes]]
    title = "The build ran ahead of my ears."
    text = "Agents can't hear, and in five days they made more sound than I could judge."
    
    [method]
    started_as = "A question on a Sunday night"
    first_working = "A sound spike, heard on Pages the first night"
    biggest_cut = "Finger drumming, samples, screen-off play"
    memory = "Spec, backlog, changelog, run model"
    review = "383 findings in 38 reviews, 36 errors"
    judge = "1524 tests, a smoke in thirteen parts, a screen walk"
    my_test = "By ear"
    
    [cleared]
    people = []

## case.md

    ![Play tab, Simple](shots/play.jpg "Play | Each instrument shows the bar it is playing. One playhead sweeps all five.")
    ![Vibe picker](shots/picker.jpg "24 vibes | One tap loads a complete groove on the next bar.")
    ![Layer 1, Simple](shots/layer.jpg "Simple | A lead style, four dials, two effects.")
    ![Layer 1, Advanced, Notes page](shots/layer-advanced.jpg "Advanced | The same lead with every control.")
    ![Play tab during a drop's build](shots/drop.jpg "The Drop | Builds on the bar lines, lands wider at the same level, stays on until the second press.")
    ![Tablet landscape, Advanced, the desk](shots/desk.jpg "The desk | Tablet landscape: the pads on the left, one panel with every control on the right.")
    
    I designed with the most capable model and let cheaper ones build. Every feature went to one agent to build and to a second, which had not seen the build, to review. Four files in the repo carry the product from one chat to the next, so a build session starts from two lines of text.
    
    Sixteen features were live in under two days. The reviewers caught 36 errors before they reached me.

