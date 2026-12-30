# Design

## Context

See proposal.md for why. In `factotum.py` the status line is built by `status_line(client)`, which collects connector names with `bar_names(client)` (only for a valid client with a client folder), reads the cache, finds the active change and calls `bar_lines(...)`, themed (via `themed_rows(...)` and `themed_plan_row(...)`) or plain. Today `names` starts as `[]` and stays `[]` for an unknown client, for a `bar_names` error and for a client with no connectors, so these three cases cannot be told apart. `themed_rows` returns the badge alone for `not names`; `bar_lines` adds the `connectors:` row only `if names`. The shell fallback in the `statusLine` command (`|| printf '%s\n' <client>`, built in `write_launch_settings`) prints `factotum: <client>` when Python cannot run.

## Goals / Non-Goals

**Goals:**

- Show `no connectors` only when Factotum knows the client has none.
- Keep the badge row, the plan row, the `connectors:` row and the themed connector row byte-for-byte as they are.
- Keep the status line's guarantees: no process for a client without connectors, every error still prints something and exits 0.

**Non-Goals:**

- Detecting connectors Factotum does not configure (Claude.ai connectors, plugin MCP servers, `claude mcp add` entries in the user's own Claude config). The bar only ever listed Factotum's global and client connector files; this change keeps that source.
- A setting to hide the row. `status_line` stays the one switch; `visuals` only picks the look.
- Fixing the other points listed in issue #21 (relaunch after upgrade, `COLUMNS` edge cases, temp file and lock follow-ups).

## Decisions

1. **"No connectors" means `bar_names` returned an empty list for a known client.** That is the existing definition the spec scenario "No connectors, one row" already used: no file, or files whose `mcpServers` is empty, not an object or not JSON, global and client together. Alternative: treat "no file at all" differently from "empty file". Rejected: both mean nothing is hooked up, and a broken file already shows no connectors.
2. **`None` means unknown, `[]` means none.** `status_line` starts with `names = None` and sets it to `bar_names(client)` only inside the valid-client branch; an exception keeps `None`. `bar_lines` and `themed_rows` add the row only for `names == []` (an explicit check, never `not names`). An unknown client or a read error prints no row, because saying `no connectors` there could be wrong. The cache read and the background check already test `if names`, which is false for both, so no check starts.
3. **Wording `no connectors`, the same in both looks, with no glyph.** It is the user's own phrase and reads the same in color or plain. The plain look does not use `connectors: none`, so the bar has one wording to document. The themed look does not use `○`: that dot already means "a connector whose state is not known", so `○ no connectors` would read as a connector of that name.
4. **Its own row, never on the badge row.** The user asked for the badge row to stay byte-for-byte, and a sharing layout would change row 1 whenever `COLUMNS` is wide. The row takes the connectors' slot and alignment: plain right-aligned to `COLUMNS - 4` when it fits (the `connectors:` rule), themed left-padded to `COLUMNS - 4` visible characters and cut with `fit` (the two-row connectors rule). Alternative: share the badge row like live connectors. Rejected for the byte-for-byte rule; it can be revisited later without changing the definition.
5. **Muted color.** `THEME_MUTED` (`169;159;201`) is already used for the no-state dot and `+N more`, and it is in the spec's allowed list, so the "only color codes" requirement holds unchanged.
6. **The shell fallback stays one row.** Without Python it cannot read connector files. Saying nothing is safer than guessing.

## Risks / Trade-offs

- [A user with Claude.ai or plugin connectors but no Factotum connector files sees `no connectors`] → The docs say the row is about the connectors Factotum configures (global and client connector files). This is the same source the `connectors:` row always used.
- [About 15 existing test asserts expect exactly `factotum: acme\n` or the badge alone for a client with a folder and no connectors] → tasks.md lists each test by name. After the change, sweep with `grep -n 'factotum: acme\\n"' tests/test_core.py`. Unit tests of `bar_lines` that want the old one-row output pass `names=None`.
- [`None` and `[]` get mixed up again later] → New tests pin all three cases: unknown client, a `bar_names` error and none.
- [One extra row of height when there are no connectors] → This is the point of the change: the bar is two rows at most without a plan, the same height as with connectors on a narrow terminal.

## Migration Plan

None. The status line is regenerated each refresh. Running sessions show the row at their next refresh after the upgrade, because the launch settings call the installed `factotum.py`. Rollback is a revert.
