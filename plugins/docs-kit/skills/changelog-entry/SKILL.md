---
name: changelog-entry
description: Use when changes need recording in the changelog - the user says "update the changelog", "add a changelog entry", "what changed since the last release", "prepare release notes" - or work has just been finished and CHANGELOG.md exists. Writes a Keep a Changelog entry from the actual git diff.
---

# Add a changelog entry

Write what changed for a person using the project, taken from the real diff, in the Keep a Changelog format. The changelog is for readers; it is not a copy of the commit log.

## 1. Read what changed

Use read-only git. Do not run any git write.

```
git --no-pager status --short
git --no-pager diff
git --no-pager diff --staged
git --no-pager log --oneline -20
```

- For uncommitted work, the two diffs are the source.
- For work since the last release, find the last version tag with `git --no-pager tag -l` and read `git --no-pager log <tag>..HEAD --oneline` and `git --no-pager diff <tag>..HEAD --stat`, then the files that matter.
- Read untracked files listed by `status` directly.

Then read the changed code enough to say what each change means for a user. A file name is not a changelog line.

If the folder is not a git repository, ask the user what changed and say the entry is based on their description.

## 2. Decide what belongs

Include changes a user, an API client or a contributor setting up the project would notice:

- New features, changed behaviour, removed features.
- Bug fixes, described by the symptom that is gone.
- Security fixes.
- Changes to setup: a new environment variable, a migration to run, a new required version.

Leave out: refactors with no behaviour change, formatting, test-only changes, internal renames, and changes to the changelog itself. If the whole diff is internal, say there is nothing to add and stop.

## 3. Sort into the standard groups

Use only these headings, in this order, and only the ones that have entries:

| Heading | For |
|---|---|
| `### Added` | New features |
| `### Changed` | Changes to existing behaviour |
| `### Deprecated` | Features that will be removed later |
| `### Removed` | Features removed now |
| `### Fixed` | Bug fixes |
| `### Security` | Vulnerability fixes |

## 4. Write the lines

- One line per change, starting with a capital letter, written for a user: "Added a retry button to the error state on the projects page."
- Say what changed and, where it is not obvious, what the user must do: "Added `PROXY_SECRET` (required in production). Set it on the host before deploying."
- Mark a breaking change at the start of its line with `**Breaking:**` and say how to migrate.
- Only what the diff shows. Do not claim a speed-up, a percentage or a fix that the diff and tests do not demonstrate. A performance line needs a measurement and a link to it, or it is written without a number.
- No commit hashes, no file lists, no internal jargon.
- No author credit lines, and no AI attribution.

## 5. Put it in the file

The file is `CHANGELOG.md` at the repo root. If it does not exist, create it with:

```markdown
# Changelog

All notable changes to this project are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
```

Then:

- **Ordinary work:** add the lines under `## [Unreleased]`, inside the right group. Merge with groups already there; do not create a second `### Added`.
- **Cutting a release** (only when the user asks): rename the Unreleased content to `## [X.Y.Z] - YYYY-MM-DD`, with the date from the system, and leave a fresh empty `## [Unreleased]` above it. Newest version first.
- **Choosing the version:** suggest one from the changes (a breaking change raises the major number, a new feature the minor, fixes only the patch; before 1.0.0, breaking changes raise the minor) and let the user confirm. Update the version in `package.json` or `pyproject.toml` only if asked.
- If the file has comparison links at the bottom, update them to match. Do not add links to a repository URL you have not seen.

Never rewrite or reorder entries for versions already released.

## 6. Report

Show the lines added and where. List any change you left out as internal, so the user can overrule you. If a release was cut, give the commands as text for the user to run, for example:

```
git add CHANGELOG.md
git commit -m "docs: update changelog for X.Y.Z"
git tag vX.Y.Z
```

Do not run them.
