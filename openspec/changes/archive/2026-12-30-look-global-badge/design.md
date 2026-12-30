# Design

## Context

See proposal.md (Why). Today, on `origin/beta` (`b684cd7`, released as v0.2.0-beta.6):

- `write_launch_settings()` adds `theme`, `spinnerVerbs` and `spinnerTipsOverride` only when `visuals_on(client)` and neither the client's `.claude/settings.json` (`data`) nor the user's `~/.claude/settings.json` (`user_claude_setting(key)`) holds the key.
- `claude_launch()` adds `--plugin-dir <factotum.py dir>/look` only when `visuals_on(client)` and the written launch settings hold `LOOK_THEME`.
- `status_line()` picks the themed rows only when `CLIENT_NAME.match(client)`, the client folder exists and `visuals_on(client)`.
- `launch()` refuses a client with no folder ("No client '<name>'"), so every real Factotum session has its client folder. The folder check in `status_line()` therefore never made a real session plain; it only affects a manual `factotum status-line <name>` or a client folder deleted mid-session.
- The visual-theme spike (PR #56, claude 2.1.352) found: a `--plugin-dir` theme loads despite `"*": false`; `theme` from `--settings` applies at start; first run writes `theme` to user settings. Claude Code ranks `--settings` above user, project and local settings (visual-theme design decision 16).

Per-client or per-machine inputs that decide the look today, and what this change does with each:

| Input | Today | After |
|---|---|---|
| user `~/.claude/settings.json` `theme` / `spinnerVerbs` / `spinnerTipsOverride` | Factotum steps aside | Factotum's wins in its launches |
| client `.claude/settings.json` same keys | Factotum steps aside (client value passed through) | Factotum's wins |
| client folder exists (status line) | needed for the themed rows | not needed (name must still be valid) |
| `visuals` (global, then client) and `NO_COLOR` | the one switch | unchanged |
| user `statusLine` | Factotum's status line (and badge) not shown | unchanged (see open question) |
| terminal color support (24-bit) | not checked | not checked |

## Goals / Non-Goals

**Goals:**

- With the look on, every Factotum launch gets the theme, `--plugin-dir`, spinner verbs, tips and the themed status line, on any machine.

**Non-Goals:**

- Writing to `~/.claude/settings.json` or a client's `.claude/settings.json`, or changing plain `claude` sessions.
- Changing how `visuals` resolves, the `status_line` setting, or the user-`statusLine` rule.
- Detecting terminal color support.

## Approaches

1. **Factotum's look always wins in its own launches (chosen).** Drop the step-aside checks; `--settings` already outranks both files. Small, no new setting, matches "every launch gets this look". Trade-off: a user's own theme no longer shows in Factotum sessions; `visuals: false` is the way out, and it also drops verbs, tips and the themed status line.
2. **Keep the guard but add a `force_look` style setting.** Keeps today's courtesy, but the user must set something on each machine, which is the problem being fixed. Rejected.
3. **Step aside only for the client's file, win over the user's.** Still per-client, which the user ruled out. Rejected.

## Decisions

1. **The three look keys are set unconditionally when `visuals_on(client)`.** In `write_launch_settings()` assign `theme`, `spinnerVerbs`, `spinnerTipsOverride` directly. A client's own value for those keys is replaced in the launch settings only; the client file is read, never written. `user_claude_setting()` has no caller left and is removed (keep `user_status_line()`).
2. **`--plugin-dir` follows `visuals_on(client)` alone.** The theme is now always written when the look is on, so the "launch settings hold `LOOK_THEME`" re-read in `claude_launch()` becomes redundant; drop it so the two never drift. The argv position (after `--settings`, before `--mcp-config`) stays.
3. **The status line's themed branch keeps the name check, drops the folder check.** Condition becomes `CLIENT_NAME.match(client) and visuals_on(client)`. The name check stays: it keeps arbitrary text out of a settings path and out of the painted badge. A valid folderless name has `names = None` and no plan, so `themed_rows()` already returns the badge alone, no connectors row, and no background check starts (`if not names: return 0`). Connector names and the plan row keep their folder checks.
4. **No change to `visuals_on()` or `resolve()`.** A missing client settings file already loads as `{}`.
5. **The claude-look Purpose line** ("Each piece steps aside when the client or the user already set it") goes stale. A delta cannot edit Purpose; the archive commit fixes that one sentence by hand to "Factotum's values win in its launches; the one `visuals` switch (or `NO_COLOR`) turns every piece off."

## Risks / Trade-offs

- [A user who picked a theme on purpose sees purple in Factotum] → documented; `visuals: false` (globally or per client) or `NO_COLOR` restores their theme. A `/theme` pick inside a Factotum session never sticks there now.
- [The real cause on the second machine is something else] → the user-theme guard is the only path that drops theme and `--plugin-dir` together for a real session (the folder check cannot, the launch refuses a folderless client). Other per-machine causes stay possible: `visuals: false` in that machine's global Factotum settings, `NO_COLOR` set in the shell, a user `statusLine` (hides the badge only), or a terminal without 24-bit color. Task 4.2 checks on the second machine.
- [Overriding a client's deliberate theme] → same `visuals: false` per-client opt-out.

## Migration Plan

No data migration. Takes effect at the next launch after upgrading. Rollback: revert the commits.

## Open Questions

None that change the specs. Lead decisions are listed in the hand-off report (scope of the override, `visuals` resolution, user `statusLine`).
