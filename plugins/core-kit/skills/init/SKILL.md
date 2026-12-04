---
name: init
description: Use when setting up Claude Code rules in a new or existing project - the user says "init the project", "set up CLAUDE.md", "add my rules here", or a project has no CLAUDE.md yet. Asks the project type, detects the stack, then writes CLAUDE.md, docs/PROGRESS.md and .claude/settings.json without overwriting anything.
---

# Set up a project

Write three files into the project: `CLAUDE.md`, `docs/PROGRESS.md` and `.claude/settings.json`. Never overwrite or silently change a file that already exists.

## 1. Ask the project type

Ask one question: is this a **frontend**, **backend**, **full-stack** or **hackathon** project? Do not infer it from the files; the answer decides which rules go in.

## 2. Detect the stack

Run the detector and read its JSON:

```
python "${CLAUDE_SKILL_DIR}/scripts/detect_stack.py" . "${CLAUDE_PLUGIN_ROOT}"
```

It reports `node` and `python` findings (packages, versions, scripts, shadcn, Alembic), which of the target files already exist, and `kit_templates`: paths to frontend-kit and backend-kit templates when those kits are installed.

If the detector finds nothing (empty project), ask what stack is planned. Do not guess one.

If the answer in step 1 and the detected stack disagree (for example "backend" but only a Vite app is present), say so and ask which is right.

## 3. Draft CLAUDE.md

Start from `${CLAUDE_PLUGIN_ROOT}/templates/CLAUDE.base.md` and fill the placeholders:

| Placeholder | Fill with |
|---|---|
| `{{PROJECT_NAME}}` | Folder name, or `name` from `package.json` / `pyproject.toml` |
| `{{ONE_LINE_DESCRIPTION}}` | Ask. If the user has none yet, write `TODO: one-line description` |
| `{{PROJECT_TYPE}}` | The answer from step 1 |
| `{{STACK}}` | Only what the detector found, with versions where it gave them |
| `{{RUN_COMMAND}}`, `{{TEST_COMMAND}}`, `{{LINT_COMMAND}}` | From `scripts` in `package.json`, or the Python defaults in [references/stack-notes.md](references/stack-notes.md) when the packages are present. Write `TODO` for any that does not exist |
| `{{STACK_SECTION}}` | See below |

For `{{STACK_SECTION}}`:

- If `kit_templates` has a path for this stack (`frontend`, `backend_python`, `backend_node`), read that file and use its content.
- Otherwise use the matching section of [references/stack-notes.md](references/stack-notes.md).
- Full-stack projects get both a frontend and a backend section.
- Hackathon projects also get the hackathon section from stack-notes.md.

Keep every rule from the base template. Do not add rules that are not in a template.

## 4. Write the files, asking first where one exists

For each target, check the `existing` map from the detector.

**`CLAUDE.md`**
- Missing: show the draft, then write it.
- Exists: do not replace it. Show a diff between the existing file and the draft, list which sections are new, and ask which to add. Append only what the user approves.

**`docs/PROGRESS.md`**
- Missing: write it from `${CLAUDE_PLUGIN_ROOT}/templates/PROGRESS.template.md`, with `{{DATE}}` set to today's date from the system (run `Get-Date -Format yyyy-MM-dd` or `date +%F`; do not guess it).
- Exists: leave it alone.

**`.claude/settings.json`**
- Missing: write `${CLAUDE_PLUGIN_ROOT}/templates/settings.template.json` as is. It turns off commit and pull-request attribution.
- Exists: read it. If `attribution` is already set to empty `commit` and `pr`, do nothing. Otherwise show the one key to add as a diff and ask before merging it. Keep every other key unchanged.

This skill only writes inside the project. It never touches `~/.claude/`.

## 5. Check .gitignore

If the project has a `.gitignore` that does not list `.env`, or has no `.gitignore` at all, say so and offer the line to add. Do not edit it without a yes.

## 6. Report and stop

List each file as written, merged, or left alone. Then give the git commands to commit them as text; do not run them. If the type is hackathon and hackathon-kit is installed, mention `/hackathon-kit:kickoff` as the next step.
