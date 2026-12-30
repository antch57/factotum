# Tasks

Read `brief.md` first. Branch `chore/remove-legacy-agentdeck` from `beta`. Each numbered group is one commit. This change only removes code, so there is no new failing test: the first step of each group deletes or adjusts the tests that assert the removed behavior.

## 1. Stop removing the old Copilot hook file

- [x] 1.1 Tests first, in `tests/test_package.py`: rename `CopilotHookCleanupTest` to `InstallScriptTest` with docstring `"""install.sh and uninstall.sh."""`; delete `OURS`, `run_script` and the seven tests `test_uninstall_removes_agentdeck_hook_file`, `test_install_removes_agentdeck_hook_file_before_macos_check`, `test_install_check_removes_nothing`, `test_foreign_hook_file_and_disable_sibling_are_kept`, `test_file_naming_only_one_marker_is_kept`, `test_missing_file_is_not_an_error`, `test_symlink_is_not_removed`; trim `setUp` to `tmp`, `home`, `prefix`, `stubs` (no `copilot`, `uname` stub, `hook` or `disabled`). Keep `test_check_reports_a_missing_claude` and `test_installer_installs_no_copilot_hook` unchanged. Verify `python3 -m unittest tests.test_package.InstallScriptTest` runs 2 tests, OK.
- [x] 1.2 In `install.sh`, delete the "Old AgentDeck versions..." block (comment, `old_hook=`, the `if ... fi`, and the blank line after it), end the header comment at "...harness state, or client state." (drop "The one exception ... --check)."), and drop the usage line "(it also leaves an old Copilot hook file alone)." In `uninstall.sh`, delete the same block and the header line "It also removes an old AgentDeck Copilot hook file, and no other Copilot file." Verify `bash -n install.sh uninstall.sh`, `git grep -n -i -E 'agentdeck|COPILOT_HOME' -- install.sh uninstall.sh` prints nothing, and `python3 -m unittest discover -s tests` passes with 247 tests (git checkout). Commit `chore(install): stop removing the old agentdeck copilot hook`.

## 2. Match only Factotum hook groups

- [x] 2.1 Test first, in `tests/test_core.py` `test_user_hooks_kept_factotum_hook_added_once`: rename `legacy` to `stale` with command `python3 /old/factotum.py hook acme`; add `user = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo pre"}]}` and write `"PreToolUse": [user, stale]`; replace `assertEqual(len(pre), 1)` and `entry = pre[0]["hooks"][0]` with `assertEqual(len(pre), 2)`, `assertEqual(pre[0], user)` and `entry = pre[1]["hooks"][0]` (and use `pre[1]["matcher"]` in the tuple assert); assert `"/old/factotum.py"` is not in the file text; the client-file assert becomes `[user, stale]`. Verify the test passes before the code change (both regexes drop a `factotum.py` group).
- [x] 2.2 In `factotum.py` `is_factotum_hook_group`, change the regex to `r"factotum\.py'?\s(?:.*\s)?hook\b"` and the docstring to `"""Is this hook group one that runs a factotum.py hook?"""`. Verify `python3 -m unittest tests.test_core` passes, `git grep -n -i agentdeck -- factotum.py tests` prints nothing, and the full suite passes with 247 tests. Commit `chore(settings): match only factotum hook groups`.

## 3. Drop the Copilot plugin files guard

- [x] 3.1 Delete `PackageTest.test_copilot_plugin_files_are_gone` from `tests/test_package.py`. Verify the full suite passes with 246 tests and `python3 scripts/package.py --check` prints "metadata is consistent". Commit `test(package): drop the copilot plugin files guard`.

## 4. Docs

- [x] 4.1 In `docs/install.md`, delete the installer bullet "removes an old agentdeck copilot hook file ..." (two lines) and the paragraph "`uninstall.sh` also removes an old agentdeck copilot hook file, ... and no other file." (three lines plus its blank line). In `docs/reference/files.md`, change "hook groups left by older factotum or agentdeck installs" to "hook groups left by older factotum installs". In `DESIGN.md`, delete the paragraph "This file describes the current design. The older tmux dashboard, ... no background process." and its blank line. In `AGENTS.md` (`CLAUDE.md` is its symlink; edit `AGENTS.md` only), change the Tests bullet to "Take the baseline from a git checkout; on an exported tree one test errors: `test_build_contains_installable_source_files`." Verify `python3 scripts/lowercase_docs.py --check` prints nothing and exits 0, `git grep -n -i agentdeck -- . ':!openspec'` prints nothing, and the full suite still passes with 246 tests. Commit `docs: drop the agentdeck cleanup notes`.

## 5. Check

- [x] 5.1 Before merge, the user greps their clients' `.claude` folders for `agentdeck` (design.md, Risks) and confirms no hit. Run `openspec validate remove-legacy-agentdeck --strict`; it reports the change valid.

## Workflow follow-up

- Run the review and security groups once before opening the pull request into `beta`.
- After merge, archive on `chore/archive-remove-legacy-agentdeck` as one `chore(openspec): archive remove-legacy-agentdeck` commit, and in the same commit drop "and how the old Copilot hook file is cleaned up" from the Purpose of `openspec/specs/claude-harness/spec.md`.
