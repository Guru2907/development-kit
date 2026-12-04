"""secret-guard: PreToolUse hook for the Edit and Write tools.

Denies writing real-looking secrets into files git would track. Files that git
ignores (a local .env) and placeholder values (.env.example) pass.

Input: hook JSON on stdin. Output: a deny decision as JSON on stdout, or nothing.
Always exits 0. Any internal error lets the write through.
"""

import json
import os
import re
import subprocess
import sys

# (label, pattern, needs_letter_and_digit)
KEY_PATTERNS = [
    ("AWS access key ID", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b", False),
    ("OpenAI/Anthropic-style API key", r"\bsk-[A-Za-z0-9_\-]{20,}", True),
    ("Groq API key", r"\bgsk_[A-Za-z0-9]{20,}", True),
    ("Google API key", r"\bAIza[0-9A-Za-z_\-]{35}", True),
    (
        "GitHub token",
        r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})",
        True,
    ),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9\-]{10,}", True),
    ("Telegram bot token", r"\b\d{8,10}:[A-Za-z0-9_\-]{35}(?![A-Za-z0-9_\-])", False),
    ("Stripe live key", r"\b[sr]k_live_[A-Za-z0-9]{20,}", True),
    ("Hugging Face token", r"\bhf_[A-Za-z0-9]{30,}", True),
]
PRIVATE_KEY = re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")
DB_URL = re.compile(
    r"\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|rediss?|amqps?)"
    r"(?:\+[a-z0-9]+)?://([^\s:/@'\"]+):([^\s@/'\"]+)@([^\s:/'\"?]+)",
    re.IGNORECASE,
)
ENV_LINE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
SENSITIVE_NAME = re.compile(
    r"KEY|SECRET|TOKEN|PASSWORD|PASSWD|CREDENTIAL|PRIVATE|AUTH", re.IGNORECASE
)

PLACEHOLDER_WORDS = (
    "your",
    "example",
    "placeholder",
    "changeme",
    "change-me",
    "change_me",
    "dummy",
    "xxxx",
    "replace",
    "todo",
    "redacted",
    "<",
    "${",
    "...",
    "****",
)
LOCAL_HOSTS = {
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "host.docker.internal",
    "db",
    "postgres",
    "mysql",
    "mongo",
    "redis",
    "host",
}
DEV_PASSWORDS = {
    "password",
    "postgres",
    "pass",
    "secret",
    "root",
    "admin",
    "test",
    "user",
    "pwd",
    "mysql",
}
EXAMPLE_SUFFIXES = (".example", ".sample", ".template", ".dist", ".defaults")


def is_placeholder(value):
    low = value.lower()
    if any(word in low for word in PLACEHOLDER_WORDS):
        return True
    return len(set(value)) <= 4


def mixed(value):
    return any(c.isdigit() for c in value) and any(c.isalpha() for c in value)


def mask(value):
    return f"{value[:6]}... ({len(value)} characters)"


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def is_real_env_file(name):
    low = name.lower()
    is_env = low == ".env" or low.startswith(".env.") or low.endswith(".env")
    return is_env and not low.endswith(EXAMPLE_SUFFIXES) and "example" not in low


def find_secrets(text, file_name):
    """Return a list of (label, line number, masked value)."""
    found = []
    for label, pattern, needs_mixed in KEY_PATTERNS:
        for m in re.finditer(pattern, text):
            value = m.group(0)
            if is_placeholder(value) or (needs_mixed and not mixed(value)):
                continue
            found.append((label, line_of(text, m.start()), mask(value)))
    for m in PRIVATE_KEY.finditer(text):
        found.append(("private key block", line_of(text, m.start()), m.group(0)))
    for m in DB_URL.finditer(text):
        password, host = m.group(2), m.group(3).lower()
        if host in LOCAL_HOSTS or password.lower() in DEV_PASSWORDS:
            continue
        if password[0] in "$<{%" or is_placeholder(password):
            continue
        found.append(
            ("database URL with a password", line_of(text, m.start()), f"...@{host}")
        )
    if is_real_env_file(file_name):
        for number, line in enumerate(text.splitlines(), start=1):
            m = ENV_LINE.match(line)
            if not m or not SENSITIVE_NAME.search(m.group(1)):
                continue
            value = m.group(2).split(" #", 1)[0].strip().strip("'\"")
            if len(value) >= 16 and " " not in value and mixed(value):
                if not is_placeholder(value):
                    found.append((f"value of {m.group(1)}", number, mask(value)))
    return found


def git_ignored(path):
    folder = os.path.dirname(path)
    while folder and not os.path.isdir(folder):
        parent = os.path.dirname(folder)
        if parent == folder:
            return False
        folder = parent
    try:
        result = subprocess.run(
            ["git", "-C", folder, "check-ignore", "-q", path],
            capture_output=True,
            timeout=5,
        )
        return result.returncode == 0
    except Exception:
        return False


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    tool_input = data.get("tool_input") or {}
    path = str(tool_input.get("file_path") or "").replace("\\", "/")
    text = tool_input.get("content")
    if text is None:
        text = tool_input.get("new_string")
    if not path or not isinstance(text, str) or not text:
        return
    name = path.rsplit("/", 1)[-1]
    found = find_secrets(text, name)
    if not found or git_ignored(path):
        return
    listed = "; ".join(
        f"{label} at line {line} ({shown})" for label, line, shown in found[:5]
    )
    reason = (
        f"secret-guard blocked this write to {name}: {listed}. "
        "Real secrets do not go in files git tracks. Read the value from an "
        "environment variable in code, keep the real value in a .env that "
        ".gitignore lists, and use a placeholder such as your-key-here in "
        ".env.example. If this is a false positive, tell Gurpreet and let him "
        "decide; do not rewrite the value to slip past this check."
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
    except Exception as exc:  # fail open: a broken guard must not block work
        sys.stderr.write(f"secret-guard skipped: {exc}\n")
    sys.exit(0)
