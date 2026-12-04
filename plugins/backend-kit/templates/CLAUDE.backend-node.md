## Backend (Node)

Stack: Node.js, Express, MongoDB with Mongoose, Zod, JWT with bcrypt, Jest and Supertest.

### Structure

- Routes stay thin: validate, call a service function, send the response. Business logic lives in `services/`.
- Every request body, query string and route parameter is parsed with a Zod schema before use. Never read `req.body` fields unvalidated.
- The Express app is exported from one module without calling `listen`, so tests can import it. A separate entry file starts the server.
- Configuration comes from environment variables through one config module, validated with Zod at startup.
- Async route handlers pass errors to `next`. One error-handling middleware turns them into responses.

### Database

- Mongoose schemas mark required fields, set defaults, and declare indexes for fields used in queries and for unique fields.
- Never run a script that deletes or rewrites existing documents without asking first. Say what data would be affected.
- Every query on user-owned data filters by the current user's id.

### Auth

- Passwords are hashed with bcrypt. Plain passwords are never stored or logged.
- JWT access tokens are short-lived and verified with the algorithm pinned.

### Tests

- Every endpoint has Jest + Supertest tests for: the happy path, a validation error, an auth error, and not found.
- Tests run fully offline: an in-memory or local test database, and no real external API or LLM calls.
- Run the `test` script before reporting a change as done, and report the real counts.

### LLM calls

- All LLM calls go through the project's one client, with a fallback chain, a per-call timeout, retries with jitter and Zod-validated output.
- The newest free-tier model is never the primary path.
- Tests and demos use replay mode. A missing recording is an error, never a live call.

### Errors and logs

- Every error response uses the project's one error envelope and carries the request id.
- Logs are structured JSON. No secret, token or password goes into a log.
