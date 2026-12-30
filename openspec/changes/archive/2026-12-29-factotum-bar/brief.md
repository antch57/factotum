# Brief: factotum-bar

**Test** (run from a git checkout; on an exported tree two package tests error):
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `origin/beta` 79f430e: **197 tests, OK**. Expect fewer if a test-trim PR lands first; re-take the baseline from your branch point.
- One class: `python3 -m unittest tests.test_core.LaunchTests` (31 OK). One file: `python3 -m unittest tests.test_package`.
- Package: `python3 scripts/package.py --check` ("metadata is consistent").
- Mod, local only (CI has no `claude`): `claude plugin validate mods/factotum-bar`, then `claude plugin test mods/factotum-bar`.

**House style:** Conventional Commits, one commit per task, never amend. `factotum.py` is stdlib-only and one module, 4-space indent, short docstrings, constants at the top. Tests are `unittest`, one per behavior (`sub_agents/build.md`); table rows and `subTest` are preferred over near-duplicates. No repo linter or formatter. CI runs `bash -n` on shell files, parses every `*.json`, and runs `zensical build --strict` for docs. The mod is plain ES-module JavaScript with no build step and no Node.js.

**Key files:**
- `factotum.py`: `KEYS`, `RESERVED`, `CLIENT_NAME`, `MIN_CLAUDE`, `load_settings()`, `resolve()` (`nearest`), `claude_launch()` (connector-file list, argv), `lead_command()`, `launch()` (`os.execv`), `main()` (hidden `hook`/`setup` paths).
- `tests/test_core.py`: `CoreTestCase` (`write_client`, `run_core`, `row`), `LaunchTests` (`make_client`, `stub`, `run_launcher`, `command`), `WrongTypeTests`.
- `tests/test_package.py`: `test_build_contains_installable_source_files`.
- `scripts/package.py`: `tracked_files()` archives every tracked file except `Formula/`, `factotum.rb` and `factotum-beta.rb`, so `mods/` ships with no change. Both formulas run `libexec.install Dir["*"]`.
- New: `mods/factotum-bar/{.claude-plugin/plugin.json, hooks/hooks.json, hooks/register.js, tests/bar.test.ts}`.

**Gotchas:**
- Bar tests live in `BarTests(CoreTestCase)` and borrow helpers (`load = LaunchTests.load`, ...). Never subclass `LaunchTests`: its 30 tests would re-run. Group 2's 3 new tests join `BarTests`.
- Factotum guard: never name the Factotum settings file in tool text, and never put the Factotum home folder name and the MCP file name in one call. Tests already build those paths, so do not copy those lines as edit anchors.
- `home_dir()` is `Path.home() / ".factotum"`; tests set `HOME`. Never run a real `claude` in Python tests: use the `stubbin` stub on `PATH`.
- `FACTOTUM_BAR` is set in `launch()`, not `lead_command()`. Test it by patching `os.execv` on the module loaded with `LaunchTests.load()`.
- State check: stdin lines are `{"type":"control_request","request_id":"r0","request":{"subtype":"initialize"}}`, then `...{"subtype":"mcp_status"}`. The reply's `response.mcpServers` is a list of `{name, status}`. Statuses: `connected|failed|needs-auth|pending|disabled`. Kill and wait the child on every path; cut off at 25 s.
- Mod spike lessons:
  - `$.env.get` is async (await it).
  - A test must answer `session.start` beneath the mod with an event that has `cwd`: `on('session.start', ($, e) => e)` plus `$.session.start({ cwd: '/tmp' })`.
  - Pass `$` only to top-level functions; write each `$.ns.method` call in full; event names must be string literals.
  - Run at most one check at a time (a `running` flag). `$.process.run` rejects at its 30 s default, so the helper's 25 s cutoff must hold.
- Claude Code writes `.claude-plugin/types/` and a root `tsconfig.json` into a `--plugin-dir` mod. They are gitignored by task 3.2; never commit them.
- macOS BSD `sed -i` fails; edit with the editor or Python.
- Do not touch `VERSION`, `.claude-plugin/` at the root, `CHANGELOG.md` or the formulas: release tooling owns them.
