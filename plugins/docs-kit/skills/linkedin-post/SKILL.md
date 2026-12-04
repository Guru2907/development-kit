---
name: linkedin-post
description: Use when announcing a project publicly - the user says "write a LinkedIn post", "draft a launch post", "announce this project", "write a post about what I built". Drafts a project launch post in plain English with no hype words, built only on facts from the repo, ending with the repo or live link.
---

# Draft a LinkedIn launch post

A short post that tells a reader what was built, for whom, and what was learned, in the voice of a person talking plainly about their own work. It ends with the link. Every claim in it is true and checkable.

This skill writes a draft. Gurpreet posts it himself.

## 1. Read the project

- The README, the main features, the tests, and any measured results with their evidence.
- The live URL and repo URL. If either is not in the repo, ask. Do not make up a URL.
- What is still unfinished. A good post can say so.

## 2. Ask for what makes it his

In one message:

- Why he built it: the person or problem that started it.
- The hardest part, or the thing that surprised him.
- One thing he would do differently.
- Who to credit (teammates, a mentor, an open-source project), and whether to tag them.
- Which link the post should end with: the repo, the live demo, or both.

If he does not answer, write the draft from the repo alone and mark the personal lines as `[TODO: …]` for him to fill. Do not invent a backstory, a feeling or a lesson for him.

## 3. Structure

Keep it between about 120 and 220 words. Short paragraphs of one to three sentences, with a blank line between them, because the feed shows only the first lines before "see more".

1. **Opening (first two lines):** the problem and who has it, or the plain statement of what he built. This is what shows before the cut, so it carries the point.
2. **What it does:** two or three concrete things a user can do. A short list is fine.
3. **How it is built:** the one or two engineering choices worth mentioning, in plain words, with the reason.
4. **What was hard or what he learned:** specific to this project.
5. **What is not done yet:** one honest line, if it applies.
6. **Credit:** teammates or sources, if any.
7. **The link, last.** The repo or live link on its own line at the end. If the first request is slow because the server sleeps, say so next to the link.

Hashtags: at most three, specific (`#FastAPI`, `#RAG`), on the last line after the link, or none.

## 4. Plain English, no hype

Write it the way he would explain the project to a classmate.

- **Do not use:** excited, thrilled, proud to announce, humbled, game-changing, revolutionary, cutting-edge, state-of-the-art, blazing fast, seamless, robust, powerful, leverage, unlock, supercharge, journey, passionate, "I'm happy to share".
- No opening question used as bait ("Ever wondered…?"), no "Here's what I learned 👇", no one-word lines for drama.
- No emoji as bullets or decoration. One or two in the whole post at most, and none is fine.
- No exclamation marks after the first paragraph, and at most one in the post.
- First person, active voice, past tense for what was done.
- Name the tools he used once, where relevant. Do not list every dependency.

## 5. Honesty

- Every number comes from the repo with its conditions, or from Gurpreet with a source. "Answered N of M test questions with the right citation", with the real counts, is fine if the eval output says so. A bare percentage with no sample size is not.
- No user counts, testimonials, rankings or "used by" claims without evidence.
- Do not call it "production-ready", "secure" or "scalable". Say what it does: "every query is scoped to the signed-in user, with tests for it".
- Describe team work as his part.
- If the post would be stronger with a fact that does not exist yet, list it for him; do not write it in.

Run the draft against `/core-kit:honest-claims` if core-kit is installed.

## 6. Output

Give the post as plain text in one block, ready to paste. LinkedIn does not render Markdown, so no `**bold**`, no headings, no Markdown links: write URLs in full.

Then give:

```markdown
**Word count:** <N>
**Ends with:** <the link>
**Claims and their evidence**
| Claim | Source |
|---|---|
| … | `<file or link>` |

**For Gurpreet to fill or confirm**
- <each [TODO] in the draft>
- <people to tag>

**Before posting:** check the link opens, the repo is public, and the README shows the demo.
```

Offer one alternative opening line, so he has a choice. Do not produce several full versions unless asked.
