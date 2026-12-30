# Tasks

Branch `feat/status-line-bar` from current `origin/beta`; PR into `beta` only (squash, title `feat(status-line): grow the status line into the Factotum bar`). The `feat` cuts a beta prerelease, so the merge waits for the user. No `!` (see design D10). Read `brief.md` first.

Test budget (Python, CI): baseline 205 on `origin/beta` 7ea8e31. Group 1 adds 3; group 2 removes 3 and reshapes the rest. End: 205, flat. Each spec scenario maps to one assertion or subTest named below, or to the manual check in group 4.

Docs come last as one `docs(bar): ...` commit (the user's rule and `AGENTS.md`), not per group.

## 1. The two-row status line (test first)

Commit: `feat(status-line): show connector states under the client in the status line`

- [x] 1.1 Tests first in `tests/test_core.py`. Put new tests in `BarTests` (reuse `mcp`, `claude_stub`, `state`, `make_client`). Then:
  - New `test_bar_lines_format_the_rows`: one table over the pure `bar_lines()` with `subTest` rows for "Names with their states", "More than four connectors", "A connector without a known state shows its name alone", "No connectors, one row" (empty names), "Right-aligned to the terminal width" (`"80"` gives a 76-character row), "Too narrow or no width stays left-aligned" (`"20"`, `"wide"`, `None`), and the `PWNED` half of "Odd names are cleaned" (a cache name not in `names` is dropped).
  - New `test_status_line_reads_the_cache_and_refreshes_when_stale`: run `module.main(["status-line", "acme"])` in-process with `HOME` set, stdout captured, and `subprocess.Popen` patched on the module. `subTest` rows: cache age 10 s (states, no spawn), 60 s (states, one spawn whose argv ends `["connector-state", "acme"]` with `start_new_session=True`), 200 s (names alone, one spawn), missing / `not json` / `{"checked": "soon", "states": []}` (names alone, one spawn each), 60 s with a 5-second-old `state/connectors.lock` (no spawn), and no connector files (row 1 only, no spawn). Write `checked` as `time.time() - age`. Also covers the `s3cret` half of "Odd names are cleaned" (a connector file with secrets in `url`, `headers`, `env`).
  - New `test_one_check_at_a_time`: a fresh lock means `connector-state` prints `{}`, exits 0, leaves an existing cache unchanged, and `argv.json` is not written by the stub. `subTest("abandoned")`: set the lock's mtime 60 s back with `os.utime`; the stub runs and the cache states are `{"jira": "ok"}`.
  - Widen `test_states_map_to_words_and_hide_error_text`: the cache file has mode `0o600`, its `states` equal the printed object, `checked` is within 5 s of now, and `s3cret` is not in it.
  - Widen `test_a_stuck_or_missing_claude_gives_an_empty_answer`: after the stuck run, the cache `states` is `{}`.
  - Change `test_status_line_names_the_client`: also assert `data["statusLine"]["refreshInterval"] == 10`. `test_each_client_sees_its_own_name` and `test_unreadable_user_settings_do_not_stop_the_launch` stay as they are and must pass against the new command.
  - Change `test_status_line_command_needs_nothing_from_factotum` into the fallback check: replace `sys.executable` in the command with a path that does not exist, run with `PATH` a missing folder and `HOME` empty, and expect exactly `factotum: acme\n`, exit 0.
  - Run `python3 -m unittest tests.test_core.BarTests tests.test_core.LaunchTests`. The new and changed tests fail on the missing `bar_lines`, `status-line` path, cache and `refreshInterval`; paste the first failing line. (The fallback test already passes against today's `printf` command; it guards the new one.)
- [x] 1.2 In `factotum.py` (design D1-D6):
  - constants `STATE_TTL = 45`, `STATE_SHOW = 180`, `LOCK_STALE = PROBE_LIMIT + 5`, `STATUS_REFRESH = 10`, `CONNECTORS_SHOWN = 4`; add `status-line` to `RESERVED`
  - `bar_lines(client, names, states, columns)` (pure), `read_states(client)` (lenient cache read, returns `(states, checked)` or `({}, None)`), a small lock helper
  - `connector_state()`: take the lock or print `{}`; probe; write the cache with `write_private()` to a temp name and `os.replace`; release the lock in `finally`; keep printing the JSON and returning 0
  - `status_line(client)`: print rows, flush, then spawn the detached check when D5 says so; never raise; return 0
  - route `status-line <client>` in `main()` next to `connector-state`
  - in `write_launch_settings()`, the `statusLine` becomes D1's command plus `"refreshInterval": STATUS_REFRESH`, built with `shlex.quote` around `sys.executable`, `factotum_script()` and the client
  - update the module docstring only if it lists hidden paths (it does not today; leave it)
- [x] 1.3 Verify: `python3 -m unittest discover -s tests -p 'test_*.py'` gives 208 OK (205 + 3). By hand, in a scratch `HOME` with one connector file, `COLUMNS=60 python3 factotum.py status-line acme </dev/null` returns in well under a second and prints two rows, the second right-aligned to 56 columns. Commit.

## 2. Remove the mod and the bar setting

Commit: `refactor(bar): remove the factotum-bar mod and the bar setting`

- [x] 2.1 Tests first:
  - Change `test_launch_loads_the_bar_without_secrets` into `test_launch_loads_no_mod`: `launched()` loads `SCRIPT` directly (drop the install copy and the `mods` folder), and the test asserts no `--plugin-dir` in argv and no `FACTOTUM_BAR` in the environment. Covers "A launch loads no mod".
  - Remove `test_bar_off_adds_neither_flag_nor_variable` and `test_config_shows_bar_default`.
  - `WrongTypeTests`: drop `{"bar": "no"}` from the table and `"bar"` from the `status_line` loop.
  - `test_unknown_key_warns_once`: add `subTest("bar")` with `{"bar": False}`: exit 0, exactly one stderr line ending `ignoring unknown key bar`, and no output line starting `bar `. Covers "An old bar key only warns".
  - `tests/test_package.py`: remove `test_shipped_mod_folder_is_a_valid_plugin`; in `test_build_contains_installable_source_files` replace the two `mods/factotum-bar/...` `assertIn` lines with an assertion that no name starts with `root + "mods/"`. Covers "The archive ships no mod".
  - Run both test files; `test_launch_loads_no_mod`, the `bar` subTest and the archive assertion fail; paste the first failing line.
- [x] 2.2 Remove:
  - `git rm -r mods/factotum-bar`
  - in `factotum.py`: `BAR_MOD`, `"bar"` in `KEYS`, the `("status_line", "bar")` bool loop becomes `status_line` only, the `bar` row in `resolve()`, the `--plugin-dir` branch in `claude_launch()`, the `FACTOTUM_BAR` block in `launch()`
  - the two `mods/factotum-bar/...` lines in `.gitignore`
- [x] 2.3 Verify: the full suite gives 205 OK; `python3 scripts/package.py --check` passes; `git grep -n -e BAR_MOD -e FACTOTUM_BAR -e plugin-dir -e 'mods/' -- factotum.py tests scripts .gitignore` prints nothing. Commit.

## 3. Docs (final commit)

Commit: `docs(bar): describe the two-row status line bar`

- [x] 3.1 Update, checked against groups 1 and 2:
  - `docs/harness.md`: drop `[--plugin-dir ...]` from the command block and the `--plugin-dir` table row; the `--settings` row says "a status line with the client and its connectors"; replace the section "The Factotum bar" with the two rows, right-align from `COLUMNS`, the cap of 4, the words, the cache and the detached check (45 s, 3 minutes, one at a time, 25 s cutoff, `refreshInterval` 10), the step-aside rule, `status_line: false`, and the new manual check (a `broken` connector, about a minute). Remove the fullscreen and `CLAUDE_CODE_NO_FLICKER` text.
  - `docs/reference/settings.md`: the `status_line` row covers both rows; remove the `bar` row, its notes, its wrong-type row and the `bar` line in the `config` sample; add one sentence that an old `bar` key only warns.
  - `docs/reference/files.md`: add `state/connectors.json` (written by Factotum's check; names and words only; mode 0600; do not edit) and `state/connectors.lock`; remove the `mods/factotum-bar/` row and the `FACTOTUM_BAR` paragraph; extend the status line note with the connectors row.
  - `docs/guides/connectors.md`: "The Factotum bar, in the corner beside the prompt or the row above it" becomes the status line's second row; timing "about once a minute"; the off switch is `status_line: false`.
  - `DESIGN.md`: remove the `mods/factotum-bar/` file-table row; step 4 says the status line shows the client and its connectors; step 6 is replaced with the status-line command reading the cache and starting `connector-state` when stale.
- [x] 3.2 Verify: `git grep -n -i -e factotum-bar -e FACTOTUM_BAR -e plugin-dir -e '`bar`' -e fullscreen -- docs DESIGN.md README.md` leaves nothing about the mod; run `zensical build --clean --strict` if installed (CI runs it); the full suite still gives 205 OK. Commit.

## 4. Integration and manual check

- [ ] 4.1 Before the PR: run the `superpowers:requesting-code-review` skill (read from disk) and fix Critical and Important findings; re-run the suite (205 OK) and `python3 scripts/package.py --check`.
- [ ] 4.2 Manual check (the user, after the beta prerelease or from the branch with `bin/factotum`), per the spec's two manual scenarios:
  - on a machine with live connectors, `fct <client>`; within a minute the bottom shows `factotum: <client>` and below it `connectors: ... ok`, right-aligned, staying put while the chat scrolls; no settings error
  - break one connector (point its `command` at a missing program, or sign it out) and wait without typing: its word changes within about a minute (two at most)
  - note whether the second row is right-aligned or Claude Code trimmed the leading spaces (design Open Questions)

## Workflow follow-up

- Push, PR (base `beta`) and merge wait for the user.
- After merge, on a `chore/` branch from `beta`, in one `chore(openspec): archive the status-line bar and the superseded bar changes` commit: `openspec archive status-line-bar --yes` (syncs `client-status-line`), then `openspec archive factotum-bar --skip-specs --yes` and `openspec archive bar-corner-cell --skip-specs --yes` (their `factotum-bar` capability is removed by this change and was never synced). Those two folders exist only, untracked, in the main checkout; copy them onto the branch first. Delete a stray `openspec/config.yaml` if it appears.
