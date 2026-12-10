---
paths:
  - "flask_template/static/js/**/*.js"
---

# JavaScript

- Modern JavaScript (ES2020+). Libraries are welcome when they make the design better or the code simpler (animation, smooth scrolling, sliders, charts, icons, 3D, small reactive helpers).
- No npm, no bundlers, no build step. Load a library with a `<script>` tag from jsDelivr (or unpkg) with an **exact version** in the URL (`https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/gsap.min.js`, never `@latest` or no version). ES-module libraries (e.g. Three.js) load with `<script type="module">` from a file in `static/js/` that imports the pinned CDN URL.
- Load a library only on the pages that use it, in that template's `{% block scripts %}` (or `{% block head %}` for its CSS), before the page's own script. A library used on every page goes directly in `base.html`.
- Which library for what: `.claude/rules/libraries.md` (Claude picks it from what the student wants to see; students never have to know library names). No SPA frameworks (React, Vue, Svelte, Angular): Flask renders the pages.
- Write down every library you add (name, exact version, what it is for) in the "Libraries" section of `DESIGN.md`, so teammates use the same ones and versions.
- `js/main.js` is loaded on every page; page-specific code goes in `js/<feature>.js` and is loaded from that page's template via `{% block scripts %}` with `defer`.
- JavaScript only enhances: the page must still show its content and forms must still submit without it. Add behaviour to existing elements instead of building the page in JS.
- Find elements with `data-` attributes (`<button data-action="like">` -> `document.querySelector('[data-action="like"]')`), never by styling classes, so designers can restyle freely.
- Animations: CSS for simple things (`transition`, `@keyframes`, toggling a class); a library such as GSAP for scroll-triggered, sequenced or physics-like motion. Respect `prefers-reduced-motion: reduce` by turning non-essential animation off (`gsap.matchMedia()` or `window.matchMedia`).
- Talk to the server with `fetch()` against a normal controller route that returns `jsonify(...)`. Never build SQL or trust data in the browser; the controller validates everything again.
- Insert text with `textContent`, never `innerHTML` with user data.
- `const`/`let`, never `var`. Small functions with clear names; wrap page code in `document.addEventListener("DOMContentLoaded", ...)` or use `defer` and run directly.
- No `console.log` left behind and no inline `onclick="..."` attributes in templates.
- Colours, sizes and timings come from the CSS variables in `style.css` (`getComputedStyle(document.documentElement).getPropertyValue("--color-primary")`), not hard-coded in JS.
