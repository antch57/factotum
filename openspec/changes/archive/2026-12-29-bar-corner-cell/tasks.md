# Tasks

Branch `feat/bar-corner-cell` from current `origin/beta`; PR into `beta` only (squash). The `feat` commit cuts a beta prerelease, so the merge waits for the user. Read `brief.md` first. Test budget: 2 new mod tests (4 → 6) and 1 widened mod test; no Python test changes (196 stay). Each spec scenario maps to one test assertion or the manual check.

## 1. The corner cell and the row stepping aside (mod)

Commit: `feat(bar): show the bar in the corner beside the prompt in fullscreen`

- [x] 1.1 Tests first in `mods/factotum-bar/tests/bar.test.ts`. Add a `CORNER` mount constant: `component: 'BesidePrompt'`, `surface: 'terminal'`, `viewport: { columns: 120, rows: 30, isFullscreen: true }`, `props: { maxColumns: 80 }`, with `maxColumns` overridden per call. Then:
  - Widen `connectorText caps at four names and hides when empty`: import `compactText` and assert `compactText(['a','b','c','d'], all connected)` is `4 ok`; `a` connected, `b` needs-auth, `c` failed, `d` needs-auth gives `1 ok, b reauth, c not connected +1 more`; `compactText(['jira'], {})` is `''`. Covers "All connected", "More than two need attention" and the summary half of "No state yet".
  - New test `fullscreen corner draws the summary and the row steps aside`: `process.run` answers `{"jira":"connected","datadog":"needs-auth","github":"failed"}`. Mount `CORNER` and expect the texts `factotum: acme` and `1 ok, datadog reauth, github not connected`. Then mount `ROW` and expect no `factotum: ` text. Covers "Wide corner after a check" and "Fullscreen with room shows only the corner".
  - New test `a narrow corner trims, then passes, and the row comes back`: same states. `CORNER` at `maxColumns: 14` shows `factotum: acme` and no summary text. At `maxColumns: 5` it shows no `factotum: ` text. Then `ROW` shows `factotum: acme`. Before any check answers (a pending `process.run`), `CORNER` at 80 shows only `factotum: acme`. Covers "Room for the client only", "No room", "Corner passed, row comes back" and the cell half of "No state yet".
  - "No variable, no cell": add one `CORNER` mount to the existing `no variable draws nothing...` test (no new test) and expect no `factotum: ` text.
  - "Main screen keeps the row" is the four existing tests: they mount `ROW` without the corner and must still pass unchanged.
  - Run `claude plugin test <checkout>/mods/factotum-bar`. The new assertions should fail on missing `compactText` and the missing corner. Paste the failing line.
- [x] 1.2 In `mods/factotum-bar/hooks/register.js` (design D1-D4):
  - export `compactText(connectors, states)` next to `connectorText` (cap of 2 as a constant)
  - add a module `cornerShown = false`, reset in `start()`
  - hook `on('ui.render', { component: 'BesidePrompt' }, ...)`: pass when there's no `bar` or `e.surface !== 'terminal'`; apply the width tiers from `e.props.maxColumns`; set `cornerShown` to whether a cell is returned; on a flip, call `$.ui.invalidate('ui.render')` without awaiting it, in a try/catch with `.catch(() => {})`
  - in the `AbovePrompt` hook, return `next(e)` when `cornerShown && e.surface === 'terminal'`
  - update the header comment, and `.claude-plugin/plugin.json` `description` to name both placements (keep `name`; leave `version` alone)
- [x] 1.3 Verify: `claude plugin test <checkout>/mods/factotum-bar` shows `6 pass`. `claude plugin validate <checkout>/mods/factotum-bar` passes and lists `ui.render{component=BesidePrompt}` alongside `AbovePrompt`. `python3 -m unittest discover -s tests -p 'test_*.py'` gives 196 OK, and `python3 scripts/package.py --check` passes. Paste the mod outputs in the PR summary. Commit.

## 2. Docs

Commit: `docs(bar): describe the corner cell and the row fallback`

- [x] 2.1 Update, checked against the code from group 1:
  - `docs/harness.md`, section "The Factotum bar": replace "The bar draws a row above the prompt..." with both placements. Corner: fullscreen terminal (`/tui fullscreen`), Claude Code 2.1.331 or later, `factotum: <client>` plus the summary (`2 ok, jira reauth`), trims to the client and then hides when narrow, gone while a picker or help is open. Row: the main screen, a screen reader, older Claude Code, or no room. Say that the bar never shows in both places at once. Name the known limit (another mod's cell can push the corner out). Keep the check and `bar: false` text.
  - `docs/reference/settings.md`: the `bar` table row ("a row above the prompt" becomes "the bottom-right corner beside the prompt in fullscreen, otherwise a row above the prompt"), and the note under it with "the corner needs Claude Code 2.1.331 or later".
  - `DESIGN.md` file table line for `mods/factotum-bar/` ("the bar above the prompt" becomes "the bar in the corner beside the prompt, or above it").
  - Leave alone: `docs/reference/files.md` (still accurate), version pins (no `MIN_CLAUDE` change), and the untracked `openspec/changes/factotum-bar/` folder.
- [x] 2.2 Verify: `git grep -n "row above the prompt" -- docs DESIGN.md` leaves no claim that the row is the only placement. Run `zensical build --clean --strict` if installed (CI runs it; it is not installed on this machine). Run the full Python suite. Commit.

## 3. Manual check (the user)

- [ ] 3.1 After the beta prerelease, follow the spec's "Manual check in fullscreen and on the main screen":
  - a scratch client with a `broken` server; `factotum scratch fresh`; `/tui fullscreen`; wait a minute. Expect the corner right of the prompt to show `factotum: scratch`, then `factotum: scratch broken not connected`, with no bar row above the prompt.
  - narrow the terminal until the corner hides. Expect the row to come back.
  - quit; `CLAUDE_CODE_NO_FLICKER=0 factotum scratch`. Expect the row `factotum: scratch` / `connectors: broken not connected` and no corner cell.

## Workflow follow-up

- Before the PR: run the `superpowers:requesting-code-review` skill and fix Critical and Important findings.
- Push, PR (base `beta`) and merge wait for the user.
