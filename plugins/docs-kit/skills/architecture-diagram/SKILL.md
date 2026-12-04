---
name: architecture-diagram
description: Use when a project needs a diagram of how it is built - the user says "draw the architecture", "add an architecture diagram", "make a Mermaid diagram", "show how the pieces fit", "diagram the request flow" - or a README or design doc needs one. Reads the actual code and config, then writes a Mermaid diagram of the real structure, never a guessed one.
---

# Draw the architecture from the code

The diagram shows what the code does today. Every box and every arrow can be traced to a file. Nothing is drawn because a project of this kind usually has it.

## 1. Read before drawing

Find each of these in the code, and note the file that proves it:

| What | Where to look |
|---|---|
| Entry points | `main.py`, `app.py`, `server.js`, `index.html`, `src/main.*`, bot or worker start scripts |
| Clients | Frontend apps, bots, CLIs: anything a person or another system uses |
| API surface | Router registrations and route files |
| Internal modules | Service, domain and data-access layers, and which imports which |
| Data stores | Database URLs and models, vector stores, caches, file storage |
| Outside services | SDK imports and HTTP calls: LLM providers, auth, email, payment, storage |
| Background work | Queues, schedulers, cron entries, webhooks |
| Deploy shape | Host config files, Dockerfiles, CI workflows, environment variable names |

Follow one real request from the client to the store and back, reading each file on the way. That path is the spine of the diagram.

If you cannot find evidence for a component, it does not go in. If something is planned and not built, leave it out, or draw it with a dashed border and the label "planned" only if the user asks.

## 2. Choose one diagram for one question

Ask what the reader needs to learn, and pick the type that answers it. One diagram, one question.

| Question | Mermaid type |
|---|---|
| What are the parts and how do they connect? | `flowchart LR` (or `TD` if it is tall) |
| What happens, in order, for one request? | `sequenceDiagram` |
| What are the tables and their relationships? | `erDiagram` |
| What states does a thing move through? | `stateDiagram-v2` |

For a README, the default is a `flowchart` of the parts. Add a `sequenceDiagram` only when one flow is the interesting thing (a fallback chain, an approval gate, a RAG query).

## 3. Draw it

- **Five to twelve nodes.** Group smaller pieces into one node, or into a `subgraph` (Frontend, Backend, Data, External). A diagram with thirty boxes teaches nothing.
- Name nodes with the project's own names (the real service or module names), plus the technology in a second line where it helps.
- Label arrows with what crosses them: "REST / JSON", "SQL", "embeddings", "webhook".
- Arrows point the way the request or data goes.
- Shapes carry meaning, used the same way throughout: a rounded node for a person or client, a rectangle for a service, a cylinder for a store.
- Show the order of a fallback chain or a gate decision when that is a real part of the design.
- No colours or styling unless the user asks. Default rendering works in both light and dark themes.

Mermaid syntax rules, with a worked example of each type, are in [references/mermaid-notes.md](references/mermaid-notes.md). Read it before writing; small syntax errors make GitHub show the source text in place of the diagram.

## 4. Check it

- Go through every node and arrow and name the file that supports it. Remove any you cannot support.
- Check the syntax against the notes: one statement per line, ids without spaces, labels with special characters in double quotes, every `subgraph` closed with `end`.
- If a Mermaid renderer is available locally (a preview extension, or the project already has the Mermaid CLI), render it. Do not install a tool for this without asking. If it was not rendered, say so.

## 5. Write it

Put the diagram where the user asked: usually the Architecture section of `README.md`, or `docs/ARCHITECTURE.md`. Use a fenced block with the language `mermaid`.

Under it, write two or three plain sentences: the path of a request, and the one design decision a reader should know.

If a diagram already exists, show the difference and ask before replacing it.

## 6. Report

```markdown
## Architecture diagram: <file>

**Type:** <flowchart | sequence | ER | state>
**Evidence**
| Node or arrow | File |
|---|---|
| <API -> Database> | `app/db.py` |

**Left out:** <components found but grouped or omitted, and why>
**Not found in code:** <anything the user mentioned that has no evidence>
**Rendered:** yes, with <tool> | no, syntax checked by reading only
```
