---
name: scope-guard
description: Use when someone proposes a new feature, page, flow, integration or bit of polish during a hackathon - "let's also add", "what if we", "it would be cool if", "can we quickly add", "one more thing" - and before building anything that is not already in docs/HACKATHON.md. Checks the idea against the three features and says no if it does not serve them.
---

# Scope guard

During a hackathon, every new idea is checked against `docs/HACKATHON.md` before any code is written. The default answer is no. Extra features are how a team ends up with five half-working things and no demo.

## 1. Read the plan

Read `docs/HACKATHON.md`: the user, the USP, the three features, the "Not now" list, the demo script and `FREEZE_AT`.

If the file does not exist, say so and offer `/hackathon-kit:kickoff`. Without the three features written down there is nothing to check against.

Get the current time from the system and compare it with `FREEZE_AT`.

## 2. Classify the request

| The request is | Answer |
|---|---|
| A bug fix on the demo path | **Yes**, at any time, including after the freeze |
| Work needed to finish one of the three features as written | **Yes**, before the freeze |
| A change that makes the demo deterministic or able to run offline | **Yes**, before the freeze. After it, only if the demo is broken without it |
| A new feature, page, flow, integration, setting or data source | **No**, unless it replaces one of the three (see step 3) |
| Polish: animations, onboarding tours, landing page, empty states nobody will see, refactors, dark mode | **Not now.** Only after the core demo is done and rehearsed, and never after the freeze |
| Anything after the freeze that is not a bug fix | **No** |

Be strict about what counts as a bug fix: something in the demo path that worked or was meant to work, and does not. "It would be better if" is not a bug.

If the request seems to be one of the three features but larger than what was written (a "small" extension), treat the extra part as a new feature.

## 3. If it is a no

Say no plainly, in one or two sentences, with the reason tied to the plan:

- Which of the three features it does not serve, or
- That the core demo is not done and rehearsed yet, or
- That the freeze has passed.

Then:

- Add the idea to the "Not now" list in `docs/HACKATHON.md` so it is not lost, with one line on why it was parked.
- If the person believes it is better than one of the current three, offer the only allowed trade: **swap, not add.** Ask which of the three it replaces, what that costs in work already done, and whether the feature's owner agrees. A swap changes `docs/HACKATHON.md` first, and is not available after the freeze.

Do not build a "quick version" of a rejected idea. Do not soften the no into a maybe.

## 4. If it is a yes

Say which feature and which demo step it serves, then do the work. Keep it to what was asked.

## 5. When the core demo is done early

Ideas from "Not now" open up only when all of these are true:

- All three features work end to end on the replay path.
- The demo has been rehearsed once, timed, from start to finish.
- The freeze has not passed.

Then pick the one parked idea that most improves what a judge sees in the demo. One at a time.

## Reply format

```
Scope check: <the idea in a few words>
Verdict: yes | no | not now | swap only
Why: <one sentence tied to the user, the USP or the freeze>
Time to freeze: <h min> | passed <h min> ago
Next: <what happens now: build it, parked in "Not now", or the swap question>
```
