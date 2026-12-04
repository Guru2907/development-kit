---
name: build-section
description: Use when building or rebuilding one section or page of a React + Vite + Tailwind site - the user says "build the hero", "add the projects section", "make the about page". Builds that one piece from docs/DESIGN.md and the data file, checks it in a real browser at 375px and 1280px in light and dark mode, runs lint and build, reports, and stops.
---

# Build one section

Build exactly one section or page, verify it in a browser, report, and stop. Do not start the next section.

## 1. Before writing code

- Read `docs/DESIGN.md`. If it does not exist, stop and offer `/frontend-kit:design-brief`.
- Read the data file (default `src/data/profile.json`; check `CLAUDE.md` for another path). Every fact the section shows must already be in it. If one is missing, ask; do not make it up.
- Confirm which section this is in the brief's "Section order" table. If the request does not match a row, ask whether to add it to the brief first.
- Look at the existing components and use them. With `components.json` present, use shadcn/ui components. With MUI installed, use MUI. Do not add a library.
- Match the project's language: TypeScript files in a TypeScript project, JavaScript in a JavaScript one.

## 2. Build

- One component file per section, in the folder the project already uses for sections.
- Style with Tailwind utilities that come from the `@theme` tokens. No hex codes, pixel font sizes or one-off spacing values in the component. If the brief's tokens are not in the CSS file yet, add the `@theme` block from the brief first.
- Content comes from the data file by import or props. No hard-coded names, numbers or links.
- Mobile first: write the 375px layout, then add `md:` and `lg:` changes.
- Semantic HTML: one `h1` per page, headings in order, `section` with an accessible name, `button` for actions and `a` for navigation.
- Images: `width` and `height` set, real `alt` text from the data file, `loading="lazy"` unless the image is in the first screen.
- If the section loads data, give it loading, empty, error and success states.
- Any animation follows the brief's motion rules and is disabled or reduced under `prefers-reduced-motion`.

For Tailwind v4, React or Vite behaviour you are not sure of, look it up with the `context7` docs server.

## 3. Check in a browser

Start the dev server in the background (`npm run dev`, or the project's package manager) and note the URL it prints.

With the Playwright browser tools, for each of the four combinations **375 light, 375 dark, 1280 light, 1280 dark**:

1. Resize the browser to that width and open the page.
2. Set the colour mode. For class-based dark mode, add or remove the class on the root element. For system-based dark mode, emulate the colour scheme if the tools allow it.
3. Scroll the section into view and take a screenshot. Look at it.
4. Check for horizontal overflow: the document's scroll width must not exceed the window's inner width.
5. Read the browser console for errors.

Compare each screenshot with the brief: grid, type sizes, colours, spacing, radius. Fix what does not match and re-check that combination.

Stop the dev server when done.

If something cannot be checked, say so in the report. Examples: the Playwright tools are not connected, the project has no dark mode, system dark mode cannot be emulated. Never report a combination as checked without having looked at its screenshot.

## 4. Lint and build

Run the project's `lint` and `build` scripts. Fix errors the new code caused. If a script does not exist, report that it does not exist.

## 5. Report and stop

```markdown
## Built: <section name>

**Files:** `path` (new), `path` (changed)

**Browser check**
| Width | Light | Dark |
|---|---|---|
| 375 | ok / issue / not checked | … |
| 1280 | … | … |

**Lint:** passed / N errors / no script
**Build:** passed / failed / no script

**Differences from DESIGN.md:** <any, with the reason> or none
**Needs your decision:** <questions> or none
```

Report real results, including failures you could not fix. Then stop and wait.
