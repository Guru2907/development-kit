---
name: pitch-builder
description: Use when preparing the pitch for a hackathon or demo day - the user says "write the pitch", "make the slides", "what do we say to the judges", "write the demo script", "prepare the presentation". Produces a slide outline and a 90-second demo script in a fixed order - problem and user, evidence, cost, solution, demo in the user's journey, before and after, tech, team.
---

# Build the pitch

Write a slide outline and a 90-second demo script into `docs/PITCH.md`. The order is fixed, and every number in it can be defended.

## 1. Gather

- Read `docs/HACKATHON.md`: the user, the cost and its source, the USP, the three features, the demo script, the evidence table.
- Read the README and look at what is actually built. The pitch describes the product as it is at freeze, not as planned.
- Ask for: the time limit for the pitch, whether slides are allowed, the judging criteria, and who presents which part.

If the cost has no source, or a feature in the plan is not working, say so now. Those change the pitch.

## 2. The order

Use this order. Do not open with the tech or the team.

| # | Slide | What it must do |
|---|---|---|
| 1 | **Problem and user** | Name the one specific user and their situation in a sentence a judge can picture |
| 2 | **Evidence** | Show the problem is real: the source, a quote, a number with where it came from |
| 3 | **Cost** | What it costs that user today, in time or money, with the source on the slide |
| 4 | **Solution** | The USP in one sentence, then the three features as three short lines |
| 5 | **Demo** | The product, following the user's journey from the problem to the result |
| 6 | **Before and after** | The same user, side by side: what they did before, what they do now |
| 7 | **Tech** | How it works, in one diagram and three lines. What was hard, and what is replayed in the demo |
| 8 | **Team** | Who built what. Each person names their demo-visible piece |

Close by repeating the user and the one-sentence USP. Put the repo and live links on the last slide.

For each slide write: a title that states the point (not a label), at most three short lines or one visual, and the speaker's words. One idea per slide.

## 3. Only defensible numbers

Go through every number and claim in the pitch:

- It has a source the team can show, or a measurement the team made and can repeat. Put the source on the slide, small.
- A result on a small sample states the sample: "12 of 15 test cases", not a bare percentage.
- **Show misses next to wins.** If it works on 12 of 15, say what the 3 were. Judges trust a team that shows its failures.
- No invented users, testimonials, market sizes or accuracy figures. No "up to", "blazing", "revolutionary".
- Say plainly what is replayed or sample data in the demo.
- "Before and after" compares real things: the user's current steps against the product's steps as built.

Anything that cannot be backed is cut or reworded to what is true. List what was cut and why, so the team can decide whether to go and get the evidence.

Never fill a gap with a number of your own. Write `TODO` and ask.

## 4. The 90-second demo script

Write it as a table the presenter can read from:

| Time | Presenter says | Presenter does | Screen shows |
|---|---|---|---|
| 0:00 | … | … | … |

Rules:

- It follows the user's journey: start in the user's problem, end on the result that removes their cost.
- All three features appear. Nothing else does: no settings, no sign-up, no tour of every page.
- It runs in demo mode on seeded and replayed data (see `/hackathon-kit:deterministic-demo`). Name the mode in the script.
- About 90 seconds spoken aloud, which is roughly 200 to 220 words. Count the words and give the count. Adjust to the event's real limit if it differs.
- One presenter drives; one person speaks. Decide who.
- Add one line for what to say if a step fails: move to the backup video, keep talking.

## 5. Likely questions

List the five questions judges are most likely to ask, with honest answers of two sentences each. Always include: what does not work yet, how the numbers were measured, and what is different from the nearest existing tool. An answer of "we did not test that" is acceptable; a made-up answer is not.

## 6. Write and report

Write `docs/PITCH.md` with three parts: slide outline, demo script, likely questions. If the file exists, show what would change and ask first.

Report:

```
Pitch written: docs/PITCH.md
Slides: 8, in the fixed order
Demo script: <N> words, about <N> seconds
Numbers used: <N>, each with its source
Cut for lack of evidence: <list, or none>
Still TODO: <facts only the team can supply>
```

Then remind the team to rehearse it aloud, timed, from start to finish, at least twice before the deadline. A pitch that has only been read silently has not been tested.
