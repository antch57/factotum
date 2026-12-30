# Proposal

## Why

The user wants the Factotum bar fixed at the bottom of the terminal, slim, and without tmux. The mod placements on `beta` (a row above the prompt, a `BesidePrompt` corner in fullscreen) scroll with the chat, so the user rejected them. The only thing Claude Code keeps at the bottom of the terminal is its status line, and the user already sees Factotum's `factotum: <client>` there. So the bar grows out of that line, and the mod goes.

## What Changes

- **The status line becomes the bar.** When Factotum owns the status line (the `status_line` setting is on and neither the client nor the user has a `statusLine` of their own), it shows two rows at the bottom of Claude Code:
  - row 1: `factotum: <client>` (unchanged)
  - row 2, only when the client has connectors: `connectors: jira ok · datadog reauth · github not connected`, right-aligned to the terminal width that Claude Code passes in `COLUMNS`, and left-aligned when `COLUMNS` is missing or the row does not fit. At most 4 names, then ` +N more`. Names are cleaned as today (`A-Z a-z 0-9 . _ -`, at most 24 characters). No secrets.
- **Fast and non-blocking.** The status line command is a hidden `factotum.py status-line <client>`. It never runs `claude` itself. It reads a small cached result and prints straight away. When the cache is 45 seconds old or more, missing or broken, it starts a detached background check (the existing `connector-state` probe, one at a time per client, cut off at 25 s) and still prints what it has. States older than 3 minutes, or no cache, show names alone. The launch settings set `refreshInterval: 10` so an idle session also picks up new states. A broken connector shows within about a minute.
- **The cache** is `~/.factotum/clients/<client>/state/connectors.json` (mode 0600, in the existing 0700 `state/` folder). It holds only a timestamp and `{cleaned name: word}`. Factotum's existing rules hold: no Claude settings file, client or user, is ever written; only the launch settings Factotum already regenerates at every launch change.
- **Fallback.** If Python or `factotum.py` cannot run, the command still prints `factotum: <client>` from plain `sh`.
- **The step-aside rule is unchanged.** A user's or client's own `statusLine` still wins, and then no Factotum line (and no connectors row) shows.
- **Removed (beta only; looks breaking, but the mod never reached a stable release):**
  - `mods/factotum-bar/` (mod, hooks, tests) and its launch wiring: `--plugin-dir`, the `FACTOTUM_BAR` environment variable, `BAR_MOD`, and the `.gitignore` lines for the mod's generated files.
  - The `bar` setting. `status_line` is the one switch for the whole bar. A `bar` key a user already set gets the existing one-line `warning: <file>: ignoring unknown key bar`, and nothing else changes.
  - The mod's Python tests and the package test for the mod folder.
- **Superseded changes.** The untracked, unarchived `factotum-bar` and `bar-corner-cell` change folders describe the removed mod. Their `factotum-bar` capability never reached `openspec/specs/`. After this change merges, both are archived with `--skip-specs`, in the same `chore(openspec)` commit that archives this change.
- **Docs**, as the change's last commit `docs(bar): ...`: `docs/harness.md`, `docs/reference/settings.md`, `docs/reference/files.md`, `docs/guides/connectors.md`, `DESIGN.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `client-status-line`: the status line gains the connectors row, the cached and detached state check, the `refreshInterval`, and the plain-`sh` fallback. "Launch settings show the client in the status line" and "The status line shows in Claude Code" change; the connectors row, the cache and the `bar` key are added. The step-aside, client-wins, `status_line` switch and never-touch-the-client's-file requirements stay as they are.

## Impact

- Code: `factotum.py`: `write_launch_settings()` (the command and `refreshInterval`), `connector_state()` (writes the cache, takes a lock), new hidden `status-line` path in `main()` and `RESERVED`, small helpers for the cache and the row text; removes `BAR_MOD`, the `--plugin-dir` branch in `claude_launch()`, the `FACTOTUM_BAR` block in `launch()`, and `bar` in `KEYS`, `load_settings()` and `resolve()`. `bar_names()`, `mcp_files()`, `clean_connector()` and `probe_states()` are reused unchanged.
- Deleted: `mods/factotum-bar/` (4 files), two `.gitignore` lines.
- Tests: `tests/test_core.py` and `tests/test_package.py`. Python tests stay flat (205 → 205: 3 added, 3 removed, the rest reshaped). The 6 local-only mod tests are deleted with the mod.
- Users: the bar appears at the bottom of every Claude Code app that shows a status line; no mod, no `--plugin-dir`, no fullscreen requirement. Users who set `bar` see one warning line at launch.
- Release: branch `feat/status-line-bar` from `beta`, PR into `beta` (squash). The `feat` PR title cuts a beta prerelease, so the merge waits for the user. No `!`.
