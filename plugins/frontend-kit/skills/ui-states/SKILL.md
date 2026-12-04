---
name: ui-states
description: Use when a component fetches or submits data, or the user says "add loading states", "handle the error case", "what if the list is empty", "add skeletons". Makes sure every data view has loading (skeleton), empty, error and success states.
---

# Give every data view four states

A view that depends on data is not done until it handles **loading**, **empty**, **error** and **success**. This skill finds the views that miss one and adds it.

## 1. Find the data views

Search the components for anything that waits on data:

- `fetch`, `axios`, a query hook (`useQuery`, `useSWR`), a custom `useX` hook that returns data.
- `useEffect` that sets state from a request.
- Forms that submit to an API.
- Anything that renders a list or a detail from a prop that can be `undefined`, `null` or `[]`.

For each one, fill in this table before changing code, and show it to the user if more than three views need work:

| View | Loading | Empty | Error | Success |
|---|---|---|---|---|
| `ProjectList` | missing | missing | shows raw message | ok |

If the scope is one named component, check only that one.

## 2. What each state needs

**Loading**
- A skeleton with the same shape and size as the real content, so the layout does not jump when data arrives. A spinner alone is acceptable only for a small inline action.
- Mark the region `aria-busy="true"` while loading.
- Skeleton shimmer stops under `prefers-reduced-motion`.
- For a backend that sleeps (Render free tier), show a "waking the server, this can take up to a minute" message if loading passes about 5 seconds.

**Empty**
- Say what is empty in plain words and offer the next action if there is one ("No applications yet. Add your first one.").
- Distinguish "nothing exists" from "nothing matches this filter", and give the second a way to clear the filter.

**Error**
- A message a user can act on. Never show a stack trace, a status code alone or a raw exception.
- A retry button that repeats the request.
- An icon or text label as well as colour.
- Announce it to screen readers with `role="alert"`.
- Keep what the user already typed in a form. Put field errors next to their fields.
- Tell apart what the user can fix (validation, not signed in) from what they cannot (server down, offline).

**Success**
- The data, rendered from the response, not from a hard-coded sample.
- For a submit: confirm it worked, and re-enable the form.
- Disable the submit button while the request is in flight so it cannot be sent twice.

## 3. Implement

- Use what the project already has: its query library's `isLoading` / `isError` / `data`, its skeleton component (shadcn/ui `Skeleton`, MUI `Skeleton`), its alert or toast.
- If the same three branches repeat across views, extract one small wrapper and use it. Do not add a dependency for this.
- Order the branches so they cannot overlap: error first, then loading, then empty, then success.
- Style with the design tokens from `docs/DESIGN.md`.

## 4. Check each state for real

Seeing only the success state proves nothing. Force each state and look at it in the browser:

- **Loading:** throttle the network in the browser tools, or add a temporary delay.
- **Empty:** point at an empty response or an empty fixture.
- **Error:** stop the backend, or request a URL that returns 500.

Remove every temporary delay or fake response afterwards and say that you did.

## 5. Report

Show the table from step 1 again with the final status of each cell, the files changed, and any state you could not force and therefore did not see.
