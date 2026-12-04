"""lint-on-edit: PostToolUse hook for the Edit and Write tools (frontend-kit).

After a .js/.jsx/.ts/.tsx/.css file is edited, lints that one file with the
project's own linter and reports any problems to Claude. Does nothing when the
project has no lint script, no local linter, or no Node.

Input: hook JSON on stdin. Output: additionalContext JSON on stdout, or nothing.
Always exits 0 and never blocks.
"""

import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

JS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
CSS = {".css"}
# name, word to find in the lint scripts, entry under node_modules, extra args, extensions
LINTERS = [
    ("eslint", "eslint", "eslint/bin/eslint.js", [], JS),
    ("biome", "biome", "@biomejs/biome/bin/biome", ["lint"], JS | CSS),
    ("oxlint", "oxlint", "oxlint/bin/oxlint", [], JS),
    ("stylelint", "stylelint", "stylelint/bin/stylelint.mjs", [], CSS),
]
LINT_TIMEOUT = 25
MAX_OUTPUT = 3000


def find_up(start, relative):
    """Return the nearest ancestor folder of start that contains relative."""
    folder = start
    while True:
        if os.path.exists(os.path.join(folder, relative)):
            return folder
        parent = os.path.dirname(folder)
        if parent == folder:
            return None
        folder = parent


def lint_script_text(package_dir):
    try:
        with open(
            os.path.join(package_dir, "package.json"), encoding="utf-8"
        ) as handle:
            scripts = json.load(handle).get("scripts", {})
    except (OSError, ValueError):
        return ""
    if not isinstance(scripts, dict) or "lint" not in scripts:
        return ""
    return " ".join(
        str(value) for name, value in scripts.items() if name.startswith("lint")
    )


def claim(tool_use_id):
    """True if this hook is the first to lint this edit (another kit may also try)."""
    if not tool_use_id:
        return True
    safe = "".join(c for c in str(tool_use_id) if c.isalnum() or c in "-_")
    folder = tempfile.gettempdir()
    for stale in glob.glob(os.path.join(folder, "gk-lint-*")):
        try:
            if time.time() - os.path.getmtime(stale) > 3600:
                os.remove(stale)
        except OSError:
            pass
    try:
        os.close(
            os.open(os.path.join(folder, f"gk-lint-{safe}"), os.O_CREAT | os.O_EXCL)
        )
        return True
    except FileExistsError:
        return False
    except OSError:
        return True


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    path = str((data.get("tool_input") or {}).get("file_path") or "")
    extension = os.path.splitext(path)[1].lower()
    if extension not in JS | CSS or not os.path.isfile(path):
        return
    path = os.path.abspath(path)
    package_dir = find_up(os.path.dirname(path), "package.json")
    if not package_dir:
        return
    script_text = lint_script_text(package_dir)
    node = shutil.which("node")
    if not script_text or not node:
        return
    for name, word, entry, extra, extensions in LINTERS:
        if extension not in extensions or word not in script_text:
            continue
        modules_home = find_up(package_dir, os.path.join("node_modules", entry))
        if not modules_home:
            continue
        if not claim(data.get("tool_use_id")):
            return
        result = subprocess.run(
            [node, os.path.join(modules_home, "node_modules", entry), *extra, path],
            cwd=package_dir,
            capture_output=True,
            timeout=LINT_TIMEOUT,
        )
        # Exit 1 means lint problems. Other codes mean the linter itself failed
        # (bad config, crash); that is not this edit's fault, so stay quiet.
        if result.returncode != 1:
            return
        output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
        output = output.strip()
        if not output:
            return
        if len(output) > MAX_OUTPUT:
            output = output[:MAX_OUTPUT] + "\n[output cut]"
        shown = os.path.relpath(path, package_dir).replace("\\", "/")
        context = (
            f"{name} found problems in {shown}, the file just edited:\n\n"
            f"{output}\n\nFix these before moving on."
        )
        out = {
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": context,
            }
        }
        sys.stdout.buffer.write(json.dumps(out).encode("utf-8"))
        return


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # a missing or broken tool must never fail the session
        sys.stderr.write(f"lint-on-edit skipped: {exc}\n")
    sys.exit(0)
