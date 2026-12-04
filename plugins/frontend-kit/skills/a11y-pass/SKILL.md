---
name: a11y-pass
description: Use when a page or component needs an accessibility check and fixes - the user says "make it accessible", "check a11y", "fix keyboard navigation", "check contrast" - or before a launch. Covers labels, focus order, visible focus rings, contrast, colour plus icon for status, and prefers-reduced-motion.
---

# Accessibility pass

Find and fix accessibility problems in six areas. Check in a real browser with the keyboard, then fix in code, then re-check.

## 1. Set up

- Confirm the pages or components in scope.
- Start the dev server in the background. Use the Playwright browser tools for the keyboard and contrast checks. If they are not connected, do the code review parts and say clearly which checks were not run.

## 2. Check

**Labels and names**
- Every `input`, `select` and `textarea` has a visible `<label>` tied to it with `htmlFor`/`id`. A placeholder is not a label.
- Every button and link has a name that says what it does. An icon-only button has `aria-label`. No "click here" or bare "read more".
- Every `img` has `alt`: a description for content, `alt=""` for decoration.
- The page has one `h1`, headings go in order without skipping a level, and `<html>` has `lang`.
- Regions use landmarks: `header`, `nav`, `main`, `footer`.

**Focus order**
- Press Tab from the top of the page to the end. Take an accessibility snapshot or note the focused element after each press. The order must follow the visual order.
- Nothing interactive is skipped, and nothing hidden receives focus.
- No positive `tabindex`. A `div` or `span` with a click handler becomes a `button`.
- A dialog or menu moves focus inside when it opens, keeps it there, closes on Escape, and returns focus to the control that opened it.
- A "skip to content" link is the first focusable element on a page with a long header.

**Visible focus**
- Every focusable element shows a clear ring when focused by keyboard. Screenshot a few focused elements in light and dark mode and look.
- No `outline-none` without a `focus-visible:` replacement. The ring has at least 3:1 contrast against what is behind it.

**Contrast**
- Body text against its background: at least 4.5:1. Large text (24px, or 18.66px bold) and interface outlines and icons: at least 3:1.
- Compute the ratio from the real colours in each mode; read them with the browser's computed styles. Check muted text, placeholder text, text on the accent colour, disabled states and text over images.
- Record the measured ratios. Do not judge by eye.

**Status without colour alone**
- Success, error, warning and "required" each carry an icon or text as well as colour.
- Links inside body text are distinguishable by more than colour (an underline).
- Form errors are text next to the field, tied to it with `aria-describedby`, and announced with `role="alert"` or `aria-live`.

**Reduced motion**
- Search the CSS and components for `transition`, `animate-`, `@keyframes`, scroll-linked effects and any animation library.
- Under `prefers-reduced-motion: reduce`, movement is removed or reduced to a short fade. In Tailwind, use the `motion-reduce:` and `motion-safe:` variants.
- Nothing flashes more than three times a second. Auto-playing motion longer than five seconds can be paused.

## 3. Fix

- Prefer the native element over ARIA: a real `button`, `a`, `label`, `dialog`. Add ARIA only where no native element fits.
- Fix contrast by changing the token in `@theme`, so every use is fixed at once. If that changes a colour in `docs/DESIGN.md`, update the brief and tell the user.
- A standard focus style for the project: `focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`.
- Do not remove content or features to pass a check.

## 4. Re-check and report

Repeat the keyboard walk and the contrast measurements for everything you changed. Stop the dev server.

```markdown
## Accessibility pass: <scope>

| Area | Found | Fixed | Left open |
|---|---|---|---|
| Labels and names | … | … | … |
| Focus order | | | |
| Visible focus | | | |
| Contrast | | | |
| Status without colour | | | |
| Reduced motion | | | |

**Contrast measured:** <pair: ratio, mode> …
**Not checked:** <what and why>
```

This pass covers common problems. It is not a full WCAG audit and does not replace testing with a screen reader; say so in the report.
