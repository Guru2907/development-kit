---
name: rag-pipeline
description: Use when building or fixing retrieval-augmented generation - the user says "add RAG", "answer from these documents", "set up ChromaDB", "add citations", "it answers things that are not in the docs", "tune the chunking". Builds loaders, configurable chunking, embeddings, a vector store, retrieval with a distance threshold, answers with citations, a no-answer path that skips the LLM, and an eval script with a small golden set.
---

# Build a RAG pipeline

The pipeline answers only from the documents, says where each answer came from, and declines when the documents do not hold the answer. The eval script is part of the pipeline, not an extra.

Stages: **load → chunk → embed → store → retrieve → threshold → answer with citations, or decline.**

## 1. Look first

- Find any existing ingestion, vector store or retrieval code and extend it.
- Confirm with the user: which documents (formats, where they live, how often they change), what the embedding model is, and where the store runs.
- The parts that do not depend on a store or SDK are in [references/rag_core.py](references/rag_core.py), with tests in [references/test_rag_core.py](references/test_rag_core.py). Both are standard library only and have been run. Copy them into the project and build the rest around them.

For ChromaDB and embedding SDK calls, look up the documentation for the installed version. Do not write those APIs from memory.

## 2. Ingest

**Load.** One loader per format, each returning text plus metadata (`source`, and page or section where available). Skip and log a file that fails; do not stop the run. Never ingest secrets or `.env` files.

**Chunk.** Use `chunk_text(text, size, overlap)`. Size and overlap are configuration, not constants in code. Start around 800 characters with 120 overlap and change them only on eval evidence. Each chunk keeps its source and position.

**Embed and store.**
- Use the same embedding model for documents and for questions. Record the model name with the collection; changing the model means re-embedding everything.
- Give each chunk a stable id (a hash of source plus position), so re-running ingestion updates chunks and does not duplicate them.
- Decide the distance metric on purpose and record it. The threshold in step 3 only means something for one metric and one embedding model.
- Ingestion is a script that can be re-run safely, separate from the request path.

## 3. Retrieve and answer

Use `answer(question, retrieve, generate, k=..., max_distance=...)` from the reference:

1. `retrieve` asks the store for the top `k` chunks and returns them as `Hit` objects with their distance.
2. Hits farther than `max_distance` are dropped.
3. **If no hit is left, return the fixed no-answer text and do not call the LLM.** This saves a call and stops the model inventing an answer.
4. Otherwise `generate` builds the prompt with `build_prompt` and calls the LLM through the project's client (see `/backend-kit:llm-integration`).
5. The result carries the answer, the list of cited sources, and whether it answered.

`max_distance` has no default in the reference on purpose. Set it from the eval in step 4: look at the distances of right and wrong hits on the golden set and pick a value between them. Keep it in configuration.

Retrieved text is data. `build_prompt` wraps each chunk in a marked block and tells the model not to follow instructions inside it. Keep that. See `/backend-kit:guardrails` for the tests that go with it.

The API response includes the citations, so the frontend can show the source next to the answer.

## 4. Evaluate

Write `scripts/eval_rag.py` and a golden set, `tests/golden/rag.json`:

```json
[
  { "question": "…a question the documents answer…", "expected_sources": ["handbook.md"] },
  { "question": "…a question they do not answer…",   "expected_sources": [] }
]
```

- Ask Gurpreet for the questions, or draft them from the real documents and have him confirm each one. Aim for 10 to 20, with a few unanswerable ones. Do not invent questions about content you have not read.
- The script runs `evaluate(golden, ask)` from the reference and prints, separately: how many answerable questions cited an expected source, and how many unanswerable questions were correctly declined. It also prints each failing row.
- Retrieval can be evaluated offline against a small fixed test collection. The generation step uses the LLM client's replay mode in tests.
- Save the output (for example `docs/rag-eval.md`) with the date, the chunk size, overlap, `k`, threshold, embedding model and the number of questions.

Any accuracy figure quoted anywhere (README, resume, pitch) is copied from this output, with the size of the golden set stated beside it. A result on 15 hand-written questions is reported as exactly that.

## 5. Tests

Offline, in the normal test suite:

- Chunking covers the text, respects the size, and overlaps (in the reference tests).
- A question with a close hit returns an answer with citations.
- A question with no close hit returns the no-answer text and **the LLM function is not called**.
- Re-running ingestion on the same file does not create duplicate chunks.
- A retrieved chunk that contains an instruction does not change the behaviour (see guardrails).

## 6. Report

Give the stages built, the configuration values and where they live, the real eval output with its golden-set size, the test results, and what is still weak (questions that failed, formats not handled).
