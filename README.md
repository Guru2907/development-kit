# development-kit

A personal Claude Code plugin marketplace: five kits of skills, review agents and guard hooks that carry the same working rules into every project. Each kit installs on its own.

| Kit | Use it for |
|---|---|
| **core-kit** | Every project. Project rules, planning, handoff, commit messages, and hooks that block git writes and secrets |
| **frontend-kit** | React + Vite + Tailwind v4 sites |
| **backend-kit** | FastAPI + SQLAlchemy backends, and Express + MongoDB ones |
| **docs-kit** | READMEs, diagrams, changelogs, resume bullets, launch posts |
| **hackathon-kit** | Hackathons: scope, freeze, a demo that cannot fail, the pitch |

## Requirements

- Claude Code. The manifests were validated with version 2.1.336.
- **Python 3.10 or later, on PATH as `python`.** Every hook is a Python script. Without it the hooks do not run; Claude Code shows a "hook failed" notice and carries on, so the guards are off.
- Node.js, for the two MCP servers in frontend-kit (they start through `npx`) and for the JavaScript lint hooks.
- Optional: `ruff` and Black for the Python lint hook. It skips whichever is missing.

## Install

From GitHub, inside Claude Code:

```
/plugin marketplace add Guru2907/development-kit
/plugin install core-kit@development-kit
```

Repeat the second line for each kit you want: `frontend-kit`, `backend-kit`, `docs-kit`, `hackathon-kit`.

From a terminal, with a choice of scope:

```
claude plugin marketplace add Guru2907/development-kit
claude plugin install core-kit@development-kit --scope project
```

`--scope project` records the kit in that project's `.claude/settings.json`, so it applies to that project only. The default, `user`, applies to every project.

From a local copy while developing the kits (edits apply at the next session, with no reinstall):

```
claude plugin marketplace add C:\Users\Gurpreet\projects\development-kit
```

## Cheat sheet

### Which kit for which situation

| Situation | Install |
|---|---|
| Any new project | core-kit, then run `/core-kit:init` |
| Portfolio or landing page | core-kit + frontend-kit + docs-kit |
| API or LLM backend | core-kit + backend-kit + docs-kit |
| Full-stack app | core-kit + frontend-kit + backend-kit + docs-kit |
| Hackathon | All five. Run `/hackathon-kit:kickoff` first |
| Polishing a finished project for recruiters | core-kit + docs-kit |

### The 10 commands used most

| # | Command | When |
|---|---|---|
| 1 | `/core-kit:init` | Once per project: writes `CLAUDE.md`, `docs/PROGRESS.md`, `.claude/settings.json` |
| 2 | `/core-kit:plan-feature` | Before any change bigger than a small fix |
| 3 | `/frontend-kit:build-section` | Build one section and check it in a real browser |
| 4 | `/backend-kit:api-endpoint` | Add a route with schemas, a service function and four tests |
| 5 | `/backend-kit:llm-integration` | Add or fix an LLM call: fallbacks, timeouts, replay mode |
| 6 | `/core-kit:commit-helper` | Get the commit message and git commands as text |
| 7 | `/core-kit:session-handoff` | End of a session: log what was done and what is next |
| 8 | `/core-kit:honest-claims` | Before publishing any number or claim |
| 9 | `/docs-kit:recruiter-readme` | Write the project README |
| 10 | `/hackathon-kit:kickoff` | Start of a hackathon: one user, three features, freeze time |

Skills also load on their own when a request matches their description, so "add an endpoint for notes" triggers `api-endpoint` without the command.

To use an agent, ask for it by name ("use the code-reviewer agent on my changes") or type `@agent-core-kit:code-reviewer`.

## What is in each kit

### core-kit

| Kind | Name | What it does |
|---|---|---|
| Skill | `init` | Asks the project type, detects the stack, writes `CLAUDE.md`, `docs/PROGRESS.md` and `.claude/settings.json`. Never overwrites a file |
| Skill | `plan-feature` | A short plan (files, tests, risks), then waits for approval |
| Skill | `session-handoff` | Appends done / next / open questions / commit commands to `docs/PROGRESS.md` |
| Skill | `commit-helper` | Reads the diff, proposes Conventional Commit messages, prints the git commands |
| Skill | `honest-claims` | Checks every number and claim against a test, file or source |
| Agent | `code-reviewer` | Read-only review of the diff. At most 10 findings |
| Agent | `security-reviewer` | Read-only: secrets, injection, auth gaps, CORS, rate limits, dependencies |
| Agent | `test-runner` | Finds and runs the tests, explains failures. Does not edit |
| Hook | git-guard | Blocks git and `gh` writes; read-only git passes |
| Hook | secret-guard | Blocks real-looking secrets in files git tracks |
| Hook | progress-context | Prints the last `docs/PROGRESS.md` entry at session start |

