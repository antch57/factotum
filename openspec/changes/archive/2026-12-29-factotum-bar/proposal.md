# Proposal

## Why

The user wants a part of the bottom of the terminal that belongs to Factotum: "our first UI portion", custom, and not shared with or replaced by anyone's status line. The first slice shows the client and the connectors the session is hooked into, each with a state of `ok`, `reauth` or `not connected`, as AgentDeck's bar did. Today Factotum only writes `factotum: <client>` into Claude Code's single status line, which a user's own status line can replace.

## What Changes

- **A Factotum bar.** A small Claude Code mod, shipped in the Factotum install at `mods/factotum-bar/`, draws one row in Claude Code's band directly above the prompt, like a status bar: `factotum: personal` at the left, and `connectors: jira ok, datadog reauth, github not connected` right-aligned at the right.
  - The band is Claude Code's own extension point for mods. Each mod gets its own row there, so no status line or other mod can replace it.
  - It works in the terminal, the Desktop app and the VS Code extension.
- **Loaded only by Factotum.** `factotum <client>` adds `--plugin-dir <install>/mods/factotum-bar` and one environment variable, `FACTOTUM_BAR`, holding the client name, the cleaned connector names and the state-check command.
  - Nothing is installed into the user's other Claude Code sessions.
  - It ships with `brew install`, the release archive and a source clone, because the formula installs every tracked file.
- **Connector names.** Python reads the keys of `mcpServers` from the two connector files Factotum already passes with `--mcp-config`. They are cleaned (only `A-Z a-z 0-9 . _ -`, at most 24 characters), repeats are dropped, and at most four are shown, then `+N more`.
- **Connector state.** About once a minute the mod runs a new hidden subcommand, `factotum.py connector-state <client>`, with the documented `$.process.run`. That asks Claude Code itself for MCP status, using the quiet print-mode check the user approved: hooks off, no saved session, no model request, the same connector files. `connected` becomes `ok`, `needs-auth` becomes `reauth`, `failed` becomes `not connected`. Anything else shows the name alone.
  - It is started by the session's mod, so there is no watcher, lock or cache file.
  - It prints only names and words, and writes nothing to disk.
  - It stops `claude` within 25 seconds (inside `$.process.run`'s 30-second default), and any failure quietly shows names alone.
- **An off switch.** A new Factotum setting, `bar` (default `true`). With `bar: false`, Factotum adds neither the flag nor the variable.
- **Unchanged.** The existing status line (`factotum: <client>`, its `status_line` switch and step-aside rule) stays as it is, as the fallback.
- **Docs.** `docs/reference/settings.md`, `docs/reference/files.md`, `docs/harness.md`, `DESIGN.md`, `docs/guides/connectors.md`, plus a short note for builders that tests stay lean.

## Capabilities

### New Capabilities

- `factotum-bar`: the Factotum-owned row in Claude Code's band above the prompt. It covers how a launch loads it, where the connector names come from and how they are cleaned, the row's text, the once-a-minute state check, and the `bar` off switch.

### Modified Capabilities

None. The client status line is unchanged.

## Impact

- Code: `factotum.py`: `claude_launch()`, `launch()` (the environment variable), `KEYS`, `load_settings()` and `resolve()` for `bar`, a hidden `connector-state` subcommand in `main()`, and small helpers. New `mods/factotum-bar/`: `.claude-plugin/plugin.json`, `hooks/hooks.json`, `hooks/register.js` (plain JavaScript; Claude Code loads it directly, with no build step or Node.js needed) and one test file.
- Tests: about 8 in `tests/test_core.py` (CI runs them), plus about 4 mod tests run locally with `claude plugin test` (no session, sign-in or network). CI is unchanged.
- Requirements: mods need Claude Code 2.1.287 or later; the repo already requires 2.1.295. No new dependency for users.
- Not covered: claude.ai account connectors, plugin MCP servers, and user or project MCP scopes. Also out of scope for now: a bottom-right `BesidePrompt` cell (it needs fullscreen rendering) and anything beyond client and connectors.
- Packaging: `scripts/package.py` archives every tracked file (`git ls-files`, minus `Formula/` and the two formula files), and both formulas run `libexec.install Dir["*"]`, so `mods/` ships with no packaging change. One package test asserts it.
- Release: branch from `origin/beta`, PR into `beta`. Merging publishes a beta prerelease, so the merge waits for the user.
