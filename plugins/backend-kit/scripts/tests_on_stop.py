"""tests-on-stop: optional Stop hook (backend-kit). Off by default.

When Claude finishes a turn, runs the tests related to the files that changed.

Turn it on per project with an environment variable, for example in
.claude/settings.json:  {"env": {"GK_TESTS_ON_STOP": "1"}}

  GK_TESTS_ON_STOP=1     run related tests and show the result to the user
  GK_TESTS_ON_STOP=fix   same, and on failure hand the output back to Claude
                         once so it keeps working on the fix
  (unset)                do nothing

Changed files come from `git status` (read-only). GK_CHANGED_FILES, a list
separated by the OS path separator, overrides that for projects without git.

Input: hook JSON on stdin. Output: JSON on stdout, or nothing. Always exits 0.
"""

import json
import os
import re
import shutil
import subprocess
import sys

MODE = os.environ.get("GK_TESTS_ON_STOP", "").strip().lower()
SKIP_FOLDERS = {".venv", "venv", "env", "node_modules", ".git", "__pycache__", "dist"}
JS = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs")
TEST_TIMEOUT = 170
MAX_OUTPUT = 2500


def changed_files(root):
    override = os.environ.get("GK_CHANGED_FILES")
    if override:
        names = [name for name in override.split(os.pathsep) if name]
    else:
        try:
            result = subprocess.run(
                # -uall lists files inside new folders one by one, not just "app/"
                ["git", "-C", root, "status", "--porcelain", "--untracked-files=all"],
                capture_output=True,
                timeout=15,
            )
        except (OSError, subprocess.SubprocessError):
            return []
        if result.returncode != 0:
            return []
        names = []
        for line in result.stdout.decode("utf-8", errors="replace").splitlines():
            name = line[3:].split(" -> ")[-1].strip().strip('"')
            if name:
                names.append(name)
    paths = [os.path.normpath(os.path.join(root, name)) for name in names]
    return [path for path in paths if os.path.isfile(path)]


def is_python_test(name):
    return bool(re.match(r"^(test_.+|.+_test)\.py$", name))


def related_python_tests(root, changed):
    """Changed test files, plus test_<name>.py / <name>_test.py for changed modules."""
    wanted, tests = set(), set()
    for path in changed:
        name = os.path.basename(path)
        if not name.endswith(".py"):
            continue
        if is_python_test(name):
            tests.add(path)
        else:
            stem = name[:-3]
            wanted.update({f"test_{stem}.py", f"{stem}_test.py"})
    if wanted:
        for folder, subfolders, files in os.walk(root):
            subfolders[:] = [s for s in subfolders if s not in SKIP_FOLDERS]
            tests.update(os.path.join(folder, f) for f in files if f in wanted)
    return sorted(tests)


def project_python(root):
    for venv in (".venv", "venv"):
        for sub, name in (("Scripts", "python.exe"), ("bin", "python")):
            candidate = os.path.join(root, venv, sub, name)
            if os.path.isfile(candidate):
                return candidate
    return shutil.which("python") or sys.executable


def find_up(start, relative, stop):
    folder = start
    while True:
        if os.path.exists(os.path.join(folder, relative)):
            return folder
        parent = os.path.dirname(folder)
        if folder == stop or parent == folder:
            return None
        folder = parent


def build_runs(root, changed):
    """Return a list of (label, command, working folder)."""
    runs = []
    tests = related_python_tests(root, changed)
    if tests:
        command = [project_python(root), "-m", "pytest", "-q", *tests]
        runs.append((f"pytest, {len(tests)} file(s)", command, root))
    js_files = [path for path in changed if path.endswith(JS)]
    node = shutil.which("node")
    by_package = {}
    for path in js_files:
        package_dir = find_up(os.path.dirname(path), "package.json", root)
        if package_dir:
            by_package.setdefault(package_dir, []).append(path)
    for package_dir, files in by_package.items():
        if not node:
            break
        jest = os.path.join(package_dir, "node_modules", "jest", "bin", "jest.js")
        vitest = os.path.join(package_dir, "node_modules", "vitest", "vitest.mjs")
        if os.path.isfile(jest):
            command = [node, jest, "--findRelatedTests", *files, "--passWithNoTests"]
            runs.append(
                (f"jest, related to {len(files)} file(s)", command, package_dir)
            )
        elif os.path.isfile(vitest):
            command = [node, vitest, "related", *files, "--run", "--passWithNoTests"]
            runs.append(
                (f"vitest, related to {len(files)} file(s)", command, package_dir)
            )
    return runs


def main():
    if MODE not in ("1", "fix"):
        return
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    if data.get("stop_hook_active"):  # already continued once because of this hook
        return
    root = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    runs = build_runs(root, changed_files(root))
    if not runs:
        return
    passed, failures = [], []
    for label, command, folder in runs:
        try:
            result = subprocess.run(
                command, cwd=folder, capture_output=True, timeout=TEST_TIMEOUT
            )
        except subprocess.TimeoutExpired:
            failures.append(f"{label}: timed out after {TEST_TIMEOUT} seconds")
            continue
        except OSError as exc:
            failures.append(f"{label}: could not start ({exc})")
            continue
        output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
        if "No module named pytest" in output:
            continue  # pytest is not installed here; nothing to report
        if result.returncode == 0:
            passed.append(label)
        else:
            failures.append(f"{label}: failed\n{output.strip()[-MAX_OUTPUT:]}")
    if not passed and not failures:
        return
    if failures:
        text = "tests-on-stop: related tests failed.\n\n" + "\n\n".join(failures)
        if MODE == "fix":
            out = {"decision": "block", "reason": text}
        else:
            out = {"systemMessage": text}
    else:
        out = {
            "systemMessage": "tests-on-stop: related tests passed ("
            + "; ".join(passed)
            + ")"
        }
    sys.stdout.buffer.write(json.dumps(out).encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.stderr.write(f"tests-on-stop skipped: {exc}\n")
    sys.exit(0)
