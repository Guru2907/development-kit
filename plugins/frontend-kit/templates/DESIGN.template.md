# Design

Source of truth for how this project looks. Written from the reference screenshots in `docs/reference/`. It describes a style; it does not reproduce anyone's text, logo or images.

Values marked *(estimate)* were read off screenshots by eye and should be adjusted once seen in the browser.

## References

| File | What to take from it | What to ignore |
|---|---|---|
| `docs/reference/TODO.png` | TODO | TODO |

## Direction

TODO: two or three sentences on the overall feel, in plain words (for example: dense and editorial, one accent colour, large type, almost no decoration).

## Layout grid

| | Mobile (375) | Tablet (768) | Desktop (1280) |
|---|---|---|---|
| Columns | TODO | TODO | TODO |
| Gutter | TODO | TODO | TODO |
| Page margin | TODO | TODO | TODO |
| Max content width | n/a | TODO | TODO |

## Type scale

| Role | Font | Size / line height | Weight | Tracking | Used for |
|---|---|---|---|---|---|
| Display | TODO | TODO | TODO | TODO | TODO |
| H1 | TODO | TODO | TODO | TODO | TODO |
| H2 | TODO | TODO | TODO | TODO | TODO |
| Body | TODO | TODO | TODO | TODO | TODO |
| Small | TODO | TODO | TODO | TODO | TODO |

Fonts: TODO (name, where it is loaded from, and its licence).

## Colour

| Token | Light | Dark | Used for |
|---|---|---|---|
| `--color-bg` | TODO | TODO | Page background |
| `--color-surface` | TODO | TODO | Cards, panels |
| `--color-text` | TODO | TODO | Body text |
| `--color-muted` | TODO | TODO | Secondary text |
| `--color-border` | TODO | TODO | Dividers, outlines |
| `--color-accent` | TODO | TODO | Links, primary buttons |
| `--color-success` | TODO | TODO | Status, always with an icon |
| `--color-danger` | TODO | TODO | Status, always with an icon |

Contrast: body text on background must be at least 4.5:1, large text and UI outlines at least 3:1. Record the measured ratios here once checked.

## Spacing, radius, shadow

- Spacing unit: TODO (Tailwind v4 default is `--spacing: 0.25rem`).
- Section padding: TODO mobile / TODO desktop.
- Radius: TODO (buttons), TODO (cards).
- Shadow: TODO, or none.

## Motion

- Durations: TODO (for example 150ms for hover, 250ms for enter).
- Easing: TODO.
- What moves: TODO. What never moves: TODO.
- With `prefers-reduced-motion: reduce`, transitions drop to opacity only or are removed.

## Tailwind v4 theme

Paste into the main CSS file, after `@import "tailwindcss";`.

```css
@theme {
  --font-sans: TODO;
  --font-display: TODO;

  --color-bg: TODO;
  --color-surface: TODO;
  --color-text: TODO;
  --color-muted: TODO;
  --color-border: TODO;
  --color-accent: TODO;
  --color-success: TODO;
  --color-danger: TODO;

  --radius-button: TODO;
  --radius-card: TODO;

  --ease-standard: TODO;
}
```

Dark mode: TODO (say whether the project follows the system setting or a `.dark` class, and where the dark values are set).

## Section order

| # | Section | Purpose | Data it reads |
|---|---|---|---|
| 1 | TODO | TODO | TODO |

## Components

| Component | Variants | States | Notes |
|---|---|---|---|
| Button | TODO | default, hover, focus, active, disabled | TODO |

## Do and do not

- Do: TODO
- Do not: TODO
