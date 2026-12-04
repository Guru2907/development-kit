---
name: decisions-log
description: Use when a technical decision has just been made or needs recording - the user says "log this decision", "add an ADR", "record why we chose X", "write down this trade-off" - or the session settled a choice between options (a library, a database, an architecture, a fallback order, a cut feature). Appends an ADR-style entry to docs/DECISIONS.md.
---

# Record a decision

Append one entry to `docs/DECISIONS.md` that tells a future reader what was decided, why, and what was given up. Someone who was not in this conversation should be able to tell whether the decision still holds.

## 1. Check it is a decision worth logging

Log it when a choice was made between real alternatives and undoing it later would cost something: a framework or library, a data model, an API shape, a provider order, a security rule, a hosting choice, a feature deliberately cut.

Do not log routine work, bug fixes, or anything with only one sensible option. If unsure, ask.

## 2. Gather the facts

- **From the conversation:** the options that were considered, the reasons given, and who decided. If Gurpreet decided, record that. If you recommended and he agreed, record that.
- **From the code:** what was actually implemented. Read it. The entry describes the real state, not the plan.
- **From evidence:** any measurement, test or source behind the reasoning, with a path or link.
- **The date:** from the system (`Get-Date -Format yyyy-MM-dd` or `date +%F`). Do not guess it.

If the reason for the decision was never stated, ask. Do not invent a rationale that sounds good. If no alternative was really considered, say "No alternatives were evaluated" in the entry.

## 3. Find the next number

Read `docs/DECISIONS.md`. Entries are numbered in order: `ADR-001`, `ADR-002`. Use the next number. If the file does not exist, create it with this header first:

```markdown
# Decisions

Architecture and design decisions for this project, oldest first. Each entry records what was decided, why, and what it cost. Entries are not edited after the fact; a changed decision gets a new entry that supersedes the old one.
```

## 4. Write the entry

Append it at the end. Never edit or reorder earlier entries, with one exception in step 5.

```markdown
## ADR-<NNN>: <the decision as a short statement, e.g. "Use SQLite for tests, PostgreSQL in production">

- **Date:** <YYYY-MM-DD>
- **Status:** Accepted
- **Decided by:** <who>

### Context

<Two to five sentences. The situation and the forces at play: what was needed, what constrained the choice (time, cost, free-tier limits, skills, existing code). Facts only.>

### Decision

<One to three sentences, in the active voice: "We use X for Y." Name the files or modules where it is implemented.>

### Alternatives considered

| Option | Why not |
|---|---|
| <option> | <the specific reason it lost> |

### Consequences

- **Gained:** <what this makes easier or possible>
- **Given up:** <what this costs or rules out>
- **Risks and follow-ups:** <what could make this wrong, and what would trigger a rethink>

### Evidence

- <test, measurement, file or link that backs the reasoning; or "None recorded">
```

Rules for the entry:

- The title states the decision, not the topic. "Use bcrypt directly, not passlib", not "Password hashing".
- Every reason is specific to this project. "It is the industry standard" is not a reason; "the team already knows it and the deadline is Friday" is.
- **Given up** is never empty. Every real decision costs something.
- Numbers (latency, cost, limits) appear only with their source. A number that was not measured or looked up is left out, or marked `TODO` with a question for Gurpreet.
- No secrets, keys or personal data.
- Status values: `Proposed`, `Accepted`, `Superseded by ADR-<NNN>`, `Deprecated`.

## 5. When a decision replaces an earlier one

Write the new entry with a line in its Context: "Supersedes ADR-<NNN>." Then change only the **Status** line of the old entry to `Superseded by ADR-<new>`. Leave the rest of the old entry as it was; its history is the point.

## 6. Report

Show the entry that was added and its number. List any `TODO` in it as a question. Give the git commands to commit `docs/DECISIONS.md` as text; do not run them.
