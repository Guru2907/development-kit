# Third-party work

**No third-party code is copied into this repository.** Everything below is referenced only: a skill you install from its own repository when you choose to, or a server that `npx` or `uvx` downloads and runs on your machine.

Each entry was checked on 2026-12-04: the repository exists, its licence was read, and the commit shown was the latest on its default branch that day.

## Recommended skills

Listed in [`plugins/frontend-kit/skills/add-recommended-skills/references/recommended.md`](plugins/frontend-kit/skills/add-recommended-skills/references/recommended.md), which also holds the install commands. Installed only when you pick them.

| Repository | What is referenced | Licence | Commit checked | Ships its own plugin manifest |
|---|---|---|---|---|
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | `design-taste-frontend` skill | MIT | `952435f63acece7d2fcb4b4d3c1786c1c43603e0` | Marketplace file only |
| [anthropics/skills](https://github.com/anthropics/skills) | `frontend-design` skill (inside the `example-skills` plugin) | Apache-2.0, from the skill's own `LICENSE.txt`. The repository has no root licence file | `6e83444ffacecd38b93d1be8381967de84a427f6` | Marketplace file only |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | `vercel-react-best-practices`, `web-design-guidelines`, `deploy-to-vercel` | **No LICENSE file.** The README says MIT, and one skill's frontmatter says `license: MIT` | `5a37a6329fbad3666c3207392a6a7c0110e92efb` | No |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | `shadcn` skill | MIT | `9c96bbc1bbcc076aa14f7cf55af1da479220f8bf` | No |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | `emil` plugin | MIT | `f2a50de0df80919bea4a498af1c7d2b38bce5ebf` | Yes |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `impeccable` plugin | Apache-2.0 | `63469aab280ac4e0829ef97f85f7a224c85569ca` | Yes |
| [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) | `web-quality-skills` plugin | MIT | `afa8da942115f2961fdbfa80807ea0b232ff6c00` | Yes |
| [blader/humanizer](https://github.com/blader/humanizer) | `humanizer` skill | MIT | `a32f24407364c74c812b43c15926d638bee1e072` | Yes |

Notes:

- **vercel-labs/agent-skills** is referenced, not copied, because it has no licence file. Do not copy its files into this or any other repository on the strength of the README line alone.
- **pbakaus/impeccable**: its README says installing it adds command hooks and that telemetry is on by default. The recommended list repeats that warning.
- The repositories that ship a plugin manifest are **not** listed in this marketplace's `marketplace.json`. You install them from their own marketplaces, so nothing third-party installs under the `development-kit` name.

## Tools the kits run but do not contain

| Tool | Used by | Licence | Commit checked | How it runs |
|---|---|---|---|---|
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) (`@playwright/mcp`) | frontend-kit `.mcp.json` | Apache-2.0 | `1c3292069e5e04b6f206734eaa64464c6fc10cea` | `npx @playwright/mcp@latest`, downloaded at first use |
| [upstash/context7](https://github.com/upstash/context7) (`@upstash/context7-mcp`) | frontend-kit `.mcp.json` | MIT | `87db9cee348f295c711a792586430bc3861e228d` | `npx -y @upstash/context7-mcp`, no API key configured |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) (`skills` CLI) | Install commands in the recommended list | MIT | `71e158fd4abf3aa2f1c9d51d06e83d74a1cfa862` | `npx skills add …`, only when you run it |

Both MCP entries use `@latest` or no version, so the code that runs is whatever is current when you start a session, not the commit above.

## Optional, not loaded by default

Described in [`plugins/backend-kit/templates/MCP_OPTIONAL.md`](plugins/backend-kit/templates/MCP_OPTIONAL.md). They run only if you copy an entry into a project's `.mcp.json`.

| Tool | Licence | Commit checked | Note |
|---|---|---|---|
| [github/github-mcp-server](https://github.com/github/github-mcp-server) | MIT | `ded51aa89719d1b33ff6055516adc8d4ae5ab910` | The hosted endpoint is used; needs `GITHUB_PERSONAL_ACCESS_TOKEN` |
| [crystaldba/postgres-mcp](https://github.com/crystaldba/postgres-mcp) | MIT | Not recorded | A community server. The former official `@modelcontextprotocol/server-postgres` is archived and unmaintained. Needs `DATABASE_URI` and `uvx` |

## Adding something here

Before referencing or copying anyone's skill:

1. Read its LICENSE file. MIT and Apache-2.0 are fine. "Personal use only", no licence, or anything unclear means reference it at most; do not copy it.
2. If the repository ships its own plugin manifest, point to it. Do not copy it.
3. Add a row above with the repository, the licence as you read it, and the commit you looked at.
