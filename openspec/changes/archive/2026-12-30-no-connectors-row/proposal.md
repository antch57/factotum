# Proposal

## Why

When a client has no connectors, the status line shows the client row alone (plus the plan row when there is an active change). With nothing where the connectors usually sit, the bar looks broken rather than empty: issue #21 was opened because a user saw no connectors row and could not tell "nothing hooked up" from "the bar is not working". The user wants the bar to say so outright.

## What Changes

- A client that Factotum knows (valid name, client folder exists) and that has no connectors gets one extra status line row reading `no connectors`, in the slot where the connectors row would be: after the client row, before the plan row.
- "No connectors" is exactly the case that today prints no connectors row: no connector file, or files whose `mcpServers` is empty, not an object or not JSON, global and client together.
- Plain look (`visuals: false`, `NO_COLOR`, unreadable settings, or a theming failure): the row is `no connectors`, right-aligned to `COLUMNS - 4` when it fits, like the `connectors:` row.
- Themed look: the row is `no connectors` in the muted color, no glyph, on its own row below the badge, left-padded to `COLUMNS - 4` visible characters when it fits. The badge row and the plan row keep their bytes.
- No row when Factotum cannot tell: an invalid client name, a missing client folder, an error reading the connector names, or the shell fallback when Python cannot run.
- Unchanged: no background connector check for a client without connectors, `status_line: false` still adds no status line, no new setting.
- Docs that say a client without connectors shows one row are updated.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `client-status-line`: the plain rows gain the `no connectors` row; every exact-output scenario for a client with no connectors gains it.
- `status-line-theme`: the themed look gains the muted `no connectors` row; exact-output scenarios for no connectors gain it, in both looks.

## Impact

- Code: `factotum.py` (`status_line()`, `bar_lines()`, `themed_rows()`).
- Tests: `tests/test_core.py` (`LaunchTests` and `BarTests` assertions that expect exactly `factotum: acme\n` or the badge alone for a client with no connectors), plus new tests for the row.
- Docs: the status line sections that describe its rows.
- No new dependency, setting, file or process. The status line still never starts a process for a client without connectors.
