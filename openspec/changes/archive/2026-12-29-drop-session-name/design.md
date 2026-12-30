# Design

## Context

`claude_launch()` in `factotum.py` adds `argv += ["--name", "factotum:" + client]` inside its `if visuals_on(client):` block, next to `--plugin-dir`. Claude Code shows that name in the prompt box, the `/resume` picker and the terminal title. The user wants it gone; everything else about the look and the status line stays.

## Goals / Non-Goals

**Goals:**

- No `--name` on any launch: look on or off, fresh or `--continue`.

**Non-Goals:**

- No change to the status line: the badge row, the connector rows and the plan row (with its progress bar) stay byte for byte, as do their specs (`client-status-line`, `status-line-theme`) and code.
- No change to `--plugin-dir`, the theme, spinner verbs, tips, `write_launch_settings()` or its `statusLine` fallback.
- No new setting.
- Viewing and switching the active change is a separate change.

## Decisions

1. **Drop `--name`, don't make it optional.** The `if visuals_on(client):` block keeps `--plugin-dir` only. A setting for the name was considered and rejected: the user wants it gone, not configurable.
2. **Spec deltas.** In `claude-look`, "The session is named for the client" is REMOVED. "One switch turns the whole look off" is REMOVED and re-ADDED as "One switch turns every look piece off" with the same rules and scenarios minus `--name`, because OpenSpec will not let a MODIFIED block drop its "Visuals false gives no session name" scenario. "The launch names no session" is ADDED.
3. **Commit type `fix`.** It removes visible output the user reported as a problem; a patch release ships it. Docs land last as their own `docs(launch): ...` commit.

## `/resume` and the session name

Without `--name`, Claude Code uses its own default session title. `--continue` still picks the latest chat by the workspace folder, not by name, and each client has its own workspace, so continuing works and `/resume` stays per client. Users who want a label can run `/rename`. Unverified: whether a session already named `factotum:<client>` keeps that label when continued after this change (likely, since the name is stored with the session). The status-line badge still shows which client is running.

## Risks / Trade-offs

- [Harder to tell clients apart in `/resume` or terminal tabs] → the status-line badge shows the client; `/rename` is available.
- [`look_pieces()` stops checking for `--name` and so stops catching a regression] → the task keeps `--name` in its scan list, so every case asserts it is absent.

## Migration Plan

Ships with the next release; nothing to migrate. Rollback is a revert of the `fix` commit.

## Open Questions

(none)
