"""test-writer-guard: PreToolUse hook for the Edit and Write tools (backend-kit).

The test-writer agent may edit test files only. This hook denies an edit to any
other file when the caller is that agent. Everyone else passes untouched.

Input: hook JSON on stdin. Output: a deny decision as JSON on stdout, or nothing.
Always exits 0. Any internal error lets the edit through.
"""

import json
import re
import sys

TEST_FOLDERS = {"tests", "test", "__tests__", "spec", "specs", "e2e"}
TEST_NAMES = [
    r"^test_.+\.py$",
    r"^.+_test\.py$",
    r"^conftest\.py$",
    r"^.+\.(test|spec)\.(js|jsx|ts|tsx|mjs|cjs)$",
]


def is_test_writer(agent_type):
    return str(agent_type or "").split(":")[-1] == "test-writer"


def is_test_path(path):
    parts = path.replace("\\", "/").lower().split("/")
    if TEST_FOLDERS & set(parts[:-1]):
        return True
    return any(re.match(pattern, parts[-1]) for pattern in TEST_NAMES)


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    if not is_test_writer(data.get("agent_type")):
        return
    path = str((data.get("tool_input") or {}).get("file_path") or "")
    if not path or is_test_path(path):
        return
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    reason = (
        f"test-writer may edit test files only, and {name} is not one. "
        "A test file is inside a tests/, test/, __tests__/, spec/ or e2e/ folder, "
        "or is named test_*.py, *_test.py, conftest.py, *.test.* or *.spec.*. "
        "If the code under test needs to change, stop and report what needs "
        "changing and why; do not change it yourself."
    )
    out = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    sys.stdout.buffer.write(json.dumps(out).encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.stderr.write(f"test-writer-guard skipped: {exc}\n")
    sys.exit(0)
