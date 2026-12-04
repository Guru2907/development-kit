# Format notes

What the official Claude Code docs say about the formats this repo uses. Read on 2026-12-04. Everything in this repo follows these notes; if the docs change, update this file first.

"Not stated" means the docs are silent, so the behaviour is untested until `docs/TESTING.md` says otherwise.

## Sources

Three of the URLs in the original brief have moved. Current pages, all under `https://code.claude.com/docs/en/`:

| Topic | Page |
|---|---|
| Plugins overview (was `/plugins`) | `plugins/overview` |
| Manifest reference (was `/plugins-reference`) | `plugins/manifest-reference` |
| Create a marketplace (was `/plugin-marketplaces`) | `plugins/create-marketplace`, `plugins/marketplace-reference` |
| Components, CLI, install, dependencies | `plugins/components`, `plugins/cli-reference`, `plugins/install`, `plugins/dependencies` |
| Team setup | `plugins/org` |
| Skills | `skills` |
| Subagents | `sub-agents` |
| Hooks | `hooks`, `hooks-guide` |
| MCP | `mcp` |
| Settings keys | `settings-reference` (`settings` now covers only files and precedence) |

## 1. Marketplace

File: `.claude-plugin/marketplace.json` at the repo root. Relative plugin sources resolve from the repo root, not from `.claude-plugin/`.

```json
{
  "name": "development-kit",
  "description": "…",
  "owner": { "name": "…" },
  "plugins": [
    { "name": "core-kit", "source": "./plugins/core-kit", "description": "…" }
  ]
}
```

- Required: `name`, `owner` (with `name`), `plugins`. `description` is optional, but validation warns without it.
- Each entry needs `name` and `source`. A relative `source` must start with `./`.
- Keep the entry `name` equal to the plugin's `plugin.json` `name`. The entry name is the install id; the manifest name is the namespace prefix.
- Do not set `version` in both the entry and `plugin.json`. This repo sets it only in `plugin.json`.
- Unknown keys are ignored at runtime and reported only by validation.
- Many marketplace names are reserved (anything that looks official, such as `claude-plugins-official` or `anthropic-plugins`). `development-kit` is not one of them.
- A missing source directory passes validation and fails only at install.

**Local path vs GitHub.** Added from a local path, plugins load in place and edits apply at the next session or `/reload-plugins`. Added from GitHub, plugins are copied to `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/` and the version rules in section 2 apply.

Seen on 2.1.336 (see `docs/TESTING.md`): installing from a local folder also creates the `cache/<marketplace>/<plugin>/<version>/` copy, but sessions load each kit from the source folder; `claude plugin list --json` shows both paths (`installPath` and `readFromFolder`).

## 2. Plugin

```
plugins/core-kit/
├─ .claude-plugin/plugin.json   ← only this file goes in .claude-plugin/
├─ skills/<skill-name>/SKILL.md
├─ agents/<agent-name>.md
├─ hooks/hooks.json
├─ .mcp.json
├─ scripts/                     ← convention only; Claude Code does not scan it
└─ templates/                   ← convention only
```

`plugin.json`: `name` is the only required key. This repo uses `name`, `version`, `description`, `author`.

- `name` is kebab-case. Names starting with `claude-` or `anthropic-` are rejected.
- **`version` pins users.** With a version set, GitHub installs stay on the cached copy until the string changes. Bump it on every change you want users to receive.
- Component path overrides (`skills`, `agents`, `hooks`, `mcpServers`) are not needed with the standard layout. If used, paths must start with `./`, and `agents`/`commands` replace the default folder while `skills` adds to it.
- **Nothing outside the plugin's own folder is copied on install.** A plugin cannot reference `../shared`. This is why each kit carries its own scripts.
- A `CLAUDE.md` at the plugin root is not loaded and validation warns about it.
- A top-level `bin/` folder blocks claude.ai and Cowork distribution. Use `scripts/`.
- Plugins can declare `dependencies` on other plugins. This repo does not, so each kit installs alone.

## 3. Skills

File: `skills/<skill-name>/SKILL.md`, YAML frontmatter then Markdown. Invoked as `/<plugin>:<skill>`, for example `/core-kit:init`.

