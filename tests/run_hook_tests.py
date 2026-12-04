"""Feed sample hook JSON to every hook script and check the result.

Run from anywhere:  python tests/run_hook_tests.py
Exits 1 if any case fails. Kits that are not built yet are skipped.

Fake secrets are built by joining pieces, so this file never contains a string
that secret-guard would block.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = []


def run_hook(script, payload, raw=None, env=None):
    """Run a hook script with JSON on stdin. Returns (exit code, stdout, stderr)."""
    data = raw if raw is not None else json.dumps(payload)
    proc = subprocess.run(
        [sys.executable, str(script)],
        input=data.encode("utf-8"),
        capture_output=True,
        timeout=120,
        env=env,
    )
    return proc.returncode, proc.stdout.decode("utf-8"), proc.stderr.decode("utf-8")


def decision(stdout):
    if not stdout.strip():
        return None
    return json.loads(stdout).get("hookSpecificOutput", {}).get("permissionDecision")


def record(kit, hook, case, passed, detail=""):
    RESULTS.append((kit, hook, case, passed, detail))


def expect_decision(kit, hook, script, case, payload, want):
    code, out, err = run_hook(script, payload)
    try:
        got = decision(out)
    except ValueError:
        got = "invalid JSON"
    passed = code == 0 and got == want
    record(
        kit, hook, case, passed, f"exit {code}, decision {got}, stderr {err.strip()!r}"
    )


def shell(command, tool="Bash"):
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": {"command": command},
    }


def write(path, content):
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Write",
        "tool_input": {"file_path": str(path), "content": content},
    }


def edit(path, new_string):
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Edit",
        "tool_input": {
            "file_path": str(path),
            "old_string": "x",
            "new_string": new_string,
        },
    }


def test_git_guard():
    script = ROOT / "plugins/core-kit/scripts/git_guard.py"
    if not script.exists():
        return
    deny = [
        ("git commit -m x", "Bash"),
        ("git add .", "Bash"),
        ("git push origin main", "Bash"),
        ("git -C repo commit -m x", "Bash"),
        ("git status && git push", "Bash"),
        ("git branch -D old", "Bash"),
        ("git branch feature", "Bash"),
        ("git checkout -b feature", "Bash"),
        ("git stash", "Bash"),
        ("git tag v0.1.0", "Bash"),
        ("git fetch --force", "Bash"),
        ('bash -c "git reset --hard HEAD~1"', "Bash"),
        ('echo "$(git push)"', "Bash"),
        ("gh pr create --title x --body y", "Bash"),
        ("gh pr merge 3", "Bash"),
        ("gh api -X DELETE repos/o/r", "Bash"),
        ('git add .; git commit -m "x"', "PowerShell"),
        ("git.exe commit -m x", "PowerShell"),
        ('& "C:\\Program Files\\Git\\cmd\\git.exe" add .', "PowerShell"),
    ]
    allow = [
        ("git status", "Bash"),
        ("git --no-pager diff", "Bash"),
        ("git --no-pager log --oneline -5", "Bash"),
        ("git show HEAD", "Bash"),
        ("git branch", "Bash"),
        ("git branch -a", "Bash"),
        ("git branch --show-current", "Bash"),
        ("git stash list", "Bash"),
        ("git tag -l", "Bash"),
        ("git fetch", "Bash"),
        ("git grep -f patterns.txt", "Bash"),
        ('echo "git commit is run by Gurpreet"', "Bash"),
        ('grep -r "git push" docs', "Bash"),
        ("gh pr view 3", "Bash"),
        ("gh pr list", "Bash"),
        ("gh auth status", "Bash"),
        ("npm test", "Bash"),
        ("git --no-pager status; npm run build", "PowerShell"),
        ("", "Bash"),
    ]
    for command, tool in deny:
        expect_decision(
            "core-kit",
            "git-guard",
            script,
            f"blocks ({tool}): {command}",
            shell(command, tool),
            "deny",
        )
    for command, tool in allow:
        expect_decision(
            "core-kit",
            "git-guard",
            script,
            f"allows ({tool}): {command}",
            shell(command, tool),
            None,
        )
    code, out, _ = run_hook(script, None, raw="not json")
    record(
        "core-kit",
        "git-guard",
        "bad input: exits 0, no output",
        code == 0 and not out.strip(),
    )
    _, out, _ = run_hook(script, shell("git commit -m x"))
    reason = json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]
    record(
        "core-kit",
        "git-guard",
        "message names Gurpreet and repeats the command",
        "Gurpreet runs git writes himself" in reason and "git commit -m x" in reason,
        reason,
    )


def test_secret_guard(tmp):
    script = ROOT / "plugins/core-kit/scripts/secret_guard.py"
    if not script.exists():
        return
    groq = "gsk" + "_" + "Zq8rT2mVx7Lp4Kd9Wn3Bf6Hj1Yc5Ua0Se"
    openai = "sk" + "-" + "proj-9fK2mQ7xT4vB8nL1cR6wZ3pH5jD0aYsE"
    aws = "AKIA" + "Q7M2XK4T9ZP1LW8B"
    github = "ghp" + "_" + "a8Kd2Lm9Qx4Tz7Vb1Nc6Rw3Py5Hj0SfUeG2i"
    telegram = "7123456789" + ":" + "AAH" + "k3Lm9Qx4Tz7Vb1Nc6Rw3Py5Hj0SfUe-_"
    private_key = "-----BEGIN " + "RSA PRIVATE KEY-----\nMIIEow...\n"
    remote_db = (
        "postgresql://app_owner:" + "nP4xQ9wLm2Zt" + "@ep-cool-123.aws.neon.tech/app"
    )
    deny = [
        (
            "fake Groq key in config.py",
            write(tmp / "src/config.py", f'GROQ_API_KEY = "{groq}"\n'),
        ),
        (
            "fake OpenAI-style key via Edit",
            edit(tmp / "src/llm.py", f'client = Client("{openai}")'),
        ),
        (
            "fake AWS key in README.md",
            write(tmp / "README.md", f"Use {aws} to log in.\n"),
        ),
        (
            "fake GitHub token in ci.yml",
            write(tmp / ".github/workflows/ci.yml", f"token: {github}\n"),
        ),
        ("fake Telegram bot token", write(tmp / "bot.py", f'TOKEN = "{telegram}"\n')),
        ("private key block", write(tmp / "deploy/key.pem", private_key)),
        (
            "remote database URL with password",
            write(tmp / "app/db.py", f'URL = "{remote_db}"\n'),
        ),
        (
            "real-looking value in .env (not ignored)",
            write(tmp / ".env", "JWT_SECRET=h7Kp2Lm9Qx4Tz7Vb1Nc6Rw3P\n"),
        ),
        (
            "real-looking key in .env.example",
            write(tmp / ".env.example", f"GROQ_API_KEY={groq}\n"),
        ),
    ]
    allow = [
        (
            ".env.example with placeholders",
            write(
                tmp / ".env.example",
                "GROQ_API_KEY=your-groq-key-here\nJWT_SECRET=change-me\nDATABASE_URL=postgresql://user:password@localhost:5432/app\n",
            ),
        ),
        (
            "code that reads the environment",
            write(
                tmp / "src/config.py",
                'import os\nGROQ_API_KEY = os.environ["GROQ_API_KEY"]\n',
            ),
        ),
        (
            "AWS documentation example key",
            write(tmp / "docs/aws.md", "AKIA" + "IOSFODNN7EXAMPLE\n"),
        ),
        (
            "local database URL",
            write(
                tmp / "app/db.py",
                'URL = "postgresql://postgres:postgres@localhost:5432/app"\n',
            ),
        ),
        (
            "database URL built from variables",
            write(
                tmp / "app/db.py",
                'URL = f"postgresql://{user}:{password}@{host}/app"\n',
            ),
        ),
        (
            "ordinary code edit",
            edit(tmp / "src/app.py", "def add(a, b):\n    return a + b\n"),
        ),
        (
            "word that only looks like a key prefix",
            write(
                tmp / "notes.md",
                "The task-management-and-risk-register-overview page.\n",
            ),
        ),
    ]
    for case, payload in deny:
        expect_decision(
            "core-kit", "secret-guard", script, f"blocks: {case}", payload, "deny"
        )
    for case, payload in allow:
        expect_decision(
            "core-kit", "secret-guard", script, f"allows: {case}", payload, None
        )
    code, out, _ = run_hook(script, None, raw="not json")
    record(
        "core-kit",
        "secret-guard",
        "bad input: exits 0, no output",
        code == 0 and not out.strip(),
    )
    _, out, _ = run_hook(script, write(tmp / "src/config.py", f'KEY = "{groq}"\n'))
    record(
        "core-kit",
        "secret-guard",
        "message does not repeat the full secret",
        groq not in out,
        out,
    )


def test_progress_context(tmp):
    script = ROOT / "plugins/core-kit/scripts/progress_context.py"
    if not script.exists():
        return
    project = tmp / "with-progress"
    (project / "docs").mkdir(parents=True)
    (project / "docs/PROGRESS.md").write_text(
        "# Progress log\n\n## 2026-01-01 - First\n- old work\n\n## 2026-01-02 - Second\n- new work\n- next: tests\n",
        encoding="utf-8",
    )
    code, out, _ = run_hook(
        script,
        {"hook_event_name": "SessionStart", "source": "startup", "cwd": str(project)},
    )
    record(
        "core-kit",
        "progress-context",
        "prints only the last entry",
        code == 0 and "Second" in out and "new work" in out and "old work" not in out,
        out,
    )
    empty = tmp / "no-progress"
    empty.mkdir()
    code, out, _ = run_hook(
        script,
        {"hook_event_name": "SessionStart", "source": "startup", "cwd": str(empty)},
    )
    record(
        "core-kit",
        "progress-context",
        "no PROGRESS.md: exits 0, no output",
        code == 0 and not out.strip(),
        out,
    )
    code, out, _ = run_hook(script, None, raw="")
    record("core-kit", "progress-context", "empty input: exits 0", code == 0)


def post_edit(path, tool_use_id=None):
    payload = {
        "hook_event_name": "PostToolUse",
        "tool_name": "Edit",
        "tool_input": {"file_path": str(path)},
    }
    if tool_use_id:
        payload["tool_use_id"] = tool_use_id
    return payload


def added_context(stdout):
    if not stdout.strip():
        return None
    return json.loads(stdout).get("hookSpecificOutput", {}).get("additionalContext")


def expect_silent(kit, hook, script, case, payload=None, raw=None, env=None):
    code, out, err = run_hook(script, payload, raw=raw, env=env)
    record(
        kit,
        hook,
        case,
        code == 0 and not out.strip(),
        f"exit {code}, stdout {out!r}, stderr {err!r}",
    )


def make_js_project(folder, scripts, eslint_exit=None):
    """A tiny Node project. With eslint_exit, add a stub ESLint that exits with it."""
    (folder / "src").mkdir(parents=True)
    (folder / "package.json").write_text(
        json.dumps({"name": "demo", "scripts": scripts}), encoding="utf-8"
    )
    (folder / "src/App.jsx").write_text(
        "export default function App() { return null }\n", encoding="utf-8"
    )
    (folder / "src/index.css").write_text("body { margin: 0 }\n", encoding="utf-8")
    (folder / "README.md").write_text("# demo\n", encoding="utf-8")
    if eslint_exit is not None:
        stub = folder / "node_modules/eslint/bin/eslint.js"
        stub.parent.mkdir(parents=True)
        stub.write_text(
            "console.log(\"  1:1  error  'x' is not defined  no-undef\");\n"
            f"process.exit({eslint_exit});\n",
            encoding="utf-8",
        )
    return folder


def js_lint_cases(kit, script, tmp):
    """Cases shared by the frontend-kit and backend-kit lint hooks."""
    hook = "lint-on-edit"
    loose = tmp / f"{kit}-loose"
    loose.mkdir()
    (loose / "a.js").write_text("x\n", encoding="utf-8")
    expect_silent(
        kit, hook, script, "no package.json: silent", post_edit(loose / "a.js")
    )
    project = make_js_project(tmp / f"{kit}-noscript", {"dev": "vite"})
    expect_silent(
        kit, hook, script, "no lint script: silent", post_edit(project / "src/App.jsx")
    )
    project = make_js_project(tmp / f"{kit}-nolinter", {"lint": "eslint ."})
    expect_silent(
        kit,
        hook,
        script,
        "lint script but linter not installed: silent",
        post_edit(project / "src/App.jsx"),
    )
    project = make_js_project(tmp / f"{kit}-failing", {"lint": "eslint ."}, 1)
    edit_id = f"{kit}-test-{uuid.uuid4().hex}"  # unique, so reruns do not collide
    code, out, err = run_hook(script, post_edit(project / "src/App.jsx", edit_id))
    context = added_context(out) or ""
    record(
        kit,
        hook,
        "linter finds problems: reported to Claude, exit 0",
        code == 0 and "no-undef" in context and "src/App.jsx" in context,
        f"exit {code}, stdout {out!r}, stderr {err!r}",
    )
    expect_silent(
        kit,
        hook,
        script,
        "same edit seen a second time (two kits installed): silent",
        post_edit(project / "src/App.jsx", edit_id),
    )
    expect_silent(
        kit,
        hook,
        script,
        "CSS file in an ESLint-only project: silent",
        post_edit(project / "src/index.css"),
    )
    expect_silent(
        kit,
        hook,
        script,
        "file type that is not linted (.md): silent",
        post_edit(project / "README.md"),
    )
    project = make_js_project(tmp / f"{kit}-clean", {"lint": "eslint ."}, 0)
    expect_silent(
        kit, hook, script, "linter passes: silent", post_edit(project / "src/App.jsx")
    )
    project = make_js_project(tmp / f"{kit}-crash", {"lint": "eslint ."}, 2)
    expect_silent(
        kit,
        hook,
        script,
        "linter itself crashes (exit 2): silent",
        post_edit(project / "src/App.jsx"),
    )
    expect_silent(kit, hook, script, "bad input: exits 0, no output", raw="not json")


def test_frontend_lint(tmp):
    script = ROOT / "plugins/frontend-kit/scripts/lint_on_edit.py"
    if script.exists():
        js_lint_cases("frontend-kit", script, tmp)


def bare_env(tmp, *extra_dirs, **variables):
    """An environment whose PATH holds only the given folders, so py, ruff, black
    and node are not found unless a test puts a stub there."""
    empty = tmp / "empty-path"
    empty.mkdir(exist_ok=True)
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join([str(empty), *map(str, extra_dirs)])
    env.update(variables)
    return env


def make_stub_tool(folder, name, message, exit_code):
    """A fake command-line tool that prints a message and exits with a code."""
    folder.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        (folder / f"{name}.cmd").write_text(
            f"@echo off\r\necho {message}\r\nexit /b {exit_code}\r\n", encoding="utf-8"
        )
    else:
        stub = folder / name
        stub.write_text(
            f"#!/bin/sh\necho '{message}'\nexit {exit_code}\n", encoding="utf-8"
        )
        stub.chmod(0o755)
    return folder


def works(command):
    try:
        return subprocess.run(command, capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def test_backend_lint(tmp):
    kit, hook = "backend-kit", "lint-on-edit"
    script = ROOT / "plugins/backend-kit/scripts/lint_on_edit.py"
    if not script.exists():
        return
    project = tmp / "py-project"
    (project / "app").mkdir(parents=True)
    (project / ".venv/Lib").mkdir(parents=True)
    clean = project / "app/clean.py"
    clean.write_text("x = 1\n", encoding="utf-8")
    messy = project / "app/messy.py"
    messy.write_text("import os\nx = {  'a':1 }\n", encoding="utf-8")
    in_venv = project / ".venv/Lib/messy.py"
    in_venv.write_text("x = {  'a':1 }\n", encoding="utf-8")

    expect_silent(
        kit,
        hook,
        script,
        "Python file, no ruff or Black on PATH: silent",
        post_edit(messy),
        env=bare_env(tmp),
    )
    stubs = make_stub_tool(
        tmp / "stub-ruff", "ruff", "messy.py:1:8: F401 os imported but unused", 1
    )
    code, out, err = run_hook(script, post_edit(messy), env=bare_env(tmp, stubs))
    record(
        kit,
        hook,
        "ruff finds a problem: reported to Claude, exit 0",
        code == 0 and "F401" in (added_context(out) or ""),
        f"exit {code}, stdout {out!r}, stderr {err!r}",
    )
    if works(["py", "-3.14", "-m", "black", "--version"]):
        code, out, err = run_hook(script, post_edit(messy))
        record(
            kit,
            hook,
            "Black (py -3.14) would reformat: reported to Claude, exit 0",
            code == 0 and "Black would reformat" in (added_context(out) or ""),
            f"exit {code}, stdout {out!r}, stderr {err!r}",
        )
        if not shutil.which("ruff"):
            expect_silent(
                kit,
                hook,
                script,
                "well-formatted Python file: silent",
                post_edit(clean),
            )
        expect_silent(
            kit, hook, script, "file inside .venv: silent", post_edit(in_venv)
        )
        before = messy.read_text(encoding="utf-8")
        run_hook(script, post_edit(messy))
        record(
            kit,
            hook,
            "never changes the file it checks",
            messy.read_text(encoding="utf-8") == before,
        )
    else:
        record(kit, hook, "Black cases", None, "py -3.14 -m black is not available")
    js_lint_cases(kit, script, tmp)


def as_agent(payload, agent_type):
    return {**payload, "agent_type": agent_type} if agent_type else payload


def test_test_writer_guard(tmp):
    kit, hook = "backend-kit", "test-writer-guard"
    script = ROOT / "plugins/backend-kit/scripts/test_writer_guard.py"
    if not script.exists():
        return
    cases = [
        ("backend-kit:test-writer", "app/services/users.py", "deny"),
        ("test-writer", "src/routes/users.js", "deny"),
        ("backend-kit:test-writer", "alembic/versions/001_init.py", "deny"),
        ("backend-kit:test-writer", "tests/test_users.py", None),
        ("backend-kit:test-writer", "tests/conftest.py", None),
        ("backend-kit:test-writer", "tests/fixtures/users.json", None),
        ("backend-kit:test-writer", "app/users_test.py", None),
        ("backend-kit:test-writer", "src/routes/users.test.ts", None),
        ("backend-kit:test-writer", "src/__tests__/users.js", None),
        (None, "app/services/users.py", None),
        ("core-kit:code-reviewer", "app/services/users.py", None),
        ("general-purpose", "app/services/users.py", None),
    ]
    for agent, relative, want in cases:
        who = agent or "main session"
        verb = "blocks" if want else "allows"
        expect_decision(
            kit,
            hook,
            script,
            f"{verb}: {who} editing {relative}",
            as_agent(write(tmp / relative, "x = 1\n"), agent),
            want,
        )
    expect_silent(kit, hook, script, "bad input: exits 0, no output", raw="not json")


def test_tests_on_stop(tmp):
    kit, hook = "backend-kit", "tests-on-stop"
    script = ROOT / "plugins/backend-kit/scripts/tests_on_stop.py"
    if not script.exists():
        return
    project = tmp / "stop-project"
    (project / "app").mkdir(parents=True)
    (project / "tests").mkdir()
    module = project / "app/calc.py"
    module.write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    (project / "tests/test_calc.py").write_text(
        "import sys, pathlib\n"
        "sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))\n"
        "from app.calc import add\n\n\n"
        "def test_add():\n    assert add(2, 2) == 4\n",
        encoding="utf-8",
    )
    stop = {"hook_event_name": "Stop", "cwd": str(project), "stop_hook_active": False}
    env = dict(os.environ)
    env.pop("GK_TESTS_ON_STOP", None)
    expect_silent(
        kit, hook, script, "GK_TESTS_ON_STOP not set: does nothing", stop, env=env
    )
    on = {**env, "GK_TESTS_ON_STOP": "1"}
    expect_silent(
        kit,
        hook,
        script,
        "turned on, but already continued once: does nothing",
        {**stop, "stop_hook_active": True},
        env={**on, "GK_CHANGED_FILES": str(module)},
    )
    expect_silent(
        kit, hook, script, "turned on, no changed files: does nothing", stop, env=on
    )
    python = shutil.which("python") or sys.executable
    if not works([python, "-c", "import pytest"]):
        expect_silent(
            kit,
            hook,
            script,
            "turned on, changed file, pytest not installed: does nothing",
            stop,
            env={**on, "GK_CHANGED_FILES": str(module)},
        )
        record(
            kit,
            hook,
            "runs related tests and reports pass or fail",
            None,
            f"pytest is not installed for {python}",
        )
        return
    code, out, _ = run_hook(script, stop, env={**on, "GK_CHANGED_FILES": str(module)})
    message = json.loads(out).get("systemMessage", "") if out.strip() else ""
    record(
        kit,
        hook,
        "mode 1, related test fails: shown to the user, exit 0",
        code == 0 and "failed" in message,
        out,
    )
    code, out, _ = run_hook(
        script,
        stop,
        env={**on, "GK_TESTS_ON_STOP": "fix", "GK_CHANGED_FILES": str(module)},
    )
    record(
        kit,
        hook,
        "mode fix, related test fails: handed back to Claude",
        code == 0 and out.strip() and json.loads(out).get("decision") == "block",
        out,
    )
    module.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    code, out, _ = run_hook(script, stop, env={**on, "GK_CHANGED_FILES": str(module)})
    message = json.loads(out).get("systemMessage", "") if out.strip() else ""
    record(kit, hook, "mode 1, related test passes: says so", "passed" in message, out)


def make_hackathon_project(folder, plan_text=None):
    """A project folder, with docs/HACKATHON.md when plan_text is given."""
    (folder / "src").mkdir(parents=True)
    (folder / "docs").mkdir()
    if plan_text is not None:
        (folder / "docs/HACKATHON.md").write_text(plan_text, encoding="utf-8")
    return folder


def test_freeze_warn(tmp):
    kit, hook = "hackathon-kit", "freeze-warn"
    script = ROOT / "plugins/hackathon-kit/scripts/freeze_warn.py"
    if not script.exists():
        return
    freeze = "2026-12-06T18:00:00+05:30"
    before = {**os.environ, "GK_NOW": "2026-12-06T17:59:00+05:30"}
    after = {**os.environ, "GK_NOW": "2026-12-06T19:30:00+05:30"}
    plan = f"# Hackathon\n\n## Timeline\n\nFREEZE_AT: {freeze}\n\n## Features\n"

    def code_edit(project):
        return {**edit(project / "src/app.py", "x = 1\n"), "cwd": str(project)}

    project = make_hackathon_project(tmp / "hack-none")
    expect_silent(
        kit, hook, script, "no docs/HACKATHON.md: silent", code_edit(project), env=after
    )
    project = make_hackathon_project(tmp / "hack-noline", "# Hackathon\n\nNo time.\n")
    expect_silent(
        kit,
        hook,
        script,
        "HACKATHON.md without FREEZE_AT: silent",
        code_edit(project),
        env=after,
    )
    project = make_hackathon_project(
        tmp / "hack-todo", "# Hackathon\n\nFREEZE_AT: TODO ask the organisers\n"
    )
    expect_silent(
        kit,
        hook,
        script,
        "FREEZE_AT that is not a time: silent",
        code_edit(project),
        env=after,
    )
    project = make_hackathon_project(tmp / "hack-live", plan)
    expect_silent(
        kit,
        hook,
        script,
        "one minute before the freeze: silent",
        code_edit(project),
        env=before,
    )
    code, out, err = run_hook(script, code_edit(project), env=after)
    try:
        data = json.loads(out) if out.strip() else {}
    except ValueError:
        data = {"invalid": True}
    specific = data.get("hookSpecificOutput", {})
    record(
        kit,
        hook,
        "after the freeze: warns the user and Claude, does not block, exit 0",
        code == 0
        and "Bug fixes only" in data.get("systemMessage", "")
        and "only bug fixes are allowed" in specific.get("additionalContext", "")
        and specific.get("hookEventName") == "PreToolUse"
        and "permissionDecision" not in specific
        and "decision" not in data,
        f"exit {code}, stdout {out!r}, stderr {err!r}",
    )
    expect_silent(
        kit,
        hook,
        script,
        "after the freeze, editing docs/HACKATHON.md itself: silent",
        {
            **write(project / "docs/HACKATHON.md", plan + "\nnote\n"),
            "cwd": str(project),
        },
        env=after,
    )
    expect_silent(
        kit,
        hook,
        script,
        "after the freeze, editing another file under docs/: silent",
        {**write(project / "docs/PITCH.md", "# Pitch\n"), "cwd": str(project)},
        env=after,
    )
    project = make_hackathon_project(
        tmp / "hack-bullet", "# Hackathon\n\n- **FREEZE_AT**: `2026-12-06T12:30:00Z`\n"
    )
    code, out, _ = run_hook(script, code_edit(project), env=after)
    record(
        kit,
        hook,
        "FREEZE_AT written as a bold bullet with a Z time: still read",
        code == 0 and "Bug fixes only" in out,
        out,
    )
    expect_silent(kit, hook, script, "bad input: exits 0, no output", raw="not json")


def main():
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        test_git_guard()
        test_secret_guard(tmp)
        test_progress_context(tmp)
        test_frontend_lint(tmp)
        test_backend_lint(tmp)
        test_test_writer_guard(tmp)
        test_tests_on_stop(tmp)
        test_freeze_warn(tmp)
    failed = [r for r in RESULTS if r[3] is False or (r[3] is not None and not r[3])]
    skipped = [r for r in RESULTS if r[3] is None]
    for kit, hook, case, passed, detail in RESULTS:
        status = "SKIP" if passed is None else ("PASS" if passed else "FAIL")
        print(f"{status}  {kit} / {hook} / {case}")
        if status != "PASS" and detail:
            print(f"      {detail}")
    done = len(RESULTS) - len(failed) - len(skipped)
    print(
        f"\n{done} passed, {len(failed)} failed, {len(skipped)} skipped, "
        f"{len(RESULTS)} total"
    )
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
