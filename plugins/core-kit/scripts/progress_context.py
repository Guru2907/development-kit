"""progress-context: SessionStart hook.

Prints the last entry of docs/PROGRESS.md so each session starts with context.
An entry starts at a "## " heading. Prints nothing if the file is missing.

Input: hook JSON on stdin. Output: plain text on stdout. Always exits 0.
"""

import json
import os
import sys

MAX_CHARS = 4000


def last_entry(text):
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith("## ")]
    chosen = lines[starts[-1] :] if starts else lines[-40:]
    return "\n".join(chosen).strip()


def main():
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        data = json.loads(raw) if raw.strip() else {}
    except ValueError:
        data = {}
    root = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    path = os.path.join(root, "docs", "PROGRESS.md")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8", errors="replace") as handle:
        entry = last_entry(handle.read())
    if not entry:
        return
    if len(entry) > MAX_CHARS:
        entry = entry[:MAX_CHARS] + "\n[entry cut; read docs/PROGRESS.md for the rest]"
    message = "Last entry in docs/PROGRESS.md (where the previous session stopped):\n\n"
    sys.stdout.buffer.write((message + entry + "\n").encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.stderr.write(f"progress-context skipped: {exc}\n")
    sys.exit(0)
