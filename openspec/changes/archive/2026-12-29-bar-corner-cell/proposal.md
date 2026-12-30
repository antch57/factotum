# Proposal: bar-corner-cell

## Why

The Factotum bar (change `factotum-bar`, merged to `beta` in #15) is a row in the band above the prompt. The user wants it in the bottom-right corner of Claude Code, like the AgentDeck status corner, without tmux. Claude Code's `BesidePrompt` render site is that corner: a small cell to the right of the prompt. It is only drawn in the terminal's fullscreen layout, so the existing row stays as the fallback everywhere else.

## What Changes

- The bar mod also hooks `BesidePrompt`. In the terminal it draws one compact cell: `factotum: <client>`, then a dim summary such as `2 ok, jira reauth`. If that doesn't fit `maxColumns`, the cell shows only `factotum: <client>`. If even that doesn't fit, the mod passes and draws no cell.
- While the corner cell is drawn, the row above the prompt steps aside (draws nothing of its own) in the terminal, so the bar never shows twice. When the corner passes or is never asked for, the row draws as it does today. That covers the main screen, a narrow terminal, a screen reader, and Claude Code older than 2.1.331.
- The mod's `plugin.json` description now names both placements.
- No new setting: `bar` still turns the whole bar (row and corner) on or off. No Python change; `MIN_CLAUDE` stays at 2.1.295.
- Docs: `docs/harness.md`, `docs/reference/settings.md` and the `DESIGN.md` file-table line describe both placements and the fullscreen and 2.1.331 conditions for the corner.

## Capabilities

### New Capabilities

- `factotum-bar`: adds requirements for the corner cell and the row stepping aside. The capability is defined by the in-flight `factotum-bar` change, which is merged but not archived, so `openspec/specs/factotum-bar/` does not exist on `beta` yet. This delta only adds requirements and leaves the other change's requirements alone.

### Modified Capabilities

(none)

## Impact

- Code: `mods/factotum-bar/hooks/register.js`, `mods/factotum-bar/tests/bar.test.ts`, `mods/factotum-bar/.claude-plugin/plugin.json`.
- Docs: `docs/harness.md`, `docs/reference/settings.md`, `DESIGN.md`.
- No change to `factotum.py`, the Python tests, packaging or settings. The archive already ships every tracked file under `mods/`.
- Users: in `/tui fullscreen` (Claude Code 2.1.331 or later) the bar moves to the bottom-right corner; on the main screen nothing changes.
- Branch `feat/bar-corner-cell` from `beta`; PR into `beta` only.
