---
paths:
  - "flask_template/templates/**/*.html"
  - "flask_template/static/**"
  - "DESIGN.md"
---

# Frontend libraries (Claude picks them, students never have to)

Students describe **what they want to see or do**, in their own words ("a chart of my spending", "the pictures should
slide", "show the cafes on a map"). They do not know library names and should never be asked to choose one. Claude
picks the library from the table below, builds it, and explains the result in plain words ("I added a chart that
shows..."), not the tool ("I installed Chart.js").

## What the student wants -> what Claude uses

| The student says something like | Use | npm name (for the CDN URL) |
|---|---|---|
| things move, animate in, text appears line by line, numbers count up | GSAP | `gsap` |
| animations while scrolling, a section that stays while its content changes, horizontal scrolling | GSAP ScrollTrigger (in the `gsap` package) | `gsap` |
| text splits into letters or words that animate | GSAP SplitText (in the `gsap` package) | `gsap` |
| smooth, soft scrolling | Lenis (synced with ScrollTrigger) | `lenis` |
| 3D object, 3D background, something you can rotate | Three.js | `three` |
| pictures or cards you can swipe or slide through | Swiper (moved by the visitor, never auto-playing) | `swiper` |
| click a photo to see it big | GLightbox | `glightbox` |
| chart, graph, statistics, progress over time | Chart.js | `chart.js` |
| map, places on a map, "where is it" | Leaflet with OpenStreetMap tiles (no key needed; credit OpenStreetMap) | `leaflet` |
| calendar, schedule, bookings by day | FullCalendar | `fullcalendar` |
| choose a date nicely | flatpickr (or a plain `<input type="date">` when that is enough) | `flatpickr` |
| drag things to reorder them, a board with columns | SortableJS (send the new order to a JSON route) | `sortablejs` |
| confetti or a small celebration when something is done | canvas-confetti | `canvas-confetti` |
| a ready-made animated illustration | dotLottie | `@lottiefiles/dotlottie-web` |
| icons | Lucide | `lucide` |
| small interactive bits: tabs, show and hide, a filter, a menu | Alpine.js (or a few lines of plain JavaScript) | `alpinejs` |
| smooth change when going from one page to the next | no library: CSS View Transitions (`@view-transition { navigation: auto; }`) | - |

Not in the table? Choose a well-known library that loads from jsDelivr without a build step, works with plain HTML
(no React or Vue), and needs no account or paid key. Prefer CSS or a few lines of plain JavaScript when they are enough.

## How to add one

1. Get the newest exact version: `curl -s https://data.jsdelivr.com/v1/packages/npm/<npm name>/resolved` (the
   `version` field). Use it in the URL, e.g. `https://cdn.jsdelivr.net/npm/chart.js@4.6.3/dist/chart.umd.min.js`.
   Never `@latest` and never a URL without a version. If `DESIGN.md` already lists the library, use **its** version so
   the whole team stays on one.
2. Load it only on the pages that use it, as the javascript rule says (`{% block scripts %}`, its CSS in
   `{% block head %}`), or in `base.html` if every page needs it.
3. Colours and fonts come from the CSS variables (read them with `getComputedStyle`), so a chart or a map matches the
   design.
4. Add a row to the "Libraries" table in `DESIGN.md` (name, exact version, what it is for in plain words, where it is
   used), so teammates use the same one.
5. Respect `prefers-reduced-motion` for anything that moves, and keep the page readable if the library fails to load.
