# Tasks

Branch: `feat/task-switcher` from `beta`; the pull request targets `beta` and is squash merged. Tasks 1 to 3 edit `factotum.py`'s `main`, `RESERVED` and helpers: run them in order in one worktree, never in parallel.

## 1. List the changes in flight

- [x] 1.1 Test first: in `tests/test_core.py`, add `test_list_shows_the_changes_in_flight` with subtests for every `active-work` scenario under "The list shows every change in flight", "Each line shows progress, the next task and the branch", "The list marks the change in focus" (pre-written `state/focus.json`), "The list only reads" (mock `Popen`, as `test_status_line_shows_the_active_change_plan` does) and "A damaged focus file is ignored"; and `test_list_and_switch_are_reserved_client_names` on the pattern of `test_upgrade_is_a_reserved_client_name`, plus the "Missing client" and "Unknown client" scenarios. Call `module.main([...])` in-process. Verify both fail for the missing verb, not for a launch.
- [x] 1.2 In `factotum.py`: add `"list"` and `"switch"` to `RESERVED`; add a focus reader (returns None on any error or a name outside `CLIENT_NAME`, or `change == "archive"`); a change scanner over `projects/*/repos/*/openspec/changes/*/` that reuses `plan_progress` and `PLAN_READ_MAX` and finds the branch under `projects/<p>/worktrees/<repo>/*/<change>`; a line formatter; and `list_command`. Dispatch `args[0] == "list"` in `main` before the client launch, reusing the `config` branch's unknown-client message. Add `list <client>` and `switch <client> <change>` to the `__doc__` usage block and the final usage line. Verify the 1.1 tests pass and `make check` passes.
- [x] 1.3 Commit as `feat(cli): list the changes in flight`. Verify `git status --short` shows no `openspec/` file staged.

## 2. Switch the focused change

- [x] 2.1 Test first: add `test_switch_focuses_one_change` with subtests for every scenario under "Switch moves the focus to one change", "Switch refuses an unknown or ambiguous name" and "Missing change name", including mode 0600 and a repeat switch replacing the focus. Verify it fails for the missing verb.
- [x] 2.2 Add `switch_command` in `factotum.py`: match `<change>`, `<repo>/<change>` or `<project>/<repo>/<change>` against the task 1 scan only; on one match `private_dir` the client's `state/` folder, `write_private` a temp file there and `os.replace` it onto `state/focus.json`, then print the marked line; otherwise exit 1 with the spec's messages and leave the focus alone. Dispatch `args[0] == "switch"` in `main`. Verify the 2.1 test and `make check` pass.
- [x] 2.3 Commit as `feat(cli): switch the focused change`. Verify no `openspec/` file is staged.

## 3. Status line follows the focus

- [x] 3.1 Test first: add `test_status_line_follows_the_focused_change` with subtests for the `client-status-line` scenarios "The focused change wins over a newer tasks.md", "A focus without tasks shows no plan row", "A stale focus falls back to the newest tasks.md" and "The status line ignores a damaged focus file", with `Popen` mocked and never called. Leave `test_status_line_shows_the_active_change_plan` unchanged as the no-focus guard. Verify the new test fails.
- [x] 3.2 In `factotum.py`, give `active_tasks` a `focus` argument (or have `status_line` check the focus first): a valid focus whose change folder exists and is not a symlink wins, with its `tasks.md` read up to `PLAN_READ_MAX` or no plan row; otherwise the newest-`tasks.md` rule. The status line still writes nothing. Verify the 3.1 test and `make check` pass.
- [x] 3.3 Commit as `feat(cli): follow the focused change in the status line`. Verify no `openspec/` file is staged.

## 4. Lead rule for switching work

- [x] 4.1 Test first: add `test_lead_switches_between_changes_in_flight` in the style of `test_lead_asks_whether_a_detour_is_for_now_or_later`, checking the exact phrases of the `active-work` scenarios "The lead lists and offers" and "Switch rule text" on whitespace-collapsed `lead.md`. Verify it fails.
- [x] 4.2 In `lead.md`, add a short "switching work" rule next to the one-change-at-a-time and detour rules, carrying those phrases. Verify the 4.1 test and `make check` pass.
- [x] 4.3 Commit as `feat(lead): offer and switch between changes in flight`. Verify no `openspec/` file is staged.

## 5. Docs

- [x] 5.1 Update every doc the change touches: `docs/reference/commands.md` (at-a-glance block, new `list` and `switch` sections, reserved names, the status-line paragraph's newest-`tasks.md` sentence), `docs/reference/files.md` (`state/focus.json` in the state table and the plan-row line), `docs/reference/settings.md` and `docs/supported-harnesses.md` (the active-change rule now starts with the focus), `docs/concepts/workflow.md` and `docs/concepts/notes-and-threads.md` (switching parks the current change, `threads.md` still records why), and the `README.md` command list. No new page, so no `zensical.toml` nav change. Run `python3 scripts/lowercase_docs.py`, then verify `python3 scripts/lowercase_docs.py --check` and `make check` pass.
- [x] 5.2 Commit as `docs(cli): document list, switch and the focus`. Verify no `openspec/` file is staged.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge, with every task ticked, archive on its own `chore/archive-task-switcher` branch and pull request, as one `chore(openspec): archive task-switcher` commit.
