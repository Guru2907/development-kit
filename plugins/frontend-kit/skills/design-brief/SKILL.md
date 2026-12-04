---
name: design-brief
description: Use when starting the UI of a project from reference screenshots, or the user says "write the design brief", "make DESIGN.md", "match this style", or puts images in docs/reference/. Reads the screenshots and writes docs/DESIGN.md with grid, type scale, colour tokens as a Tailwind v4 @theme block, spacing, radius, motion and section order.
---

# Write the design brief

Turn the reference screenshots in `docs/reference/` into `docs/DESIGN.md`, the document every later UI step builds from. The brief describes a style. It never copies text, logos, photos, illustrations or icons from the references.

## 1. Read the references

- List the image files in `docs/reference/` and open each one.
- If the folder is missing or empty, stop and ask the user to add screenshots, or to describe the style in words. Do not invent a style.
- For each image, note what the user likely wants from it. If there are several references that disagree (one dense, one airy), ask which wins for what.

## 2. Read the project

- Find the main CSS file and any existing `@theme` block. Existing tokens are kept unless the user says to replace them.
- Check `package.json` for Tailwind v4, shadcn/ui (`components.json`) and MUI. Note fonts already loaded in `index.html` or CSS.
- If `docs/DESIGN.md` already exists, do not overwrite it. Show what you would change and ask.

## 3. Extract the style

Work through each area. Describe what you see in general terms and give values a developer can use.

| Area | What to record |
|---|---|
| Grid | Columns, gutter, page margin and max width at 375, 768 and 1280 |
| Type | Roles (display, headings, body, small) with size, line height, weight and tracking. Name the kind of typeface (geometric sans, old-style serif, mono) |
| Colour | Background, surface, text, muted text, border, accent, status colours, for light and dark |
| Spacing | Base unit, section padding, gaps inside cards and between sections |
| Shape | Corner radius for buttons and cards, border weight, shadow or none |
| Motion | Only what a still image implies. Otherwise propose a restrained default and mark it as a proposal |
| Sections | The order of sections on the page and the job each one does |

Rules:

- Values read from a screenshot are estimates. Mark them *(estimate)* in the brief.
- **Fonts:** do not name the reference's exact commercial typeface as the choice. Pick a font the project can legally load (already installed, or open-licence) with a similar feel, and record its licence.
- **Colour:** propose a palette in the same spirit, not a pixel-sampled copy of a brand's colours. Check text-on-background contrast (4.5:1 for body, 3:1 for large text) and adjust until it passes. If the references show only one mode, derive the other and mark it as derived.
- **Sections:** record structure and purpose ("hero with one headline and one button"), never the reference's wording.

## 4. Write docs/DESIGN.md

Start from `${CLAUDE_PLUGIN_ROOT}/templates/DESIGN.template.md` and fill every section. Leave `TODO` only where the user has to decide, and list those at the end.

The `@theme` block must be valid Tailwind v4 CSS:

- It goes after `@import "tailwindcss";` in the main CSS file.
- Token names follow the v4 namespaces so utilities are generated: `--color-*`, `--font-*`, `--text-*`, `--radius-*`, `--shadow-*`, `--ease-*`, `--breakpoint-*`, `--spacing`.
- If you are unsure a namespace exists in the installed version, look it up with the `context7` docs server before writing it.

State how dark mode works in this project: following the system setting (the default), or a `.dark` class with a custom variant. Put the dark values where that mechanism reads them.

Write the brief only. Do not edit the CSS file or any component in this step.

## 5. Report and stop

Show:

- The path written.
- The decisions you made that the user might disagree with (font choice, accent colour, derived dark mode).
- Every remaining `TODO` as a question.

Then stop. Building starts with `/frontend-kit:build-section` after the user has read the brief.
