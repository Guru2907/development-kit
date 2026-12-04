---
name: add-recommended-skills
description: Use when the user asks which extra frontend skills to install, says "add the recommended skills", "install the design skills", "set up skills for this project", or wants a third-party skill for art direction, components, motion, design critique, launch audit, copy or deploy. Shows the vetted list and installs only what the user picks, into the current project.
---

# Add recommended third-party skills

Show the user the list in [references/recommended.md](references/recommended.md), let them pick, and install only what they pick, into this project. Nothing is installed without a clear yes for that specific item.

These skills are other people's work. This kit does not contain or copy them; it only points to them.

## 1. See what is already there

Before offering anything:

- Look at the skills available in this session, and at `.claude/skills/` in the project.
- Mark anything on the list that is already available as "already installed" and do not offer to install it again. Gurpreet's own machine already has some of these installed for all projects.
- Check `components.json`: the shadcn/ui skill is offered only if it exists.

## 2. Show the list

Read [references/recommended.md](references/recommended.md) and present its table: stage, skill, what it is for, licence, and whether it is already installed.

Tell the user, in these words or close to them:

- One lead skill per stage. For art direction, pick taste-skill **or** frontend-design, not both.
- Two notes from the reference file must be repeated when relevant: `vercel-labs/agent-skills` has no LICENSE file (its README says MIT), and `pbakaus/impeccable` installs command hooks and has telemetry on by default.

Then ask which ones they want. Wait for the answer.

## 3. Install what was picked

For each pick, one at a time:

1. Show the exact command from the reference file and what it will change (files under `.claude/skills/`, or a plugin install).
2. Wait for a yes.
3. Run it from the project root.
4. Confirm it worked: the skill folder exists, or the install command reported success.

Rules:

- Use the per-project command from the reference file. Do not add `--global`, `-g` or `--scope user`.
- `npx skills add` commands include `--copy` here, because symlinks need extra rights on Windows.
- A plugin-based install registers that author's marketplace and downloads the plugin into `~/.claude/plugins/`, even at project scope. Say this before running it, since it touches the user's global Claude folder.
- If a command fails, show the output and stop. Do not try a different install route or copy the skill's files by hand.
- If a command in the reference file no longer works, the repo may have changed. Say so and point to the repo's README; do not guess a new command.

## 4. Report

List what was installed, where, and what was skipped. Then give the git commands, as text, to commit any new files under `.claude/skills/` and any change to `.claude/settings.json`. Do not run them.

Remind the user that new skills load at the next session, or after `/reload-plugins` for plugin installs.
