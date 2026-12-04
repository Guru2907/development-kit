# Stack notes

Fallback sections for `CLAUDE.md`, used when frontend-kit or backend-kit is not installed. Copy only the section that matches what the detector found. Drop any line about a tool the project does not use.

## Default commands (Python)

Use these only when the package is present in the project.

| Purpose | Command |
|---|---|
| Run (FastAPI) | `uvicorn app.main:app --reload` (check the real module path first) |
| Test | `python -m pytest -q` |
| Lint | `ruff check .` |
| Format check | `py -3.14 -m black --check <files>` |
| Migrate | `alembic upgrade head` |

## Frontend section (React + Vite + Tailwind v4)

```markdown
## Frontend

- React with Vite. Follow the language already in the project (TypeScript or JavaScript); do not mix them.
- Tailwind CSS v4: design tokens live in `@theme` in the main CSS file. Use the tokens; do not hard-code colours or spacing in components.
- Facts shown on the page (names, numbers, links) come from one data file. Components read from it and never hard-code them.
- Every data view has four states: loading, empty, error and success.
- Check each change at 375px and 1280px, in light and dark mode if the project has both.
- Run lint and build before reporting a change as done.
```

Add if detected:

- shadcn (`components.json` present): "Use the existing shadcn/ui components before writing a new one."
- MUI: "Use MUI components and the theme; do not mix in a second component library."

## Backend section (Python: FastAPI + SQLAlchemy)

```markdown
## Backend

- FastAPI with Pydantic schemas for every request and response. Routes stay thin; logic lives in service functions.
- SQLAlchemy models change only together with an Alembic migration. Never drop a column or table without asking.
- Every endpoint gets tests: happy path, validation error, auth error, not found.
- Tests run offline. No test calls a real LLM or external API; use the mock or replay mode.
- Every query on user data is scoped to the current user.
- LLM calls have a timeout, a fallback chain and validated structured output. The newest free-tier model is never the primary path.
```

## Backend section (Node: Express)

```markdown
## Backend

- Express with Zod validation on every request body, query and params.
- Routes stay thin; logic lives in service functions.
- Every endpoint gets Jest + Supertest tests: happy path, validation error, auth error, not found.
- Passwords are hashed with bcrypt. JWT access tokens are short-lived.
- Every query on user data is scoped to the current user.
- Tests run offline, with no real external API calls.
```

## Hackathon section

```markdown
## Hackathon rules

- One specific user, with their cost stated and sourced. See `docs/HACKATHON.md`.
- At most 3 features, all serving the USP. Anything else waits until the core demo is done and rehearsed.
- After the freeze time, bug fixes only. No new flows, tours or landing polish.
- The demo runs from seeded or replayed data and works offline. Live mode is a bonus.
- Only claim numbers that can be defended. Show misses next to wins.
```
