# Design: <Project name>

## Mood

<One or two sentences: how the app should feel.>

## Inspiration

<Apps or sites the team likes, and what is liked about them. Awwwards references with links and what was borrowed from each. Palette and font pairing ids from `.claude/skills/new-design/taste/`.>

## Design tokens

These are the values used in the CSS variables at the top of `flask_template/static/css/style.css`.

| Token | Value | Used for |
|-------|-------|----------|
| `--color-bg` | #... | Page background |
| `--color-surface` | #... | Cards, list items |
| `--color-text` | #... | Normal text |
| `--color-primary` | #... | Main buttons, links, highlights |
| `--color-on-primary` | #... | Text on primary-coloured things |
| `--color-accent` | #... | Secondary highlights |
| `--font-body` | ... | All text |
| `--font-heading` | ... | Headings |
| `--radius` | ...px | Corner roundness |
| `--shadow` | ... | Depth (or `none`) |
| `--transition` | ...ms ease | Speed of hover and small animations |

## Typography

<Style of text, sizes, heading style.>

## Layout

<What is on the main screen and where; phone-first or computer-first.>

## Motion

<How much animation, and which things move (buttons, cards, page load, scroll...). Always respect reduced-motion settings.>

## Libraries

| Library | Version | Used for | Loaded on |
|---------|---------|----------|-----------|
| <e.g. GSAP + ScrollTrigger> | <3.13.0> | <scroll animations> | <home page> |

Fonts: <font names and where they come from (Google Fonts, Fontshare, self-hosted)>.

## Pages

| Page | What it shows | Main action | Notes on the look |
|------|---------------|-------------|-------------------|
| <Home> | <...> | <...> | <the most special page: where the big effects go> |

## Pages and sections

<Short notes on the design chosen for specific pages or parts (header, cards, login page...), added each time `/new-design` is used for one.>

## Extras

<Icons, illustrations, background, logo idea.>

## Notes for Claude

- Language of this file and of everything shown to the student: <Bulgarian | English>. Code, file names and comments stay in English.
- Follow the frontend rules in `.claude/rules/` (static, javascript, templates). Colours and sizes always come from the tokens above, never hard-coded.
- Use the libraries above (same versions) before adding new ones; add any new one to the table.
- For new design ideas, run `/new-design` again: it shows 3 options in the design lab (`/design-lab`).
