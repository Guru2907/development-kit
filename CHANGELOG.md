# Changelog

All notable changes to this marketplace are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each kit has its own version in its `plugin.json`; this file records them together.

## [0.1.0] - 2026-12-04

First version. All five kits are at 0.1.0.

### Added

**Marketplace**

- `.claude-plugin/marketplace.json` listing five kits: core-kit, frontend-kit, backend-kit, docs-kit, hackathon-kit. Each installs on its own.
- `docs/FORMAT_NOTES.md`: the plugin, skill, agent, hook, MCP and settings formats as read from the official docs.
- `tests/run_hook_tests.py`: feeds sample hook input to every hook script and checks the result.
- `tests/run_sandbox_tests.py`: runs the hooks against two real projects with real ESLint, Ruff, Black and pytest.
- `docs/TESTING.md`: what was tested, the results, what was fixed, and what was not tested.
- `LICENSE`: MIT. Each kit's `plugin.json` names the same licence.

**core-kit**

- Skills: `init`, `plan-feature`, `session-handoff`, `commit-helper`, `honest-claims`.
- Agents: `code-reviewer`, `security-reviewer`, `test-runner`.
- Hooks: git-guard (blocks git and `gh` writes from the Bash and PowerShell tools), secret-guard (blocks real-looking secrets in files git tracks), progress-context (prints the last entry of `docs/PROGRESS.md` at session start).
- Templates: `CLAUDE.base.md`, `PROGRESS.template.md`, `settings.template.json` (turns off commit and pull-request attribution).

**frontend-kit**

- Skills: `design-brief`, `build-section`, `ui-states`, `responsive-pass`, `a11y-pass`, `perf-pass`, `data-driven-content`, `add-recommended-skills`.
- Agents: `design-reviewer`, `a11y-reviewer`, `content-checker`.
- Hook: lint-on-edit for `.js`, `.jsx`, `.ts`, `.tsx` and `.css`.
- MCP servers: Playwright and Context7, with no API keys.
- Templates: `CLAUDE.frontend.md`, `DESIGN.template.md`, `profile.template.json`.
- A list of recommended third-party skills with licences and install commands.

**backend-kit**

- Skills: `api-endpoint`, `db-model-migration`, `auth-setup`, `llm-integration`, `rag-pipeline`, `guardrails`, `rate-limit-and-abuse`, `error-handling-logging`, `deploy-backend`, `ci-setup`.
- Agents: `api-reviewer`, `test-writer`, `db-reviewer`, `llm-reviewer`.
- Hooks: lint-on-edit for Python (ruff, Black) and JavaScript; test-writer-guard (keeps the test-writer agent to test files); tests-on-stop (off unless `GK_TESTS_ON_STOP` is set).
- Reference code with its own offline tests: an LLM client with fallback chain, retries and replay mode, and a RAG core with chunking, distance threshold, no-answer path and eval scoring.
- Templates: `CLAUDE.backend-python.md`, `CLAUDE.backend-node.md`, `.env.example`, `ci.yml`, `ci.node.yml`, and optional MCP entries for GitHub and Postgres that are not loaded by default.

**docs-kit**

- Skills: `recruiter-readme`, `architecture-diagram`, `decisions-log`, `changelog-entry`, `resume-bullets`, `linkedin-post`.
- Agent: `docs-checker`.

**hackathon-kit**

- Skills: `kickoff`, `scope-guard`, `deterministic-demo`, `pitch-builder`, `submission`.
- Agent: `judge`.
- Hook: freeze-warn (warns, without blocking, when editing after the `FREEZE_AT` time in `docs/HACKATHON.md`).

### Known limits

See `docs/TESTING.md` for what was tested, on which machine, and what was not.
