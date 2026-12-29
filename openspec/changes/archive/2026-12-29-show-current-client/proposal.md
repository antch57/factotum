# Proposal

## Why

A Factotum session looks the same whichever client launched it. Once a few terminals are open, nothing on screen says which client a session belongs to, so it is easy to type into the wrong one. The user wants the current client shown "somewhere at the bottom". Claude Code's status line is that place: one line under the prompt that stays visible the whole session.

## What Changes

- At each launch, the Claude settings Factotum writes for the lead (`state/claude-settings.json`) gain a `statusLine` entry. It runs a fixed shell command that prints `factotum: <client>`. The line shows only the client name.
- Factotum steps aside for status lines the user set up:
  - **Client's own Claude settings** (`clients/<client>/.claude/settings.json`) set a `statusLine` object: that line is kept as it is, and nothing is printed. That is a deliberate per-client choice.
  - **User's Claude settings** (`~/.claude/settings.json`) set a `statusLine` object: Factotum adds no `statusLine`, so Claude Code shows the user's line. Factotum prints one short `note:` line to stderr at launch.
- A new Factotum setting, `status_line` (true or false, default `true`), turns the feature off. Either the global or the client settings file may set it, and the client wins. When it is `false`, Factotum adds no status line and prints nothing about it, which also silences the step-aside note. `factotum config <client>` shows its value and source.
- Neither Claude settings file is ever written.
- Docs:
  - The `--settings` row in `docs/harness.md`, the Claude Code note in `docs/reference/files.md`, and launch step 4 in `DESIGN.md` mention the status line.
  - `docs/reference/settings.md` gains the `status_line` row. "Seven keys" becomes "eight" there, in `docs/faq.md` and in `DESIGN.md`.
- No new command, nothing breaking.

## Capabilities

### New Capabilities

- `client-status-line`: how a Factotum lead session shows which client it belongs to at the bottom of the Claude Code screen, and how it steps aside for a status line the user set up.

### Modified Capabilities

None. (`claude-settings` in `openspec/specs/` still describes the old AgentDeck `launch_settings()` and is out of date. This change leaves it alone, so the new behavior goes in its own capability.)

## Impact

- Code: `write_launch_settings()` in `factotum.py`, a small helper that reads `statusLine` from the user's Claude settings, and the `status_line` key in `KEYS`, `load_settings()` and `resolve()`.
- Tests: new cases in `LaunchTests` in `tests/test_core.py`.
- Docs: `docs/harness.md`, `docs/reference/files.md`, `DESIGN.md`.
- Users: with no status line of their own, every launch shows `factotum: <client>`. With one, they keep it and see a one-line note at launch, unless `status_line` is `false`. Today this user has no global status line. The user changes the setting in their own terminal (`factotum client --edit <client> settings`, or the global file). Agents are blocked from editing settings files.
- Plugin installs (`hook-auto`) do not know a client, so they get no status line.
- Releases: this change makes no version bump and no release of its own. The repo's `release.yml` runs semantic-release on every push to `main`, so merging the `feat` commit would publish a minor release. The user prefers grouped releases, so when to merge is the user's call.
