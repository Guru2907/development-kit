# Errors, request IDs, logs and health: Express

A reference shape. Match the project's names and module system. If an API here does not match the installed version, look it up before using it.

## Request id and access log

```js
// src/middleware/requestContext.js
const crypto = require("node:crypto");

const SAFE_ID = /^[A-Za-z0-9._-]{1,64}$/;

function log(level, message, fields = {}) {
  process.stdout.write(
    `${JSON.stringify({ time: new Date().toISOString(), level, message, ...fields })}\n`
  );
}

function requestContext(req, res, next) {
  const incoming = req.get("X-Request-ID") || "";
  req.id = SAFE_ID.test(incoming) ? incoming : crypto.randomUUID();
  res.set("X-Request-ID", req.id);
  const started = process.hrtime.bigint();
  res.on("finish", () => {
    log("info", "request", {
      request_id: req.id,
      method: req.method,
      path: req.originalUrl.split("?")[0],
      status: res.statusCode,
      duration_ms: Number((process.hrtime.bigint() - started) / 1000000n),
      user_id: req.user ? req.user.id : undefined,
    });
  });
  next();
}

module.exports = { requestContext, log };
```

Register it before every route: `app.use(requestContext)`.

To reach the request id from code that has no `req` (services, the LLM client), store it in an `AsyncLocalStorage` instance inside this middleware and read it in the logger.

## Error envelope and handlers

```js
// src/middleware/errors.js
const { ZodError } = require("zod");
const { log } = require("./requestContext");

class AppError extends Error {
  constructor(status, code, message, details) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

function sendError(req, res, status, code, message, details) {
  const error = { code, message, request_id: req.id };
  if (details) error.details = details;
  res.status(status).json({ error });
}

// Unknown routes. Register after all routers.
function notFound(req, res) {
  sendError(req, res, 404, "not_found", "Route not found");
}

// Register last. The four arguments are what make Express treat it as an error handler.
function errorHandler(err, req, res, next) {
  if (res.headersSent) return next(err);

  if (err instanceof ZodError) {
    const details = err.issues.map((issue) => ({
      field: issue.path.join("."),
      message: issue.message,
    }));
    return sendError(req, res, 400, "validation_error", "Some fields are not valid", details);
  }
  if (err instanceof AppError) {
    return sendError(req, res, err.status, err.code, err.message, err.details);
  }
  if (err.type === "entity.parse.failed") {
    return sendError(req, res, 400, "validation_error", "Request body is not valid JSON");
  }
  if (err.type === "entity.too.large") {
    return sendError(req, res, 413, "validation_error", "Request body is too large");
  }

  log("error", "unhandled_error", { request_id: req.id, error: err.message, stack: err.stack });
  sendError(req, res, 500, "internal_error", "Something went wrong");
}

module.exports = { AppError, notFound, errorHandler };
```

Order in the app module:

```js
app.use(requestContext);
app.use(express.json({ limit: "100kb" }));
app.use("/api/health", healthRouter);
app.use("/api/notes", notesRouter);
app.use(notFound);
app.use(errorHandler);
```

Services throw `new AppError(404, "not_found", "Note not found")`; routes pass errors on with `next(err)` (in Express 4, every async handler needs `try`/`catch`; Express 5 forwards rejected promises itself).

## Health

```js
// src/routes/health.js
const express = require("express");
const mongoose = require("mongoose");
const config = require("../config");

const router = express.Router();

router.get("/", async (req, res) => {
  let db = "error";
  try {
    if (mongoose.connection.readyState === 1) {
      await mongoose.connection.db.admin().ping();
      db = "ok";
    }
  } catch (err) {
    db = "error";
  }
  res.status(db === "ok" ? 200 : 503).json({
    status: db === "ok" ? "ok" : "degraded",
    db,
    llm_mode: config.llmMode,
    model: config.llmPrimaryModel,
    version: config.version,
  });
});

module.exports = router;
```

## Tests

```js
it("returns the envelope for an unknown route", async () => {
  const res = await request(app).get("/api/does-not-exist");
  expect(res.status).toBe(404);
  expect(res.body.error.code).toBe("not_found");
  expect(res.body.error.request_id).toBe(res.headers["x-request-id"]);
});

it("echoes an incoming request id", async () => {
  const res = await request(app).get("/api/health").set("X-Request-ID", "abc-123");
  expect(res.headers["x-request-id"]).toBe("abc-123");
});

it("rejects malformed JSON with the envelope", async () => {
  const res = await request(app)
    .post("/api/notes")
    .set("Content-Type", "application/json")
    .send("{not json");
  expect(res.status).toBe(400);
  expect(res.body.error.code).toBe("validation_error");
});

it("hides details of an unexpected error", async () => {
  const res = await request(appWithBoomRoute).get("/api/_test/boom");
  expect(res.status).toBe(500);
  expect(res.body.error.code).toBe("internal_error");
  expect(JSON.stringify(res.body)).not.toContain("boom details");
});
```

For the last test, build an app instance in the test that adds one route throwing `new Error("boom details")` before the error handler.
