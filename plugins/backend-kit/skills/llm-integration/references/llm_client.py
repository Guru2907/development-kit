"""Provider-agnostic LLM client. Standard library only; copy into the project.

What it gives you:
  - a fallback chain: providers are tried in the order you list them
  - a per-call timeout, passed to each provider
  - retries with exponential backoff and full jitter
  - structured output: `parse` must return the validated object or raise
  - replay mode: tests and demos read saved responses and never touch the network
  - one log line per call with provider, latency and token counts

It knows nothing about Groq, Gemini or any SDK. You wrap each one in a small
function with this shape and list them in order:

    def call_groq(prompt: str, timeout_s: float) -> tuple[str, dict]:
        ...call the SDK with timeout=timeout_s...
        return text, {"tokens_in": ..., "tokens_out": ...}

Usage with Pydantic:

    client = LLMClient([Provider("groq", call_groq), Provider("gemini", call_gemini)])
    ticket = client.complete(prompt, parse=Ticket.model_validate_json,
                             fallback=lambda: rule_based_ticket(text))

Modes, from the LLM_MODE environment variable or the `mode` argument:
  live     call providers (default)
  record   call providers and save each raw response under replay_dir
  replay   read saved responses only; a missing one raises, it never calls out
"""

from __future__ import annotations

import hashlib
import logging
import os
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, TypeVar

T = TypeVar("T")
log = logging.getLogger("llm")


class LLMError(Exception):
    """Base class for errors raised by this client."""


class NonRetryable(LLMError):
    """Raise from a provider function for errors a retry cannot fix, such as a
    rejected API key. The client moves straight to the next provider."""


class AllProvidersFailed(LLMError):
    """Every provider failed and no rule-based fallback was given."""


@dataclass
class Provider:
    name: str
    call: Callable[[str, float], tuple[str, dict]]
    retries: int = 1  # extra attempts after the first


class LLMClient:
    def __init__(
        self,
        providers: list[Provider],
        *,
        mode: str | None = None,
        replay_dir: str | Path = "tests/llm_replays",
        timeout_s: float = 20.0,
        backoff_base_s: float = 0.5,
        backoff_cap_s: float = 8.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.providers = providers
        self.mode = (mode or os.environ.get("LLM_MODE", "live")).lower()
        if self.mode not in ("live", "record", "replay"):
            raise ValueError(f"Unknown LLM mode: {self.mode}")
        self.replay_dir = Path(replay_dir)
        self.timeout_s = timeout_s
        self.backoff_base_s = backoff_base_s
        self.backoff_cap_s = backoff_cap_s
        self._sleep = sleep

    def complete(
        self,
        prompt: str,
        parse: Callable[[str], T],
        fallback: Callable[[], T] | None = None,
    ) -> T:
        """Return parse(response text) from the first provider that succeeds."""
        key = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]
        if self.mode == "replay":
            return parse(self._load(key))

        errors: list[str] = []
        for provider in self.providers:
            for attempt in range(provider.retries + 1):
                started = time.perf_counter()
                try:
                    text, usage = provider.call(prompt, self.timeout_s)
                    result = parse(text)  # invalid output counts as a failure
                except NonRetryable as exc:
                    self._log_failure(provider, attempt, started, exc)
                    errors.append(f"{provider.name}: {exc}")
                    break
                except Exception as exc:
                    self._log_failure(provider, attempt, started, exc)
                    errors.append(f"{provider.name}: {type(exc).__name__}: {exc}")
                    if attempt < provider.retries:
                        self._sleep(self._backoff(attempt))
                    continue
                log.info(
                    "llm_call_ok",
                    extra={
                        "provider": provider.name,
                        "attempt": attempt + 1,
                        "latency_ms": round((time.perf_counter() - started) * 1000),
                        "tokens_in": usage.get("tokens_in"),
                        "tokens_out": usage.get("tokens_out"),
                    },
                )
                if self.mode == "record":
                    self._save(key, text)
                return result

        if fallback is not None:
            log.warning("llm_rule_based_fallback", extra={"errors": errors})
            return fallback()
        raise AllProvidersFailed("; ".join(errors))

    def _backoff(self, attempt: int) -> float:
        """Full jitter: a random wait between 0 and the capped exponential delay."""
        ceiling = min(self.backoff_cap_s, self.backoff_base_s * (2**attempt))
        return random.uniform(0, ceiling)

    def _log_failure(
        self, provider: Provider, attempt: int, started: float, exc: Exception
    ) -> None:
        log.warning(
            "llm_call_failed",
            extra={
                "provider": provider.name,
                "attempt": attempt + 1,
                "latency_ms": round((time.perf_counter() - started) * 1000),
                "error": f"{type(exc).__name__}: {exc}",
            },
        )

    def _path(self, key: str) -> Path:
        return self.replay_dir / f"{key}.txt"

    def _load(self, key: str) -> str:
        path = self._path(key)
        if not path.is_file():
            raise LLMError(
                f"No recorded response for this prompt ({path}). "
                "Run once with LLM_MODE=record to create it."
            )
        return path.read_text(encoding="utf-8")

    def _save(self, key: str, text: str) -> None:
        self.replay_dir.mkdir(parents=True, exist_ok=True)
        self._path(key).write_text(text, encoding="utf-8")
