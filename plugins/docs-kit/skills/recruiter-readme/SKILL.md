---
name: recruiter-readme
description: Use when writing or rewriting a project's README for people who will judge the project quickly - the user says "write the README", "make the README recruiter-ready", "improve my README", "polish this repo for my portfolio" - or a project is about to be made public or linked from a resume. Produces a README with a one-line problem and user, a demo slot, a live link, the stack, a Mermaid architecture diagram, setup steps, honest results with known gaps, and a Team section, with every number linked to a test or file.
---

# Write a recruiter-ready README

A reader gives a README about a minute. In that minute it must say what problem this solves and for whom, show it working, and prove the claims. Everything in it is true and checkable.

## 1. Read the project before writing

Do not write from the project's name or from memory of the conversation. Read:

- The entry points, the routes or pages, the main modules, the tests, the CI workflow and the deploy config.
- `package.json`, `pyproject.toml` or `requirements*.txt` for the real stack and the real commands.
- `.env.example` for the variables a new user must set.
- Any eval output, benchmark log or saved test result that could back a number.
- The existing README. Keep what is true and useful in it.

Run the test suite if that is quick and safe, and note the real counts. If you cannot run it, say so; do not state a count you did not see.

## 2. Collect what only Gurpreet knows

Ask for these in one message, and leave a `TODO` in the README for any that is not answered. Never fill one in yourself.

- The specific user and their problem, in his words.
- The live URL, if it is deployed.
- The demo GIF or screenshot (he records it; you leave the slot).
- Team members, their roles, and what each built. For a solo project, just his name and links.
- Any result he wants to state, and where the evidence for it is.

## 3. Write the sections, in this order

Start from the skeleton in [references/readme-skeleton.md](references/readme-skeleton.md). Keep the order; a reader scanning from the top should meet the most important thing first.

| Section | Rule |
|---|---|
| Title and one line | The problem and the user in one sentence: "<what it does> for <who>, so that <outcome>". No tagline, no adjectives |
| Demo | A GIF or screenshot directly under the one line. If none exists yet, leave the marked slot with a `TODO` and say what to record |
| Live link | The URL, plus a note if the first request is slow because the server sleeps. If not deployed, say "Not deployed" |
| What it does | Three to five bullets, each a thing a user can do. Only features that work today |
| Stack | Grouped (frontend, backend, data, AI, deploy). Only what the manifests show is used |
| Architecture | One Mermaid diagram drawn from the code, with two or three sentences under it. Use `/docs-kit:architecture-diagram` |
| Setup | Numbered steps that work on a fresh clone: prerequisites with versions, install, environment variables, database setup, run, test. Commands copied from the real scripts |
| Results | What was measured, how, on what, with a link to the test, eval output or file for every number |
| Known gaps | What does not work, was not measured, or was cut. Always present |
| Team | Names, roles, and what each person built |

## 4. The evidence rule

- **Every number links to its source**: a test file, an eval output, a CI run, a file in the repo. Use a relative link so it works on GitHub.
- A number with no source is removed and listed for Gurpreet as a question. It is not softened into "around" or "up to".
- State the conditions: sample size, the machine, the date. "N of M golden-set questions, see `docs/rag-eval.md`" (with the real counts) is acceptable. A bare percentage with no sample size and no link is not.
- No users, testimonials, awards or rankings without a source.
- Capabilities are stated as what the code does, not as qualities. Write "passwords are hashed with bcrypt and every query is scoped to the signed-in user", not "secure".
- Wins and misses sit together. If results are shown, Known gaps is not empty.

After drafting, check the result with `/core-kit:honest-claims` if core-kit is installed, or apply the same check by hand.

## 5. Make setup steps real

- Take every command from the project's own scripts and config. Do not write a command you have not seen defined.
- Walk through the steps in order against the repo: does each file, script and variable they mention exist?
- List every required environment variable with a placeholder and one line on where to get the value. Never a real value.
- Say which steps you ran and which you only read. Offer the `docs-checker` agent for a full check.

## 6. Style

- Plain words and short sentences. No "blazing fast", "robust", "seamless", "cutting-edge", "revolutionary".
- No badges that are not real. A CI badge goes in only after a green run exists.
- No emoji headings, no table of contents for a README under about 150 lines.
- Relative links for files in the repo; they must resolve.
- No AI attribution line anywhere in the file.

## 7. Write the file and report

If `README.md` exists, show the difference and ask before replacing it. Do not overwrite it silently.

```markdown
## README written: <path>

**Sections:** <list, with any left as TODO>
**Numbers stated:** <each number -> its source>
**Removed for lack of evidence:** <claim> ...
**Setup steps:** <ran: ... | read only: ...>
**Needs from Gurpreet:** <demo recording, live URL, team details, ...>
```

Then give the git commands to commit it, as text. Do not run them.
