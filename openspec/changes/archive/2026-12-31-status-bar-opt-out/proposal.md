## Why

In its own launches, Factotum's status line is the product's face: the client badge, connector states and the plan row. Today it hands that spot to any `statusLine` in `~/.claude/settings.json` and prints a note. The result is a Factotum session that doesn't look like Factotum and doesn't show connectors. The user wants Factotum to take precedence in Factotum launches. Their own status line should stay theirs everywhere else.

## What Changes

- Factotum always writes its `statusLine` into the launch settings when `status_line` is not `false` and the client's own Claude settings set none. A status line in `~/.claude/settings.json` or in the workspace's `.claude/settings.json` / `.claude/settings.local.json` no longer stops it.
- The step-aside is removed outright: `user_status_line()` and the `note: keeping your Claude Code status line; ...` line go away.
- `status_line: false` stays the opt-out. With it off, there is no status line and no connector states are shown. A later mod change is parked to give connectors a home of their own.
- Plain (non-Factotum) `claude` sessions are untouched. Factotum's status line lives only in the per-launch settings file passed with `--settings`, and no user or workspace Claude settings file is ever written.
- The client's own Claude settings `statusLine` still wins, as today.
- The Factotum look (theme, spinner verbs, tips) already wins over the user's and the client's settings on `origin/beta`, with `visuals: false` / `NO_COLOR` as its opt-out. It needs no change here beyond fixing one stale Purpose sentence in the `claude-look` spec at archive time.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `client-status-line`: the step-aside requirement is removed, and a "Factotum's status line wins in its own launches" requirement is added. The launch-settings and `status_line` requirements are reworded. The "never touch" requirement now covers the user's and the workspace's settings files.

## Impact

- `factotum.py`: `write_launch_settings` (drop the step-aside branch), `user_status_line` (deleted).
- `tests/test_core.py`:
  - Rework `test_user_status_line_is_not_overridden`, `test_empty_user_status_line_does_not_step_aside` and `test_stepping_aside_prints_one_note`.
  - Drop the `NOTE` constant.
  - Keep `test_status_line_off_globally_silences_the_note` and `test_client_status_line_wins_quietly`.
- Docs: `docs/reference/settings.md`, `docs/reference/files.md`, `docs/supported-harnesses.md`, `docs/guides/connectors.md`, `README.md` as they apply.
- No settings key is added or removed, and no CLI verb or reserved name changes.
- Not a breaking change in release terms: pre-release, no `!`.
