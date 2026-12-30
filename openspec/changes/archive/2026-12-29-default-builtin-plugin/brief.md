# Brief: default-builtin-plugin

**Test**
- Full suite: `python3 -m unittest discover -s tests`, then `python3 scripts/package.py --check`
- One test: `python3 -m unittest tests.test_core -k <test_name>`
- Baseline on `origin/beta` 7ea8e31, from a git checkout: 205 tests OK (109 in `tests/test_core.py`); `package.py --check` prints `Factotum version 0.0.1: metadata is consistent`. This change widens 2 tests and adds none, so the count stays at 205.

**House style**
- Conventional Commits `type(scope): subject`, imperative and short. This change uses `feat(plugins): ...`, then a final `docs(plugins): ...`. Keep the harness's `Co-Authored-By:` trailer. Never amend.
- Branch `feat/default-builtin-plugin` from `origin/beta`; PR into `beta` only (squash). Never push to `beta` or `main`.
- Python: 4-space indentation, stdlib only, module-level UPPER_CASE constants at the top of `factotum.py`, one-line docstrings, lines kept to about 120 characters (3 lines run longer today). There is no linter or formatter config in the repo, so match the surrounding code.
- Tests: `unittest`, one per behavior, lean. Widen existing tests rather than adding near-duplicates.

**Key files**
- `factotum.py`: `RELIED_PLUGINS` (put the new `DEFAULT_ON_PLUGINS` beside it). `resolve()` builds `plugin_defaults` and the `plugins.*` rows. `write_launch_settings()` merges `*`, the client's own `enabledPlugins` and the rows (no change needed). `installed_plugins()` never lists `@builtin` keys. `show_config()` prints the rows.
- `tests/test_core.py`: `test_config_shows_status_line_default`, `test_client_claude_choice_beats_the_built_in_plugin_default`, helpers `launch_settings()`, `make_client()`, `write_global()`, `install_relied_plugins()`, `row()`.
- `docs/reference/settings.md`: the `plugins` table row, the "Claude Code" note, the `factotum config acme` sample.
- `docs/reference/commands.md`: the `setup` notes line about relied-on plugins.

**Gotchas**
- Take the baseline from a git checkout. On an exported tree, `test_build_contains_installable_source_files` and `test_copilot_plugin_files_are_gone` error.
- macOS BSD sed: `sed -i` fails, so edit with the edit tool or Python.
- Under Factotum, never name the user's Factotum settings file in tool text, and never put the Factotum home folder name and the MCP file name in one call; the guard blocks both. The tests' helpers already handle the file.
- The plugin key is exactly `cc-plugin-you-should-know@builtin` (verified with `claude plugin list --json` on Claude Code 2.1.352). Do not run `claude plugin enable` or touch `~/.claude/settings.json`; the change lives only in the generated launch settings.
- Do not add the key to `RELIED_PLUGINS`: that would put it into `setup`'s install list and the skill-reference hints.
- Do not edit `VERSION`, `CHANGELOG.md` or the plugin manifests (release automation owns them).
- `openspec/` is not committed by builds. Leave the change folder alone.
