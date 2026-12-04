---
name: perf-pass
description: Use when a Vite + React site needs to load faster - the user says "improve performance", "check Lighthouse", "the bundle is too big", "optimize images", "it loads slowly" - or before a launch. Covers route code-splitting, image compression and lazy loading, font loading and a bundle check, aiming for a Lighthouse performance score of 90 or more.
---

# Performance pass

Measure first, fix the biggest costs, measure again. The target is a Lighthouse performance score of **90 or more** on the production build. Every number reported comes from a run in this session.

## 1. Measure the starting point

Always measure the production build. The dev server is slower and tells you nothing about what ships.

1. Run the project's `build` script. Keep the table of output files and sizes that Vite prints.
2. Start `vite preview` in the background (usually `npm run preview`) and note the URL.
3. Run Lighthouse against it, mobile settings, performance only:

   ```
   npx lighthouse <url> --only-categories=performance --output=json --output-path=./lighthouse-before.json --chrome-flags="--headless"
   ```

   Read the score and these metrics from the JSON: LCP, CLS, TBT, FCP, and the list of opportunities.

If Lighthouse cannot run (no Chrome, command fails), say so and continue with the build output alone. Do not estimate a score.

Scores vary between runs. For a result near the target, run it three times and report the median.

## 2. Find the biggest costs

From the build output and the Lighthouse opportunities, rank what costs most. Fix in that order; do not work down a generic checklist.

**JavaScript**
- One large entry chunk: split routes with `React.lazy` and `Suspense`, with a skeleton as the fallback. Keep the first route's code in the entry.
- A heavy library used on one page (charts, editors, maps, syntax highlighters): load it with a dynamic `import()` where it is used.
- A whole library imported for one function: import the single function, or replace it with a few lines of code.
- Icon packs: import icons one by one, not the whole set.
- To see what is in a chunk, `rollup-plugin-visualizer` helps. It is a new dev dependency, so ask before adding it.

**Images**
- Serve AVIF or WebP, with a fallback only if the audience needs one. Resize to the largest size actually displayed, times two for sharp screens, and no larger.
- Every `img` has `width` and `height` so the page does not shift.
- Below the first screen: `loading="lazy"` and `decoding="async"`.
- The largest image in the first screen (usually the LCP element): no lazy loading, and `fetchpriority="high"`.
- Use `srcset` and `sizes` when the same image is shown at very different widths.
- Compressing images changes files in the repo. List what you will convert, with before and after sizes, and ask before replacing originals.

**Fonts**
- Self-host the font files; do not link to a font CDN. Use WOFF2 only.
- `font-display: swap`, and preload only the one or two files used in the first screen.
- Load only the weights and styles the design uses. A variable font can replace several files.
- Subset to the characters the site needs if the files are large.

**Everything else**
- No render-blocking third-party scripts in `<head>`. Load analytics and embeds after the page is interactive.
- Reserve space for anything that arrives late (embeds, images, banners) so CLS stays low.
- Static assets get long cache lifetimes from the host; Vite's hashed file names make that safe.

## 3. Fix, one change at a time

After each change, rebuild and compare the output sizes, so you know which change helped. Do not trade away accessibility or content for score. Run `lint` and `build` at the end.

## 4. Measure again and report

Re-run Lighthouse the same way as in step 1. Stop the preview server. Delete the `lighthouse-*.json` files or tell the user they exist; do not leave them to be committed by accident.

```markdown
## Performance pass

| | Before | After |
|---|---|---|
| Lighthouse performance (mobile) | … | … |
| LCP | … | … |
| CLS | … | … |
| TBT | … | … |
| Entry JS (gzip) | … | … |
| Total JS (gzip) | … | … |

**Changes:** <each change and the file>
**Target of 90:** met / not met. <If not met, what is left and why>
**Measured on:** this machine, production build via `vite preview`, <N> runs
```

These are lab numbers from one machine. Do not present them as how the site performs for real users.
