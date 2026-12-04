---
name: submission
description: Use when a hackathon project is about to be submitted - the user says "we're submitting", "final checklist", "prepare the submission", "tag the release", "write the release notes", "is it ready to submit". Runs the final checklist, writes the tag and release notes text, and prints the git commands for the user to run.
---

# Submit

Run the final checklist, write the release notes, and hand over the git commands as text. This skill checks and writes; it does not add features and it does not run git writes.

## 1. Read the rules

- Read `docs/HACKATHON.md` for the deadline, what must be submitted, and the three features.
- Ask for the submission requirements if they are not written down: repo link, live link, video (and its length limit), deck, form fields, team details.
- Get the current time from the system and state how long is left until the deadline.

If the time left is short, say which checks you will do first: the ones that can lose the submission (broken demo, secret in the repo, missing required item).

## 2. Checklist

Check each item for real: run the command, open the link, read the file. Mark it **done**, **not done** or **could not check**, with the evidence.

**The product**
- [ ] The app starts from a fresh clone by following the README, step by step. Do this in a clean folder if time allows.
- [ ] The demo path works in demo mode with the network off (see `/hackathon-kit:deterministic-demo`). State when it was last run and by whom.
- [ ] All three features in `docs/HACKATHON.md` work. A feature that does not is removed from the README and the pitch, not described as working.
- [ ] Tests and lint pass. Report the real counts. If there are no tests, say so.
- [ ] No debug output, test accounts with real passwords, or leftover placeholder text on screen.

**The repository**
- [ ] No secrets: no `.env` tracked, no keys in code, config, notebooks or recordings. Check `git --no-pager ls-files` and search the tracked files.
- [ ] `.env.example` lists every variable, with placeholders.
- [ ] `git --no-pager status` is clean, or what is uncommitted is listed for Gurpreet.
- [ ] Every team member has commits in the history, if the event looks at that. Report what `git --no-pager shortlog -sn` shows; do not rewrite anything.
- [ ] A licence file exists, if the event requires one.

**The README**
- [ ] One line on the problem and the user, at the top.
- [ ] A screenshot or GIF, and the live link if there is one. Open the link.
- [ ] Setup steps that match what you ran above.
- [ ] How to run demo mode, and a note of what is sample or replayed data.
- [ ] Honest results and known gaps. Every number points to a test, a file or a source. Run `/core-kit:honest-claims` on it if core-kit is installed.
- [ ] A team section: who built what.

**The submission items**
- [ ] Each required item exists: video within the length limit, deck, links. Open each link in a private window to confirm it is public.
- [ ] The video shows the same demo path as the script, and says what is replayed.
- [ ] The deployed version, if any, is the same commit that is being tagged.

Stop at the first item that could lose the submission and report it immediately. Do not fix anything beyond a bug on the demo path; the freeze has passed.

## 3. Release notes

Write the text for the tag and the release, from what is actually in the repo:

```markdown
## <Project name> - <event name> submission

**For:** <the one user, in a sentence>
**Does:** <the USP, in a sentence>

### What works
- <feature 1, as built>
- <feature 2>
- <feature 3>

### How to run
<the two or three commands, including demo mode>

### Known gaps
- <what does not work yet, what is sample data, what was not measured>

### Team
- <name>: <what they built>
```

Rules: list only what works. "Known gaps" is never empty; every hackathon project has some. No numbers without a source. No AI attribution line of any kind.

## 4. Git commands, as text

Gurpreet runs these himself. Print them; do not run them.

```
git --no-pager status
git add <files, listed by path>
git commit -m "chore: prepare submission"
git push origin <branch>
git tag -a v0.1.0-<event> -m "<event> submission"
git push origin v0.1.0-<event>
```

- List the files by path. Do not use `git add .`.
- Suggest a tag name and let him change it. Tagging after the push means the tag marks exactly what was submitted.
- If the event wants a GitHub release, give the `gh release create` command as text too, with the notes saved to a file he can pass with `--notes-file`.
- Commit messages and release text are in his name only.

## 5. Report

```
Time to deadline: <h min>
Checklist: <N> done, <N> not done, <N> could not check
Blocking: <items that must be fixed before submitting, or none>
Not blocking: <items to accept or fix if time allows>
Release notes: <shown above / saved to path>
Commands: <shown above>
```

If something blocking remains, say so first and plainly. Do not report the project as ready when it is not.
