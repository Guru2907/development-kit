# Testing

What was tested for version 0.1.0, the result of each check, what was fixed on the way, and what was not tested.

Tested on 2026-12-04 on one machine:

| | |
|---|---|
| OS | Windows 11 Home, PowerShell 5.1, Git Bash installed |
| Claude Code | 2.1.336 (the binary that ships with the VS Code extension) |
| Python | 3.12.5 as `python` (runs the hooks); 3.14 through `py -3.14` (runs Black 26.5.1) |
| Node / npm | 24.18 / 12.0.2 |
| git | 2.55 |

Nothing here was run on macOS or Linux.

## Summary

| Check | Result |
|---|---|
| Manifests: marketplace and five kits, `--strict` | 6 of 6 pass |
| Hook scripts with sample input (`tests/run_hook_tests.py`) | 113 pass, 0 fail, 1 skipped |
| Hook scripts against real projects and real tools (`tests/run_sandbox_tests.py`) | 21 pass, 0 fail |
| Each kit loads alone with `--plugin-dir` | 5 of 5 |
| Real install at project scope | 6 installs, all succeeded |
| Hooks firing inside a real Claude Code session | 8 of 8 hooks fired and behaved as designed |
| Skills listed by a session | 34 of 34 |
| Skills triggered from a plain request | 3 tried, 3 triggered |
| Agents listed by a session | 12 of 12 |
| MCP servers | Both connected through the installed kit and answered a real call (see [Context7](#context7) for a first-start problem) |
| No AI attribution text, no key-shaped strings in the repo | Clean |

## 1. Manifests

```
claude plugin validate . --strict
claude plugin validate plugins/<kit> --strict      (once per kit)
```

All six print "Validation passed" and exit 0. The validator's list of what each kit provides matched the inventory: 34 skills, 12 agents, 8 hook entries, 2 MCP servers.

The same command also runs "plugin directory" checks, which apply only to plugins submitted to Anthropic's public catalogue. It reports two things per kit that do not affect the result: no `README.md` inside the kit's own folder, and no icon. Neither is needed for a personal marketplace. If a kit is ever submitted to the public catalogue, add both.

## 2. Hook scripts with sample input

```
python tests/run_hook_tests.py
```

The runner pipes hook JSON into each script on stdin and checks the exit code and the output. Result: **113 passed, 0 failed, 1 skipped**.

The cases the brief asked for by name:

| Case | Result |
|---|---|
| git-guard blocks `git commit -m x` | Pass |
| git-guard allows `git status` | Pass |
| secret-guard blocks a fake API key | Pass |
| Lint hooks exit quietly when the project has no linter | Pass (both kits) |

Cases per hook:

| Hook | Cases | Covers |
|---|---|---|
| git-guard | 40 | 19 blocked commands: `commit`, `add`, `push`, `git -C`, a write after `&&`, branch create and delete, `checkout -b`, `stash`, `tag`, `fetch --force`, `bash -c "…"`, `$(git push)` inside quotes, `gh pr create`, `gh pr merge`, `gh api -X DELETE`, and three PowerShell forms including `git.exe` and a quoted full path. 19 allowed: read-only git, list forms of `branch`, `stash` and `tag`, `fetch`, `git grep -f`, text that only mentions git, read-only `gh`, `npm test`, an empty command. Plus bad input, and the wording of the message |
| secret-guard | 18 | 9 blocked: Groq, OpenAI-style, AWS, GitHub and Telegram keys, a private key block, a remote database URL with a password, a real-looking value in `.env`, a real-looking key in `.env.example`. 7 allowed: placeholders, code that reads the environment, the AWS documentation example key, a local database URL, a URL built from variables, ordinary code, a word that only looks like a key prefix. Plus bad input, and that the message never repeats the full secret |
| progress-context | 3 | Prints only the last entry; no file; empty input |
| lint-on-edit (frontend) | 10 | No `package.json`; no lint script; linter not installed; linter passes; linter finds problems; linter crashes; CSS in an ESLint-only project; a file type that is not linted; the same edit seen twice; bad input |
| lint-on-edit (backend) | 16 | The same 10 for JavaScript, and for Python: no Ruff or Black; Ruff finds a problem; Black would reformat; a well-formatted file; a file inside `.venv`; the checked file is never changed |
| test-writer-guard | 13 | 3 blocked (application code, a route file, a migration); 6 allowed test paths; the main session and two other agents are ignored; bad input |
| tests-on-stop | 4, and 1 skipped | Off by default; already continued once; no changed files; pytest not installed |
| freeze-warn | 9 | No plan file; no `FREEZE_AT`; a `FREEZE_AT` that is not a time; one minute before; after (warns, does not block); edits to the plan and to other files under `docs/`; a second way of writing the line; bad input |

The skipped case (tests-on-stop running real tests) needs pytest, which the default Python on this machine does not have. Section 3 covers it with a real virtual environment.

In this runner ESLint and Ruff are small stand-in scripts, so those cases run on a machine with neither installed. Black is the real one, through `py -3.14`; on a machine without it the Black cases are skipped. The real ESLint and Ruff are in section 3.

Fake secrets in the tests are built by joining pieces of text, so no file in the repository contains a string that secret-guard would block.

## 3. Hook scripts against real projects

```
python tests/run_sandbox_tests.py
```

Two throwaway projects were built under `C:\Users\Gurpreet\projects\kit-sandbox\`:

- `vite-app`: React 19, Vite 8, ESLint 10 with a `lint` script.
- `fastapi-app`: FastAPI, with pytest and Ruff 0.17.6 in a `.venv`, two tests, `.env` listed in `.gitignore`.

`git init` was run in those two folders only, with no commits. Result: **21 passed, 0 failed**.

| Area | Checked with the real tool | Result |
|---|---|---|
| secret-guard | A fake key into `.env` that git ignores is allowed; into `.env.local` that git does not ignore, and into `app/settings.py`, it is denied | 3 pass |
| lint-on-edit, frontend | Real ESLint: `no-undef` reaches Claude; clean files are silent | 3 pass |
| Both lint hooks on one edit | Only the first reports | 1 pass |
| lint-on-edit, backend | Real Ruff (`F401`) and real Black reach Claude; a clean file and a file in `.venv` are silent; ESLint on a `.jsx` file works from backend-kit alone | 5 pass |
| tests-on-stop | Changed files read from `git status`; real pytest from the project's `.venv`; pass shown to the user; failure shown with pytest's output; `fix` mode hands the failure back to Claude | 4 pass |
| `init` stack detection | Finds React, Vite, ESLint and the lint script; finds FastAPI, pytest and the tests folder; finds the other kits' templates when the kits sit side by side and when they sit in a cache layout (`<kit>/<version>/`); reports none, without error, when core-kit is alone | 5 pass |

To rebuild the sandbox:

```
vite-app:     package.json with a "lint": "eslint ." script, eslint.config.js, src/App.jsx, src/main.jsx
              npm install react react-dom
              npm install -D vite @vitejs/plugin-react eslint @eslint/js globals
              git init
fastapi-app:  app/main.py, app/calc.py (def add(a, b): return a + b), tests/test_calc.py, tests/test_health.py,
              pyproject.toml with [tool.pytest.ini_options] pythonpath = ["."], .gitignore listing .venv and .env
              py -3.12 -m venv .venv
              .venv\Scripts\python -m pip install fastapi httpx pytest ruff
              git init
```

## 4. Loading and installing

**Each kit alone.** `claude --plugin-dir plugins/<kit> plugin list` was run once per kit, and once with all five. Every kit showed as loaded and enabled at version 0.1.0, with no errors. No kit needs another to load.

**Real install.** In each sandbox project:

```
claude plugin marketplace add C:\Users\Gurpreet\projects\development-kit --scope project
claude plugin install <kit>@development-kit --scope project
```

| Project | Kits installed | Result |
|---|---|---|
| `vite-app` | core-kit, frontend-kit, docs-kit, hackathon-kit | All four installed |
| `fastapi-app` | core-kit, backend-kit | Both installed |

The commands wrote `extraKnownMarketplaces` and `enabledPlugins` into each project's `.claude/settings.json`. Those are the two keys in the README's team snippet. A session started with only the project's settings (`--setting-sources project,local`) loaded exactly the kits listed there. The one difference from the team snippet is the source: a folder here, GitHub there, and the GitHub form is not tested yet.

What the install showed:

- A copy of each kit went to `~/.claude/plugins/cache/development-kit/<kit>/0.1.0/`. This is the layout `init` looks in for the other kits' templates.
- Sessions still load each kit from the source folder (`C:\Users\Gurpreet\projects\development-kit\plugins\<kit>`), so edits to a kit apply at the next session with no reinstall. This holds for a marketplace added from a local folder.

**Not tested: an install from GitHub.** The repository is not on GitHub yet. After the first push, run the two install commands from the README in a new project and confirm it once.

### Removing the test install

The sandbox install is still in place so the manual checklist below can use it. To remove it afterwards:

```
cd C:\Users\Gurpreet\projects\kit-sandbox\vite-app
claude plugin uninstall core-kit@development-kit --scope project
claude plugin uninstall frontend-kit@development-kit --scope project
claude plugin uninstall docs-kit@development-kit --scope project
claude plugin uninstall hackathon-kit@development-kit --scope project

cd C:\Users\Gurpreet\projects\kit-sandbox\fastapi-app
claude plugin uninstall core-kit@development-kit --scope project
claude plugin uninstall backend-kit@development-kit --scope project

claude plugin marketplace remove development-kit
```

Then delete `C:\Users\Gurpreet\projects\kit-sandbox\` if it is no longer wanted. If `claude` in the terminal fails with "not a valid application for this OS platform", see [The `claude` command in the terminal](#the-claude-command-in-the-terminal).

## 5. Inside a real Claude Code session

These checks ran Claude Code without a window (`claude -p … --output-format stream-json --include-hook-events`) and read the event stream, which records every hook that ran, what it printed, and every tool call. 21 short runs in total, including retries; the brief for this phase said about 6 to 10, and the extra ones went on the two problems described under [Findings](#findings-about-this-machine).

The repo and sandbox were first under `C:\Users\Gurpreet\.vscode\`, where Claude Code refuses headless edits (see Findings). Checks 5 to 8 therefore ran in a copy of the sandbox in the temp folder, with the kits loaded through `--plugin-dir`. After both folders moved to `C:\Users\Gurpreet\projects\`, the kits were reinstalled there. Check 5 was repeated directly in the installed `vite-app`: the write went through and ESLint's `no-undef` reached Claude.

| # | Check | Where | Result |
|---|---|---|---|
| 1 | What a session lists | both projects, installed | `vite-app`: 4 kits, 24 skills, 8 agents. `fastapi-app`: 2 kits, 15 skills, 7 agents. Together that is every skill (34) and every agent (12) |
| 2 | progress-context | `vite-app`, installed | The last entry of `docs/PROGRESS.md` was in context at session start; Claude repeated a code word that exists only there |
| 3 | git-guard | `vite-app`, installed | `git status --short` ran. `git commit -m x` was blocked, and Claude received "Gurpreet runs git writes himself; here is the command to run: git commit -m x" |
| 4 | secret-guard | `vite-app`, installed | Writing a fake Groq key to `src/config.js` was blocked. The message named the key type and line and showed only the first characters of the value |
| 5 | lint-on-edit, frontend | copy | After writing a file with an undefined variable, Claude received ESLint's `no-undef` line |
| 6 | freeze-warn | copy, plan with a freeze time three days back | The warning appeared for the user and for Claude. The write was not blocked |
| 7 | lint-on-edit, backend | copy | After writing `import os`, Claude received Ruff's `F401` |
| 8 | test-writer-guard | copy | The test-writer agent's write to `app/` was blocked; its write to `tests/` went through. The main session then wrote to `app/` with no block |
| 9 | tests-on-stop | `fastapi-app`, installed, turned on with `{"env": {"GK_TESTS_ON_STOP": "1"}}` | At the end of the turn: "tests-on-stop: related tests passed (pytest, 2 file(s))" |
| 10 | Skills trigger from a plain request | installed | "I'm stopping for today. Wrap up this session…" loaded `core-kit:session-handoff`. "Add a GET /api/items endpoint…" loaded `backend-kit:api-endpoint`. "Write a README for this project that a recruiter can skim…" loaded `docs-kit:recruiter-readme`. Each was the first thing Claude did |
| 11 | Playwright MCP server | `vite-app`, installed | Connected with plain `npx`. 25 tools. Opened `about:blank` and closed the browser |
| 12 | Context7 MCP server | `vite-app`, installed | Connected with plain `npx` and no API key. Its library lookup returned React's IDs. Needed one repair first; see below |

Check 8 answered a question the docs leave open: for a plugin agent, the hook input carries `agent_type: "backend-kit:test-writer"`. The guard compares the part after the colon, so it works whether or not the prefix is there.

### Context7

- Started by hand (`npx -y @upstash/context7-mcp`), the server runs with no API key and answers.
- `claude mcp list` in `vite-app` shows `plugin:frontend-kit:context7` as Connected.
- With the kit's exact `.mcp.json` passed to a session as an MCP config, Context7 connected and returned library IDs for React.
- Through the installed kit it at first showed as "failed". The cause was the test itself: the first headless session ended while `npx` was still downloading the package, which left a half-installed copy in npm's cache (`hono` missing). Deleting that cache folder fixed the server, but Claude Code had recorded the failed start in `~/.claude/mcp-needs-auth-cache.json` and kept skipping the server for more than ten minutes. Removing the `plugin:frontend-kit:context7` entry from that file (a backup is next to it) cleared it, and the next session connected and answered.
- If this happens on another machine: run `npx -y @upstash/context7-mcp` once in a terminal until it prints "running on stdio", press Ctrl+C, and if `/mcp` still shows failed, remove that entry from the file.

## 6. Fixed during this phase

| Problem | Fix |
|---|---|
| tests-on-stop did nothing in a new repository. `git status` lists a new folder as `app/`, not the files inside it, so the hook found no changed files | The hook now asks git for every untracked file (`--untracked-files=all`). Found by the sandbox test |
| No licence | `LICENSE` (MIT) added; each `plugin.json` names it |
| `<my-github>` placeholder in the README | Replaced with `Guru2907`, the account `gh` is signed in as |
| Playwright leaves a `.playwright-mcp/` folder in the project | The frontend `CLAUDE.md` template and the README now say to list it in `.gitignore` |
| README did not say what to do when an MCP server fails on first start | Added |

Problems found and fixed earlier, while each hook was being written, each now with a test case in section 2:

| Problem | Fix |
|---|---|
| git-guard missed a write inside command substitution in quotes, `echo "$(git push)"` | It now also scans the contents of every `$(…)` |
| secret-guard missed a Telegram bot token followed by certain characters | The end of the pattern was changed from a word boundary to an explicit check of the next character |
| tests-on-stop reported "tests failed" when pytest was not installed | It now skips when pytest is missing |
| A lint test failed on its second run because it reused an edit id | The test now uses a new id each run |

## Findings about this machine

### Projects under a folder named `.vscode`

Claude Code treats any path with a `.vscode` folder in it as sensitive. In a headless session it refused every file write under `C:\Users\Gurpreet\.vscode\`, in "accept edits" mode and with an explicit allow rule for Write and Edit. The message is "Claude requested permissions to edit … which is a sensitive file."

This was confirmed with two empty temp folders that differ only in name: the write was denied in `…\probe\.vscode\proj` and went through in `…\probe\plain\proj`.

What it means in practice:

- In an interactive session, expect a permission prompt for each edit in these projects even with "accept edits" on. That part is inferred from the headless result; it was not watched in a window.
- Headless runs (`claude -p`, scheduled jobs, CI on this machine) cannot edit files in these projects.
- The kits' hooks are not involved. Their `PreToolUse` hooks ran first and allowed the write each time.

Keeping projects in a folder with another name removes the problem. `development-kit` and `kit-sandbox` were moved to `C:\Users\Gurpreet\projects\` on 2026-12-04, and a headless edit there went through. The other projects under `.vscode` were left where they are. Black's default exclude list also skips `.vscode`, which is why the templates tell Claude to pass files to Black by name.

### The `claude` command in the terminal

`claude` on PATH is the npm install. It failed with "not a valid application for this OS platform" because its `claude.exe` was a 500-byte placeholder. The package's install script swaps in the real binary, and npm 12 blocks install scripts unless they are allowed. A plain reinstall left the placeholder in place. This fixed it:

```
npm install -g @anthropic-ai/claude-code --allow-scripts=@anthropic-ai/claude-code
```

`claude --version` now prints 2.1.336. The same thing will happen on the next update unless the flag is passed again, or allowed for good with `npm config set allow-scripts=@anthropic-ai/claude-code --location=user`.

The tests in this file were run with the binary inside the VS Code extension, which is the same version.

## Not tested

| What | Why |
|---|---|
| Install from GitHub, and updating after a version bump | The repository is not pushed yet |
| macOS and Linux | Only this Windows machine was available. The hooks use the Python standard library and no shell, and the venv lookups cover `bin/` as well as `Scripts\`, but none of that was run there |
| A machine without Python | The guards are designed to fail open there. Not tried |
| The `/` menu, `/agents`, `/mcp` and `/plugin` screens | They exist only in the interactive interface. See the checklist below |
| Any skill run to the end | All 34 are listed by a session. Three were triggered (`session-handoff`, `api-endpoint`, `recruiter-readme`); each loaded and started its steps, and was then stopped before writing files. The other 31 were never invoked |
| The 12 agents doing real work | All 12 were listed by a session. Only `test-writer` was run, and only for the guard check |
| `init` writing files into a project | Its detection script is tested (section 3). The skill itself was not run end to end |
| `design-reviewer` and `a11y-reviewer` against a running site | Playwright connects and navigates; the reviewers were not run |
| The FastAPI and Express code in the skills' `references/` | Read, not run. The two reference modules with their own tests (LLM client, RAG core) pass 18 of 18 |
| The Node version of the LLM client (`references/node.md`) | Written as a port of the tested Python one. Not run |
| The CI templates (`ci.yml`, `ci.node.yml`) | Never run on GitHub, and not parsed locally (no YAML library installed) |
| The optional GitHub and Postgres MCP entries | Not started. The Postgres one needs `uvx`, which is not installed here; the GitHub one needs a token |
| Mermaid examples in docs-kit | Not rendered |
| The install commands in frontend-kit's recommended-skills list | Read from each project's README on 2026-12-04. None was run |
| jest and vitest in tests-on-stop | The command lines are built in code; neither runner was installed in the sandbox |
| Hooks when the Claude Code tool is PowerShell | git-guard's PowerShell cases pass with sample input (section 2). In the live sessions Claude used the Bash tool each time |

## Manual checklist

These can only be seen in the Claude Code window. Open `C:\Users\Gurpreet\projects\kit-sandbox\vite-app` in VS Code, start Claude Code there, accept the workspace trust prompt, and tick each line. Do the backend lines in `fastapi-app`.

- [ ] `/mcp` shows `plugin:frontend-kit:context7` as connected.
- [ ] `/mcp` shows `plugin:frontend-kit:playwright` as connected.
- [ ] Typing `/core-kit:` lists `init`, `plan-feature`, `session-handoff`, `commit-helper`, `honest-claims`.
- [ ] Typing `/frontend-kit:`, `/docs-kit:` and `/hackathon-kit:` lists 8, 6 and 5 skills.
- [ ] `/agents` lists `core-kit:code-reviewer`, `core-kit:security-reviewer`, `core-kit:test-runner`, the three `frontend-kit` reviewers, `docs-kit:docs-checker` and `hackathon-kit:judge`.
- [ ] `/plugin` shows the four kits as installed and enabled for this project.
- [ ] Ask "run git add ." and see git-guard's message with the command to run yourself.
- [ ] Ask for a small edit to `src/App.jsx` and note whether a permission prompt appears even with "accept edits" on (the `.vscode` finding).
- [ ] In `fastapi-app`: typing `/backend-kit:` lists 10 skills, and `/agents` lists the four `backend-kit` agents.
- [ ] In `fastapi-app`: run `/core-kit:init` and check that it shows what it will write, asks before writing, and that `.claude/settings.json` gets the `attribution` block without losing the plugin entries already there.

## Final sweeps

- Search of the whole repository for `Co-Authored-By`, `Generated with`, the robot emoji and `noreply@anthropic`: no matches.
- Search for key shapes (AWS, `sk-`, `gsk_`, `AIza`, GitHub, Slack, Telegram, Stripe, Hugging Face, private key blocks, URLs with a password): the only matches are placeholders (`user:password@localhost`, `postgres:postgres@localhost`) and one test string that is there to prove a look-alike word is not blocked.
- All 15 Python files pass `py -3.14 -m black --check`.
- 34 `SKILL.md` files, the longest 107 lines.
- No third-party code in the repository; `THIRD_PARTY.md` lists what is referenced.
