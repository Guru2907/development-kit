# {{PROJECT_NAME}}

{{ONE_LINE_DESCRIPTION}}

## Project

- Type: {{PROJECT_TYPE}}
- Stack: {{STACK}}
- Run: `{{RUN_COMMAND}}`
- Test: `{{TEST_COMMAND}}`
- Lint: `{{LINT_COMMAND}}`
- Progress log: `docs/PROGRESS.md`. Read its last entry before starting work.

## Rules

### Git

Gurpreet runs every git write himself. This keeps the history his and lets him review each change before it is recorded.

- Never run `git add`, `commit`, `push`, `pull`, `merge`, `rebase`, `reset`, `checkout`, `switch`, `restore`, `stash`, `tag`, `rm`, `mv`, `clean` or `cherry-pick`, never create or delete a branch, never use `--force`, `-f` or `--amend`, and never run a `gh` command that writes.
- Read-only git is fine: `git --no-pager status`, `diff`, `log`, `show`, and listing branches.
- When work is ready to commit, give him the exact commands as text.
- Commit messages and pull-request text are plain and in his name only. No AI co-author trailer, no AI attribution line, no robot emoji footer, anywhere: commits, PRs, changelog, README, code comments.

### Honesty

- Never invent metrics, users, testimonials, benchmark numbers or skills.
- Every number or claim in a README, landing page or resume text must point to a test, a file or a source. If the data is missing, leave a `TODO` and ask.
- Report results as they are. If a test fails or a step was skipped, say so.

### Ask before guessing

- If a requirement, a file's purpose or a design choice is unclear, ask one short question before writing code.
- Do not add features, dependencies or files that were not asked for.

### One step at a time

- For anything bigger than a small fix, give a short plan first (files to touch, tests, risks) and wait for approval.
- Finish and verify one step before starting the next. Stop and report at the end of each step.

### Secrets

- No secret goes in a tracked file. Code reads secrets from environment variables.
- `.env` stays untracked and listed in `.gitignore`. `.env.example` holds placeholder values only.

### Windows and PowerShell

- This machine runs Windows with PowerShell 5.1. Chain commands with `;`, not `&&`.
- Activate a virtual environment with `.venv\Scripts\Activate.ps1`.
- `python` is 3.12. Black does not run on it here, so format with `py -3.14 -m black <file>`.
- Black skips anything under a `.vscode` folder when given a directory, and some projects here live under `C:\Users\Gurpreet\.vscode\`. Pass files to Black by name.
- Use `git --no-pager` for read-only git so output does not wait for a key press.

{{STACK_SECTION}}
