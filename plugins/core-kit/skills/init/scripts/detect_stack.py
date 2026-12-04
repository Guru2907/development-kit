"""Detect a project's stack from its files and print the result as JSON.

Usage: python detect_stack.py <project dir> [<core-kit plugin root>]

Looks in the project root and one level down (frontend/, backend/, ...).
With a plugin root, also reports where frontend-kit and backend-kit templates
are, if those kits are installed next to core-kit.
"""

import glob
import json
import os
import re
import sys

SUBDIRS = ["", "frontend", "client", "web", "app", "backend", "server", "api"]
KIT_TEMPLATES = {
    "frontend": ("frontend-kit", "CLAUDE.frontend.md"),
    "backend_python": ("backend-kit", "CLAUDE.backend-python.md"),
    "backend_node": ("backend-kit", "CLAUDE.backend-node.md"),
}
PY_NAMES = [
    "fastapi",
    "pydantic",
    "sqlalchemy",
    "alembic",
    "pytest",
    "ruff",
    "black",
    "chromadb",
    "groq",
    "google-generativeai",
    "google-genai",
    "psycopg",
    "psycopg2",
    "psycopg2-binary",
    "asyncpg",
    "uvicorn",
    "httpx",
    "python-telegram-bot",
    "ultralytics",
    "flask",
    "django",
]
JS_FRONTEND = [
    "react",
    "vite",
    "next",
    "typescript",
    "tailwindcss",
    "@tailwindcss/postcss",
    "@tailwindcss/vite",
    "@mui/material",
    "eslint",
    "@biomejs/biome",
    "vitest",
    "@playwright/test",
]
JS_BACKEND = [
    "express",
    "mongoose",
    "zod",
    "jsonwebtoken",
    "bcrypt",
    "bcryptjs",
    "jest",
    "supertest",
]


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            return handle.read()
    except OSError:
        return ""


def scan_package_json(folder, result):
    path = os.path.join(folder, "package.json")
    if not os.path.isfile(path):
        return
    try:
        data = json.loads(read(path))
    except ValueError:
        result["warnings"].append(f"could not parse {path}")
        return
    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    entry = {
        "path": os.path.relpath(path, result["root"]),
        "scripts": data.get("scripts", {}),
        "frontend": [name for name in JS_FRONTEND if name in deps],
        "backend": [name for name in JS_BACKEND if name in deps],
        "versions": {
            name: deps[name] for name in JS_FRONTEND + JS_BACKEND if name in deps
        },
        "shadcn": os.path.isfile(os.path.join(folder, "components.json")),
    }
    for lock, manager in (
        ("pnpm-lock.yaml", "pnpm"),
        ("yarn.lock", "yarn"),
        ("bun.lock", "bun"),
        ("package-lock.json", "npm"),
    ):
        if os.path.isfile(os.path.join(folder, lock)):
            entry["package_manager"] = manager
            break
    result["node"].append(entry)


def scan_python(folder, result):
    sources = [os.path.join(folder, "pyproject.toml")]
    sources += sorted(glob.glob(os.path.join(folder, "requirements*.txt")))
    sources = [path for path in sources if os.path.isfile(path)]
    if not sources:
        return
    text = "\n".join(read(path) for path in sources).lower()
    found = [
        name
        for name in PY_NAMES
        if re.search(rf"(?<![a-z0-9_-]){re.escape(name)}(?![a-z0-9_-])", text)
    ]
    result["python"].append(
        {
            "paths": [os.path.relpath(path, result["root"]) for path in sources],
            "packages": found,
            "alembic_dir": os.path.isdir(os.path.join(folder, "alembic")),
            "tests_dir": os.path.isdir(os.path.join(folder, "tests")),
        }
    )


def find_kit_templates(plugin_root):
    """Look for sibling kits: side by side (local marketplace) or in the cache."""
    found = {}
    for key, (kit, name) in KIT_TEMPLATES.items():
        candidates = [os.path.join(plugin_root, "..", kit, "templates", name)]
        candidates += glob.glob(
            os.path.join(plugin_root, "..", "..", kit, "*", "templates", name)
        )
        existing = [path for path in candidates if os.path.isfile(path)]
        if existing:
            newest = max(existing, key=os.path.getmtime)
            found[key] = os.path.abspath(newest).replace("\\", "/")
    return found


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    result = {"root": root.replace("\\", "/"), "node": [], "python": [], "warnings": []}
    for sub in SUBDIRS:
        folder = os.path.join(root, sub)
        if os.path.isdir(folder):
            scan_package_json(folder, result)
            scan_python(folder, result)
    result["existing"] = {
        name: os.path.isfile(os.path.join(root, *name.split("/")))
        for name in (
            "CLAUDE.md",
            "docs/PROGRESS.md",
            ".claude/settings.json",
            ".gitignore",
            ".env",
            ".env.example",
        )
    }
    result["is_git_repo"] = os.path.isdir(os.path.join(root, ".git"))
    result["kit_templates"] = (
        find_kit_templates(sys.argv[2]) if len(sys.argv) > 2 else {}
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