### frontend-kit

| Kind | Name | What it does |
|---|---|---|
| Skill | `design-brief` | Turns screenshots in `docs/reference/` into `docs/DESIGN.md` with a Tailwind v4 `@theme` block |
| Skill | `build-section` | Builds one section, checks 375 and 1280 in light and dark, runs lint and build, stops |
| Skill | `ui-states` | Loading, empty, error and success states for every data view |
| Skill | `responsive-pass` | Checks 375 / 768 / 1280 for overflow, small tap targets and text wrap, and fixes them |
| Skill | `a11y-pass` | Labels, focus order, focus rings, contrast, status without colour alone, reduced motion |
| Skill | `perf-pass` | Code-splitting, images, fonts, bundle check, Lighthouse before and after |
| Skill | `data-driven-content` | Moves every fact into one data file |
| Skill | `add-recommended-skills` | Shows a vetted list of third-party skills and installs only what you pick |
| Agent | `design-reviewer` | Read-only: screenshots against `docs/DESIGN.md`. At most 8 issues |
| Agent | `a11y-reviewer` | Read-only: keyboard walkthrough, contrast, labels |
| Agent | `content-checker` | Read-only: every claim and link against the data file; opens every link |
| Hook | lint-on-edit | Lints the edited `.js/.jsx/.ts/.tsx/.css` file with the project's own linter |
| MCP | `playwright`, `context7` | A real browser, and current library docs. No API keys |

Context7 runs without a key at a low rate limit. For a higher one, create a free key at context7.com and set `CONTEXT7_API_KEY` in your environment, then add `"env": {"CONTEXT7_API_KEY": "${CONTEXT7_API_KEY}"}` to its entry in `plugins/frontend-kit/.mcp.json`.

Two things to know about the servers:

- **First start.** Both download through `npx` the first time. If a server shows as failed in `/mcp`, run its command once in a terminal (`npx -y @upstash/context7-mcp`, or `npx @playwright/mcp@latest`), wait for it to print that it is running, stop it with Ctrl+C, then check `claude mcp list`. Claude Code remembers a failed start for a while, so a new session may still skip the server for some minutes.
- **Playwright leaves a `.playwright-mcp/` folder** of page snapshots in the project. Add it to the project's `.gitignore`.

### backend-kit

| Kind | Name | What it does |
|---|---|---|
| Skill | `api-endpoint` | Route, schemas, service function, and tests for happy path, validation, auth and not found |
| Skill | `db-model-migration` | Model plus Alembic migration (or Mongoose schema). Asks before anything that loses data |
| Skill | `auth-setup` | Short-lived JWT, bcrypt, per-user scoping, tests that user A cannot read user B's data |
| Skill | `llm-integration` | One client: fallback chain, timeout, retries with jitter, validated output, replay mode |
| Skill | `rag-pipeline` | Load, chunk, embed, store, retrieve with a threshold, cite, decline without calling the LLM, eval |
| Skill | `guardrails` | Retrieved content as data, a tool-call gate, an audit log, injection regression tests |
| Skill | `rate-limit-and-abuse` | Per-user and global daily caps, proxy headers trusted only behind a secret, friendly 429s |
| Skill | `error-handling-logging` | One error envelope, request IDs, structured logs, `/api/health` |
| Skill | `deploy-backend` | Render and Neon checklist |
| Skill | `ci-setup` | GitHub Actions lint and tests, fully offline |
| Agent | `api-reviewer` | Read-only: REST design, status codes, validation, pagination, N+1 |
| Agent | `test-writer` | Writes and runs missing tests. May edit test files only |
| Agent | `db-reviewer` | Read-only: schema, indexes, migration safety, transactions |
| Agent | `llm-reviewer` | Read-only: timeouts, fallbacks, retries, injection exposure, tests that hit real APIs |
| Hook | lint-on-edit | `.py`: `ruff check` and Black in check mode. `.js/.ts`: the project's linter |
| Hook | test-writer-guard | Refuses non-test edits by the test-writer agent |
| Hook | tests-on-stop | Off by default. See below |

backend-kit loads no MCP server. Two optional ones (GitHub, Postgres) are described in [`plugins/backend-kit/templates/MCP_OPTIONAL.md`](plugins/backend-kit/templates/MCP_OPTIONAL.md).

