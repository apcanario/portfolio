Between the 23rd and the 25th of December I ended up with a typeface generator, a video app, a suite that puts six of my apps in one wrapper, and a design system that anyone can use for free. This is how I got there, and what broke along the way.

## Before the three days

I run most of my projects at the same time. I plan them at different points in time, but each one takes days or weeks to build, and as they're building I start new ones. What I've come to realise is that errors pop up. Things I thought worked in the first project don't work in the fifth or sixth, and a smoke test that would take 30 seconds in the first will take 5 hours in the eighth.

So on the 21st I went back, looked at the lessons learned and started building one process for all of them, from the idea to the release and the maintenance after that. By the afternoon of the 22nd all of my projects had it.

That same day I dropped something. I had decided on a shared kit of buttons and other parts, and it was already built, but each app has its own look. So we started again, with a library that shares how a button works and leaves the look to the app.

## The 23rd

esc, my handpan app, was the first one to move onto that library. A check compared 388 screens before and after, and they were the same.

Then we tried a playable handpan in every look, and each look came with its own layout. I played the first four and said no. The UX is always the same, and the UI adapts. By that night there was one handpan in 13 looks, and you can play it on the [systems page](https://apcanario.github.io/portfolio/systems/).

## The 24th

My master's thesis was in type design, and back in college the generative side of design really captured my attention. I tried to do something with that at the time, but typefaces are really hard to design as it is, let alone generatively.

On the 24th I described what I wanted. A full Latin typeface, everything as sliders, no predefined choices. About an hour later [fnt](https://apcanario.github.io/fnt/) was a live page, and the letters were still wonky. I went through them test by test and marked the ones that were wrong, an a, an e, an s, and sent them back. By the evening I had a round with nothing to mark. It also got an option I had asked for, to decide how the endings of the letters are cut, and I love it.

The sci-fi look didn't go as well. The first one looked like fire with a glow, and I didn't like the next one either. I asked for more research and for it to be done again, and two of the new ones were so good that I kept them as separate themes.

## The 25th

Before going to sleep I had asked for five suggestions of how my creative apps could become one suite. In the morning I had them, by lunchtime there was a repo, and by the evening five apps were running in the same wrapper. The whole story is in [the case study](https://apcanario.github.io/portfolio/work/suite/).

The suite needed a video app, so that afternoon I asked for a repo for one. It's called [vdo](https://apcanario.github.io/vdo/), and it went live before midnight. My favourites are the flat scenes, where simple shapes mimic a 3D space.

![suite](shots/suite.jpg "suite | A poster made with my own letters, moving.")
![vdo](shots/vdo.jpg "vdo | A sphere made of flat shapes.")

That evening I also wanted the design system online. At first I called it a showcase, with open source access coming soon. About half an hour later I changed my mind and said to make it public, accessible and free. It's called [armory](https://github.com/apcanario/armory), and it has versions, a changelog and a public backlog, so we mean business.

## What broke

The suite went live without the video app in it, and I only saw that when I opened the live page. The first scenes in vdo seemed to last 2 seconds before going to the next one, and one of its styles had a fake 3D that I didn't like at all, so now it's flat, like ink dropped in water. In grv, setting the tempo to the same value again could freeze the page, and that's fixed.

Then there was me. One step was finished and waited more than 12 hours for something that only I could do on my laptop. On the last evening I asked why so many questions were waiting for me, and to get them as cards so I could chew through them. I answered 40 in about 15 minutes.

## What I took from it

289 pull requests were merged in my public repos in those three days, and I didn't write that code. AI agents did. What I did was say what I wanted, look at what came back and decide. A lot of it I dictated, because I can visualise the planning in my head and writing it just didn't match the speed of my thoughts.

I want to keep the tech stacks lean and few, because that makes it sustainable to maintain multiple projects at the same time, and it keeps the focus on what I really want to work on, which is generating new ideas and products.

Next week I'm closing out the first versions of the apps and finishing the courses I have in progress.
