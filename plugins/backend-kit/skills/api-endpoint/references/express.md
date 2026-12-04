# Endpoint pattern: Express + Zod + Mongoose + Jest/Supertest

A reference shape, not code to paste blindly. Match the project's existing names, folders, module system (CommonJS or ES modules) and middleware (`requireAuth`, the error handler). If an API here does not match the installed version, look it up before using it.

## Schema

```js
// src/schemas/note.js
const { z } = require("zod");

const noteCreate = z.object({
  title: z.string().trim().min(1).max(200),
  body: z.string().max(10000).default(""),
});

const listQuery = z.object({
  limit: z.coerce.number().int().min(1).max(100).default(20),
  offset: z.coerce.number().int().min(0).default(0),
});

module.exports = { noteCreate, listQuery };
```

## Service

```js
// src/services/notes.js
const mongoose = require("mongoose");
const Note = require("../models/Note");

async function createNote(ownerId, data) {
  return Note.create({ ...data, owner: ownerId });
}

async function getNote(ownerId, noteId) {
  if (!mongoose.isValidObjectId(noteId)) return null;
  // Filtering by owner here is what stops user A reading user B's note.
  return Note.findOne({ _id: noteId, owner: ownerId });
}

async function listNotes(ownerId, { limit, offset }) {
  return Note.find({ owner: ownerId }).sort({ _id: -1 }).skip(offset).limit(limit);
}

module.exports = { createNote, getNote, listNotes };
```

## Route

```js
// src/routes/notes.js
const express = require("express");
const { noteCreate, listQuery } = require("../schemas/note");
const notes = require("../services/notes");
const requireAuth = require("../middleware/requireAuth");

const router = express.Router();
router.use(requireAuth);

const toResponse = (note) => ({ id: note.id, title: note.title, body: note.body });

router.post("/", async (req, res, next) => {
  try {
    const data = noteCreate.parse(req.body);
    const note = await notes.createNote(req.user.id, data);
    res.status(201).json(toResponse(note));
  } catch (err) {
    next(err);
  }
});

router.get("/:id", async (req, res, next) => {
  try {
    const note = await notes.getNote(req.user.id, req.params.id);
    if (!note) return res.status(404).json({ error: { code: "not_found", message: "Note not found" } });
    res.json(toResponse(note));
  } catch (err) {
    next(err);
  }
});

router.get("/", async (req, res, next) => {
  try {
    const page = listQuery.parse(req.query);
    const found = await notes.listNotes(req.user.id, page);
    res.json(found.map(toResponse));
  } catch (err) {
    next(err);
  }
});

module.exports = router;
```

Register it once in the app module: `app.use("/api/notes", notesRouter)`.

The error-handling middleware turns a `ZodError` into a 400 with the project's error envelope. If the project has no such middleware yet, add it with `/backend-kit:error-handling-logging` first.

## Tests

The app module exports `app` without calling `listen`. Tests need a database that is not the real one: an in-memory MongoDB if the project already has `mongodb-memory-server`, otherwise a local test database from `MONGODB_URI`. Adding `mongodb-memory-server` is a new dependency, so ask first.

```js
// tests/notes.test.js
const request = require("supertest");
const app = require("../src/app");
const { createUserAndToken } = require("./helpers");

describe("POST /api/notes", () => {
  it("creates a note and returns 201", async () => {
    const { token } = await createUserAndToken();
    const res = await request(app)
      .post("/api/notes")
      .set("Authorization", `Bearer ${token}`)
      .send({ title: "First" });
    expect(res.status).toBe(201);
    expect(res.body.title).toBe("First");
  });

  it("rejects an empty title with 400", async () => {
    const { token } = await createUserAndToken();
    const res = await request(app)
      .post("/api/notes")
      .set("Authorization", `Bearer ${token}`)
      .send({ title: "" });
    expect(res.status).toBe(400);
  });

  it("returns 401 without a token", async () => {
    const res = await request(app).post("/api/notes").send({ title: "First" });
    expect(res.status).toBe(401);
  });
});

describe("GET /api/notes/:id", () => {
  it("returns 404 for a note that does not exist", async () => {
    const { token } = await createUserAndToken();
    const res = await request(app)
      .get("/api/notes/000000000000000000000000")
      .set("Authorization", `Bearer ${token}`);
    expect(res.status).toBe(404);
  });

  it("returns 404 for another user's note", async () => {
    const owner = await createUserAndToken();
    const other = await createUserAndToken();
    const created = await request(app)
      .post("/api/notes")
      .set("Authorization", `Bearer ${owner.token}`)
      .send({ title: "Mine" });
    const res = await request(app)
      .get(`/api/notes/${created.body.id}`)
      .set("Authorization", `Bearer ${other.token}`);
    expect(res.status).toBe(404);
  });
});
```

## Notes

- Express 4 does not catch errors thrown in async handlers, which is why each handler has `try`/`catch` with `next(err)`. Express 5 forwards rejected promises itself. Check the installed version and follow what the project already does.
- Map the document to a plain response object. Never send a Mongoose document straight to the client; it can carry fields that should stay private.
