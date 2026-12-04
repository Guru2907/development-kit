---
name: session-handoff
description: Use when a work session is ending - the user says "wrap up", "handoff", "save progress", "that's it for today", or asks to update the progress log. Appends what was done, what is next, open questions and the commit commands to docs/PROGRESS.md.
---

# Hand off the session

Append one entry to `docs/PROGRESS.md` so the next session can start without this conversation. The session-start hook prints the last entry, so the entry must make sense on its own.

## 1. Gather the facts

- Run `git --no-pager status --short` and `git --no-pager diff --stat` to see what changed. Skip this if the folder is not a git repository.
- Get the date and time from the system (`Get-Date -Format "yyyy-MM-dd HH:mm"` or `date "+%F %H:%M"`). Do not guess it.
- Recall from this session: what was finished, what was started but not finished, what was verified and how, and what is still undecided.

## 2. Write the entry

Append to the end of `docs/PROGRESS.md`. Never edit or reorder earlier entries. If the file does not exist, create it with a `# Progress log` heading first.

````markdown
## <YYYY-MM-DD HH:MM> - <what this session was about, in a few words>

**Done**
- <finished item> (`path/to/file`)

**Verified**
- <command run and its result, e.g. `python -m pytest -q`: 14 passed>

**Not finished**
- <item, and the exact state it was left in>

**Next**
1. <the first thing to do next session>

**Open questions**
- <question for Gurpreet>

**Commands to commit**
```
git add <files>
git commit -m "<type>: <subject>"
```
````

Rules for the entry:

- The heading starts with `## `. The hook finds entries by that.
- Write for a reader who has not seen this session: full sentences, real file paths, no "the thing we discussed".
- **Verified** lists only checks that were run this session, with their real results. If nothing was run, write "Nothing was run this session."
- If tests are failing or something is broken, say so under **Not finished**.
- Leave out a section only if it would be empty, except **Next**, which always has at least one item.
- No secrets, tokens or personal data in the log.

## 3. Commit commands

Follow the same rules as `/core-kit:commit-helper`: Conventional Commit messages, plain text, no AI attribution. Include `docs/PROGRESS.md` in the `git add` line. Do not run the commands.

## 4. Report

Show the entry that was added and stop.
