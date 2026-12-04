# Mermaid notes

Syntax rules that most often break a diagram on GitHub, and one small example of each diagram type. The examples use placeholder names; they describe no real project.

If a diagram does not render, GitHub shows the raw text. Check these rules first. For anything not covered here, look up the current Mermaid documentation; do not guess syntax.

## Rules

- The fenced block's language is `mermaid`. The first line inside is the diagram type.
- One statement per line.
- Node ids are plain words: letters, digits and underscores. No spaces, no hyphens, no dots. Put the readable name in the label: `api[Orders API]`.
- Do not use `end` as a node id. It closes a subgraph. Other reserved-looking ids to avoid: `graph`, `subgraph`, `class`, `style`.
- Put a label in double quotes if it contains brackets, parentheses, a colon, a slash, a quote, a hash, or starts with a digit: `api["POST /api/notes"]`.
- For a line break inside a label, use `<br/>` inside a quoted label: `api["Orders API<br/>FastAPI"]`.
- Every `subgraph` needs a matching `end`.
- Arrow labels go between pipes: `a -->|REST / JSON| b`.
- Comments start with `%%` on their own line.
- Do not add `style`, `classDef` or theme settings unless asked. Hard-coded colours can become unreadable in dark mode.

## Flowchart: parts and connections

Shapes: `id([text])` rounded for a person or client, `id[text]` rectangle for a service, `id[(text)]` cylinder for a store, `id{{text}}` hexagon for an outside service.

```mermaid
flowchart LR
  user([User])

  subgraph frontend [Frontend]
    web["Web app<br/>React + Vite"]
  end

  subgraph backend [Backend]
    api["API<br/>FastAPI"]
    llm["LLM client<br/>fallback chain"]
  end

  subgraph data [Data]
    db[(PostgreSQL)]
    vec[(Vector store)]
  end

  p1{{Provider A}}
  p2{{Provider B}}

  user --> web
  web -->|REST / JSON| api
  api -->|SQL| db
  api -->|query| vec
  api --> llm
  llm -->|1st| p1
  llm -.->|on failure| p2
```

`-->` is a solid arrow, `-.->` a dotted one (use it for a fallback or an optional path), `==>` a thick one.

## Sequence diagram: one request in order

```mermaid
sequenceDiagram
  actor User
  participant Web as Web app
  participant API
  participant Store as Vector store
  participant LLM

  User->>Web: Ask a question
  Web->>API: POST /api/ask
  API->>Store: Top k chunks
  Store-->>API: Chunks with distances

  alt No chunk under the threshold
    API-->>Web: "Not found in the documents"
  else At least one close chunk
    API->>LLM: Question + chunks
    LLM-->>API: Answer
    API-->>Web: Answer + citations
  end

  Web-->>User: Show result
```

`->>` is a call, `-->>` a reply. `alt` / `else` / `end` shows a branch; `opt` / `end` an optional step; `loop` / `end` a repeat. A participant alias (`participant Web as Web app`) lets the display name have spaces.

## ER diagram: tables and relationships

```mermaid
erDiagram
  USER ||--o{ NOTE : owns
  NOTE ||--o{ TAG_LINK : has
  TAG ||--o{ TAG_LINK : labels

  USER {
    int id PK
    string email UK
    string password_hash
  }
  NOTE {
    int id PK
    int owner_id FK
    string title
    datetime created_at
  }
```

Relationship ends: `||` exactly one, `o|` zero or one, `}o` zero or many, `}|` one or many. Read `USER ||--o{ NOTE` as "one user has zero or many notes". Take entity and column names from the real models.

## State diagram: states of one thing

```mermaid
stateDiagram-v2
  [*] --> Proposed
  Proposed --> Allowed: read-only tool
  Proposed --> NeedsReview: tool that changes data
  Proposed --> Denied: not on the allow list
  NeedsReview --> Allowed: user confirms
  NeedsReview --> Denied: user rejects
  Allowed --> [*]
  Denied --> [*]
```

State ids follow the same rule as node ids: no spaces. Use `state "Readable name" as Id` for a display name with spaces.
