---
name: deploy-backend
description: Use when deploying or preparing to deploy a backend to Render with a Neon Postgres database - the user says "deploy the backend", "put this on Render", "set up Neon", "it works locally but not in production", "CORS error in production", "the first request is slow". Walks the checklist - environment variables, DATABASE_URL, health check, the cold-start "waking server" message on the frontend, and CORS for the real frontend origin only.
---

# Deploy a backend to Render and Neon

A checklist. Go through it in order, verify each item against the code or a real response, and report each as done, not done or not applicable. Gurpreet performs the steps in the Render and Neon dashboards himself; this skill prepares the code and tells him exactly what to set.

Platform details (plan limits, sleep behaviour, dashboard field names) change. Where a step depends on one, check the platform's current documentation and do not state limits from memory.

## 1. Before deploying

- [ ] Tests and lint pass locally. Run them and report the real result.
- [ ] The app reads its port from the `PORT` environment variable and binds to `0.0.0.0`, not `localhost`.
- [ ] The start command is known and works locally with production settings, for example `uvicorn app.main:app --host 0.0.0.0 --port $PORT` or `node src/server.js`.
- [ ] Dependencies are pinned (`requirements.txt` or a lock file) and the runtime version is set where the host reads it.
- [ ] Debug mode and auto-reload are off in production. Interactive API docs are off or deliberately left on.
- [ ] `.env` is in `.gitignore` and not tracked. Check with `git --no-pager ls-files`.

## 2. Environment variables

Go through the settings module and list every variable the app reads. For each: its name, whether it is a secret, and what to set on Render. Compare with `.env.example` and add any that are missing there, as placeholders.

- [ ] Every required variable is listed for Gurpreet to enter in the Render dashboard. Give names and where each value comes from, never the values.
- [ ] The app fails at startup with a clear message when a required variable is missing, and does not fall back to a development default in production.
- [ ] `JWT_SECRET` and similar are new random values for production, not the development ones.
- [ ] `LLM_MODE` is set deliberately: `live` for the real service, `replay` for a demo that must not depend on the network.
- [ ] No secret is in the repository, the build command, or the logs.

## 3. Database (Neon)

- [ ] `DATABASE_URL` is the Neon connection string, set on Render only.
- [ ] The URL scheme matches the installed driver. A URL beginning `postgres://` is not accepted by SQLAlchemy; it needs `postgresql://` or the driver-specific form such as `postgresql+psycopg://`. Normalise it in the settings module if the host supplies the short form.
- [ ] TLS is on (`sslmode=require` in the URL, as Neon provides it).
- [ ] The engine tolerates dropped connections, because a serverless database closes idle ones: `pool_pre_ping=True` and a modest `pool_recycle`. Use Neon's pooled connection string if the app opens many connections.
- [ ] Migrations run on deploy (`alembic upgrade head` in the pre-deploy or start step), not `create_all`.
- [ ] Migrations were tested against a copy or a fresh Neon branch before running on the real database. Nothing in the pending migrations drops data without Gurpreet having agreed to it.
- [ ] SQLite is used only locally and in tests.

## 4. Health check

- [ ] `GET /api/health` exists, needs no auth, and reports database, mode and model (see `/backend-kit:error-handling-logging`).
- [ ] Render's health check path is set to `/api/health`.
- [ ] After deploy, call it on the live URL and paste the real response into the report.

## 5. Cold start: the "waking server" message

A free web service sleeps when idle and takes a while to answer the first request afterwards. Without handling, the frontend looks broken.

- [ ] On load, the frontend calls `/api/health`. If there is no answer within about 3 seconds, it shows a clear message, for example: "Waking the server. The first request can take up to a minute."
- [ ] It keeps retrying with a short pause between attempts, up to a sensible limit, and then shows a real error with a retry button.
- [ ] Requests made while waking have a timeout long enough for the wake-up, so they are not reported as failures too early.
- [ ] The message disappears as soon as health answers.
- [ ] Measure the real wake-up time on the deployed service once and use that in the message. Do not quote a figure that was not measured.

## 6. CORS

- [ ] Allowed origins come from an environment variable (`CORS_ORIGINS`) and in production list only the real frontend origin, for example `https://your-app.vercel.app`. Exact scheme and host, no trailing slash.
- [ ] No `*` in production. Never `*` together with credentials.
- [ ] `localhost` origins are allowed only in development.
- [ ] If Vercel preview deployments must call the API, allow them deliberately with a specific pattern, and say so in the report.
- [ ] Allowed methods and headers are limited to what the frontend uses, and include `Authorization` if tokens are sent in a header.
- [ ] Verify with a real request from the deployed frontend, and with a request from another origin that should be refused.

## 7. After deploying

- [ ] Health returns `ok` on the live URL.
- [ ] Sign up, sign in and one core action work from the deployed frontend.
- [ ] An error path returns the error envelope, not a stack trace.
- [ ] Logs show request lines with request ids and no secrets.
- [ ] The frontend's API base URL points at the deployed backend, set through the frontend host's environment variables.
- [ ] Rate limits are on for costly endpoints (see `/backend-kit:rate-limit-and-abuse`).

## Report

A table of every item above with its status and the evidence (a command output, a response, a file and line). List what Gurpreet must do in the dashboards, step by step. State anything that could not be verified from here, such as dashboard settings.
