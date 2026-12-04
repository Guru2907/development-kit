---
name: error-handling-logging
description: Use when a backend needs consistent errors, logs or a health check - the user says "standardise the errors", "add request ids", "add structured logging", "add a health endpoint", "the frontend gets different error shapes" - or when setting up a new API. Adds one error envelope, request IDs, structured logs, and an /api/health endpoint that shows database, mode and model.
---

# Errors, logging and health

Give the API one error shape, a request id that ties a response to its log lines, logs a machine can read, and a health endpoint that says what is actually running.

Detect the stack first: FastAPI follows [references/fastapi.md](references/fastapi.md), Express follows [references/express.md](references/express.md). If the project already has an error handler, a logger or a health route, extend it and keep its shape unless the user wants it changed; changing the error shape breaks the frontend.

## 1. One error envelope

Every error response, from every route, has this body:

```json
{
  "error": {
    "code": "not_found",
    "message": "Note not found",
    "request_id": "9f1c…",
    "details": [{ "field": "title", "message": "Must not be empty" }]
  }
}
```

- `code`: a stable, lower-case identifier the frontend can branch on. Keep the list short: `validation_error`, `unauthorized`, `forbidden`, `not_found`, `conflict`, `rate_limited`, `upstream_error`, `internal_error`.
- `message`: one sentence a person can read. Safe to show in the interface.
- `request_id`: always present.
- `details`: only for validation errors, one entry per field.

Central handlers produce it, so routes never build error JSON by hand:

| Source | Status | Code |
|---|---|---|
| Request validation failure | 400 or 422 (keep what the project uses) | `validation_error` |
| Framework HTTP errors (401, 403, 404, 405, 409, 429) | as raised | mapped from the status |
| The project's own domain errors | as defined | as defined |
| A failed call to another service (LLM, external API) | 502 or 503 | `upstream_error` |
| Anything unexpected | 500 | `internal_error` |

For an unexpected error, the response says only "Something went wrong" with the request id. The stack trace, the SQL and the exception text go to the log, never to the client. Unknown routes and unsupported methods return the envelope too, not the framework's default page.

## 2. Request IDs

- A middleware runs first on every request. It takes `X-Request-ID` from the incoming request if present and well-formed (short, safe characters), otherwise creates a new id.
- The id is stored where the rest of the request can reach it (a context variable in Python, `AsyncLocalStorage` or `req` in Node).
- It is returned in the `X-Request-ID` response header, included in every error envelope, and attached to every log line written during the request.
- It is passed on in calls to other services where that helps tracing.

## 3. Structured logs

- One JSON object per line, to standard output. The host collects it.
- Every line has: timestamp, level, message or event name, and request id. Request lines add method, path, status and duration in milliseconds. Add the user id when signed in.
- One access-log line per request, written when the response is sent.
- Levels: `info` for normal events, `warning` for handled problems (a fallback used, a rate limit hit), `error` for failures with the stack trace.
- **Never log:** passwords, tokens, API keys, `Authorization` headers, cookies, full request bodies, or prompts and documents containing personal data. Log ids and sizes.
- Use the standard library logger or the logger the project already has. A new logging library is a new dependency; ask first.
- Log level comes from the environment.

## 4. Health endpoint

`GET /api/health`, no auth, fast:

```json
{ "status": "ok", "db": "ok", "llm_mode": "replay", "model": "provider:model-name", "version": "abc1234" }
```

- `db`: run a trivial query (`SELECT 1`, or a ping) with a short timeout. Report `ok` or `error`.
- `llm_mode`: `live`, `record` or `replay`, so nobody demos replay thinking it is live.
- `model`: the primary provider and model from configuration. Leave it out if the project has no LLM.
- `version`: the commit hash or version from the environment, if the host provides one.
- `status` is `ok` only when every check passes; otherwise `degraded`, with HTTP 503.
- No secrets, no connection strings, no hostnames, no error text from the database.
- It makes no LLM call. A health check must not spend quota.

The host's health check and the frontend's "waking the server" check both use this route.

## 5. Tests

- A missing resource, a validation failure, a missing token and an unknown route each return the envelope with the right `code` and status.
- A route that raises an unexpected error returns 500 with `internal_error`, and the response body does not contain the exception text.
- The response carries `X-Request-ID`, and the same id is in the error body. An incoming `X-Request-ID` is echoed back.
- `/api/health` returns `ok` with the test database, and `degraded` with 503 when the database check is made to fail.
- No secret appears in captured log output for a login request.

## 6. Report

List the handlers added, the error codes in use, a sample log line, the health output from a real call, and the test results. Tell the user if the error shape changed, because the frontend must be updated to match.
