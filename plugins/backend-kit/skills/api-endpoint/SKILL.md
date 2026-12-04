---
name: api-endpoint
description: Use when adding or changing an API endpoint in a FastAPI or Express backend - the user says "add an endpoint", "add a route", "create a POST for X", "expose X over the API". Writes the route, request and response schemas, a service function, and tests for the happy path, validation error, auth error and not found.
---

# Add an API endpoint

Build one endpoint with its schemas, its service function and its tests. Follow the stack the project already uses.

## 1. Detect the stack and the conventions

- `fastapi` in `pyproject.toml` or `requirements*.txt`: follow [references/fastapi.md](references/fastapi.md).
- `express` in `package.json`: follow [references/express.md](references/express.md).
- Neither, or both: ask which.

Then read one existing endpoint from top to bottom (route, schema, service, test) and copy its conventions: folder layout, naming, how the database session and the current user are injected, the error envelope, the test fixtures. The project's conventions win over the reference files.

## 2. Agree the contract before coding

State it in a few lines and confirm it if anything was not given:

- Method and path, following REST: plural nouns, no verbs in the path, nesting only for real ownership (`/api/projects/{id}/tasks`).
- Who may call it: public, any signed-in user, or only the owner of the resource.
- Request fields with types and limits. Response fields.
- Status codes: 200 for a read or update, 201 for a create (with the created resource), 204 for a delete, 400 or 422 for invalid input (whichever the project uses), 401 when not signed in, 403 when signed in and not allowed, 404 when missing, 409 for a conflict.
- For a list: pagination (limit with a maximum, plus offset or cursor), a stable sort order, and any filters.

A resource that belongs to another user returns **404, not 403**, so the API does not reveal that it exists.

## 3. Build in this order

Default order:

1. **Schemas:** request and response. Limits on every string and number (min and max length, ranges). The response schema lists fields one by one; it never exposes password hashes, internal flags or other users' data.
2. **Service function:** takes plain arguments and the database session, returns a model or raises a domain error. No request or response objects inside it. Every query on user-owned data filters by the current user's id.
3. **Route:** parse, call the service, map the result or the error to a response. No business logic and no queries here.
4. **Tests.**

If the user asks for **test first**, write the four tests in step 4 before the schemas, run them to see them fail for the right reason, then build until they pass.

## 4. Tests

At least these four, each named for what it proves:

| Test | Proves |
|---|---|
| Happy path | Valid request by an allowed user returns the right status and body, and the change is in the database |
| Validation error | A bad body (missing field, wrong type, over a limit) is rejected with the project's validation status and nothing is written |
| Auth error | No token returns 401. For an owned resource, another user's token gets 404 |
| Not found | An id that does not exist returns 404 |

Add when they apply: a duplicate returns 409; a list is paginated and never returns another user's rows; a boundary value at each limit.

Tests run offline against the test database. No test calls a real external service.

## 5. Verify and report

- Run the new tests, then the whole suite. Run the linter.
- Check the endpoint is registered (the router is included in the app) by calling it in a test, not by reading the code.
- If the endpoint adds a query that loads related rows inside a loop, fix it with a join or eager load before reporting.

Report: the contract, the files added or changed, the real test counts, and anything left open. Then offer `/core-kit:commit-helper`.
