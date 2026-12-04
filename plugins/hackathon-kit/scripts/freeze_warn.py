"""freeze-warn: PreToolUse hook for the Edit and Write tools (hackathon-kit).

Reads the freeze time from docs/HACKATHON.md, from a line such as

    FREEZE_AT: 2026-12-06T18:00:00+05:30

and, once that time has passed, warns on each edit that only bug fixes are
allowed. A time with no offset is read as local time.

It warns and never blocks. It stays silent when the file or the line is
missing, when the time cannot be parsed, when the freeze has not passed, and
for edits to files under docs/ (the plan, the pitch and the README notes are
not features).

Test seam: the environment variable GK_NOW (an ISO time) replaces the current
time, so tests do not depend on the clock.

Input: hook JSON on stdin. Output: one JSON object on stdout, or nothing.
Always exits 0.
"""

import json
import os
import re
import sys
from datetime import datetime, timezone

FREEZE_LINE = re.compile(
    r"^[ \t]*(?:[-*][ \t]+)?(?:\*\*)?FREEZE_AT(?:\*\*)?[ \t]*:[ \t]*(.+?)[ \t]*$",
    re.MULTILINE,
)


def parse_time(value):
    """Return an aware datetime, or None if the text is not an ISO time."""
    text = value.strip().strip("`*").strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.astimezone()  # no offset given: read it as local time
    return moment


def is_under_docs(path, root):
    if not path:
        return False
    try:
        relative = os.path.relpath(os.path.abspath(path), os.path.abspath(root))
    except ValueError:  # different drive on Windows
        return False
    parts = relative.replace("\\", "/").lower().split("/")
    return parts[0] == "docs"


def how_long(seconds):
    minutes = int(seconds // 60)
    if minutes < 60:
        return f"{minutes} min"
    hours, rest = divmod(minutes, 60)
    return f"{hours} h {rest} min"


def main():
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    data = json.loads(raw)
    root = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    plan = os.path.join(root, "docs", "HACKATHON.md")
    if not os.path.isfile(plan):
        return
    edited = str((data.get("tool_input") or {}).get("file_path") or "")
    if is_under_docs(edited, root):
        return
    with open(plan, encoding="utf-8", errors="replace") as handle:
        match = FREEZE_LINE.search(handle.read())
    if not match:
        return
    freeze = parse_time(match.group(1))
    if freeze is None:
        return
    override = os.environ.get("GK_NOW")
    now = parse_time(override) if override else datetime.now(timezone.utc)
    if now is None or now < freeze:
        return
    shown = freeze.isoformat(timespec="minutes")
    since = how_long((now - freeze).total_seconds())
    user_message = (
        f"hackathon-kit: the freeze passed at {shown} ({since} ago). Bug fixes only."
    )
    context = (
        f"The hackathon freeze time (FREEZE_AT in docs/HACKATHON.md) passed at "
        f"{shown}, {since} ago. From now on only bug fixes are allowed: no new "
        "features, no new flows, no tours, no landing polish. If this edit "
        "fixes a bug in the demo path, carry on. If it adds or polishes "
        "anything, stop and tell Gurpreet it is past the freeze; let him decide."
    )
    out = {
        "systemMessage": user_message,
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": context,
        },
    }
    sys.stdout.buffer.write(json.dumps(out).encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # a warning hook must never get in the way
        sys.stderr.write(f"freeze-warn skipped: {exc}\n")
    sys.exit(0)
