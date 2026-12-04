# Optional MCP servers

backend-kit loads no MCP server by default. `mcp.optional.json` in this folder holds two you can turn on per project. Neither contains a secret: both read theirs from an environment variable.

## How to turn one on

1. Copy the entry you want from `mcp.optional.json` into a `.mcp.json` file at the root of your project (create the file with a top-level `"mcpServers"` object if it does not exist).
2. Set the environment variable it needs, in your shell or user environment. Do not write the value into `.mcp.json`.
3. Restart Claude Code and approve the server when asked. Check it with `/mcp`.

To turn it off again, delete the entry or switch it off in `/mcp`.

## github

- Server: GitHub's official MCP server (github/github-mcp-server, MIT), the hosted version at `https://api.githubcopilot.com/mcp`.
- Needs: `GITHUB_PERSONAL_ACCESS_TOKEN`, a GitHub personal access token. Give it the smallest scopes that cover what you want Claude to read.
- Caution: with a token that can write, this server lets Claude create issues, comments and pull requests. core-kit's git-guard covers the `git` and `gh` commands only; it does not cover this server. Use a read-only token if you want reads only.

## postgres

- Server: crystaldba/postgres-mcp (MIT), a community server. The old official `@modelcontextprotocol/server-postgres` is archived and unmaintained, and the MCP project names no official replacement.
- Needs: `DATABASE_URI`, a PostgreSQL connection string, and the `uvx` command (part of `uv`).
- The entry uses `--access-mode=restricted`, which the server's README recommends unless writes are needed. Keep it that way.
- Point it at a local or development database. Do not give it the production connection string.

## Not tested here

These two entries were written from each server's README on 2026-12-04 and have not been run from this kit: `uvx` is not installed on the machine it was built on, and no token was used. Treat the first run as the test.
