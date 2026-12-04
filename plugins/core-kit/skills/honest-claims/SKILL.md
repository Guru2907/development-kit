---
name: honest-claims
description: Use when writing or reviewing a README, landing page, portfolio, resume bullet, pitch or post that states numbers or results - or the user asks "is this honest", "check my claims", "can I defend these numbers". Checks that every number and claim points to a test, file or source, and flags the ones that do not.
---

# Check claims against evidence

Every number and every factual claim in public text must point to something a reader could check: a test, a file in the repo, a command's output, or an outside source. This skill finds the claims and sorts them by whether that evidence exists.

It reports. It does not rewrite the text unless the user asks.

## 1. Collect the claims

Read the text the user points to (default: `README.md`, then any landing or profile data file). List each statement that is one of:

- A number: accuracy, speed, latency, percentage, count of users, tests, endpoints, requests, cost, time saved.
- A comparison: "faster than", "reduces", "improves", "outperforms".
- A capability: "supports X", "handles Y", "works offline", "secure", "production-ready".
- A fact about people: users, testimonials, team roles, awards, rankings.
- A status: "live at <url>", "deployed", "CI passing", "100% test coverage".

Skip plain descriptions of what the code is for.

## 2. Look for the evidence

For each claim, look in this order and stop at the first hit:

1. A test that proves it. Run the test if that is quick and safe; otherwise read it.
2. A file that shows it: code, config, an eval script and its saved output, a benchmark log, a data file.
3. A command whose output shows it (a test count, a route list, a bundle size). Run it and record the result.
4. An outside source: a link to a paper, documentation, a dataset or a public page. Open the link and confirm it says what the claim says.

Check a link by opening it. A link that does not load is not evidence.

## 3. Sort each claim

| Verdict | Meaning |
|---|---|
| **Backed** | Evidence found and it matches the claim. |
| **Mismatch** | Evidence found, but it says something different (README says 95%, the eval output says 88%). |
| **Unbacked** | No evidence found. This includes numbers with no test, eval or source behind them. |
| **Vague** | Cannot be checked as written ("blazing fast", "robust", "secure"). |

Rules:

- A number measured once on one machine is backed only if the text says so ("on my laptop, 20 runs").
- A result on a small or hand-picked sample must state the sample size.
- "Users", testimonials and awards are unbacked unless there is a source.
- If wins are shown, the known misses must be shown next to them. Flag a results section with no limitations.

## 4. Report

```markdown
## Claims check: <file>

| # | Claim (quoted) | Verdict | Evidence or what is missing |
|---|---|---|---|
| 1 | "…" | Backed | `tests/test_x.py::test_y`, passed today |
| 2 | "…" | Unbacked | No test or eval produces this number |

**To fix**
- #2: either add <the specific test or eval that would back it>, or remove the number.

**Facts only Gurpreet can supply**
- <question>
```

- Quote each claim exactly, with its line number.
- For each mismatch, unbacked or vague claim, say what would make it backed, or give the honest wording the evidence does support.
- Never supply a missing number yourself. Leave a `TODO` and ask.
- If everything is backed, say so in one line.
