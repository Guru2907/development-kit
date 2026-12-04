# LLM client pattern: Node + Zod

Port of [llm_client.py](llm_client.py). Unlike the Python file, this snippet has not been run as part of this kit: write its tests first (the list is at the end) and make them pass before relying on it.

Match the project's module system and logger. Keep every SDK-specific call inside a provider function.

## Shape

```js
// src/llm/client.js
const crypto = require("node:crypto");
const fs = require("node:fs/promises");
const path = require("node:path");

class NonRetryable extends Error {}
class AllProvidersFailed extends Error {}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * providers: [{ name, call: async (prompt, { signal }) => ({ text, usage }), retries }]
 * parse:     (text) => validated value, or throws   e.g. (t) => Ticket.parse(JSON.parse(t))
 * fallback:  optional () => value, used when every provider fails
 */
function createLlmClient(providers, options = {}) {
  const mode = (options.mode || process.env.LLM_MODE || "live").toLowerCase();
  const replayDir = options.replayDir || "tests/llm_replays";
  const timeoutMs = options.timeoutMs || 20000;
  const wait = options.sleep || sleep;
  const log = options.log || console;

  const fileFor = (prompt) => {
    const key = crypto.createHash("sha256").update(prompt).digest("hex").slice(0, 16);
    return path.join(replayDir, `${key}.txt`);
  };

  async function complete(prompt, parse, fallback) {
    if (mode === "replay") {
      let text;
      try {
        text = await fs.readFile(fileFor(prompt), "utf8");
      } catch {
        throw new Error("No recorded response for this prompt. Run once with LLM_MODE=record.");
      }
      return parse(text);
    }

    const errors = [];
    for (const provider of providers) {
      const retries = provider.retries ?? 1;
      for (let attempt = 0; attempt <= retries; attempt += 1) {
        const started = Date.now();
        try {
          const { text, usage = {} } = await provider.call(prompt, {
            signal: AbortSignal.timeout(timeoutMs),
          });
          const result = parse(text); // invalid output counts as a failure
          log.info({ event: "llm_call_ok", provider: provider.name, attempt: attempt + 1, latencyMs: Date.now() - started, ...usage });
          if (mode === "record") {
            await fs.mkdir(replayDir, { recursive: true });
            await fs.writeFile(fileFor(prompt), text, "utf8");
          }
          return result;
        } catch (err) {
          log.warn({ event: "llm_call_failed", provider: provider.name, attempt: attempt + 1, latencyMs: Date.now() - started, error: `${err.name}: ${err.message}` });
          errors.push(`${provider.name}: ${err.message}`);
          if (err instanceof NonRetryable) break;
          if (attempt < retries) {
            const ceiling = Math.min(8000, 500 * 2 ** attempt);
            await wait(Math.random() * ceiling); // full jitter
          }
        }
      }
    }
    if (fallback) return fallback();
    throw new AllProvidersFailed(errors.join("; "));
  }

  return { complete };
}

module.exports = { createLlmClient, NonRetryable, AllProvidersFailed };
```

## Notes

- Each provider function must pass `signal` to its SDK call or `fetch`, or the timeout does nothing. Check how the installed SDK accepts an abort signal or a timeout.
- `AbortSignal.timeout` needs Node 18 or later.
- Validate with Zod: `const Ticket = z.object({ ... }); parse = (text) => Ticket.parse(JSON.parse(text))`.
- Throw `NonRetryable` from a provider function for a rejected key or a bad request.

## Tests to write first (Jest, fake providers, no network)

1. First provider answers.
2. First provider throws on every attempt; second answers; the first was called `retries + 1` times.
3. Invalid JSON from the first provider falls back to the second.
4. `NonRetryable` skips the remaining retries.
5. All fail and a `fallback` is given: returns its value.
6. All fail and no `fallback`: rejects with `AllProvidersFailed`.
7. Record then replay: the replay client's provider is never called.
8. Replay with no recording: rejects, and the provider is never called.

Pass `sleep: async () => {}` in tests so retries do not wait.
