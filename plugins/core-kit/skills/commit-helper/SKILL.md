---
name: commit-helper
description: Use when work is ready to commit - the user says "commit this", "write a commit message", "what should I commit", or a step has just been finished and verified. Reads the git diff, proposes Conventional Commit messages and prints the git commands as text for the user to run.
---

# Propose a commit

Gurpreet runs every git write himself. This skill reads the diff and gives him the commands as text. It never runs `git add`, `git commit` or any other git write.

## 1. Read the changes

```
git --no-pager status --short
git --no-pager diff
git --no-pager diff --staged
```

For a long diff, read `git --no-pager diff --stat` first, then the files that matter. Untracked files appear only in `status`; read them directly.

## 2. Check before proposing

Stop and tell the user if any of these is true:

- A `.env` file, a key, a token or a database URL with a password is among the changes.
- Build output, `node_modules`, a virtual environment or other generated files are among the changes. Suggest the `.gitignore` line.
- Tests or lint for the changed code were not run this session, or failed. Say which.

## 3. Group the changes

One commit per logical change. If the diff mixes unrelated work (a feature plus a formatting sweep, say), propose separate commits, each with its own file list. If two changes sit in the same file and cannot be split by file, say so and propose one commit that names both.

## 4. Write each message

Format: `<type>(<optional scope>): <subject>`

| Type | Use for |
|---|---|
| `feat` | New behaviour the user can see |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `test` | Tests only |
| `refactor` | Code change with no behaviour change |
| `perf` | Faster or lighter, same behaviour |
| `style` | Formatting only |
| `build`, `ci` | Dependencies, build config, CI workflow |
| `chore` | Anything else that does not touch app code |

- Subject: imperative mood ("add", not "added"), lower case, no full stop, 72 characters or fewer.
- Describe what changed and why, from the diff. Do not claim anything the diff does not show.
- Add a body only when the reason is not obvious from the subject. Wrap it at 72 characters.
- A breaking change gets `!` after the type and a `BREAKING CHANGE:` line in the body.
- The message is in Gurpreet's name only: no co-author trailer, no AI attribution line, no emoji footer.

## 5. Print the commands

Give one fenced block per commit, ready to paste into PowerShell:

```
git add path/to/file1 path/to/file2
git commit -m "feat(auth): add refresh token rotation"
```

- List files by path. Do not use `git add .` or `git add -A`.
- For a message with a body, use a second `-m`: `git commit -m "subject" -m "body"`.
- Escape a double quote inside a message as `\"`, or reword to avoid it.
- Do not add `git push`. Mention it only if the user asks.

Then stop. Do not run anything.
