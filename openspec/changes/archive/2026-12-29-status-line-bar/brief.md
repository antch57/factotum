# Brief: status-line-bar

**Test** (from a git checkout; on an exported tree `test_build_contains_installable_source_files` and `test_copilot_plugin_files_are_gone` error):
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `origin/beta` 7ea8e31: **205 tests, OK** (about 15 s). After group 1: 208. After group 2 and at the end: 205.
- One file: `python3 -m unittest tests.test_package`. One class: `python3 -m unittest tests.test_core.BarTests`.
- Package: `python3 scripts/package.py --check` ("metadata is consistent").

**House style:** Conventional Commits, one commit per task group, never amend, no `!`. `factotum.py` is one stdlib-only module, 4-space indent, short docstrings, constants at the top. Tests are `unittest`, one per behaviour (`sub_agents/build.md`); prefer table rows with `subTest` over near-duplicates. No repo linter or formatter; CI runs `bash -n` on shell files, parses every `*.json`, runs the suite and `zensical build --strict`.

**Key files:**
- `factotum.py`: `RESERVED`, `KEYS`, `BAR_MOD`, `STATE_WORDS`, `PROBE_*`; `write_private()`, `private_dir()`, `home_dir()`, `warn_once()`; `load_settings()` (bool loop, unknown-key warning), `resolve()`; `factotum_script()`; `write_launch_settings()` (the `statusLine` block); `mcp_files()`, `clean_connector()`, `bar_names()`, `probe_states()`, `connector_state()`; `claude_launch()` (`--plugin-dir`); `launch()` (`FACTOTUM_BAR`); `main()` (hidden `connector-state` route).
- `tests/test_core.py`: `LaunchTests` (`load`, `make_client`, `stub`, `launch_settings`, `run_status`, the status line tests), `BarTests` (`mcp`, `claude_stub`, `state`, `launched`), `WrongTypeTests`.
- `tests/test_package.py`: `test_shipped_mod_folder_is_a_valid_plugin`, `test_build_contains_installable_source_files`.
- Removed: `mods/factotum-bar/` (`.claude-plugin/plugin.json`, `hooks/hooks.json`, `hooks/register.js`, `tests/bar.test.ts`) and two `.gitignore` lines.
- Docs (group 3 only): `docs/harness.md`, `docs/reference/settings.md`, `docs/reference/files.md`, `docs/guides/connectors.md`, `DESIGN.md`.

**Gotchas:**
- Factotum guard: never name the user's Factotum settings file in tool text, and never put the Factotum home folder name together with the MCP file name or the Claude user settings path in one tool call. Tests already build those paths; do not copy those lines as edit anchors.
- Never run a real `claude` in tests: use `BarTests.claude_stub()` first on `PATH`. Shorten `PROBE_WAIT`, `PROBE_POLL`, `PROBE_LIMIT` through `state(..., **limits)`.
- Patch `subprocess.Popen` on the loaded module for the status-line refresh test; a real spawn would leave a background process.
- Never subclass `LaunchTests` (its tests would re-run); `BarTests` borrows helpers as class attributes.
- Age the cache by writing `checked = time.time() - age`; age the lock with `os.utime`.
- The status line must print before it spawns, and must not raise after printing: the `|| printf` fallback would print row 1 twice.
- `run_status()` runs the command with `PATH=/usr/bin:/bin`; the new command uses the absolute `sys.executable`, so it still works there.
- Spawn with `start_new_session=True` and all three streams on `DEVNULL`: Claude Code cancels an in-flight status line script.
- macOS BSD `sed -i` fails; edit with the editor or Python.
- Do not touch `VERSION`, root `.claude-plugin/`, `CHANGELOG.md` or the formulas: release tooling owns them. Do not commit `openspec/`.