- All frontmatter fields are optional; `description` is recommended. This repo sets `name` and `description`.
- `description` plus `when_to_use` is cut at 1,536 characters in the skill listing. It is what Claude matches against to auto-load the skill.
- Docs limit for the body is 500 lines. This repo keeps a stricter 150.
- Supporting files are plain Markdown links from `SKILL.md`. The docs show `reference.md` and `scripts/`; a `references/` folder is this repo's convention, not theirs.
- Other fields available: `argument-hint`, `disable-model-invocation`, `user-invocable`, `allowed-tools` (pre-approves tools for the turn; it does not restrict), `model`, `context: fork`, `agent`, `paths`.
- Substitutions in plugin skill bodies: `$ARGUMENTS`, `${CLAUDE_SKILL_DIR}` (the skill's own folder), `${CLAUDE_PLUGIN_ROOT}` (the plugin folder), `${CLAUDE_PROJECT_DIR}`.
- If the frontmatter YAML does not parse, the skill still loads with no fields set. Unknown fields are ignored silently.
- No length or lowercase rule for skill names is stated. This repo uses lowercase kebab-case.

## 4. Subagents

File: `agents/<agent-name>.md`, YAML frontmatter then the system prompt. Named `<plugin>:<agent>`, for example `core-kit:code-reviewer`.

- Required: `name` (no `:`), `description`.
- `tools` is a comma-separated list. Omitted means the agent inherits every tool. Read-only reviewers use `tools: Read, Grep, Glob`.
- An agent with `Bash` can still change files through it. Where a reviewer needs Bash, the no-edit rule is in its prompt.
- Do not give a reviewer `memory`: it adds Read, Write and Edit.
- MCP tools from a plugin server are named `mcp__plugin_<plugin>_<server>__<tool>`. To grant all Playwright tools from frontend-kit: `mcp__plugin_frontend-kit_playwright__*`.
- **Ignored in plugin agents:** `permissionMode`, `hooks`, `mcpServers`, `initialPrompt`. Ship hooks and MCP servers at the plugin level instead.
- Supported in plugin agents: `name`, `description`, `model`, `effort`, `maxTurns`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `isolation`, `color`.

## 5. Hooks

File: `hooks/hooks.json`. The top-level `"hooks"` wrapper is required; a bare event map fails to load.

```json
{
  "description": "…",
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|PowerShell",
        "hooks": [
          {
            "type": "command",
            "command": "python",
            "args": ["${CLAUDE_PLUGIN_ROOT}/scripts/git_guard.py"],
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

**Command forms**

- With `args` (exec form) there is no shell, and `${CLAUDE_PLUGIN_ROOT}` is substituted as a plain string. The docs prefer this for any hook that references a path placeholder. This repo uses it everywhere.
- On Windows, exec form needs a real `.exe`. `python.exe` and `py.exe` work. `.cmd` shims such as `npx` and `eslint` do not; call `node <script>` instead.
- Without `args` (shell form) the command runs in Git Bash on Windows, or PowerShell if Git Bash is missing.
- `timeout` is in seconds. Default is 600 for command hooks.
- `onFailure` (`"continue"` or `"block"`) needs v2.1.295 or later.

**Matchers**

- Letters, digits, `_`, `-`, `,` and `|` only: exact tool names, so `Edit|Write` matches those two tools. Anything else is treated as an unanchored regex. Case-sensitive.
- **Shell commands on Windows can arrive through the `PowerShell` tool.** A hook that inspects commands must match `Bash|PowerShell`.
- File tools are `Edit`, `Write` and `NotebookEdit`. `MultiEdit` does not appear in the docs.

**Input (JSON on stdin)**

- Common: `session_id`, `cwd`, `hook_event_name`, `permission_mode`; inside a subagent also `agent_id` and `agent_type`.
- For a plugin agent, `agent_type` is the namespaced name, for example `backend-kit:test-writer`. The docs do not say this; it was read from a live hook call on 2.1.336. In the main session both keys are absent.
- `PreToolUse` / `PostToolUse`: `tool_name`, `tool_input`, `tool_use_id`. `PostToolUse` adds `tool_response`.
- `tool_input` for Bash and PowerShell: `command`. For Write: `file_path`, `content`. For Edit: `file_path`, `old_string`, `new_string`.
- **`file_path` is absolute and uses backslashes on Windows.** Normalise before comparing.
- `SessionStart`: `source` is `startup`, `resume`, `clear`, `compact` or `fork`.
- `Stop`: `stop_hook_active`, `last_assistant_message`.

**Output**

| Goal | How |
|---|---|
| Block a tool call (`PreToolUse`) | Exit 0 and print `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "…"}}`. The reason is shown to Claude. Exit 2 with the message on stderr also blocks. |
| Warn without blocking (`PreToolUse`) | Exit 0 and print JSON with `systemMessage` (shown to the user) and/or `hookSpecificOutput.additionalContext` (shown to Claude). No `permissionDecision`. |
| Report lint results (`PostToolUse`) | Exit 0 and print `hookSpecificOutput.additionalContext`. The edit is never undone. |
| Add context at session start | Print plain text to stdout. |
| Do nothing | Exit 0 with no output. |

- `hookSpecificOutput` must include `hookEventName`.
- Exit codes other than 0 and 2 are non-blocking errors: the user sees a "hook failed" notice and the action proceeds. The exception is a shell-form guard hook on Windows without Git Bash, which can block. This is another reason to use exec form.
- `additionalContext`, `systemMessage` and plain stdout are each capped at 10,000 characters.

**Disabling**

- There is no per-hook disabled flag. Plugin hooks register when the plugin loads.
- `"disableAllHooks": true` in settings turns off all hooks.
- An optional hook in this repo is therefore registered but gated by an environment variable inside its script.

## 6. MCP servers

File: `.mcp.json` at the plugin root.

```json
{
  "mcpServers": {
    "playwright": { "command": "npx", "args": ["@playwright/mcp@latest"] }
  }
}
```

- `${VAR}` and `${VAR:-default}` expand in `command`, `args`, `env`, `url` and `headers`. An unset variable with no default stays as literal text and warns.
- A plugin server shows in `/mcp` as `plugin:<plugin>:<server>`.
- **There is no per-server disabled flag.** A user can toggle a server off in `/mcp`. Optional servers in this repo ship as a template file that is not loaded.
- Whether `npx` needs a `cmd /c` wrapper on Windows is not stated in the Claude Code docs. Tested on 2.1.336 on Windows 11: plain `"command": "npx"` starts both servers, so no wrapper is used.

## 7. Settings

**Attribution off** (the key that replaces the deprecated `includeCoAuthoredBy`):

```json
{ "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
```

Empty strings hide the commit trailer and the pull-request footer. `"attribution": false` does the same but needs v2.1.281 or later and makes older versions skip the whole file, so this repo uses the object form.

**Team setup** in a project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "development-kit": { "source": { "source": "github", "repo": "<owner>/development-kit" } }
  },
  "enabledPlugins": {
    "core-kit@development-kit": true
  }
}
```

- The `extraKnownMarketplaces` key must equal the marketplace's `name`.
- These settings apply only after the teammate accepts the workspace trust dialog.
- **`enabledPlugins` does not install anything from GitHub.** Each teammate runs `claude plugin install <kit>@development-kit --scope project` once per clone.

## 8. Commands

| Task | Command |
|---|---|
| Validate | `claude plugin validate <path> --strict` (run on the repo root and on each plugin folder; the root check does not open skill or agent files) |
| Add marketplace, local | `claude plugin marketplace add ./development-kit` (a local path must start with `./` or `../`, or be absolute) |
| Add marketplace, GitHub | `claude plugin marketplace add <owner>/development-kit` |
| Install | `claude plugin install <kit>@development-kit --scope user\|project\|local` (default `user`) |
| Try without installing | `claude --plugin-dir ./plugins/core-kit` |
| Reload in a session | `/reload-plugins` |
| In-session equivalents | `/plugin marketplace add …`, `/plugin install …`, `/plugin validate …` |

Scopes write to `~/.claude/settings.json` (user), `.claude/settings.json` (project) or `.claude/settings.local.json` (local). Removing a marketplace uninstalls its plugins.
