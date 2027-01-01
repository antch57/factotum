## 1. Factotum's status line wins

- [x] 1.1 Test first: in `LaunchTests` in `tests/test_core.py`, replace `test_user_status_line_is_not_overridden` and `test_stepping_aside_prints_one_note` with `test_factotum_status_line_wins_over_user_and_workspace`. Give it subtests for the "Factotum's status line wins in its own launches" scenarios (user, workspace project, workspace local): each prints `factotum: acme\nno connectors\n` and writes nothing to stderr. Also add "User and workspace settings files are left byte for byte". Fold `test_empty_user_status_line_does_not_step_aside` into it, or delete it; it is now covered. Drop the `NOTE` constant. Keep `test_status_line_off_globally_silences_the_note`, `test_client_status_line_wins_quietly` and the unreadable-user-settings test unchanged. Verify the new test fails because Factotum still steps aside, not because of a test error.
- [x] 1.2 In `factotum.py`, delete `user_status_line` and the step-aside branch in `write_launch_settings`. Add the `statusLine` when `status_line` is on and the client's own settings have no `statusLine` dict. Leave `warn_once` in place, since other callers use it. Verify the 1.1 test, the rest of `LaunchTests` and `make check` pass, and that `git grep -n "keeping your" -- factotum.py tests` finds nothing.
- [x] 1.3 Commit as `feat(launch): make the factotum status line win`. Verify no `openspec/` file is staged.

## 2. Docs

- [x] 2.1 Update every doc the change touches. Describe the new behavior only: no "removed", "previously" or migration wording, and no mention of the old note.
  - `docs/reference/settings.md`:
    - the `status_line` row: `false` turns off all rows, so connector states are not shown; drop "and factotum's note".
    - the paragraph at lines 56-62: factotum's line wins over `~/.claude/settings.json` and the workspace's `.claude/settings*.json` in factotum launches only; a `statusLine` in the client's own claude settings or `status_line: false` keeps another line.
  - `docs/reference/files.md`: the launch-settings description at lines 48-74 (drop the user-settings step-aside and the note, and say plain `claude` sessions are untouched).
  - `docs/supported-harnesses.md`: line 74 and the "stepping aside" block at lines 182-188, which now says only the client's own `statusLine` wins.
  - `docs/guides/connectors.md`: the status line off switch at line 90, where turning it off hides connector states.
  - `README.md`: only if it describes the status line's precedence.
  Run `python3 scripts/lowercase_docs.py`. Verify `python3 scripts/lowercase_docs.py --check` and `make check` pass, and that `git grep -n -i "keeping your\|steps aside\|stepping aside" -- docs README.md` shows no status-line step-aside text.
- [x] 2.2 Commit as `docs(cli): document that the factotum status line wins`. Verify no `openspec/` file is staged.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge, with every task ticked, archive on its own `chore/archive-status-bar-opt-out` branch and pull request, as one `chore(openspec): archive status-bar-opt-out` commit. In the same commit, change the `claude-look` spec's Purpose sentence "Each piece steps aside when the client or the user already set it" to say that each piece wins over the client's and the user's settings in factotum launches (design D6).
