# Proposal

## Why

The purple look should come with every Factotum launch (`factotum <client>`, `fct <client>`), on every machine, with nothing to set up per client or per machine. Today it does not: on a second machine with the latest beta (v0.2.0-beta.6) the launch stays plain. The likely cause is the step-aside guard in `write_launch_settings()`: Claude Code's first run saves a `theme` into `~/.claude/settings.json` (confirmed in the visual-theme spike, PR #56: "first-run writes `theme` to user settings"), and Factotum then adds no theme and no `--plugin-dir`. A `theme` in a client's own `.claude/settings.json` does the same for that client. The themed status line also checks for the client folder, which only matters for a folderless client (a launch already refuses one).

## What Changes

- With the look on, a launch always sets `theme` (Factotum's), `spinnerVerbs` and `spinnerTipsOverride` in its launch settings and always passes `--plugin-dir <look folder>`, whatever the client's or the user's Claude settings hold. `--settings` outranks those files, so Factotum's look wins in Factotum sessions without changing either file.
- The step-aside rule for these three keys is removed. A user who wants their own theme in Factotum sessions turns `visuals` off.
- The themed status line no longer needs the client folder: a valid client name with no folder gets the badge row (badge and client name), not the plain row.
- Unchanged: the one `visuals` switch and `NO_COLOR` still turn every piece off; `visuals` still resolves global then client; the user's own `statusLine` still wins over Factotum's; plain `claude` sessions and `~/.claude/settings.json` are never touched.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `claude-look`: the theme, spinner verbs and tips no longer step aside for the client's or the user's Claude settings; "A key already set by the client or the user is left alone" is removed.
- `status-line-theme`: "The look is themed or plain" drops the client-folder condition for the themed look.

## Impact

- `factotum.py`: `write_launch_settings()` (the `visuals_on()` block), `claude_launch()` (`--plugin-dir` condition), `status_line()` (the themed branch condition). `user_claude_setting()` loses its only callers and is removed.
- `tests/test_core.py`: `LaunchTests` theme, verbs and tips tests; `BarTests` status-line tests.
- Docs: `docs/reference/settings.md`, `docs/reference/files.md`, `docs/reference/commands.md`, `docs/supported-harnesses.md`, `docs/guides/plugin.md`, `DESIGN.md`.
- Users with a saved `theme`, `spinnerVerbs` or `spinnerTipsOverride` see Factotum's values in Factotum sessions from the next launch. No settings key, file or migration changes.
