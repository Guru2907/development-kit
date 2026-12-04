# Recommended third-party skills

Checked on 2026-12-04: each repository exists, its licence was read, and its install command was copied from its README. None of this code is copied into development-kit. Commit hashes are in `THIRD_PARTY.md` at the repo root.

One lead skill per stage.

| Stage | Skill | Repository | Licence | For |
|---|---|---|---|---|
| Art direction (pick one) | `design-taste-frontend` | Leonxlnx/taste-skill | MIT | A strong visual direction, away from generic layouts |
| Art direction (pick one) | `frontend-design` | anthropics/skills | Apache-2.0 (the skill's own LICENSE.txt; the repo has no root licence) | Same job; pick this or the one above, not both |
| Components | `vercel-react-best-practices` | vercel-labs/agent-skills | No LICENSE file; README says MIT | React component and rendering practices |
| Components (only with `components.json`) | `shadcn` | shadcn-ui/ui | MIT | Using shadcn/ui components correctly |
| Motion | `emil` plugin (21 skills) | emilkowalski/skills | MIT | Animation decisions and review |
| Design critique, first | `impeccable` | pbakaus/impeccable | Apache-2.0 | Critique and polish commands |
| Design critique, second | `web-design-guidelines` | vercel-labs/agent-skills | No LICENSE file; README says MIT | Review against interface guidelines |
| Launch audit | `web-quality-skills` plugin | addyosmani/web-quality-skills | MIT | Performance, Core Web Vitals, accessibility, SEO |
| Copy | `humanizer` | blader/humanizer | MIT | Removing AI-sounding phrasing from text |
| Deploy | `deploy-to-vercel` | vercel-labs/agent-skills | No LICENSE file; README says MIT | Deploying to Vercel |

## Read before installing

- **vercel-labs/agent-skills** has no LICENSE file in the repository. Its README states MIT. Installing it for your own use is what the README invites; do not copy its files into another repo.
- **pbakaus/impeccable**: its README says the install adds command hooks that "run even when you deny the model's own commands", and that telemetry is on by default and can be turned off. Read that README section before installing.
- **Art direction**: taste-skill and frontend-design do the same job. Installing both gives conflicting direction.

## Install commands

Two kinds of command appear below.

- `npx skills add …` uses the `skills` CLI (vercel-labs/skills, MIT). It needs Node 22.20 or later and installs into the current project's `.claude/skills/` by default. `-a claude-code` limits it to Claude Code. `--copy` copies files instead of symlinking, which avoids needing extra rights on Windows.
- `claude plugin …` installs a plugin from that author's own marketplace. `--scope project` records it in this project's `.claude/settings.json`. The plugin files are still downloaded to `~/.claude/plugins/`.

The plugin commands in each README are written as `/plugin marketplace add …` and `/plugin install …`, typed inside Claude Code. The `claude plugin …` lines here are the shell form of the same commands with `--scope project` added, taken from the Claude Code CLI reference, not from those READMEs.

Run every command from the project root.

### Art direction: taste-skill

```
npx skills add https://github.com/Leonxlnx/taste-skill --skill "design-taste-frontend" -a claude-code --copy
```

### Art direction: frontend-design

It ships inside the `example-skills` plugin, together with Anthropic's other example skills.

```
claude plugin marketplace add anthropics/skills --scope project
claude plugin install example-skills@anthropic-agent-skills --scope project
```

### Components: vercel-react-best-practices

```
npx skills add vercel-labs/agent-skills --skill vercel-react-best-practices -a claude-code --copy
```

### Components: shadcn (only if `components.json` exists)

```
npx skills add shadcn/ui --skill shadcn -a claude-code --copy
```

### Motion: emilkowalski/skills

```
claude plugin marketplace add emilkowalski/skills --scope project
claude plugin install emil@emilkowalski --scope project
```

### Design critique, first: impeccable

Its README gives `/plugin marketplace add pbakaus/impeccable`, then installing "Impeccable" from the `/plugin` menu. It does not state the install id; from the repo's manifests it is `impeccable@impeccable`.

```
claude plugin marketplace add pbakaus/impeccable --scope project
claude plugin install impeccable@impeccable --scope project
```

### Design critique, second: web-design-guidelines

```
npx skills add vercel-labs/agent-skills --skill web-design-guidelines -a claude-code --copy
```

### Launch audit: web-quality-skills

```
claude plugin marketplace add addyosmani/web-quality-skills --scope project
claude plugin install web-quality-skills@addy-web-quality-skills --scope project
```

### Copy: humanizer

```
npx skills add blader/humanizer -a claude-code --copy
```

### Deploy: deploy-to-vercel

```
npx skills add vercel-labs/agent-skills --skill deploy-to-vercel -a claude-code --copy
```

## Not yet run from this kit

These commands were read from the sources above. Whether each one runs cleanly on this machine is recorded in `docs/TESTING.md`, and only for the ones that were actually run.
