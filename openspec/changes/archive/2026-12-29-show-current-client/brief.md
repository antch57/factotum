# Brief: show-current-client

**Test**
- Full suite (repo root or worktree): `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `main` 0444f68 (Python 3.12.2): **96 tests, 95 pass, 1 failure**, about 5 s. The failure predates this change: `test_package.PackageTest.test_the_baseline_is_zero_zero_zero` expects `VERSION` 0.0.0, and the 0.0.1 release bumped it. Leave it alone and report it as already there.
- One file: `python3 -m unittest tests.test_core` (55 tests, OK). One class: `python3 -m unittest tests.test_core.LaunchTests` (13 tests, OK).
- CI also runs `python3 scripts/package.py --check` (passes today) and `bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh`.

**House style**
- Branch `feat/status-line` from current `main`. One commit per task, `type(scope): imperative subject`; tasks.md gives each title. End each commit with the harness's `Co-Authored-By:` trailer, as the existing commits do. Never amend. No `!`.
- Python: one module, `factotum.py`, standard library only, 4-space indent, snake_case functions, UPPER_CASE constants, one-line docstrings. `%`-formatting, not f-strings. Shell-quote with `shlex.quote`.
- Tests: `unittest` in `tests/test_core.py`. `LaunchTests(CoreTestCase)` uses a temp `self.home`, plus `make_client()`, `load()` (imports `factotum.py` fresh), and `mock.patch.dict(os.environ, {"HOME": str(self.home)})`.
- No formatter or linter config exists (no pyproject, setup.cfg or .flake8). Match the surrounding code. Keep lines under about 120 characters.

**Key files**
- `factotum.py` `write_launch_settings(client)`: builds `state/claude-settings.json` from the client's Claude settings. The status line goes here, next to the hook and `enabledPlugins` code.
- `factotum.py` `user_status_line()` (new): does the user's `~/.claude/settings.json` set `statusLine`? Follow how `installed_plugins()` tolerates read errors. `warn_once()` prints the step-aside note.
- `factotum.py` `KEYS`, `load_settings()` (type checks), `resolve()` (rows of key, value, source), `show_config()`: the new `status_line` setting, a bool with default `true`, allowed in both files.
- `factotum.py` `claude_launch()`: passes that file with `--settings`. No change.
- `tests/test_core.py` `LaunchTests`: the model to follow is `test_user_hooks_kept_factotum_hook_added_once`.
- `docs/harness.md` (the `--settings` row), `docs/reference/files.md` (the "Claude Code" note), `DESIGN.md` (Launch step 4, and "seven keys" on line 18), `docs/reference/settings.md` (keys table, merge list, mistakes table), `docs/faq.md` (line 92).
- Tests: `ClientConfigTests` (`run_core("config", ...)`, `row()`), `WrongTypeTests`, `LaunchTests`. `write_global()` and `write_client()` write Factotum settings in the temp home.

**Gotchas**
- Factotum's own PreToolUse guard runs on every tool call in this session. It denies any call whose text names the Factotum settings file name, or names the Factotum home folder together with a Claude settings path. In tests, build paths with `make_client()` and `folder / ".claude" / "settings.json"`, as the existing tests do. Do not type those paths as literal strings in Bash or in edits. Do not retry a denied call; report it.
- Tests must never touch the real home: `HOME` is always the temp folder.
- Run the status line command with `/bin/sh -c` and a minimal `env`, so the test proves the command needs nothing from Factotum.
- `write_launch_settings()` copies every client key as it is. Add the status line only when `"statusLine" not in data`, before writing.
- Do not edit `openspec/specs/claude-settings/spec.md`: it is stale AgentDeck text and out of scope. Never stage `openspec/`.
- User Claude settings in tests live at `self.home / ".claude" / "settings.json"`. With `HOME` patched, `Path.home()` points there. `warn_once()` keeps a module-level `WARNED` set, and `load()` gives each test a fresh module.
- Do not touch `VERSION`, `.claude-plugin/` or `CHANGELOG.md`. Merging to `main` publishes a release (semantic-release), and the user wants grouped releases, so the merge waits for the user.
- Task 2.1 is interactive and is for the lead or the user.
