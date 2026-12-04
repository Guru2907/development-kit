"""git-guard: PreToolUse hook for the Bash and PowerShell tools.

Denies git and gh commands that write (commit, push, checkout, ...), because
Gurpreet runs those himself. Read-only git passes through.

Input: hook JSON on stdin. Output: a deny decision as JSON on stdout, or nothing.
Always exits 0. Any internal error lets the command through.
"""

import json
import re
import sys

ALWAYS_BLOCKED = {
    "add",
    "commit",
    "push",
    "pull",
    "merge",
    "rebase",
    "reset",
    "checkout",
    "switch",
    "restore",
    "rm",
    "mv",
    "clean",
    "cherry-pick",
    "revert",
    "am",
}

# Never blocked, and exempt from the -f check (git grep -f reads a pattern file).
READ_ONLY = {
    "status",
    "diff",
    "log",
    "show",
    "blame",
    "grep",
    "ls-files",
    "ls-tree",
    "ls-remote",
    "rev-parse",
    "rev-list",
    "cat-file",
    "describe",
    "shortlog",
    "check-ignore",
    "check-attr",
    "merge-base",
    "name-rev",
    "for-each-ref",
    "show-ref",
    "diff-tree",
    "whatchanged",
    "count-objects",
    "var",
    "version",
    "help",
}

GIT_GLOBAL_VALUE_FLAGS = {
    "-C",
    "-c",
    "--git-dir",
    "--work-tree",
    "--namespace",
    "--super-prefix",
    "--config-env",
}

BRANCH_LIST_FLAGS = {"-l", "--list", "--show-current"}
BRANCH_VALUE_FLAGS = {
    "--contains",
    "--no-contains",
    "--merged",
    "--no-merged",
    "--points-at",
    "--sort",
    "--format",
}
BRANCH_WRITE_FLAGS = {
    "-d",
    "-D",
    "-m",
    "-M",
    "-c",
    "-C",
    "-f",
    "-u",
    "-t",
    "--delete",
    "--move",
    "--copy",
    "--force",
    "--track",
    "--no-track",
    "--set-upstream-to",
    "--unset-upstream",
    "--edit-description",
}

TAG_LIST_FLAGS = {"-l", "--list"}
TAG_VALUE_FLAGS = {
    "--contains",
    "--no-contains",
    "--merged",
    "--no-merged",
    "--points-at",
    "--sort",
    "--format",
}
TAG_WRITE_FLAGS = {
    "-a",
    "-s",
    "-u",
    "-f",
    "-d",
    "-m",
    "-F",
    "-e",
    "--annotate",
    "--sign",
    "--local-user",
    "--force",
    "--delete",
    "--message",
    "--file",
    "--edit",
}

WRAPPERS = {
    "sudo",
    "command",
    "exec",
    "time",
    "nice",
    "nohup",
    "winpty",
    "xargs",
    "call",
    "env",
}
SHELLS = {"bash", "sh", "zsh", "dash", "powershell", "pwsh", "cmd"}
SHELL_COMMAND_FLAGS = {"-c", "-lc", "-ic", "-command", "/c", "/k"}

GH_VALUE_FLAGS = {"-R", "--repo", "--hostname"}
GH_READ_GROUPS = {"status", "search", "browse", "help", "version", "completion"}
GH_READ_VERBS = {"view", "list", "status", "diff", "checks", "watch"}
GH_API_WRITE_FLAGS = {"-f", "-F", "--field", "--raw-field", "--input"}


def split_commands(text):
    """Split a shell line into simple commands, outside quotes."""
    parts, buf, quote = [], [], None
    for ch in text:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
            buf.append(ch)
        elif ch in ";|&\n(){}`":
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


def tokenize(segment):
    """Split one simple command into words, dropping the quotes."""
    out, buf, quote, quoted = [], [], None, False
    for ch in segment:
        if quote:
            if ch == quote:
                quote = None
            else:
                buf.append(ch)
        elif ch in "'\"":
            quote = ch
            quoted = True
        elif ch.isspace():
            if buf or quoted:
                out.append("".join(buf))
            buf, quoted = [], False
        else:
            buf.append(ch)
    if buf or quoted:
        out.append("".join(buf))
    return out


def exe_name(token):
    name = re.split(r"[\\/]", token)[-1].lower()
    return re.sub(r"\.(exe|cmd|bat)$", "", name)


