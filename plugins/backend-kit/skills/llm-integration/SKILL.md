---
name: llm-integration
description: Use when adding or fixing calls to an LLM in a backend - the user says "call Groq", "add Gemini", "add an LLM fallback", "the model times out", "get JSON back from the model", "mock the LLM in tests". Builds one provider-agnostic client with a fallback chain, per-call timeout, retries with jitter, validated structured output, an offline replay mode, and token and latency logging.
---

# Integrate an LLM

Every LLM call in the project goes through one client. The client survives a slow or failing provider, returns validated data instead of raw text, and can run with no network at all.

## 1. Look first

- Search for existing LLM calls (`groq`, `google.genai`, `google.generativeai`, `openai`, direct HTTP calls). If a client module exists, extend it. If calls are scattered, plan to route them all through the one client.
- Detect the stack: Python follows [references/llm_client.py](references/llm_client.py); Node follows [references/node.md](references/node.md).

## 2. Check every key before building on it

Free-tier keys and models fail in ways the docs do not show. Before writing the client:

1. Write a small script in the project (for example `scripts/check_llm_keys.py`) that, for each provider and model the user plans to use, sends one tiny prompt and prints: success or the exact error, the latency, and the model name returned.
2. Ask Gurpreet to run it; it uses his real keys. Run each model several times, not once.
3. Order the fallback chain from those results: fastest and most reliable first.

Rules for the order:

- **The newest free-tier model is never the primary path.** New free models are the most likely to be rate-limited, slow or withdrawn.
- A provider that failed or timed out in the check does not go first, whatever its quality.
- The last step is a rule-based fallback that needs no network, wherever the feature allows one (a template answer, a keyword rule, a clear "try again later" result).

Record the measured order and the date in a comment next to the provider list. Do not write latency or reliability numbers anywhere else unless they came from this script.

For SDK calls (parameters for a timeout, JSON mode, token usage fields), look up the current documentation for the installed SDK version. These APIs change often; do not write them from memory.

## 3. Build the client

For Python, copy [references/llm_client.py](references/llm_client.py) into the project along with its tests, [references/test_llm_client.py](references/test_llm_client.py), and wire in the providers. It is standard library only and has been run with those tests. What it does, and what any port must keep:

| Feature | Rule |
|---|---|
| Fallback chain | Providers are tried in the listed order. One provider failing never fails the request while another remains |
| Timeout | Every provider call receives a timeout and passes it to the SDK or HTTP client. No call may wait forever |
| Retries | A small number per provider, with exponential backoff and full jitter. Errors a retry cannot fix (a rejected key, a bad request) skip straight to the next provider |
| Structured output | The caller passes a `parse` function that returns a validated object or raises. Invalid output counts as a failed attempt, so it is retried and then falls back |
| Replay mode | `LLM_MODE=replay` reads saved responses and never touches the network. A missing recording raises an error; it never falls through to a live call |
| Logging | One line per attempt: provider, attempt number, latency, tokens in and out, and the error type on failure |

Each provider is a small function `(prompt, timeout_s) -> (text, usage)`. Keep SDK-specific code inside those functions only.

For structured output, define the shape as a Pydantic model (or Zod schema) and validate with it: `parse=Ticket.model_validate_json`. Ask the provider for JSON output if it supports it, and still validate. Give every field a type and limits, so a wrong shape is rejected.

Never log a full prompt or response that may contain personal data or secrets. Log sizes and ids.

## 4. Tests never call a real API

- Unit tests use fake provider functions, as in the reference tests.
- Feature tests run with `LLM_MODE=replay` against recordings committed under `tests/llm_replays/`.
- To create or refresh recordings, Gurpreet runs the feature once with `LLM_MODE=record`. Read each recording before it is committed: it must not contain a key or personal data.
- Set `LLM_MODE=replay` in the test configuration and in CI, so a test cannot reach the network by accident. CI needs no API key.

Tests to have: first provider succeeds; first fails and second answers; invalid JSON falls back; all fail and the rule-based fallback answers; replay returns the recording; replay with no recording raises.

## 5. Demo mode

The same replay mode makes a demo deterministic: record the demo path once, then run the demo with `LLM_MODE=replay`. Show the mode in `/api/health` so it is obvious which mode is live.

## 6. Report

Give: the provider order and the measurements behind it (or state plainly that the key check has not been run yet), the files added, the real test results, and which environment variables were added to `.env.example` as placeholders.
