# Tasks

One branch, `feat/status-line`, from current `main`, and one PR: `feat(launch): show the current client in the status line`. There are two commits: task 1.1 (`feat`) and task 1.2 (`docs`). Read `brief.md` first.

Releases: nothing in this change touches `VERSION`, `.claude-plugin/` or `CHANGELOG.md`. Merging to `main` publishes a release automatically (semantic-release in `release.yml`). The user prefers grouped releases, so the merge waits for the user's go.

Work test first: write the failing tests for the named scenarios, run them, watch them fail for the right reason (no `statusLine` key, no note), then change the code. Scenario names refer to `specs/client-status-line/spec.md`.

"Full suite" means `python3 -m unittest discover -s tests -p 'test_*.py'`. It passes except for the one failure already on `main` (see brief.md). The task report gives the new count.

## 1. Status line in the launch settings

- [x] 1.1 Add the client status line, its `status_line` off switch, and the step-aside for the user's line (design D1 to D7):
  - Write the tests first, in `tests/test_core.py`, one test per scenario. For the `status_line` setting:
    - In `LaunchTests`: "Off in the client file adds nothing", "Off in the global file silences the step-aside note", "The client file turns it back on" and "Off keeps the client's own status line". Use `make_client(settings=...)` and `write_global()`.
    - In `ClientConfigTests`, with `run_core("config", "acme")` and `row()`: "config shows the built-in default" and "config shows the client's value".
    - In `WrongTypeTests`: "A wrong-typed value stops with one line". Add `{"status_line": "no"}` to the loop in `test_wrong_typed_settings_give_one_line_errors`, and add a test that checks the `status_line must be true or false` text.
  - Also in `LaunchTests`, one test per scenario of the other requirements:
    - "The status line names the client"
    - "Each client sees its own name"
    - "The command runs without Factotum on PATH"
    - "Unreadable user settings do not stop the launch"
    - "The client's status line wins quietly"
    - "The user's status line is not overridden"
    - "Stepping aside prints one short note"
    - "The client's file gains no status line"
    - "A second launch gives the same status line"
  - Test setup:
    - Build the launch settings with the existing `make_client()`, `load()` and `mock.patch.dict(os.environ, {"HOME": ...})` pattern, as in `test_user_hooks_kept_factotum_hook_added_once`.
    - Write user settings to `self.home / ".claude" / "settings.json"`.
    - Capture stderr with `contextlib.redirect_stderr(io.StringIO())`. Both are already imported.
    - Run each status line command with `subprocess.run(["/bin/sh", "-c", cmd], input=..., capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": <temp>})`.
  - Then implement in `factotum.py`:
    - Add `"status_line"` to `KEYS`.
    - In `load_settings()`, raise `SettingsError("%s: status_line must be true or false" % path)` when the key is present and not a `bool`.
    - In `resolve()`, append `("status_line",) + nearest("status_line", True)` right after the `model` row.
    - Add a `user_status_line()` helper. It returns True only when `Path.home() / ".claude" / "settings.json"` parses to a dict with a `statusLine` key, and False on a missing file, `OSError` or `ValueError`.
    - In `write_launch_settings()`, when `status_line` resolves to `True` (read from `resolve(client)`, as the `plugins` rows are) and `"statusLine" not in data`:
      - If `user_status_line()` is True, call `warn_once("note: keeping your Claude Code status line; factotum: %s is not shown" % client)`.
      - Otherwise, set `data["statusLine"] = {"type": "command", "command": "printf '%s\\n' " + shlex.quote("factotum: " + client)}`.
    - Update the `write_launch_settings()` docstring.
  - Verify: the new tests pass, and the full suite shows no new failures.
  - Commit: `feat(launch): show the current client in the status line`.
- [x] 1.2 Document the status line:
  - `docs/harness.md`: add "and a status line naming the client" to the `--settings` table row.
  - `docs/reference/files.md`: in the "Claude Code" note under the files table, cover three things:
    - The file also sets a status line `factotum: <client>`.
    - A client's own `statusLine` in its Claude settings is kept.
    - If the user's own Claude settings set `statusLine`, Factotum leaves it showing and prints one `note:` line at launch.
    - `status_line: false` turns all of it off.
  - `docs/reference/settings.md`:
    - Add a `status_line` row to the keys table: where `both`, default `true`, "Show `factotum: <client>` in the Claude Code status line; `false` turns it and its note off", example `false`.
    - Add `status_line` to the nearest-value list under "How values merge".
    - Add a "`status_line` that is not `true` or `false`" row to the mistakes table: "The command stops with exit 1."
    - Change "The seven keys" and "A key outside the seven" to "eight".
  - `docs/faq.md` line 92 and `DESIGN.md` line 18: "seven" becomes "eight" (settings keys only; leave the "seven role groups" mentions alone).
  - `DESIGN.md`: in Launch step 4, add the status line to the parenthesis.
  - Verify: `grep -n "status line" docs/harness.md docs/reference/files.md DESIGN.md` shows a hit in each file, `grep -n "status_line" docs/reference/settings.md` shows the new row, `grep -n -i "seven keys\|outside the seven\|outside the \[seven\]\|with seven keys" docs DESIGN.md -r` shows nothing, and the full suite (which includes the docs nav check `test_every_nav_entry_exists` in `tests/test_package.py`) has no new failures.
  - Commit: `docs(launch): describe the client status line`.

## 2. Check in Claude Code

- [ ] 2.1 Manual check, run by the lead or the user, not a build sub-agent (it needs an interactive terminal). Scenario: "Manual check in a real session".
  - From the branch checkout, create a scratch client with `bin/factotum client --new scratch`, using a workspace that is already trusted in Claude Code. Then run `bin/factotum scratch fresh`.
  - Verify: the line under the prompt reads `factotum: scratch`, and Claude Code shows no settings error. Note whether the line shows before the trust prompt is accepted. Quit, then delete the client with `bin/factotum client --delete scratch`. This task makes no commit.

## 3. Code review follow-ups

- [x] 3.1 Ignore an empty `statusLine` value: only a JSON object counts as a status line, in `user_status_line()` and in the client-settings check in `write_launch_settings()`. A `null` or other non-object value counts as not set. Tests for both places, spec and design text say "a `statusLine` object". Commit: `fix(launch): ignore an empty statusLine value`.
- [x] 3.2 Docs for the follow-up: say in the docs that only a `statusLine` object counts (`docs/reference/files.md`, `docs/reference/settings.md` if they mention it). Commit: `docs(launch): say only a statusLine object counts`.

## Workflow follow-up

- Before the PR: run the `superpowers:requesting-code-review` skill and fix the Critical and Important findings.
- Merge only on the user's go, because merging to `main` publishes a release.
- After merge: archive the change with `openspec archive show-current-client`.
