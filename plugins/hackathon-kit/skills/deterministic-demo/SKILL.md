---
name: deterministic-demo
description: Use when preparing a demo that must not fail on stage - the user says "make the demo reliable", "add demo mode", "seed the data", "what if the wifi dies", "the API might be down during judging", "record a replay" - or once the core flow of a hackathon project works. Adds seeded or replayed sample data and a demo mode switch, so the demo runs the same way every time and works offline.
---

# Make the demo deterministic

The demo follows one path, and that path gives the same result every time with the network off. Live mode stays available as a bonus. A judge remembers the demo that crashed.

## 1. Fix the demo path

Read the demo script in `docs/HACKATHON.md`. If there is none, ask for the steps before going further.

For each step, list what it depends on:

| Step | Depends on | Could fail because |
|---|---|---|
| Upload a statement | File picker, parser | Wrong file chosen on stage |
| Get the summary | LLM call | Rate limit, slow response, different answer each run |
| Show the chart | Database rows | Empty database on the demo laptop |

Everything in the right-hand column gets removed from the demo path by the steps below.

## 2. Seed the data

- Write a seed script that puts the database into the exact state the demo starts from: the demo user, their records, anything a list or chart shows.
- The script is safe to run again: it resets the demo data to the same state each time.
- Fixed values only. No random data, no "now" timestamps that change what the screen shows; use fixed dates or dates relative to a fixed anchor.
- Keep the demo files (the document to upload, the image to analyse) in the repo, in one folder, named in the order they are used.
- The seed data is realistic but invented, and labelled as sample data wherever it could be mistaken for real results. Never use real people's personal data.

## 3. Replay the slow and flaky parts

For every call that leaves the machine (an LLM, a third-party API, a model download):

- Record the real response once, on the real demo inputs, and save it in the repo.
- In demo mode, return the recording. A missing recording is an error shown clearly, never a silent live call.
- If the backend already has a replay mode (see `/backend-kit:llm-integration`, `LLM_MODE=replay`), use it. Do not build a second mechanism.
- Recordings come from real runs of the real system. Do not hand-write a better answer than the model gave. If the real answer is not good enough to demo, change the input or fix the feature.
- Check each recording before it is committed: no key, no token, no personal data.

If the real call takes several seconds, keep a short, honest delay in replay so the loading state is seen, and say in the pitch that this run is replayed.

## 4. One switch

- One setting turns demo mode on: an environment variable such as `DEMO_MODE=1` (and `LLM_MODE=replay`), read in one place.
- The frontend reads the mode from the backend's health endpoint or its own environment, and shows a small visible "Demo data" label while it is on. Never hide that the demo is replayed.
- With the switch off, the app behaves exactly as before. Demo code paths do not leak into live mode.
- Starting the demo is one documented command or two: seed, then start.

## 5. Remove the remaining risks

- Fonts, icons and scripts load locally, not from a CDN.
- No sign-in step on stage that needs email or an outside identity provider: seed a demo user and a ready session, or a one-click demo sign-in that exists only in demo mode.
- Anything large (a model file, a dataset) is already on the laptop.
- The app starts from a cold boot without a network.

## 6. Prove it

Do this for real, and report what happened:

1. Turn the network off (aeroplane mode, or unplug).
2. Run the seed and start the app in demo mode.
3. Walk the full demo script. Note any step that hangs, errors or looks different from the last run.
4. Reset and walk it a second time. The screens must match the first run.
5. Turn the network back on and confirm live mode still works, if live mode is part of the plan.

Gurpreet or a teammate does the network-off run on the actual demo laptop. A run on another machine does not count as proof for that laptop.

Then record a backup video of the demo-mode run, in case the laptop fails.

## 7. Document it

Add a short "Demo" section to the README or `docs/HACKATHON.md`: the commands to seed and start, how to switch modes, which data is sample data, and which parts are replayed.

## Report

```
Demo path: <N> steps
Seeded: <what, and the command>
Replayed: <which calls, and where the recordings live>
Switch: <the setting>
Offline run: passed twice | failed at step <N>: <why> | not done yet
Still live in the demo path: <anything that needs a network, and why>
```

If the offline run has not been done, say so. Do not call the demo deterministic on the strength of the code alone.
