# Taste rules

The quality bar for every design option and every page. Adapted for this Flask app from
[Taste Skill](https://github.com/Leonxlnx/taste-skill) v2.5.1 (MIT, see `LICENSE`): its rules for pages that look made
for this app, not generated. `palettes.md` and `fonts.md` next to this file are its colour and font lists.

## Colours and fonts

- Pick a palette from `palettes.md` and a pairing from `fonts.md` that fit the app's subject and the mood, instead of
  inventing colours. Give options A, B and C **different** palettes and pairings. Read the palette's note: it says what
  each colour is for (usually one accent for links and the main button, nothing else tinted).
- No violet or lavender as the main colour or background (the most "AI-made" colour). A logo keeps its own colours.
- One button style pair (main and secondary), one card style, one corner radius scale, one link style per app.
- Text must be readable: contrast at least 4.5:1 for normal text.

## Layout

- Equal left and right edges: everything lines up on the same content width; nothing sticks out on one side, no
  sideways scrolling at 390 px.
- The first screen says plainly what the app is and shows its main action. One clear idea per section.
- Vary the sections (a list, a big picture, a split, a type moment), not the same "small label, heading, three cards"
  block every time. App screens (lists, forms, dashboards) stay clean and consistent instead.
- On phones: one column, buttons full width, tap targets at least 44 px tall.

## Words on the page

Use realistic sample content from `PROJECT.md`. Then check it against these:

- **The main heading names the thing** (2-8 words: "Recipe book for student kitchens"), not a riddle or a mood
  ("Where flavour meets life"). The first screen holds one hard fact: a number, a place, a price or a date.
- **Headings name things** ("Rooms and prices", "Your saved recipes"), not commands ("Get started") or questions.
- **Buttons are a verb plus what you get** ("Save recipe", "Book a table"), never "Learn more", "Discover", "Click here".
- **Banned words** (each hides a fact; say the fact): delve, tapestry, testament, realm, embark, elevate, unlock,
  unleash, empower, harness, seamless, effortless, cutting-edge, revolutionary, transformative, holistic, next-level,
  world-class, game-changer, state-of-the-art, bespoke, synergy, leverage, reimagine, powerful, robust, nestled,
  unparalleled, landscape, ecosystem, journey (unless travel), "in the heart of", "where X meets Y".
- **Banned lines:** "In today's fast-paced world", "Unlock the power of", "Say goodbye to", "Whether you're A or B",
  "Join thousands of", "Trusted by teams worldwide", "Ready to transform your X?", "X made simple", "at your
  fingertips", "It's not just X, it's Y", "This section shows", "Below you'll find".
- **No invented proof:** no made-up reviews, quotes, customer logos or figures ("10,000+ users", "3x faster", "98%
  happy"). Numbers only from `PROJECT.md`, in a sentence with their unit. No row of three big stats under the hero.
- **No tics:** headings like "Twelve rooms. Three ways to stay." once at most; no "not X but Y" again and again; no
  witty closing line on every paragraph; no exclamation marks or emoji as bullets; em dashes rarely.
- **No default names:** not Priya, Marcus, Sarah J., Elara, Acme, Lumen, Nimbus, Zenith. Use names that fit the
  students' town and the app.
- Short: one or two sentences under a heading, card text 25 words at most.

## Pictures

- Real photographs where they fit (places, food, products, people), never mood pictures in place of the real thing,
  never fake screenshots of other brands. Prefer the team's own photos; until then, licensed stand-ins from
  [Wikimedia Commons](https://commons.wikimedia.org) or [Unsplash](https://unsplash.com), saved in `static/img/` (design lab
  drafts: `static/img/lab/<topic>/`) and listed as stand-ins for the student to replace.
- No caption under every picture. Credits (author and licence) go in **one** small line in the footer.
- Real icons from one set (Lucide), never hand-drawn copies of real logos.

## Movement

Movement is chosen per design with the student's answer to the movement question. Each level adds to the one before.
Every motion needs a reason ("the name arrives first", "the steps light up as you read them"); a motion with no reason
is cut.

| Level | What moves |
|-------|------------|
| **None** | Only hover and press (below). |
| **Subtle** | + an **entrance**: the top of the page arrives once on load (heading rises line by line, then text and buttons fade up 12 px), about 1.1 s in total. |
| **Lively** | + **scroll animations** with GSAP ScrollTrigger: groups reveal as they come into view (vary them: a heading wipes in, pictures scale from 1.05, a list staggers), a statement whose words light up as you scroll, numbers that count up once, pictures that change in place while a section is pinned. One or two of these per page are the "moment" people remember. |
| **Wow** | + **smooth scrolling** (Lenis, synced with ScrollTrigger), big **pinned scroll scenes** (a section that holds while its content plays out), horizontal scrolling sections, parallax on pictures and backgrounds, 3D or WebGL (Three.js) in the hero or one scene, page transitions. |

**Hover and press** (every level), on everything clickable: a linked card lifts 2 px (border a step darker, optional
soft shadow), a photo zooms 1.02-1.03 inside its frame, a button steps up 1 px on hover and sinks on press, an underline
draws from left to right, arrows move 3 px. About 150-180 ms in, 120 ms out. Only for a mouse
(`@media (hover: hover) and (pointer: fine)`); keyboard focus shows a clear 2 px ring.

Where to spend it: the big effects go on the **home or landing page** and showcase pages. Screens people use every day
(lists, forms, settings, dashboards) stay calm at every level: hover, press and at most a quick entrance, so the app
stays fast to use.

Always:
- With `prefers-reduced-motion: reduce` everything rests in its final state, smooth scrolling off (`gsap.matchMedia()`).
- Content is readable without JavaScript: hide things for an animation only from JavaScript (or under a `js` class
  that JavaScript adds), never in plain CSS.
- Animate `transform` and `opacity` (cheap and smooth), never width, height or margin. Check it on a phone width.

Never:
- the same fade-up on every single card and section (the most common "template" look: vary or leave some still);
- parallax on body text, or text you have to wait for before you can read it; a loading screen before the page;
- carousels or sliders that move by themselves, rotating banners, timed tabs;
- random blinking, glitter, flicker, scrambled text: every change shows something real.

## Never (summary)

Copying a reference site's code, text, pictures or signature effect; violet as the main colour; invented reviews or
numbers; "Lorem ipsum" or `[Company Name]`; the same fade-in on every card and section; captions under every picture.
