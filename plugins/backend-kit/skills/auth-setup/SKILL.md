---
name: auth-setup
description: Use when adding signup, login or protected routes to a FastAPI or Express backend - the user says "add auth", "add login", "add JWT", "protect these routes", "users should only see their own data". Sets up short-lived JWT access tokens, bcrypt password hashing, per-user query scoping, and tests proving user A cannot read user B's data.
---

# Set up authentication

Add signup and login, protect the routes that need it, scope every query to the current user, and prove the scoping with tests.

## 1. Detect the stack and what exists

- FastAPI: follow [references/fastapi.md](references/fastapi.md). Express: follow [references/express.md](references/express.md).
- Look for existing auth code first: a user model, a password hasher, a token function, an auth dependency or middleware. Extend what is there; do not add a second system.
- If the project already uses a hosted auth provider, stop and ask. This skill is for auth the backend owns.

## 2. Decisions to confirm

State these and confirm any the user has not already given:

- **Identifier:** email, lowercased and trimmed before storing and comparing.
- **Access token lifetime:** 15 minutes by default. Never longer than an hour.
- **Staying signed in:** by default there is no refresh token and the user signs in again when the token expires. A refresh token is a second feature (storage, rotation, revocation); add it only if asked.
- **Where the frontend keeps the token:** the `Authorization: Bearer` header is the default. Cookies need CSRF protection and are a different setup; ask before choosing them.

## 3. Build

**Passwords**
- Hash with bcrypt, using the library the project already has. For a new Python project, check the current state of the hashing library before choosing: passlib has had no release in years and has known problems with recent bcrypt versions, so the `bcrypt` package used directly is the safer default.
- bcrypt only reads the first 72 bytes of a password. Set a maximum length in the schema (64 characters is a common choice) and a minimum of at least 8.
- Never store, log or return a plain password or a hash.

**Tokens**
- Sign with a secret from the environment (`JWT_SECRET`). The app refuses to start if it is missing, or is a known placeholder outside development.
- Claims: `sub` (the user id, as a string), `iat`, `exp`. No email, role or other personal data unless needed.
- On verify, pin the algorithm (`HS256`) and require `exp`. Reject anything else.

**Endpoints**
- `POST /api/auth/signup`: validates, hashes, creates the user, returns the user without the hash. A duplicate email returns 409.
- `POST /api/auth/login`: returns an access token. A wrong email and a wrong password give the same 401 and the same message, so the API does not reveal which emails exist.
- `GET /api/auth/me`: returns the current user.

**Protecting routes**
- One dependency or middleware resolves the current user from the token and returns 401 for a missing, malformed, expired or wrongly signed token, and for a user who no longer exists.
- Apply it to a whole router where every route needs it, so a new route cannot be left open by accident.

**Scoping**
- Every query on user-owned data filters by the current user's id, inside the service function. Go through every existing service function and fix any that does not.
- Fetching another user's resource by id returns 404, not 403.
- The user id always comes from the token. Never read it from the request body, query string or path.

## 4. Tests that prove it

Required. Each name states what it proves:

| Test | Expect |
|---|---|
| Signup then login returns a token that works on `/me` | 200 |
| Signup with an existing email | 409 |
| Login with a wrong password, and with an unknown email | 401, same message |
| Protected route without a token | 401 |
| Protected route with a malformed token, and with one signed by another secret | 401 |
| Protected route with an expired token | 401 |
| **User A cannot read user B's resource by id** | 404 |
| **User A cannot update or delete user B's resource** | 404, and B's data is unchanged |
| **User A's list never contains user B's rows** | Only A's rows |
| The stored password is not the plain password, and no response contains the hash | True |

Write the three cross-user tests for every user-owned resource in the project, not for one example only.

Make the expired-token test by issuing a token with a past `exp`, not by sleeping.

## 5. Also check

- Login and signup need a rate limit. If the project has none, say so and offer `/backend-kit:rate-limit-and-abuse`.
- `JWT_SECRET` is in `.env.example` as a placeholder, and the real value is only in the untracked `.env` and on the host.
- CORS allows the real frontend origin only.

## 6. Report

List the endpoints added, the routes now protected, every service function that gained a user filter, and the real test results. Name anything deliberately left out (refresh tokens, email verification, password reset) so it is not assumed to exist.
