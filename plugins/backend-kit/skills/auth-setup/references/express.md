# Auth pattern: Express + jsonwebtoken + bcrypt + Zod

A reference shape. Match the project's names, module system and config module. If an API here does not match the installed version, look it up before using it.

Packages: `jsonwebtoken` and `bcrypt` (or `bcryptjs`, whichever the project has).

## Passwords and tokens

```js
// src/security.js
const bcrypt = require("bcrypt");
const jwt = require("jsonwebtoken");
const config = require("./config");

const ALGORITHM = "HS256";

const hashPassword = (password) => bcrypt.hash(password, 12);
const verifyPassword = (password, hash) => bcrypt.compare(password, hash);

function createAccessToken(userId, expiresIn = config.accessTokenTtl) {
  // expiresIn: seconds as a number, or a string such as "15m"
  return jwt.sign({ sub: String(userId) }, config.jwtSecret, { algorithm: ALGORITHM, expiresIn });
}

function readAccessToken(token) {
  // Throws on a bad signature, a wrong algorithm or an expired token.
  const claims = jwt.verify(token, config.jwtSecret, { algorithms: [ALGORITHM] });
  return claims.sub;
}

module.exports = { hashPassword, verifyPassword, createAccessToken, readAccessToken };
```

## Middleware

```js
// src/middleware/requireAuth.js
const User = require("../models/User");
const { readAccessToken } = require("../security");

const unauthorized = (res) =>
  res.status(401).json({ error: { code: "unauthorized", message: "Not authenticated" } });

module.exports = async function requireAuth(req, res, next) {
  const header = req.get("Authorization") || "";
  const [scheme, token] = header.split(" ");
  if (scheme !== "Bearer" || !token) return unauthorized(res);
  try {
    const user = await User.findById(readAccessToken(token));
    if (!user) return unauthorized(res);
    req.user = user;
    next();
  } catch (err) {
    unauthorized(res);
  }
};
```

Protect a whole router with `router.use(requireAuth)` at the top, so a route added later is protected too.

## Schema and routes

```js
// src/schemas/auth.js
const { z } = require("zod");

const credentials = z.object({
  email: z.string().trim().toLowerCase().email(),
  password: z.string().min(8).max(64),
});

module.exports = { credentials };
```

```js
// src/routes/auth.js
router.post("/signup", async (req, res, next) => {
  try {
    const { email, password } = credentials.parse(req.body);
    const user = await User.create({ email, passwordHash: await hashPassword(password) });
    res.status(201).json({ id: user.id, email: user.email });
  } catch (err) {
    if (err.code === 11000) {
      return res.status(409).json({ error: { code: "conflict", message: "Email already registered" } });
    }
    next(err);
  }
});

router.post("/login", async (req, res, next) => {
  try {
    const { email, password } = credentials.parse(req.body);
    const user = await User.findOne({ email });
    if (!user || !(await verifyPassword(password, user.passwordHash))) {
      return res.status(401).json({ error: { code: "unauthorized", message: "Wrong email or password" } });
    }
    res.json({ access_token: createAccessToken(user.id), token_type: "bearer" });
  } catch (err) {
    next(err);
  }
});

router.get("/me", requireAuth, (req, res) => {
  res.json({ id: req.user.id, email: req.user.email });
});
```

The `User` schema declares `email` with `unique: true`, `lowercase: true` and `trim: true`, and `passwordHash` with `select: false` so it is never returned by accident. With `select: false`, the login query must ask for it: `User.findOne({ email }).select("+passwordHash")`.

## Test helper

```js
// tests/helpers.js
const User = require("../src/models/User");
const { hashPassword, createAccessToken } = require("../src/security");

let counter = 0;

async function createUserAndToken() {
  counter += 1;
  const user = await User.create({
    email: `user${counter}@example.com`,
    passwordHash: await hashPassword("correct-horse-1"),
  });
  return { user, token: createAccessToken(user.id) };
}

module.exports = { createUserAndToken };
```

## The tests that matter most

```js
it("does not let a user read another user's note", async () => {
  const a = await createUserAndToken();
  const b = await createUserAndToken();
  const created = await request(app)
    .post("/api/notes")
    .set("Authorization", `Bearer ${a.token}`)
    .send({ title: "A's" });
  const res = await request(app)
    .get(`/api/notes/${created.body.id}`)
    .set("Authorization", `Bearer ${b.token}`);
  expect(res.status).toBe(404);
});

it("lists only the caller's notes", async () => {
  const a = await createUserAndToken();
  const b = await createUserAndToken();
  await request(app).post("/api/notes").set("Authorization", `Bearer ${a.token}`).send({ title: "A's" });
  const res = await request(app).get("/api/notes").set("Authorization", `Bearer ${b.token}`);
  expect(res.body).toEqual([]);
});

it("rejects an expired token", async () => {
  const { user } = await createUserAndToken();
  const expired = createAccessToken(user.id, -60);
  const res = await request(app).get("/api/auth/me").set("Authorization", `Bearer ${expired}`);
  expect(res.status).toBe(401);
});

it("rejects a token signed with another secret", async () => {
  const jwt = require("jsonwebtoken");
  const forged = jwt.sign({ sub: "000000000000000000000000" }, "another-secret", { algorithm: "HS256" });
  const res = await request(app).get("/api/auth/me").set("Authorization", `Bearer ${forged}`);
  expect(res.status).toBe(401);
});
```
