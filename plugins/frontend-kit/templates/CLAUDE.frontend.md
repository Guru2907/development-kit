## Frontend

Stack: React + Vite, Tailwind CSS v4. Follow the language already in the project (TypeScript or JavaScript) and do not mix them.

### Design

- `docs/DESIGN.md` is the source of truth for layout, type, colour, spacing, radius and motion. Read it before building or changing any UI. If it does not exist, run `/frontend-kit:design-brief` first or ask.
- Design tokens live in `@theme` in the main CSS file. Use the tokens through Tailwind utilities. Do not hard-code a colour, font size, spacing value or radius in a component.
- Reference screenshots in `docs/reference/` show a style to learn from. Never copy their text, logos or images.

### Content

- Every fact shown on the page (names, numbers, links, project details) lives in one data file, by default `src/data/profile.json`. Components read from it and never hard-code a fact.
- A fact that is not in the data file does not go on the page. Leave a `TODO` in the data file and ask.

### Building

- Build one section or page at a time, then stop and report.
- Use components the project already has before writing a new one. If `components.json` exists, use the shadcn/ui components. If MUI is installed, use MUI and its theme. Do not add a second component library.
- Every view that loads data has four states: loading (a skeleton shaped like the content), empty, error (with a way to retry) and success.
- For current library behaviour (Tailwind v4, React, Vite, the router), look it up with the `context7` docs server instead of relying on memory.

### Checks before reporting a change as done

1. Open the page with the Playwright browser tools at 375px and 1280px wide, in light and dark mode if the project has both.
2. No horizontal scroll, no clipped or overlapping text, no errors in the browser console.
3. `lint` and `build` both pass. Report their real output.

If a check could not be run (no browser tools, no lint script), say so. Do not report it as passed.

The Playwright browser tools save page snapshots in a `.playwright-mcp/` folder in the project. It is scratch output: keep it listed in `.gitignore`, and if it is not listed, say so and offer the line.

### Accessibility

- Every input has a visible label. Every image has `alt` text, empty for decoration.
- Everything works with the keyboard alone, with a visible focus ring.
- Status is never shown by colour alone; pair it with an icon or text.
- Tap targets are at least 44px. Motion respects `prefers-reduced-motion`.
