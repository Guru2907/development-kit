---
name: plan-feature
description: Use when the user asks for a new feature, a multi-file change or a refactor - anything bigger than a small fix - and before writing any code for it. Produces a short plan (files to touch, tests, risks) and waits for approval.
---

# Plan a feature before coding

Turn the request into a plan the user can approve in under a minute. Write no code until they approve.

## 1. Understand the request

- Read the last entry of `docs/PROGRESS.md` and the project `CLAUDE.md` if they exist.
- Read the files the change will touch. Look for an existing function, component or pattern that already does part of the job, and plan to reuse it.
- If something that changes the design is unclear (which user, which data, what happens on failure), ask up to three short questions now. Do not fill gaps with assumptions.

## 2. Write the plan

Keep it to one screen. Use this shape:

```markdown
## Plan: <feature in a few words>

**Goal:** one sentence on what the user will be able to do afterwards.

**Steps**
1. <step> - `path/to/file` (new | change)
2. ...

**Tests**
- <what each test proves, and the file it goes in>

**Risks and open questions**
- <what could break, what is still unknown>

**Not included**
- <anything adjacent that this plan leaves out on purpose>
```

Rules for the plan:

- Each step is small enough to verify on its own, and names the files it touches.
- Order steps so the project works after each one.
- List tests for the happy path and for the failure cases that matter (bad input, not authorised, not found, external service down).
- If the change needs a new dependency, a database migration, a new environment variable or a deploy change, say so in the steps.
- If the request is larger than about five steps, split it and propose the first slice.

## 3. Stop and wait

End with the plan and nothing else. Do not start step 1 until the user approves or edits the plan.

## 4. After approval

- Do one step at a time. Verify it (run the test, lint or build that covers it) before the next.
- If a step turns out to need something the plan did not cover, stop and say so before widening the change.
- When the last step is done, report what changed and what was verified, and offer `/core-kit:commit-helper` for the commit commands.