def is_list_form(rest, list_flags, value_flags, write_flags):
    """True when a branch/tag command only lists."""
    write_letters = {f[1] for f in write_flags if len(f) == 2}
    positional, explicit_list, i = 0, False, 0
    while i < len(rest):
        tok = rest[i]
        if tok == "--":
            positional += len(rest) - i - 1
            break
        if tok.startswith("--"):
            base = tok.split("=", 1)[0]
            if base in write_flags:
                return False
            if base in list_flags:
                explicit_list = True
            if base in value_flags:
                explicit_list = True
                if "=" not in tok:
                    i += 1
        elif tok.startswith("-") and len(tok) > 1:
            if any(letter in write_letters for letter in tok[1:]):
                return False
            if tok in list_flags:
                explicit_list = True
        else:
            positional += 1
        i += 1
    return positional == 0 or explicit_list


def has_force_flag(rest):
    for tok in rest:
        if tok == "--":
            break
        if tok == "--amend" or tok.startswith("--force"):
            return True
        if re.fullmatch(r"-[A-Za-z]*f[A-Za-z]*", tok):
            return True
    return False


def check_git(args):
    """Return why this git command is blocked, or None."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in GIT_GLOBAL_VALUE_FLAGS else 1
    if i >= len(args):
        return None
    sub, rest = args[i].lower(), args[i + 1 :]
    if sub in READ_ONLY:
        return None
    if sub in ALWAYS_BLOCKED:
        return f"`git {sub}` is a git write"
    if has_force_flag(rest):
        return "it uses --force, -f or --amend"
    if sub == "branch":
        if not is_list_form(
            rest, BRANCH_LIST_FLAGS, BRANCH_VALUE_FLAGS, BRANCH_WRITE_FLAGS
        ):
            return "`git branch` here creates, deletes or changes a branch"
    elif sub == "tag":
        if not is_list_form(rest, TAG_LIST_FLAGS, TAG_VALUE_FLAGS, TAG_WRITE_FLAGS):
            return "`git tag` here creates or deletes a tag"
    elif sub == "stash":
        action = next((t for t in rest if not t.startswith("-")), None)
        if action not in ("list", "show"):
            return "`git stash` here changes the stash or the working tree"
    return None


def check_gh(args):
    """Return why this gh command is blocked, or None. Read-only allowlist."""
    words, i = [], 0
    while i < len(args):
        tok = args[i]
        if tok.startswith("-"):
            if tok in GH_VALUE_FLAGS:
                i += 1
        else:
            words.append(tok.lower())
        i += 1
    if not words:
        return None
    group = words[0]
    verb = words[1] if len(words) > 1 else None
    if group in GH_READ_GROUPS:
        return None
    if group == "api":
        for j, tok in enumerate(args):
            if tok in GH_API_WRITE_FLAGS:
                return "`gh api` with fields sends a write request"
            method = None
            if tok in ("-X", "--method") and j + 1 < len(args):
                method = args[j + 1]
            elif tok.startswith("--method="):
                method = tok.split("=", 1)[1]
            elif tok.startswith("-X") and len(tok) > 2:
                method = tok[2:]
            if method and method.upper() != "GET":
                return f"`gh api` with method {method.upper()} is a write"
        return None
    if group == "auth" and verb == "status":
        return None
    if verb is None or verb in GH_READ_VERBS:
        return None
    return f"`gh {group} {verb}` is not on the read-only list"


def check_segment(segment, depth):
    tokens = tokenize(segment)
    while tokens:
        first = tokens[0]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", first):
            tokens = tokens[1:]
        elif exe_name(first) in WRAPPERS:
            tokens = tokens[1:]
            while tokens and tokens[0].startswith("-"):
                tokens = tokens[1:]
        else:
            break
    if not tokens:
        return None
    name = exe_name(tokens[0])
    if name in SHELLS and depth < 3:
        for i, tok in enumerate(tokens[1:], start=1):
            if tok.lower() in SHELL_COMMAND_FLAGS:
                return check_command(" ".join(tokens[i + 1 :]), depth + 1)
        return None
    if name == "git":
        why = check_git(tokens[1:])
    elif name == "gh":
        why = check_gh(tokens[1:])
    else:
        why = None
    return (segment, why) if why else None


def check_command(command, depth=0):
    """Return (blocked command, reason) for the first blocked part, or None."""
    for segment in split_commands(command):
        hit = check_segment(segment, depth)
        if hit:
            return hit
    if depth < 3:
        # $(...) inside double quotes is not split above, so check it here.
        for inner in re.findall(r"\$\(([^()]*)\)", command):
            hit = check_command(inner, depth + 1)
            if hit:
                return hit
    return None


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    command = (data.get("tool_input") or {}).get("command") or ""
    hit = check_command(command)
    if not hit:
        return
    blocked, why = hit
    reason = (
        "Gurpreet runs git writes himself; here is the command to run: "
        f"{blocked}\n"
        f"Blocked because {why}. Do not retry it or work around it. "
        "Show him the command as text, then carry on with anything that "
        "does not depend on it."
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
        sys.stderr.write(f"git-guard skipped: {exc}\n")
    sys.exit(0)
