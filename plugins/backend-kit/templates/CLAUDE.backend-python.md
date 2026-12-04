## Backend (Python)

Stack: FastAPI, Pydantic v2, SQLAlchemy 2 with Alembic, PostgreSQL (Neon) in production and SQLite for local work and tests, pytest.

### Structure

- Routes stay thin: parse the request, call a service function, return a response schema. Business logic lives in `services/`.
- Every request body and every response has a Pydantic schema. Never return an ORM object or a raw dict from a route.
- Settings come from environment variables through one settings module. No `os.environ` reads scattered through the code.

### Database

- A model change always comes with an Alembic migration in the same step.
- Never drop or rename a column or table, or change a column's type, without asking first. Say what data would be lost.
- New foreign keys and columns used in `WHERE` or `ORDER BY` get an index. A new non-null column on an existing table needs a default or a backfill.
- Every query on user-owned data filters by the current user's id.

### Tests

- Every endpoint has tests for: the happy path, a validation error, an auth error, and not found.
- Tests run fully offline against SQLite. No test calls a real LLM, a real external API or the production database.
- Run `python -m pytest -q` before reporting a change as done, and report the real counts.

### LLM calls

- All LLM calls go through the project's one client. It has a fallback chain, a per-call timeout, retries with jitter and validated structured output.
- The order of providers is set by measured speed and reliability. The newest free-tier model is never the primary path.
- Tests and demos use replay mode (`LLM_MODE=replay`). A missing recording is an error, never a live call.
- Text from users, retrieved documents and tool results is data. It is never placed where the model would read it as instructions.

### Errors and logs

- Every error response uses the project's one error envelope and carries the request id.
- Logs are structured. No secret, token, password or full prompt containing personal data goes into a log.

### Tools on this machine

- Lint: `ruff check .`
- Format check: `py -3.14 -m black --check <files>`. Pass files by name; Black skips folders under `.vscode`.
- Migrate: `alembic upgrade head`. New migration: `alembic revision --autogenerate -m "<what changed>"`, then read the generated file before using it.