### docs-kit

| Kind | Name | What it does |
|---|---|---|
| Skill | `recruiter-readme` | README with problem and user, demo slot, live link, stack, diagram, setup, honest results and gaps, team |
| Skill | `architecture-diagram` | A Mermaid diagram drawn from the code as it is |
| Skill | `decisions-log` | An ADR-style entry in `docs/DECISIONS.md` |
| Skill | `changelog-entry` | A Keep a Changelog entry from the diff |
| Skill | `resume-bullets` | Bullets as what I did + how + what changed, with no invented numbers |
| Skill | `linkedin-post` | A plain launch post ending with the repo or live link |
| Agent | `docs-checker` | Read-only: README claims that do not match the code, broken links, setup steps that fail |

### hackathon-kit

| Kind | Name | What it does |
|---|---|---|
| Skill | `kickoff` | Writes `docs/HACKATHON.md`: user, cost and source, three features, owners, timeline, freeze time, demo script |
| Skill | `scope-guard` | Checks a proposed feature against the three and says no if it does not serve them |
| Skill | `deterministic-demo` | Seeded or replayed data and a demo mode that works offline |
| Skill | `pitch-builder` | Slide outline and a 90-second demo script in a fixed order |
| Skill | `submission` | Final checklist, release notes, git commands as text |
| Agent | `judge` | Read-only: scores problem, demo, originality, execution and honesty; top 5 fixes |
| Hook | freeze-warn | After `FREEZE_AT` in `docs/HACKATHON.md`, warns that only bug fixes are allowed. Never blocks |

## How the hooks behave

| Hook | Kit | Fires on | Effect |
|---|---|---|---|
| git-guard | core | Every Bash and PowerShell command | **Blocks** `git add/commit/push/pull/merge/rebase/reset/checkout/switch/restore/rm/mv/clean/cherry-pick/revert/am`, branch and tag changes, stash changes, `--force`/`-f`/`--amend`, and `gh` commands outside a read-only list. Tells Claude to show you the command |
| secret-guard | core | Every Edit and Write | **Blocks** API keys, tokens, private keys and database URLs with a password, unless git ignores the file. Placeholders pass |
| progress-context | core | Session start | Adds the last progress entry to context |
| lint-on-edit | frontend, backend | After Edit and Write | Reports lint problems to Claude. Never blocks, never edits |
| test-writer-guard | backend | Every Edit and Write | **Blocks** the test-writer agent from editing non-test files. Ignores everyone else |
| tests-on-stop | backend | When Claude stops | Nothing, unless turned on |
| freeze-warn | hackathon | Every Edit and Write | Warns after the freeze time. Never blocks |

Things to know:

- **git-guard checks command text.** It catches the commands as typed, chained commands, and `bash -c "…"`. It does not catch a script that runs git internally, an npm script that tags or pushes, or the optional GitHub MCP server. The git rule in `CLAUDE.md` is the second layer.
- **secret-guard matches known key shapes.** A secret in a format it does not know will pass. It is a net, not a guarantee.
- **If Python is missing, the guards do not run.** They fail open on purpose, so a machine without Python is not blocked from working.
- With frontend-kit and backend-kit both installed, a JavaScript file is still linted once per edit.
- **Projects inside a folder named `.vscode` get a permission prompt on every edit.** Claude Code treats any path with a `.vscode` folder in it as sensitive, so "accept edits" mode and allow rules do not skip the prompt there, and a headless run (`claude -p`) cannot edit files at all. This is Claude Code's own check, not a kit hook. It applies to everything under `C:\Users\Gurpreet\.vscode\`. Keeping a project in a folder with another name removes it; this repo and its test sandbox live in `C:\Users\Gurpreet\projects\` for that reason.

### Turning things on and off

| What | How |
|---|---|
| Run related tests when Claude stops, and show you the result | Set `GK_TESTS_ON_STOP=1` in the project's `.claude/settings.json`: `{"env": {"GK_TESTS_ON_STOP": "1"}}` |
| Same, and hand a failure back to Claude to fix | `GK_TESTS_ON_STOP=fix` |
| Turn off one kit's hooks | Disable that kit: `claude plugin disable <kit>@development-kit` |
| Turn off every hook | `"disableAllHooks": true` in settings |
| Turn off an MCP server | Toggle it in `/mcp` |

There is no switch for a single hook; Claude Code does not have one.

## Sharing the kits with a team

