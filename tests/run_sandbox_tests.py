"""Run the hooks against real projects with real tools (ESLint, Ruff, Black, pytest).

Usage: python tests/run_sandbox_tests.py [<sandbox folder>]

The sandbox folder (default: ../kit-sandbox next to this repo) must hold:
  vite-app/     a Vite + React app with ESLint installed and a "lint" script,
                with `git init` run in it
  fastapi-app/  a FastAPI app with a .venv holding pytest and ruff, tests in
                tests/, .env listed in .gitignore, with `git init` run in it

docs/TESTING.md says how to build both. Files this script adds are removed
again, and the one file it changes (app/calc.py) is put back.
Exits 1 if any case fails. A missing sandbox is a skip, not a failure.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

import run_hook_tests as base

ROOT = base.ROOT
FRONTEND_LINT = ROOT / "plugins/frontend-kit/scripts/lint_on_edit.py"
BACKEND_LINT = ROOT / "plugins/backend-kit/scripts/lint_on_edit.py"
SECRET_GUARD = ROOT / "plugins/core-kit/scripts/secret_guard.py"
TESTS_ON_STOP = ROOT / "plugins/backend-kit/scripts/tests_on_stop.py"
DETECT_STACK = ROOT / "plugins/core-kit/skills/init/scripts/detect_stack.py"


def fake_key():
    return "gsk" + "_" + "Zq8rT2mVx7Lp4Kd9Wn3Bf6Hj1Yc5Ua0Se"


def lint(script, path, edit_id=None):
    """Run a lint hook on a file. Returns (exit code, text handed to Claude)."""
    payload = base.post_edit(path, edit_id or uuid.uuid4().hex)
    code, out, _ = base.run_hook(script, payload)
    try:
        return code, base.added_context(out) or ""
    except ValueError:
        return code, f"invalid JSON: {out!r}"


def test_secret_guard(vite, fastapi):
    kit, hook = "core-kit", "secret-guard (real git repo)"
    line = "GROQ_API_KEY=" + fake_key() + "\n"
    base.expect_decision(
        kit,
        hook,
        SECRET_GUARD,
        "fake key into .env that .gitignore lists: allowed",
        base.write(fastapi / ".env", line),
        None,
    )
    base.expect_decision(
        kit,
        hook,
        SECRET_GUARD,
        "fake key into .env.local that .gitignore does not list: denied",
        base.write(vite / ".env.local", line),
        "deny",
    )
    base.expect_decision(
        kit,
        hook,
        SECRET_GUARD,
        "fake key into app/settings.py: denied",
        base.write(fastapi / "app/settings.py", 'KEY = "' + fake_key() + '"\n'),
        "deny",
    )


def test_frontend_lint(vite):
    kit, hook = "frontend-kit", "lint-on-edit (real ESLint)"
    broken = vite / "src/Broken.jsx"
    broken.write_text(
        "export default function Broken() {\n  return missingThing;\n}\n",
        encoding="utf-8",
    )
    try:
        code, text = lint(FRONTEND_LINT, broken)
        base.record(
            kit,
            hook,
            "file with an undefined variable: ESLint's no-undef reaches Claude",
            code == 0 and "no-undef" in text,
            text,
        )
        code, text = lint(FRONTEND_LINT, vite / "src/App.jsx")
        base.record(kit, hook, "clean file: silent", code == 0 and not text, text)
        code, text = lint(FRONTEND_LINT, vite / "src/main.jsx")
        base.record(
            kit, hook, "clean file that imports a component: silent", not text, text
        )
        edit_id = uuid.uuid4().hex
        _, first = lint(FRONTEND_LINT, broken, edit_id)
        _, second = lint(BACKEND_LINT, broken, edit_id)
        base.record(
            "frontend-kit + backend-kit",
            "lint-on-edit (real ESLint)",
            "both kits see the same edit: only the first one reports",
            "no-undef" in first and not second,
            f"first {first!r}, second {second!r}",
        )
        code, text = lint(BACKEND_LINT, broken)
        base.record(
            "backend-kit",
            "lint-on-edit (real ESLint)",
            "backend-kit alone on a .jsx file: no-undef reaches Claude",
            code == 0 and "no-undef" in text,
            text,
        )
    finally:
        broken.unlink(missing_ok=True)


def test_backend_lint(fastapi):
    kit, hook = "backend-kit", "lint-on-edit (real Ruff and Black)"
    unused = fastapi / "app/unused_import.py"
    ugly = fastapi / "app/ugly.py"
    unused.write_text("import os\n", encoding="utf-8")
    ugly.write_text("x = {  'a':1 }\n", encoding="utf-8")
    try:
        code, text = lint(BACKEND_LINT, unused)
        base.record(
            kit,
            hook,
            "unused import: Ruff's F401 reaches Claude",
            code == 0 and "F401" in text,
            text,
        )
        code, text = lint(BACKEND_LINT, ugly)
        base.record(
            kit,
            hook,
            "badly formatted file: Black's finding reaches Claude",
            code == 0 and "black" in text.lower(),
            text,
        )
        code, text = lint(BACKEND_LINT, fastapi / "app/calc.py")
        base.record(kit, hook, "clean file: silent", code == 0 and not text, text)
        code, text = lint(BACKEND_LINT, fastapi / ".venv/Lib/site-packages/six.py")
        base.record(kit, hook, "file inside .venv: silent", code == 0 and not text)
    finally:
        unused.unlink(missing_ok=True)
        ugly.unlink(missing_ok=True)


def stop(script_env, fastapi):
    payload = {
        "hook_event_name": "Stop",
        "cwd": str(fastapi),
        "stop_hook_active": False,
    }
    code, out, _ = base.run_hook(TESTS_ON_STOP, payload, env=script_env)
    return code, (json.loads(out) if out.strip() else {})


def test_tests_on_stop(fastapi):
    kit, hook = "backend-kit", "tests-on-stop (real pytest, files from git status)"
    env = dict(os.environ)
    env.pop("GK_CHANGED_FILES", None)
    env.pop("GK_TESTS_ON_STOP", None)
    code, out = stop(env, fastapi)
    base.record(kit, hook, "GK_TESTS_ON_STOP not set: does nothing", not out, str(out))
    calc = fastapi / "app/calc.py"
    original = calc.read_text(encoding="utf-8")
    try:
        code, out = stop({**env, "GK_TESTS_ON_STOP": "1"}, fastapi)
        message = out.get("systemMessage", "")
        base.record(
            kit,
            hook,
            "mode 1, tests pass: says so, using the project's .venv",
            code == 0 and "passed" in message,
            str(out),
        )
        calc.write_text(original.replace("a + b", "a - b"), encoding="utf-8")
        code, out = stop({**env, "GK_TESTS_ON_STOP": "1"}, fastapi)
        message = out.get("systemMessage", "")
        base.record(
            kit,
            hook,
            "mode 1, a test fails: shown to the user with pytest's output",
            code == 0 and "failed" in message and "test_add" in message,
            str(out),
        )
        code, out = stop({**env, "GK_TESTS_ON_STOP": "fix"}, fastapi)
        base.record(
            kit,
            hook,
            "mode fix, a test fails: handed back to Claude",
            code == 0 and out.get("decision") == "block",
            str(out),
        )
    finally:
        calc.write_text(original, encoding="utf-8")


def detect(script, project, plugin_root):
    result = subprocess.run(
        [sys.executable, str(script), str(project), str(plugin_root)],
        capture_output=True,
        timeout=60,
    )
    return json.loads(result.stdout.decode("utf-8"))


def test_detect_stack(vite, fastapi, tmp):
    kit, hook = "core-kit", "init / detect_stack.py"
    core = ROOT / "plugins/core-kit"
    found = detect(DETECT_STACK, vite, core)
    node = found["node"][0] if found["node"] else {}
    base.record(
        kit,
        hook,
        "Vite app: finds React, Vite, ESLint and the lint script",
        {"react", "vite", "eslint"} <= set(node.get("frontend", []))
        and "lint" in node.get("scripts", {}),
        json.dumps(found),
    )
    found = detect(DETECT_STACK, fastapi, core)
    python = found["python"][0] if found["python"] else {}
    base.record(
        kit,
        hook,
        "FastAPI app: finds fastapi, pytest and the tests folder",
        {"fastapi", "pytest"} <= set(python.get("packages", []))
        and python.get("tests_dir") is True,
        json.dumps(found),
    )
    want = {"frontend", "backend_python", "backend_node"}
    base.record(
        kit,
        hook,
        "kits side by side (this repo): finds the other kits' templates",
        set(found["kit_templates"]) == want,
        json.dumps(found["kit_templates"]),
    )
    cache = tmp / "cache/development-kit"
    for name in ("core-kit", "frontend-kit", "backend-kit"):
        shutil.copytree(ROOT / "plugins" / name, cache / name / "0.1.0")
    cached_core = cache / "core-kit/0.1.0"
    found = detect(
        cached_core / "skills/init/scripts/detect_stack.py", fastapi, cached_core
    )
    templates = found["kit_templates"]
    base.record(
        kit,
        hook,
        "kits in a cache layout (<kit>/<version>/): finds the other kits' templates",
        set(templates) == want and all("0.1.0" in path for path in templates.values()),
        json.dumps(templates),
    )
    alone = tmp / "alone/core-kit/0.1.0"
    shutil.copytree(core, alone)
    found = detect(alone / "skills/init/scripts/detect_stack.py", fastapi, alone)
    base.record(
        kit,
        hook,
        "core-kit installed alone: no other templates, no error",
        found["kit_templates"] == {},
        json.dumps(found["kit_templates"]),
    )


def main():
    default = ROOT.parent / "kit-sandbox"
    sandbox = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default
    vite, fastapi = sandbox / "vite-app", sandbox / "fastapi-app"
    if not (vite / "node_modules/eslint").is_dir() or not (fastapi / ".venv").is_dir():
        print(f"SKIP  no sandbox projects under {sandbox}; see docs/TESTING.md")
        return
    with tempfile.TemporaryDirectory() as folder:
        test_secret_guard(vite, fastapi)
        test_frontend_lint(vite)
        test_backend_lint(fastapi)
        test_tests_on_stop(fastapi)
        test_detect_stack(vite, fastapi, Path(folder))
    failed = [r for r in base.RESULTS if not r[3]]
    for kit, hook, case, passed, detail in base.RESULTS:
        print(f"{'PASS' if passed else 'FAIL'}  {kit} / {hook} / {case}")
        if not passed and detail:
            print(f"      {detail}")
    print(
        f"\n{len(base.RESULTS) - len(failed)} passed, {len(failed)} failed, "
        f"{len(base.RESULTS)} total"
    )
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
