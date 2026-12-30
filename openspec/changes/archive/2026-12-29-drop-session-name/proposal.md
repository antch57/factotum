# Proposal

## Why

`factotum <client>` passes `--name factotum:<client>` to `claude`, so Claude Code shows `factotum:<client>` in the prompt box. The user finds it in the way and wants it gone. The status line (purple badge, connector rows, plan row with its progress bar) stays as it is: the user wants the plan row kept to stay focused on the work in flight.

## What Changes

- `factotum <client>` no longer passes `--name factotum:<client>` to `claude`, with the look on or off, fresh or continued. Claude Code then titles the session the way it does for any session.
- `--plugin-dir`, the theme, spinner verbs and tips, and the `visuals` / `NO_COLOR` switch for them are unchanged.
- The status line is untouched: badge row, connector rows and plan row stay byte for byte.
- Docs that mention `--name factotum:<client>` are updated in a final docs commit.
- Not breaking: no setting, command or file format changes.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `claude-look`: the session-name requirement is removed; the one-switch requirement is replaced by one without `--name`; a requirement that the launch never passes `--name` is added.

## Impact

- Code: `factotum.py`, one line in `claude_launch()`.
- Tests: `tests/test_core.py` `LaunchTests` (the session-name test and the look-pieces test).
- Docs: `DESIGN.md`, `docs/supported-harnesses.md`, `docs/reference/commands.md`, `docs/reference/settings.md`.
- Users: the prompt box, `/resume` picker and terminal title show Claude Code's own session title instead of `factotum:<client>`.
