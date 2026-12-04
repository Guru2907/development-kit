---
name: rate-limit-and-abuse
description: Use when an API needs protection from overuse or abuse - the user says "add rate limiting", "cap the LLM calls", "someone could drain my free tier", "limit requests per user", "add a daily quota" - or before deploying any endpoint that calls a paid or quota-limited service. Adds per-user and global daily caps, trusts proxy headers only behind a secret, and returns friendly 429 messages.
---

# Add rate limits and abuse protection

Protect the endpoints that cost money or quota, and the ones attackers hammer. Two caps work together: one per user, so a single person cannot use everything, and one global, so the whole service cannot exceed what the free tier allows.

## 1. Decide what to limit

List the endpoints and sort them:

| Kind | Examples | Limit |
|---|---|---|
| Costly | Anything that calls an LLM, an embedding API, or sends email or SMS | Per-user daily cap **and** global daily cap |
| Sensitive | Login, signup, password reset | Short-window limit per IP and per account |
| Ordinary | Normal reads and writes | A generous per-user limit, mostly against runaway clients |

Set the numbers with the user. Derive the global cap from the provider's real quota, with room to spare, and record where the quota figure came from. Do not invent a quota.

All limits are configuration (environment variables with defaults), never constants buried in code.

## 2. Identify the caller

- Signed-in requests: key on the user id from the token.
- Anonymous requests: key on the client IP, and give them a much lower cap than signed-in users. Consider requiring sign-in for costly endpoints.

**The client IP is the hard part.** Behind a proxy or a platform such as Render or Vercel, the connection's address is the proxy's, and the real client is in a forwarded header. Anyone can send that header, so:

- Trust `X-Forwarded-For` and similar headers **only** when the request provably came through your own proxy.
- Prove it with a shared secret: the proxy or frontend server adds a header carrying a secret from the environment (`PROXY_SECRET`), and the backend compares it using a constant-time comparison. Only when it matches is the forwarded address used.
- Without a match, use the connection's own address.
- When the forwarded header holds several addresses, take the one your trusted proxy added, not the first one, which the client controls. Check the platform's documentation for which that is.
- If the project uses the framework's own proxy setting (Express `trust proxy`, a proxy-headers option in the ASGI server), set it to the exact number of proxies or their addresses. Never set it to trust everything.

A browser must never hold `PROXY_SECRET`. It only works when a server you control sits in front of the API.

## 3. Count

- Count per key and per day, with the day boundary in UTC. Store `(key, date) -> count`.
- **Where to store counts:** in-memory counters reset on every restart and are not shared between instances, and free hosting restarts often. Use the database the project already has (a small table with a unique `(key, date)` index and an atomic increment), or Redis if the project already runs it. Say so if the user asks for in-memory, and use it only for a single-instance demo.
- Check and increment in one atomic step, so parallel requests cannot all pass.
- Check the per-user cap and the global cap before doing the costly work. Count a request when the costly call is actually made; do not charge the user for a request that was rejected by validation.
- Old rows can be deleted by a periodic cleanup.

If the project already has a rate-limiting library, use it and add what is missing (the daily caps, the proxy check). Adding a new library is a new dependency; ask first.

## 4. Answer with a friendly 429

When a cap is hit, return status 429 with the project's error envelope:

- A message a person can act on: "You have used today's 50 requests. The limit resets at 00:00 UTC." For the global cap: "The service has reached its daily limit. Please try again tomorrow."
- A `Retry-After` header with the seconds until the reset.
- Do not reveal other users' usage or the exact global numbers.

The frontend shows this message as it is, not a generic error. On costly endpoints, also return the remaining count for the day so the interface can show it.

## 5. Other abuse checks

- Limit request body size and the length of any text sent to an LLM.
- Limit pagination (`limit` has a maximum).
- Validate upload type and size before reading the file.
- For login: the same error for a wrong email and a wrong password.

## 6. Tests

Offline, with small caps set through configuration and the clock under the test's control:

- The request at the cap succeeds; the next one returns 429 with `Retry-After` and the friendly message.
- User A reaching the cap does not block user B.
- The global cap blocks everyone once reached.
- The count resets on the next UTC day.
- A forwarded-IP header **without** the correct secret is ignored (the connection's address is used).
- The same header **with** the correct secret is used.
- A request rejected by validation does not use up quota.

## 7. Report

Give the limits chosen and where each number came from, where counts are stored, how the client is identified, and the real test results. Name what is not covered (for example, distributed attacks from many addresses).