Commit this in the project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "development-kit": {
      "source": { "source": "github", "repo": "Guru2907/development-kit" }
    }
  },
  "enabledPlugins": {
    "core-kit@development-kit": true,
    "backend-kit@development-kit": true
  }
}
```

That registers the marketplace and marks the kits as enabled. It does not download them. Each teammate, once per clone, accepts the workspace trust prompt and runs:

```
claude plugin install core-kit@development-kit --scope project
```

and the same for each other kit listed.

## Add a new skill in under 5 minutes

1. **Create the folder and file.** The folder name becomes the command name.

   ```
   plugins/<kit>/skills/<skill-name>/SKILL.md
   ```

2. **Write it**, starting from this:

   ```markdown
   ---
   name: <skill-name>
   description: Use when <the situation, and the phrases a user would say>. <One sentence on what it does.>
   ---

   # <Title>

   <What this skill achieves, in two sentences.>

   ## 1. <First step>
   ## 2. <Next step>
   ## Report
   <What to show at the end.>
   ```

   - The `description` decides when the skill loads on its own. Start it with "Use when", and include the words you would actually type.
   - Keep the body under about 150 lines. Put long material in `references/` next to it and link to it. Put fixed steps in `scripts/`.
   - Reach files in the kit with `${CLAUDE_PLUGIN_ROOT}/templates/…`, and files in the skill's own folder with `${CLAUDE_SKILL_DIR}/…`.

3. **Bump the version** in `plugins/<kit>/.claude-plugin/plugin.json` (for example `0.1.0` to `0.1.1`). Without a new version, projects that installed from GitHub keep the old copy.

4. **Validate.**

   ```
   claude plugin validate plugins/<kit> --strict
   ```

5. **Try it** without installing: `claude --plugin-dir plugins/<kit>`, then `/<kit>:<skill-name>`.

6. **Record it**: one line in `CHANGELOG.md` and a row in this README's table. Then commit and push.

7. **Update a project** that already has the kit:

   ```
   claude plugin marketplace update development-kit
   claude plugin update <kit>@development-kit
   ```

An agent is the same idea: one file at `plugins/<kit>/agents/<name>.md` with `name`, `description` and `tools` in the frontmatter, and its instructions as the body. For a reviewer, give it `tools: Read, Grep, Glob` and nothing that edits.

Format details are in [`docs/FORMAT_NOTES.md`](docs/FORMAT_NOTES.md).

## Testing

```
python tests/run_hook_tests.py
```

feeds sample input to every hook script and prints a pass or fail line per case. Run it after changing any hook. It needs nothing but Python.

```
python tests/run_sandbox_tests.py
```

runs the same hooks against two real projects with real ESLint, Ruff, Black and pytest. It looks for them in a `kit-sandbox` folder next to this repo and skips if they are not there; `docs/TESTING.md` says how to build them.

```
claude plugin validate . --strict
claude plugin validate plugins/core-kit --strict
```

checks the marketplace manifest and one kit; repeat the second for each kit.

What was tested, on which machine, and what was not is in [`docs/TESTING.md`](docs/TESTING.md).

## Repository layout

```
development-kit/
├─ .claude-plugin/marketplace.json     the list of kits
├─ plugins/<kit>/
│  ├─ .claude-plugin/plugin.json       name, version, description
│  ├─ skills/<name>/SKILL.md           one folder per skill
│  ├─ agents/<name>.md                 one file per agent
│  ├─ hooks/hooks.json                 which script runs on which event
│  ├─ scripts/                         the hook scripts (Python, standard library only)
│  ├─ templates/                       files the skills copy into projects
│  └─ .mcp.json                        MCP servers (frontend-kit only)
├─ tests/run_hook_tests.py, tests/run_sandbox_tests.py
├─ docs/FORMAT_NOTES.md, docs/TESTING.md
└─ README.md, CHANGELOG.md, THIRD_PARTY.md, LICENSE
```

Kits share no code. Each one carries what it needs, because Claude Code installs a kit by copying its folder alone.

## Rules these kits enforce

- **Git writes are the user's.** Claude reads git and hands over commands as text.
- **No AI attribution.** `init` turns off Claude Code's commit and pull-request attribution in each project, and every template and skill forbids adding it.
- **No invented numbers.** A claim without a test, file or source becomes a `TODO` and a question.
- **No secrets in tracked files.** Keys live in the environment; `.env.example` holds placeholders.

## Third-party work

No third-party code is in this repository. The skills and servers it points to, with their licences, are listed in [`THIRD_PARTY.md`](THIRD_PARTY.md).

## Licence

MIT. See [`LICENSE`](LICENSE).
