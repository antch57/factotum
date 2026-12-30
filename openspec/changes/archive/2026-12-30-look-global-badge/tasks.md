Read `brief.md` first. Tests first: write the failing test, watch it fail for the right reason, then make it pass. One commit per numbered build task, code files only, never `openspec/`.

## 1. Setup

- [x] 1.1 Branch `feat/look-global-badge` from a freshly fetched `origin/beta` and record the baseline in a git checkout: `python3 -m unittest discover -s tests` reports `Ran 274 tests` and `OK` (at b684cd7), and `python3 scripts/package.py --check` passes

## 2. The launch look always wins

- [x] 2.1 Tests first in `tests/test_core.py` `LaunchTests`: replace `test_theme_set_by_client_or_user_is_kept_without_plugin_folder` with one test where a client `{"theme": "light"}` or a user `{"theme": "dark"}` still gives `settings["theme"] == self.THEME` and `--plugin-dir`, with each input file still reading exactly its original JSON. Fold the null and unreadable user-theme cases of `test_null_or_unreadable_user_theme_does_not_step_aside` into it. Replace `test_verbs_and_tips_set_by_user_or_client_are_kept` with `..._are_replaced_in_the_launch`, covering user verbs, client verbs, user tips and client tips, each giving `self.VERBS` or the Factotum tips for the client, with input files unchanged. Update the two tests that assert the old client theme: `test_user_hooks_kept_factotum_hook_added_once` (asserts `data["theme"] == "dark"`) and `test_clients_claude_file_gains_no_status_line` (same). Keep the client `theme` in their fixtures and assert `self.THEME`, and keep the "client file unchanged" assert. Then, in `write_launch_settings()` inside `if visuals_on(client):`, set `theme`, `spinnerVerbs` and `spinnerTipsOverride` unconditionally, and delete `user_claude_setting()` (its only callers are those three lines; keep `user_status_line()`). Also in this task, in `claude_launch()`, add `--plugin-dir <repo>/look` whenever `visuals_on(client)` is true, dropping the `json.loads(launch_settings.read_text()).get("theme") == LOOK_THEME` re-read, with the argv position unchanged; `test_visuals_on_selects_the_theme_and_plugin_folder` and `test_look_is_off_with_visuals_false_or_no_color_and_on_otherwise` must stay green. Verify: `python3 -m unittest tests.test_core.LaunchTests` passes. One commit `feat(look): always set the look keys and plugin folder in factotum launches`

## 3. The badge for a client with no folder

- [x] 3.1 Test first in `tests/test_core.py` `BarTests.test_status_line_shows_no_connectors_only_for_a_known_client`: add a subtest "no client folder, themed" where `run("ghost", plain=False)` returns exactly the badge row for `ghost` (`\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253mghost\x1b[0m\n`) and `Popen` is never called. Keep the existing plain "no client folder" and "invalid name" (`factotum: bad name\n`) subtests. Then, in `status_line()`, drop the `(home_dir() / "clients" / client).is_dir()` condition from the themed branch only. The `names` and `plan` folder checks stay. Verify: `python3 -m unittest tests.test_core.BarTests` passes. Commit `feat(status-line): theme a valid client name with no folder`

## 4. Verification

- [x] 4.1 Run the full checks in the worktree: `python3 -m unittest discover -s tests` is `OK` with 273 or more tests (tests are replaced, and 3.1 adds a subtest only), and `python3 scripts/package.py --check` passes
- [x] 4.2 (skipped by decision: user verifies on beta) Ask the lead to have the user check the second machine after installing the branch build: launch `fct <client>` and confirm the purple theme, Factotum spinner and badge. If it still looks plain, report `factotum config <client>` (the `visuals` value) and `echo $NO_COLOR`, because those causes are out of scope for this change

## 5. Docs

- [x] 5.1 Update the docs that describe the step-aside rule or the folder rule. Prose stays lowercase:
  - `DESIGN.md` (the "each skipped when the client or the user already set that key" sentence)
  - `docs/reference/settings.md` (the "guarded the same way as `statusLine`" paragraph: say the look keys are always set when the look is on, `visuals: false` keeps your own theme, and a `/theme` pick does not stick in factotum sessions; leave the `statusLine` guard paragraph as it is)
  - `docs/reference/files.md` (drop "each only when neither the client's nor your claude settings set it")
  - `docs/reference/commands.md` (drop "unless a theme of yours or the client's wins")
  - `docs/supported-harnesses.md` (the `--plugin-dir` row, and the "no client folder" plain-row wording: an invalid name is plain, a valid name with no folder gets the badge)
  - `docs/guides/plugin.md` (drop "or you have your own `theme`")

  Do not touch `CHANGELOG.md`, which is generated at release. Verify: `python3 scripts/lowercase_docs.py --check` passes, and `grep -rn "already set that key\|of yours or the\|your own .theme\|neither the client's nor\|guarded the same way as" DESIGN.md docs` finds no stale step-aside text. Commit `docs(look): say factotum's look wins in its own launches`

## Workflow follow-up

- Push the branch and open the pull request into `beta` only after the user's yes.
- The lead will run review (`review` group) and security review (`security` group) in parallel once, before the pull request opens, and fix the Critical and Important findings from both.
- After merge, with every task ticked, archive on its own `chore/archive-look-global-badge` branch and pull request as one `chore(openspec): archive look-global-badge` commit. In that commit, also reword the `claude-look` spec Purpose line ("each piece steps aside") by hand.
