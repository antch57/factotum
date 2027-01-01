## Context

`write_launch_settings(client)` in `factotum.py` writes the launch settings every Factotum Claude session gets through `claude --settings <file>`, under the client's `state/` folder. It adds a `statusLine` command (`factotum.py status-line <client>`) unless one of three things holds:

- the client's own Claude settings set one;
- `status_line` is off;
- `user_status_line()` finds a `statusLine` object in `~/.claude/settings.json`. In that case it prints `note: keeping your Claude Code status line; factotum: <client> is not shown` via `warn_once`.

Claude Code ranks `--settings` above project and user settings. So once Factotum writes a `statusLine`, it wins over the workspace's `.claude/settings*.json` and `~/.claude/settings.json` in that session, and only there.

The user wants Factotum to take precedence in its own launches. A connectors mod, giving connector states a home outside the status line, is parked as a later change.

## Goals / Non-Goals

**Goals:**

- Factotum's status line always shows in a Factotum launch unless `status_line` is `false` or the client's own Claude settings set one.
- Plain `claude` sessions keep the user's status line: nothing is written to `~/.claude` or the workspace `.claude` folder.
- `status_line: false` remains the single opt-out.

**Non-Goals:**

- A `factotum connectors` verb, or any other home for connector states when the status line is off. The connectors mod comes later.
- A new settings key, or changes to `visuals`, the theme, spinner verbs or tips. The look already wins over the user's and the client's settings (D6).
- Honouring `CLAUDE_CONFIG_DIR` or managed settings.
- Plan-row changes. task-switcher owns those.

## Decisions

### D1: Factotum's line wins, no step-aside

The `user_status_line()` branch in `write_launch_settings` is deleted, and so is the function: nothing else calls it. The condition becomes "`status_line` on and the client's own settings have no `statusLine` dict".

Alternative: keep stepping aside and add workspace files to it. Rejected, because the user asked for Factotum to take precedence, and stepping aside hides connectors.

### D2: The client's own `statusLine` still wins

A `statusLine` in the client's `.claude/settings.json` is a per-client choice made for Factotum launches specifically, so it stays the escape hatch, along with `status_line: false`.

### D3: No note

With no step-aside, there is nothing to announce. Factotum prints nothing about the status line in any path. The note is removed, with no replacement and no mention in docs.

### D4: Prove nothing outside the launch file changes

The "regenerated without touching" requirement gains the user's and the workspace's settings files. The test compares bytes before and after, and checks that the `.claude` folders have no new files.

### D5: `status_line: false` hides connectors too, and docs say so

This is the honest trade-off until the connectors mod lands. The docs state it plainly in `settings.md` and `guides/connectors.md`.

### D6: The look already wins, so nothing to flip

We checked `origin/beta` (f218e78) for a look step-aside. In `write_launch_settings`, `visuals_on(client)` sets `theme`, `spinnerVerbs` and `spinnerTipsOverride` unconditionally, and nothing reads the user's file for them. The `claude-look` requirements already say "whatever `theme` / `spinnerVerbs` / `spinnerTipsOverride` the client's or the user's Claude settings hold". Their scenarios ("A user theme does not stop the Factotum theme", "Verbs set by the user or the client are replaced in the launch", "Tips set by the user or the client are replaced in the launch") check this, including that the user's and the client's files are unchanged. `docs/reference/settings.md` (the look paragraph before "how values merge") says the same.

So this change adds no `claude-look` delta and no `feat(look)` task: a test written first would pass already, with nothing to build. `visuals: false` and `NO_COLOR` remain the look's opt-outs.

The one stale line is the `claude-look` spec's Purpose, "Each piece steps aside when the client or the user already set it". OpenSpec deltas cannot edit a Purpose, so that one sentence is fixed when this change is archived. The archive tasks list it.

## Fit with task-switcher and remove-harness-flag

- task-switcher modifies only "The active change is the newest tasks.md". This change touches other requirements in `client-status-line`, so there is no delta overlap.
- This change adds no settings key and no reserved name, so remove-harness-flag's key count and the `RESERVED` and usage text are unaffected.
- The overlap is textual only: `docs/reference/settings.md` and `docs/supported-harnesses.md`, which remove-harness-flag also edits. Assumed merge order: task-switcher, then remove-harness-flag, then this change. Any order works with a small rebase.

## Risks / Trade-offs

- [A user who relied on their global status line inside Factotum loses it there] → They can set `statusLine` in the client's own Claude settings, or `status_line: false`. This is pre-release, so no migration is offered.
- [With `status_line: false`, connector states are invisible] → This is documented, and the connectors mod is parked for later.
- [Removing the user-file read changes "Unreadable user settings do not stop the launch"] → The scenario still holds, trivially, since the file is no longer read. The test stays as a guard.

## Migration Plan

None (pre-release). The note and the step-aside are removed, and docs no longer mention them.

## Open Questions

None blocking.
