# Brief: bar-corner-cell

**Test** (baseline taken on `origin/beta` 0cd8cf1):
- Mod, local only (CI has no `claude`): `claude plugin test <checkout>/mods/factotum-bar`, **4 pass**; target 6. `claude plugin validate <checkout>/mods/factotum-bar`. Give an absolute path: a relative one is read against the shell's folder.
- Python full suite (must stay green, no edits): `python3 -m unittest discover -s tests -p 'test_*.py'`, **196 tests, OK**. One file: `python3 -m unittest tests.test_package`.
- Package: `python3 scripts/package.py --check`.

**House style:** Conventional Commits (`feat(bar): ...`, then `docs(bar): ...`), one commit per task group, never amend, with the `Co-Authored-By` trailer from the session. Branch `feat/bar-corner-cell` from `origin/beta`; PR base `beta`. The mod is plain ES-module JavaScript with no build step: 2-space indent, no semicolons, single quotes, constants in UPPER_CASE at the top. Tests use `claude-code/testing` (`test`, `expect`, `mock.clock`), one test per behavior, table assertions preferred. There's no repo linter or formatter. CI parses every `*.json`, runs `bash -n` on shell files and runs `zensical build --strict` for docs.

**Key files:**
- `mods/factotum-bar/hooks/register.js`: `WORDS`, `MAX_NAMES`, `connectorText()`, `check()` (calls `$.ui.invalidate('ui.render')`), `start()` (resets state), `register()` (hooks `session.start` and `ui.render` `AbovePrompt`).
- `mods/factotum-bar/tests/bar.test.ts`: the `ROW` mount constant, `BAR`, `ran()`, `texts()`; 4 tests.
- `mods/factotum-bar/.claude-plugin/plugin.json`: `description` to update; `tests/test_package.py` `test_shipped_mod_folder_is_a_valid_plugin` checks only `name` and `./register.js`.
- `docs/harness.md` ("The Factotum bar"), `docs/reference/settings.md` (`bar` row and note), `DESIGN.md` (file table, `mods/factotum-bar/`).
- Engine types: `<mod>/.claude-plugin/types/claude-code/index.d.ts`, generated on load (`BesidePrompt` props near `maxColumns`, `RenderViewport`).

**Gotchas:**
- `BesidePrompt` exists from Claude Code 2.1.331 and draws only in the fullscreen terminal layout. The machine has 2.1.352. Don't raise `MIN_CLAUDE` (design D5).
- Module state is shared across tests in the file: `start()` must reset `cornerShown`, or the existing `ROW` tests break after a corner test.
- Each test must answer `session.start` beneath the mod with an event that has `cwd`: `on('session.start', ($, e) => e)` plus `$.session.start({ cwd: '/tmp' })`. Settle with `mock.clock(on).settle()` after a check.
- `$.env.get` is async. Pass `$` only to top-level functions, write each `$.ns.method` call in full, and keep event names as string literals.
- `texts()` finds the row by `/^factotum: /` and `/^connectors: /`. For the corner, find the summary by its exact text.
- Claude Code writes `.claude-plugin/types/` and a root `tsconfig.json` into the mod on load. They're gitignored; never commit them.
- Don't touch `factotum.py`, Python tests, `VERSION`, root `.claude-plugin/`, `CHANGELOG.md`, the formulas or `install.sh`.
- Never name the Factotum settings file in tool text. macOS BSD `sed -i` fails; edit with the editor or Python.
- The local `main` is stale: branch from `origin/beta` after `git fetch`.
