"""lint-on-edit: PostToolUse hook for the Edit and Write tools (backend-kit).

After a file is edited, lints that one file and reports problems to Claude:
  .py            ruff check, and Black in check mode
  .js .ts etc.   the project's own linter, if package.json has a lint script

Does nothing when a tool is not installed. Never changes a file.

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
# name, word to find in the lint scripts, entry under node_modules, extra args
JS_LINTERS = [
    ("eslint", "eslint", "eslint/bin/eslint.js", []),
    ("biome", "biome", "@biomejs/biome/bin/biome", ["lint"]),
    ("oxlint", "oxlint", "oxlint/bin/oxlint", []),
]
SKIP_FOLDERS = {".venv", "venv", "env", "site-packages", "node_modules", "__pycache__"}
TOOL_TIMEOUT = 25
MAX_OUTPUT = 3000


def run(command, cwd):
    """Run a tool. Returns (exit code, combined output), or (None, '') if it cannot run."""
    try:
        result = subprocess.run(
            command, cwd=cwd, capture_output=True, timeout=TOOL_TIMEOUT
        )
    except (OSError, subprocess.SubprocessError):
        return None, ""
    output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
    return result.returncode, output.strip()


def cut(text):
    return text if len(text) <= MAX_OUTPUT else text[:MAX_OUTPUT] + "\n[output cut]"


def ancestors(folder, limit=8):
    for _ in range(limit):
        yield folder
        parent = os.path.dirname(folder)
        if parent == folder:
            return
        folder = parent


def venv_tool(start, name):
    """Find a tool inside the project's virtual environment, if there is one."""
    for folder in ancestors(start):
        for venv in (".venv", "venv"):
            for sub, suffix in (("Scripts", ".exe"), ("bin", "")):
                candidate = os.path.join(folder, venv, sub, name + suffix)
                if os.path.isfile(candidate):
                    return candidate
    return None


def lint_python(path):
    folder = os.path.dirname(path)
    name = os.path.basename(path)
    problems = []

    ruff = venv_tool(folder, "ruff") or shutil.which("ruff")
    if ruff:
        code, output = run([ruff, "check", path], folder)
        if code == 1 and output:
            problems.append(f"ruff check found problems in {name}:\n\n{cut(output)}")

    # Black does not run on Gurpreet's default Python, so try 3.14 first.
    candidates = []
    if shutil.which("py"):
        candidates.append(["py", "-3.14", "-m", "black"])
    for tool in (venv_tool(folder, "black"), shutil.which("black")):
        if tool:
            candidates.append([tool])
    for command in candidates:
        code, output = run([*command, "--check", "--quiet", path], folder)
        if code == 0:
            break
        if code == 1:  # 1 means "would reformat"; anything else means Black failed
            fix = " ".join(command) + f' "{path}"'
            problems.append(
                f"Black would reformat {name}. To format it, run: {fix}"
                + (f"\n\n{cut(output)}" if output else "")
            )
            break
    return problems


def find_up(start, relative):
    for folder in ancestors(start, limit=40):
        if os.path.exists(os.path.join(folder, relative)):
            return folder
    return None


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
    """True if this hook is the first to lint this edit (frontend-kit may also try)."""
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


def lint_javascript(path, tool_use_id):
    package_dir = find_up(os.path.dirname(path), "package.json")
    node = shutil.which("node")
    if not package_dir or not node:
        return []
    script_text = lint_script_text(package_dir)
    for name, word, entry, extra in JS_LINTERS:
        if word not in script_text:
            continue
        modules_home = find_up(package_dir, os.path.join("node_modules", entry))
        if not modules_home:
            continue
        if not claim(tool_use_id):
            return []
        script = os.path.join(modules_home, "node_modules", entry)
        code, output = run([node, script, *extra, path], package_dir)
        if code == 1 and output:
            shown = os.path.relpath(path, package_dir).replace("\\", "/")
            return [f"{name} found problems in {shown}:\n\n{cut(output)}"]
        return []
    return []


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    path = str((data.get("tool_input") or {}).get("file_path") or "")
    if not path or not os.path.isfile(path):
        return
    path = os.path.abspath(path)
    if SKIP_FOLDERS & set(path.replace("\\", "/").split("/")):
        return
    extension = os.path.splitext(path)[1].lower()
    if extension == ".py":
        problems = lint_python(path)
    elif extension in JS:
        problems = lint_javascript(path, data.get("tool_use_id"))
    else:
        return
    if not problems:
        return
    context = (
        "Lint results for the file just edited:\n\n"
        + "\n\n".join(problems)
        + "\n\nFix these before moving on."
    )
    out = {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": context,
        }
    }
    sys.stdout.buffer.write(json.dumps(out).encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # a missing or broken tool must never fail the session
        sys.stderr.write(f"lint-on-edit skipped: {exc}\n")
    sys.exit(0)
