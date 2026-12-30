# Design: bar-corner-cell

## Context

See proposal.md (Why). Today `mods/factotum-bar/hooks/register.js` on `beta` (0cd8cf1) hooks `session.start` (reads `FACTOTUM_BAR`, starts the 60 s check) and `ui.render` `AbovePrompt` (the row). `connectorText()` builds the row's right part.

Facts from the engine's generated types (`.claude-plugin/types/claude-code/index.d.ts` of a `--plugin-dir` mod, Claude Code 2.1.352) and the mods reference:

- `BesidePrompt` is "the room to the right of the prompt". Each plugin draws one cell or passes. It holds `Box`, `Text`, `Client` and `Image` only, never has the keys, and every size counts in monospaced cells. Props: `maxColumns` (all cells together; cells that don't fit are dropped, from the last), `isWorking`, `view`.
- The terminal raises it only in the fullscreen layout. It doesn't raise it while a picker or help is open, the band is collapsed, or a screen reader is on. The desktop raises it in the Code tab's gutter.
- It requires Claude Code 2.1.331 or later (code.claude.com/docs/en/plugins/mods/reference.md#render-sites). Factotum's `MIN_CLAUDE` is 2.1.295.
- `e.viewport.isFullscreen` is on every terminal drawing, fixed per session.
- A hook naming an unknown *event* refuses the whole module. An unknown *component* in a `ui.render` matcher did not: a scratch mod hooking `{ component: 'NoSuchCell' }` and `AbovePrompt` validated, and its row drew in `claude plugin test` on 2.1.352.

## Goals / Non-Goals

**Goals:**
- The bar in the bottom-right corner under `/tui fullscreen`, readable in one glance.
- Never the bar twice; never no bar when one placement is possible.
- Same `bar` setting, no Python change, at most 2 new mod tests.

**Non-Goals:**
- tmux or any layout outside Claude Code.
- The corner on the desktop surface or remote surfaces (they keep the row).
- A floating Box (`position: "absolute"`), a `Client`, a pane, buttons or keys.
- Raising `MIN_CLAUDE`, or a new setting to choose the placement.
- Editing the `factotum-bar` change folder or its spec (untracked here, unarchived).

## Decisions

### D1. Corner cell on the terminal only

Hook `ui.render` `{ component: 'BesidePrompt' }`. Pass (`next(e)`) unless `bar` is set and `e.surface === 'terminal'`. Draw `Box({ flexDirection: 'row', children: [Text('factotum: <client>'), Text({ dimColor: true }, summary)] })`, the summary Text with `marginLeft: 1` (or a leading blank) and only when it is not empty.
*Why terminal only:* the user's ask is the terminal corner. The desktop gutter is a separate surface with different drawing rules, and nothing there needs a fix. *Alternative:* draw on every surface that raises it. Rejected as untested scope.

### D2. Compact text: count the good, name the bad

New exported `compactText(connectors, states)`: `<n> ok` (when n > 0), then up to 2 needs-auth/failed names with the existing words (`reauth`, `not connected`), joined `, `, then ` +N more`. Unknown states are dropped. Empty when nothing is known.
*Why:* the corner is small; what matters is "all fine" or "these two need me". Reusing the row's words keeps one vocabulary. *Alternatives:* listing every name (too wide); a glyph per connector (not readable without a key); shorter words like `off` (a second vocabulary).

### D3. Width tiers from the text itself, no fixed thresholds

Names are ASCII (`CLIENT_NAME`, and connector names are cleaned to `[A-Za-z0-9._-]`), so string length equals cells. Full cell when `left.length + 1 + summary.length <= maxColumns`. Client only when `left.length <= maxColumns`. Otherwise `next(e)`.
*Why:* a fixed column number would either waste room or overflow for long client names. *Alternative:* a fixed 40/20 column cut-off, rejected for the same reason.

### D4. The row steps aside by the corner's last answer

A module flag `cornerShown` records whether the corner hook's last answer was a cell; `start()` resets it to false. In the `AbovePrompt` hook, when `cornerShown` is true and `e.surface === 'terminal'`, return `next(e)`. When the corner hook flips the flag, it calls `$.ui.invalidate('ui.render')` without awaiting it, wrapped like the existing `check()` call, so the row redraws.
*Why:* the mod can't see a "which placement is active" fact. But it does know its own corner answer, and the corner is never asked when it isn't drawn: main screen, screen reader, older Claude Code. So the row shows in exactly those cases. *Alternatives:* (a) hide the row whenever `e.viewport.isFullscreen` is true. Simpler, but no bar at all with a screen reader on or a too-narrow corner. (b) Keep both. That's what the user asked to avoid. (c) Read `$.session.info().isScreenReader` plus viewport width. Guesswork about `maxColumns`, which only the corner hook sees.

### D5. Keep `MIN_CLAUDE` at 2.1.295

On 2.1.295-2.1.330 the `BesidePrompt` matcher names a component the build doesn't raise. The hook never runs, `cornerShown` stays false, and the row draws as today. Docs state "the corner needs 2.1.331".
*Alternative:* raise `MIN_CLAUDE` to 2.1.331. That touches `factotum.py`, two Python tests, `install.sh`, both release-owned formulas and about ten doc lines, all for an optional placement. Kept as a fallback if an old build turns out to refuse the module (see Risks).

### D6. Tests: two new mod tests, one widened

- New: "fullscreen corner draws the summary and the row steps aside" (wide corner, then the row in the terminal draws nothing).
- New: "a narrow corner trims, then passes, and the row comes back" (14 columns gives client only; 5 gives no cell; then the row draws).
- Widened, not new: the `connectorText` table test also checks `compactText` (`4 ok`; `1 ok, b reauth, c not connected +1 more`; empty).
- "Main screen keeps the row" is covered by the four existing tests, which draw the row without asking for the corner. They pass unchanged only if `start()` resets `cornerShown`.

## Risks / Trade-offs

- [Claude Code 2.1.295-2.1.330 might refuse a module whose matcher names `BesidePrompt`, which would break the row there] → Evidence on 2.1.352 says unknown components load fine. A builder with an old build can confirm with `claude plugin test`. If one refuses, raise `MIN_CLAUDE` in a follow-up (D5 alternative).
- [Another mod's cell takes the corner's room and the engine drops ours after our hook answered] → The row stays hidden while no bar shows. This is rare (only mods the user loads), and the bar comes back once that mod goes. Stated in docs as a known limit.
- [`$.ui.invalidate` from inside a render hook is refused or loops] → It is called only when the flag flips, so a second render answers the same and stops. It is fire-and-forget with a catch. The manual check confirms the row disappears on entering fullscreen.
- [The first fullscreen frame may draw the row before the corner answers] → One redraw later the row steps aside. Accepted.
- [Cell width changes when states change (at most once a minute)] → The types ask for a steady width. Accepted: the summary changes only when a check answers differently.
- [While a picker or help is open the corner isn't raised and the row stays hidden] → Brief. The corner returns when the dialog closes.

## Migration Plan

None. The next launch loads the new mod from the install. Roll back by reverting the `feat(bar)` commit; `bar: false` still turns everything off.
