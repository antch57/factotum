# Proposal

## Why

Claude Code compacts (summarizes older conversation) near 400k tokens on current 1M-context models. Factotum leads run long sessions, so they carry more context, and cost more, than they need. A 150k default keeps them smaller, while users who prefer another size keep control.

## What Changes

- A Factotum launch starts the lead with a 150k-token auto-compact window when the user has not chosen one.
- `/autocompact <size>` works inside the session at once, and Factotum respects the saved size at later launches.
- A size set in the client's `.claude/settings.json` or the user's `~/.claude/settings.json` is respected.
- The docs explain the default and how to change it.

Out of scope: a new Factotum setting key, per-role windows for sub-agents, and any change to sessions started without Factotum.

## Capabilities

### New Capabilities

- `compact-window`: the auto-compact window a launch starts with, and how a user's own choice replaces it.

### Modified Capabilities

None.

## Impact

- `factotum.py`: the launch command.
- `tests/test_core.py`: new tests.
- `DESIGN.md`, `docs/harness.md`, `docs/reference/files.md`.
- No new dependency. The `--autocompact` flag needs Claude Code 2.1.221; Factotum already requires 2.1.295.
- Base branch: `beta`.
