"""Offline tests for llm_client.py. No network, no API keys.

Copy next to the client and adjust the import. Run with pytest, or directly:
    python test_llm_client.py
"""

import json
import tempfile

from llm_client import AllProvidersFailed, LLMClient, LLMError, NonRetryable, Provider


def parse_answer(text):
    data = json.loads(text)
    if not isinstance(data.get("answer"), str):
        raise ValueError("answer must be a string")
    return data["answer"]


def ok(text):
    return lambda prompt, timeout_s: (text, {"tokens_in": 3, "tokens_out": 5})


def failing(exc, calls):
    def call(prompt, timeout_s):
        calls.append(timeout_s)
        raise exc

    return call


def make_client(providers, **options):
    options.setdefault("sleep", lambda seconds: None)
    options.setdefault("mode", "live")
    return LLMClient(providers, **options)


def test_first_provider_answers():
    client = make_client([Provider("a", ok('{"answer": "hi"}'))])
    assert client.complete("q", parse_answer) == "hi"


def test_falls_back_to_second_provider_after_retries():
    calls = []
    client = make_client(
        [
            Provider("a", failing(TimeoutError("slow"), calls), retries=2),
            Provider("b", ok('{"answer": "from b"}')),
        ],
        timeout_s=7.0,
    )
    assert client.complete("q", parse_answer) == "from b"
    assert calls == [7.0, 7.0, 7.0]  # first try + 2 retries, each given the timeout


def test_invalid_output_counts_as_failure():
    client = make_client(
        [
            Provider("a", ok("not json"), retries=0),
            Provider("b", ok('{"answer": "valid"}')),
        ]
    )
    assert client.complete("q", parse_answer) == "valid"


def test_non_retryable_skips_retries():
    calls = []
    client = make_client(
        [
            Provider("a", failing(NonRetryable("bad key"), calls), retries=3),
            Provider("b", ok('{"answer": "b"}')),
        ]
    )
    assert client.complete("q", parse_answer) == "b"
    assert len(calls) == 1


def test_rule_based_fallback_when_all_fail():
    client = make_client([Provider("a", failing(RuntimeError("down"), []), retries=0)])
    assert client.complete("q", parse_answer, fallback=lambda: "rule") == "rule"


def test_raises_when_all_fail_and_no_fallback():
    client = make_client([Provider("a", failing(RuntimeError("down"), []), retries=0)])
    try:
        client.complete("q", parse_answer)
    except AllProvidersFailed as exc:
        assert "down" in str(exc)
    else:
        raise AssertionError("expected AllProvidersFailed")


def test_backoff_is_jittered_and_capped():
    waits = []
    client = make_client(
        [Provider("a", failing(RuntimeError("x"), []), retries=5)],
        sleep=waits.append,
        backoff_base_s=1.0,
        backoff_cap_s=4.0,
    )
    client.complete("q", parse_answer, fallback=lambda: "rule")
    assert len(waits) == 5
    assert all(0 <= wait <= 4.0 for wait in waits)


def test_record_then_replay_without_any_provider_call():
    with tempfile.TemporaryDirectory() as folder:
        recorder = make_client(
            [Provider("a", ok('{"answer": "saved"}'))], mode="record", replay_dir=folder
        )
        assert recorder.complete("q", parse_answer) == "saved"

        calls = []
        replayer = make_client(
            [Provider("a", failing(RuntimeError("must not be called"), calls))],
            mode="replay",
            replay_dir=folder,
        )
        assert replayer.complete("q", parse_answer) == "saved"
        assert calls == []


def test_replay_with_no_recording_raises_and_never_calls_out():
    calls = []
    with tempfile.TemporaryDirectory() as folder:
        client = make_client(
            [Provider("a", failing(RuntimeError("x"), calls))],
            mode="replay",
            replay_dir=folder,
        )
        try:
            client.complete("never recorded", parse_answer)
        except LLMError as exc:
            assert "LLM_MODE=record" in str(exc)
        else:
            raise AssertionError("expected LLMError")
    assert calls == []


if __name__ == "__main__":
    tests = [
        value for name, value in sorted(globals().items()) if name.startswith("test_")
    ]
    for test in tests:
        test()
        print(f"ok  {test.__name__}")
    print(f"{len(tests)} passed")
