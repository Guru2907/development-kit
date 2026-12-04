---
name: responsive-pass
description: Use when a page needs checking on phone, tablet and desktop widths - the user says "make it responsive", "check mobile", "it overflows on my phone", "fix the layout on small screens" - or before a launch. Checks 375, 768 and 1280px for horizontal overflow, tap targets under 44px and text wrapping, and fixes what it finds.
---

# Responsive pass

Check every page at **375, 768 and 1280px** in a real browser, fix what is wrong, and re-check. The pass covers layout only; it does not redesign.

## 1. Set up

- List the routes to check (from the router config or the pages folder). If there are many, confirm the list with the user.
- Start the dev server in the background and note its URL.
- This needs the Playwright browser tools. If they are not connected, stop and say so. Reading the CSS is not a substitute for looking.

## 2. Measure each page at each width

For every route at 375, then 768, then 1280:

1. Resize, open the page, wait for content, and take a full-page screenshot. Look at it.
2. **Horizontal overflow.** Evaluate in the page: is `document.documentElement.scrollWidth` greater than `window.innerWidth`? If so, find the elements whose right edge passes the viewport width and record them.
3. **Tap targets.** Collect every `a`, `button`, `input`, `select`, `textarea`, `[role="button"]` and `[tabindex]` that is visible, and record those whose bounding box is under 44px in width or height. Inline links inside a paragraph are exempt.
4. **Text.** Look for clipped text, text overlapping other content, a single word alone on the last line of a heading, a long word or URL pushing its container wider, and body lines longer than about 75 characters at 1280.
5. **Images and media.** Anything stretched, squashed, or wider than its container.
6. **Fixed and sticky elements.** A header or bottom bar that covers content or more than about a quarter of the 375 screen.

Also open any menu, dialog or dropdown at 375 and check that it fits and can be closed.

Write the findings down before fixing anything:

| Page | Width | Problem | Element |
|---|---|---|---|
| `/` | 375 | overflows by 24px | `.hero-grid` |

## 3. Fix

Fix the cause, in mobile-first order (base styles for 375, then `md:` and `lg:`).

| Problem | Usual fix |
|---|---|
| Overflow from a fixed width | `w-full max-w-…` in place of a fixed `w-[…]` |
| Flex or grid child will not shrink | `min-w-0` on the child |
| Too many columns | `grid-cols-1 md:grid-cols-2 lg:grid-cols-3` |
| Long word or URL | `break-words`, or `truncate` where the full text is available elsewhere |
| Wide table or code block | Wrap it in its own `overflow-x-auto` container |
| Image overflow | `max-w-full h-auto`, and set `width` and `height` attributes |
| Small tap target | `min-h-11 min-w-11` or more padding, keeping the visible icon the same size |
| Awkward heading wrap | `text-balance` on headings, `text-pretty` on paragraphs |
| Long lines | `max-w-prose` or a `max-w-…` on the text container |

Rules:

- Never hide the symptom with `overflow-x-hidden` on `body` or the page wrapper.
- Use the spacing and breakpoint tokens from `docs/DESIGN.md`. Do not add one-off pixel values.
- Do not change content, colours or the order of sections. If a layout cannot work at a width without a design change, stop and ask.

## 4. Re-check

Repeat step 2 for every page and width you touched, and for 1280 after any mobile fix, since a fix at one width can break another. Stop the dev server.

## 5. Report

Show the findings table with a final column: fixed, not fixed (and why), or needs a design decision. Give the files changed. State which pages and widths were checked and anything that was not.
