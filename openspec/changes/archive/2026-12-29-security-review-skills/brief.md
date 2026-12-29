# Brief: security-review-skills

**Test**
- Full suite: `python3 -m unittest discover -s tests -p 'test_*.py'`. Baseline on `origin/beta` 4cae46f (Python 3.12.2): **165 tests, OK**, about 11 s. Run it in a real git checkout or worktree: two `test_package` tests call `git ls-files` and error outside one.
- One file: `python3 -m unittest tests.test_core` (73 tests, OK). One class: `python3 -m unittest tests.test_core.AgentsJsonTests` (3 tests today).
- CI also runs `python3 scripts/package.py --check` (passes), `bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh scripts/...`, and a parse of every `*.json`.

**House style**
- Branch `feat/security-review-skills` from current `origin/beta`; the pull request targets `beta` (CONTRIBUTING.md). One commit per code task group, with the titles from tasks.md (`feat(roles)`, `feat(setup)`, `feat(install)`, the `revert(install)` of its `install.sh` parts, `feat(security)`), then `docs(setup): ...` last. End each commit with the harness's `Co-Authored-By:` trailer, as recent commits do. Never amend, no `!`.
- Python: one module, `factotum.py`, standard library only (`hashlib` is fine), 4-space indent, snake_case, UPPER_CASE constants, one-line docstrings, `%`-formatting, lines under about 120 characters, subprocess argument lists (never `shell=True`). No formatter or linter config exists, so match the surrounding code.
- Role files: markdown sections, short imperative bullets. The new `## Skills and scans` section has a hard cap of 150 words and 3 named skills, enforced by a test.
- Tests: `unittest`, temp `self.home`. Helpers: `agents(client)` imports `factotum.py` fresh with `HOME` patched (`AgentsJsonTests`); `run_core()`/`row()` (`ClientConfigTests`); `make_client()`, `stub()` (logs every `claude` call) and `run_launcher()` (`LaunchTests`); `run_client()`/`run_on_terminal()` (pty, `ClientManageTests`).

**Key files**
- `factotum.py` `SKILL_REF` (line 211), `render_skill_refs()`, `plugin_install_path()` (unchanged lookup): the pin check (design D3).
- `factotum.py` `skill_digest(folder)` (new). Compute a pin from the repo root with `python3 -c 'import importlib.util as u,sys;s=u.spec_from_file_location("f","factotum.py");m=u.module_from_spec(s);s.loader.exec_module(m);print(m.skill_digest(__import__("pathlib").Path(sys.argv[1])))' <install>/skills/<skill>`.
- `factotum.py` `resolve()` (the `("plugins", {"*": False})` built-in), new `RELIED_PLUGINS`, `RESERVED` (line 30), `client_folder()`, `main()` routing, the module docstring (usage), new `builtin_pins()` and `setup_command()` (design D5, D6). Model the terminal check on `delete_client()`.
- `factotum.py` `write_launch_settings()`: read only. It already applies `"*"` first, then named entries.
- `sub_agents/security.md`: add `## Skills and scans` (design D4), keeping the header and other sections.
- `sub_agents/design.md`: one OpenSpec stop line (design D8). `sub_agents/build.md` and `review.md`: unchanged.
- Docs: `README.md` (Quick start, Commands), `docs/install.md`, `docs/concepts/workflow.md` (line 22), `docs/reference/commands.md`, `docs/reference/settings.md` (`plugins` row, example `config` output), `docs/guides/roles-and-models.md`, `docs/security.md`, `docs/concepts/lead-and-roles.md` (line 46).
- Facts: OpenSpec is npm `@fission-ai/openspec`, `engines.node >=22.20.0`, tested 2.4.1. Superpowers is `superpowers@claude-plugins-official`, marketplace source `anthropics/claude-plugins-official`, upstream pinned at `22f0b46`.

**Gotchas**
- Factotum's deny hook refuses any tool call whose text names the Factotum settings file name, even in docs or tests. Write "the global Factotum settings" or build paths from `SETTINGS_FILE`/`write_global()` as the existing tests do. Do not retry a denied call; report it.
- Tests never touch the real `~/.claude` or `~/.factotum`, and never run the real `claude`, `openspec` or `npm`: mock `subprocess.run` or use stubs. The real `openspec` is on this machine's `PATH`, so build test `PATH`s from stub folders plus `/usr/bin:/bin` only.
- `install.sh` is out of scope: don't change it. Task 3.3 only reverts what `a38a47b` added there.
- Test budget: group 4 may add at most 3 tests, groups 5 and 6 none. No tests on docs text or role wording. Justify the final count in 5.1.
- Task 4.1 (running `bin/factotum setup` and answering yes) belongs to the user, and 4.2 to the security group. A build agent never installs plugins. If 4.1 or 4.2 isn't done, stop after group 3 and report.
- The pin in `sub_agents/security.md` must come from the reviewed installed folder, never from a fresh download.
- `test_superpowers_skill_reference` must keep passing unchanged.
- Don't change the Homebrew formulas (`factotum.rb`, `factotum-beta.rb`), `VERSION`, `.claude-plugin/`, `CHANGELOG.md` or other `openspec/changes/*` folders. Never stage `openspec/`.
- Merging to `beta` cuts a beta release. Pushes, the pull request and the merge wait for the user's yes.
