---
name: data-driven-content
description: Use when setting up or cleaning up where a site's content lives - the user says "move the content to a data file", "set up profile.json", "stop hard-coding text" - or when components contain hard-coded names, numbers, links or project details. Puts every fact in one data file and makes components read only from it.
---

# One data file for every fact

Every fact a visitor can read (a name, a number, a link, a project detail) lives in one data file. Components import it and render it. Nothing factual is typed into JSX. This makes each fact easy to change, and easy to check for honesty.

## 1. Find or create the data file

- Look for an existing one: `src/data/profile.json`, or the path named in `CLAUDE.md`.
- If there is none, create `src/data/profile.json` from `${CLAUDE_PLUGIN_ROOT}/templates/profile.template.json`. Do not overwrite an existing file.
- For a site that is not a portfolio, keep the idea and change the shape: one file, grouped by section, with the same rule that each claim carries its evidence.

Fill the file only with facts the user gave you or that you can read from the repo. Everything else stays `TODO`. Never invent a metric, a user count, a testimonial, a date or a link.

## 2. Find hard-coded facts

Search the components and pages for content typed directly into JSX:

- Text nodes longer than a few words.
- Numbers and percentages.
- `href` values that are full URLs or `mailto:` links.
- Image paths and `alt` text.
- Repeated JSX blocks that differ only in their text (these should be a list in the data file, rendered with `map`).

Leave these in components: labels that belong to the interface itself ("Menu", "Close", "View project", "Send"), and `aria-label` text for controls.

List what you found before moving it:

| File | Hard-coded content | Goes to (key in data file) |
|---|---|---|
| `Hero.jsx` | "Backend developer in Bengaluru" | `role`, `location` |

## 3. Move it

- Add each fact to the data file under a clear key, then replace it in the component with a read from the data.
- Import the file once near the top of the tree and pass sections down as props, or import it directly in each section. Follow what the project already does.
- Lists render with `map` and a stable `key` (a `slug` or `id` from the data, not the array index).
- A field that can be missing (`live: null`) is handled in the component: hide the link, do not render an empty one.
- In a TypeScript project, add a type for the data and use it, so a missing field is a compile error.

## 4. The evidence rule

For any number or result, the data file stores where it comes from:

```json
{ "text": "<the result, with the real number from the test run>", "evidence": "backend/tests/test_injection.py" }
```

- A highlight whose `evidence` is `null` or `TODO` is not rendered. Filter those out in the component.
- If the user wants a claim shown and has no evidence for it, say what test or source would back it and leave it out until then.
- Known gaps go in the data too (`known_gaps`), and the project page shows them next to the wins.

## 5. Check

- Run `lint` and `build`.
- Search the components again for the patterns in step 2 and confirm nothing factual is left.
- Open the page and confirm it renders the same content as before the move.

## 6. Report

Show the table from step 2 with what moved, list every `TODO` still in the data file as a question for the user, and name any claim that is hidden because it has no evidence yet.
