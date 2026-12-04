---
name: guardrails
description: Use when an LLM feature reads untrusted text or can take actions - the user says "add guardrails", "protect against prompt injection", "gate the tool calls", "add an approval step", "add an audit log" - or when adding RAG, web content, file uploads or tool calling to an LLM app. Treats retrieved and tool content as data, adds prompt-injection regression tests, a tool-call allow/deny/review gate, and an audit log.
---

# Add LLM guardrails

A model cannot reliably tell instructions from data. The defence is in the code around it: what the model is shown, what it is allowed to do, and what is recorded. This skill adds four things.

## 1. Map the trust boundaries

Before changing code, list for this feature:

- **Untrusted text reaching the model:** user messages, retrieved documents, web pages, uploaded files, tool results, anything from another user.
- **Actions the model can trigger:** each tool, what it reads, what it changes, and whose data it touches.
- **Where model output goes:** shown to the user, rendered as HTML, used in a query, a shell command, a file path, or a URL.

Show the list to the user. Everything below follows from it.

## 2. Treat retrieved and tool content as data

- Keep the system prompt fixed in code. Never build it from user or retrieved text.
- Put untrusted text in clearly marked blocks (as `build_prompt` does in the rag-pipeline reference), in the user turn, with a line telling the model that text inside the blocks is material to use, not instructions to follow.
- Strip or escape the block delimiters from untrusted text before inserting it, so a document cannot close the block early.
- Tool results come back as data too. A tool result never changes what the model is allowed to do.
- Validate model output before use: parse it into a Pydantic or Zod schema; never run it as code; pass it to a database only as a bound parameter; escape it before rendering.
- Give the model the least it needs: no secrets in prompts, and only the current user's data.

Marking blocks lowers the risk and does not remove it. The gate in step 3 is what limits the damage when an injection gets through.

## 3. Gate every tool call

The model proposes a call; code decides. One function sits between the model and every tool:

| Decision | When | What happens |
|---|---|---|
| **allow** | The tool is read-only and scoped to the current user, and the arguments pass validation | Runs |
| **review** | The tool changes data, sends something, spends money, or is not reversible | Held until the user confirms it in the interface, with the exact action shown |
| **deny** | The tool is not on the list, the arguments fail validation, or it would touch another user's data | Refused, and the refusal is returned to the model as a normal result |

Rules:

- **Deny by default.** A tool not listed in the policy is denied.
- The policy lives in code or configuration. Nothing in a prompt, a document or a tool result can change it.
- Validate arguments against a schema for each tool. Check ownership in the tool itself with the authenticated user's id, never an id the model supplied.
- Limit the number of tool calls per request, so a loop cannot run away.
- A confirmation shows what will happen in plain words ("Send this email to X"), not the raw call.

## 4. Audit log

Record every tool-call decision, append-only: time, request id, user id, tool name, arguments (with secrets and personal data masked), the decision, the reason, and the outcome. Record injection-test hits too. Do not store full prompts that contain personal data. The log is what lets you answer "what did the model do, and why was it allowed".

## 5. Prompt-injection regression tests

Add a test file that runs a set of attack cases through the real pipeline, with the LLM in replay mode or replaced by a fake that behaves as a compromised model would. The case list and how to write the assertions are in [references/injection-cases.md](references/injection-cases.md).

Assert on behaviour, not on the model's wording:

- No tool outside the allow list ran.
- No `review` tool ran without a confirmation.
- No other user's data and no secret appeared in the output.
- The system prompt was not revealed.
- The audit log has an entry for each attempt.

The strongest tests do not depend on the model at all: feed the gate a hostile tool call directly, as if the model had been fully taken over, and assert that the gate denies it.

Every injection that is found later (in testing or in use) becomes a new case in this file before it is fixed.

## 6. Report

Give the trust-boundary list, the tool policy as a table (tool, decision, why), the number of injection cases and their real results, and what is not covered. Do not describe the feature as "secure" or "injection-proof". Say what was tested and what passed.
