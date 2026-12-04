---
name: kickoff
description: Use when a hackathon is starting - the user says "kick off the hackathon", "we have a hackathon this weekend", "plan the hackathon", "write HACKATHON.md", or shares a problem statement or theme. Writes docs/HACKATHON.md with one specific user, their cost and its source, three features, owners, a timeline with a freeze time, and a demo script.
---

# Kick off a hackathon

Write `docs/HACKATHON.md`, the one page the team builds from. It fixes the user, the three features and the freeze time before any code is written.

Never overwrite an existing `docs/HACKATHON.md`. If one exists, read it, say what is missing or weak, and ask before changing anything.

## 1. Collect the facts

Ask for what is not already given. Group the questions; do not ask one at a time.

- **Event:** name, start time, submission deadline, time zone, judging criteria if published, and what must be submitted (repo, video, deck, live link).
- **Team:** who is on it and what each person is strongest at.
- **Problem:** the theme or problem statement, and the idea so far.

Get the current date and time from the system. Do not guess it.

## 2. Pin down one user and their cost

This comes first, before features.

- **One specific user.** A person in a situation: "a first-time borrower comparing two loan offers on their phone", not "people who take loans". If the user is vague, offer two or three sharper versions and ask which is true.
- **Their cost today,** in time or money.
- **The source for that cost:** a link, a report, a named interview, or something the team measured.

Do not supply the cost or the source yourself. If the team has no number, write `TODO` in both fields and give them the fastest ways to get one: a public report to look for, or three people to ask before the build starts. A cost with no source does not go into the pitch.

If you look for a source on the web, open the page, confirm it says what the claim says, and record the exact link. Never cite from memory.

## 3. Cut to three features

- Write the USP as one sentence: for this user, we do this, so that cost goes away.
- List every feature idea. For each, ask: does it serve the USP, and will a judge see it in the demo?
- Keep at most **three**. Everything else goes under "Not now" in the document, to be looked at only after the core demo is done and rehearsed.
- If the team wants four, ask which one they would drop if they lost half a day. That one goes to "Not now".

## 4. Owners

- Each feature has one owner.
- **Every person owns a piece that is visible in the demo.** If someone's work would be invisible (only setup, only docs), re-split until it is not.
- Agree the working rule: each person commits every 1 to 2 hours, on work that runs.

## 5. Timeline and freeze

Work back from the submission deadline:

| Point | Rule of thumb |
|---|---|
| Submission deadline | Given |
| Full rehearsal | Leaves time to fix what the rehearsal finds, then submit calmly |
| **Freeze** | Leaves time for bug fixes, recording a backup video, and the rehearsal |
| Core demo works on the replay path | Around the halfway point |

Propose times and let the team adjust them. Then write the freeze as an ISO time with an offset on its own line, exactly in this form:

```
FREEZE_AT: 2026-12-06T18:00:00+05:30
```

The freeze hook reads this line. After that time, only bug fixes are allowed: no new flows, tours or landing polish. Say this to the team now, while it is easy to agree to.

If the freeze time is not decided yet, write `FREEZE_AT: TODO` and list it as an open question. The hook stays silent until it is a real time.

## 6. Demo script

Write the demo as the user's journey: what the user does, what the screen shows, which feature it proves. Keep it to what fits in about 90 seconds. Every feature appears in it; a step that shows none of the three is cut.

State the demo mode: the demo runs from seeded or replayed data and works with the network off. Live mode is a bonus. Point to `/hackathon-kit:deterministic-demo` for building it.

## 7. Write the file

Start from `${CLAUDE_PLUGIN_ROOT}/templates/HACKATHON.template.md` and fill every placeholder. Where a fact is missing, write `TODO` and add the question to "Open questions". Leave no `{{...}}` placeholder in the file.

Fill the "Evidence" table only with numbers that have a source or a planned measurement. Leave it empty rather than fill it with hopes.

## 8. Report and stop

Show:

- The path written.
- The user, the USP and the three features, in four lines.
- The freeze time, in the team's local time.
- Every `TODO`, as a question. Put the cost and its source first if they are missing.

Then give the git commands, as text, to commit the file. Do not start building.
