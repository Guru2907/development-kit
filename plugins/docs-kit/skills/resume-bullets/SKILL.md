---
name: resume-bullets
description: Use when turning a project into resume or CV content - the user says "write resume bullets", "add this project to my resume", "how do I describe this on my CV", "make bullets for my internship application". Reads the repo and writes bullets as "what I did + how or with what + what changed", with no invented numbers, and lists the facts the user must supply.
---

# Write resume bullets from the repo

Each bullet says **what I did + how or with what + what changed**. Every part is something Gurpreet can explain and defend in an interview, because it is in the code or he measured it.

## 1. Read the project

- The README, the main modules, the tests, the CI workflow, the deploy config, and any eval or benchmark output.
- `git --no-pager log --oneline -30` and `git --no-pager shortlog -sn` to see what was built and by whom. In a team project, this matters: a bullet claims only his own work.
- Count things from the code when a count is useful (endpoints, tests, models), by running a command or reading the files. Record how each count was obtained.

## 2. Ask what the code cannot tell you

Ask in one message. These decide what can be claimed:

- **His own part.** Solo or team? Which parts did he build himself?
- **The target role** (backend, AI engineer, full-stack), so the right work leads.
- **Real outcomes he has evidence for:** measurements, users, a hackathon placing, a merged pull request, a deployment in use.
- **Dates and context:** when, how long, for what (course, hackathon, open source, personal).

Use only what he answers. Anything unanswered becomes a `TODO` in the list at the end, never a guess.

## 3. Find the strongest true material

Look for work that shows engineering judgement, and note the file that proves each item:

- A design decision with a reason: a fallback chain ordered by measured reliability, an approval gate on tool calls, a no-answer path that skips the model.
- Tests that prove a property: user A cannot read user B's data, tests run offline, injection cases.
- Something shipped: deployed and reachable, CI running, a merged open-source contribution.
- A measured result with its conditions.
- A hard problem and how it was solved.

Prefer three strong bullets to six thin ones.

## 4. Write the bullets

The shape:

> **<Strong verb> <what I built or did>** using <how / with what>, **<what changed as a result>**.

| Part | Rule |
|---|---|
| What I did | Starts with a past-tense verb that names real work: built, designed, implemented, wrote, migrated, reduced, fixed. Not "worked on", "helped with", "responsible for", "utilised" |
| How / with what | The specific technique or tools, only ones he used in this project and can discuss |
| What changed | The result: what became possible, safer, faster or verified |

The "what changed" part, in order of preference:

1. **A measured number with its conditions**, from a test, eval or log in the repo: "answering N of M golden-set questions with a correct citation".
2. **A countable fact from the code:** "covered by N tests that run offline in CI".
3. **A verifiable capability:** "so a provider outage degrades to a rule-based answer instead of an error".

Never write a number that is not in the repo or supplied by Gurpreet with a source. Do not write percentages of improvement unless both the before and after were measured. If a bullet would be stronger with a number that does not exist yet, write it without one and add the missing measurement to the list in step 6.

Other rules:

- One line each where possible, two at most. No full stop needed; be consistent.
- No "I", no adjectives doing the work of evidence ("robust", "scalable", "efficient", "cutting-edge").
- No skill, tool or responsibility he did not actually use or hold. Team work is described as his part: "Built the retrieval pipeline for a team project", not the whole product.
- Each bullet must survive the question "tell me more about that". If he could not answer, cut it.

## 5. Give variants

For each project, give:

- **Three to four bullets**, strongest first.
- A **one-line project header**: name, one-phrase description, stack, links (repo, live).
- If he named a target role, order and word the bullets for it, and say which bullet to drop first if space is short.

## 6. Report

```markdown
## Resume bullets: <project>

**Header:** <Project> | <one phrase> | <stack> | <links>

- <bullet>
- <bullet>
- <bullet>

### Evidence for each claim
| Claim in the bullets | Where it is proven |
|---|---|
| <"N tests that run offline"> | `<command or file>`, counted <date> |

### Facts Gurpreet must supply
- <question whose answer would add or strengthen a bullet>
- <measurement that does not exist yet, and how to get it>

### Left out, and why
- <a claim that could not be backed>
```

The "Facts Gurpreet must supply" list is required. If it is empty, say that every claim is already backed and by what.
