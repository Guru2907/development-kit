---
name: ci-setup
description: Use when a project needs continuous integration - the user says "add CI", "set up GitHub Actions", "run tests on every push", "add a CI badge", "why is CI failing". Writes a GitHub Actions workflow with lint and tests that runs fully offline, using a mock LLM and SQLite or a service container.
---

# Set up CI

One GitHub Actions workflow that lints and tests on every push and pull request, with no secrets and no network calls to outside services.

## 1. Look first

- If `.github/workflows/` already has a workflow, read it and extend it. Do not add a second one that does the same job.
- Detect the stack and find the real commands: the test command, the lint command, the format check. Use the commands the project actually has. Run each one locally first; a workflow built on a command that fails locally will fail in CI.
- Note where the backend lives (repo root or a subfolder) and the runtime version the project uses.

## 2. Make the tests offline first

CI must pass with no API keys. Before writing the workflow, check:

| Dependency | In CI |
|---|---|
| LLM calls | `LLM_MODE=replay`, with recordings committed. No key is set, so a test that tries a live call fails loudly |
| Database (SQLAlchemy) | SQLite through `DATABASE_URL`, when the code does not rely on PostgreSQL-only features |
| Database (PostgreSQL-only features, or MongoDB) | A service container in the workflow, reachable on `localhost` |
| Other external APIs | Faked in tests |
| Secrets such as `JWT_SECRET` | A throwaway value written in the workflow, clearly not a real secret |

If a test needs the network or a real key, fix the test first. Do not add the key to CI to make it pass.

Search the tests for anything that would call out: provider SDK clients created without the fake, raw HTTP calls, hard-coded production URLs. Report what you find.

## 3. Write the workflow

Start from the template and adjust it to the project:

- Python: `${CLAUDE_PLUGIN_ROOT}/templates/ci.yml`
- Node: `${CLAUDE_PLUGIN_ROOT}/templates/ci.node.yml`

Write it to `.github/workflows/ci.yml`. If that file exists, show the difference and ask before changing it.

Adjust:

- The runtime version, to match the project.
- `working-directory` and cache paths, if the backend is in a subfolder.
- The install step, to match how the project declares dependencies.
- The lint, format and test commands, to the ones that passed locally in step 1. Remove a step for a tool the project does not use; do not leave a step that will always fail.
- The service container: keep it only if the tests need it.
- For a full-stack repo, add a second job for the frontend (install, lint, build, test) so the two run in parallel.

Keep from the template:

- `permissions: contents: read`, so the workflow token cannot write to the repo.
- `concurrency` with `cancel-in-progress`, so a new push cancels the older run.
- `timeout-minutes`, so a hung test does not run for hours.
- Dependency caching.

**Action versions:** the templates pin major versions that were current when they were written. Check the latest major version of each action before committing, and update the workflow if it has moved.

Do not add: deploy steps, steps that push commits or tags, or anything that needs a secret. Those are separate decisions for Gurpreet.

## 4. Verify what can be verified locally

- Run the exact commands from the workflow locally, with the same environment variables set, in a clean shell. Report the real results.
- Check the YAML parses.
- The workflow itself only runs on GitHub. Say plainly that it has not run yet; do not report CI as passing until a real run is green.

## 5. Hand over

Give Gurpreet:

1. The git commands, as text, to commit the workflow.
2. What to look for after pushing: the run under the repository's Actions tab.
3. A badge line for the README, to add only after the first green run:

   ```markdown
   ![CI](https://github.com/<owner>/<repo>/actions/workflows/ci.yml/badge.svg)
   ```

4. If the run fails, ask for the log of the failing step and fix the cause. Do not loosen the check to make it pass.

## 6. Report

List the jobs and steps, the commands each runs, how each outside dependency is replaced, the local results of those commands, and the fact that the first real run is still to come.
