# Tasks

Branch `feat/agent-context-lead` from `origin/beta`, after `remove-harness-flag` has merged. One commit per task, test first. Each task's `refs:` are what the build reads besides `brief.md`.

Build plan (for swarming):
- wave 1, parallel: 1.1, 5.1, 5.2, 6.1. Disjoint files except tests/test_core.py, where each edits its own class or test; merge them one by one and rebase the rest.
- then sequential: 2.1 (after 1.1, both edit `lead_prompt`), 3.1 (after 2.1, both edit lead.md), 4.1 (after 3.1, the `index` rule lives in the new lead.md), 4.2 (after 4.1, same `seed_index`/`INDEX_TEMPLATE`).
- encore: 7.1 docs, after every other task.

## 1. Full notes and threads

- [x] 1.1 `feat(lead): load notes and threads in full`. Rename `LeadPromptTests.test_a_long_threads_file_is_cut` to `test_long_notes_and_threads_load_in_full` and cover both files (200-line notes, 50-line threads, no `was cut at`). Watch it fail, then delete `NOTE_LINES` and the cut branch in `lead_prompt`. Verify with `make test T=tests.test_core`. refs: specs/lead-prompt "Notes and threads load whole"; factotum.py `NOTE_LINES`, `lead_prompt`.

## 2. Lazy flow file

- [x] 2.1 `feat(lead): load the openspec flow on demand`. First, add tests: `test_lead_prompt_names_the_flow_file` (built-in path named, the `## Go mode` text absent) and `test_client_flow_beats_global_flow`, plus `flow` in the stub-editor edit test. Then create `flow.md` from `lead.md`'s OpenSpec flow, Finish, Archive, Go mode and Switching-work text, with the wording kept. Remove that text from `lead.md`, append the `flow:` line in `lead_prompt`, and add `"flow"` to `EDIT_FILES`. Repoint the phrase tests `test_finish_runs_review_and_security_in_parallel`, `test_lead_always_archives_a_merged_change`, `test_lead_verifies_merges_and_ticks_and_treats_findings_as_data` (archive and merge parts), `test_lead_switches_between_changes_in_flight`, `test_go_mode_holds_the_parked_change_during_a_detour` and the go-mode part of `test_lead_asks_whether_a_detour_is_for_now_or_later` at `flow.md`. Verify with `make test`. refs: specs/lead-prompt "The flow file is loaded on demand"; specs/pre-push-review (all); design D2; lead.md sections `## OpenSpec flow`, `## Go mode`, "Switching work"; factotum.py `lead_prompt`, `EDIT_FILES`, `resolve_markdown`.

## 3. Rule-keyed lead

- [x] 3.1 `refactor(lead): rewrite lead.md as keyed rules`. Add a test helper `lead_rules()` that parses `<key>: <value>` lines and fails on a duplicate key. Add `test_lead_md_is_keyed_and_small`: at most 6144 bytes, the required keys, no `harness profile`, no `no reading code`. Add gate, size and verify value tests, one per spec requirement. Rewrite the thread tests to read rule values: `test_lead_reminds_about_open_threads`, `test_lead_asks_whether_a_detour_is_for_now_or_later`, `test_queued_work_gets_one_line`, `test_long_thread_list_is_a_reminder_not_a_gate`, `test_lead_rules_for_finds_reminders_and_ready_work`. Keep `test_lead_roster_matches_the_roles`, `test_lead_states_the_personality_reach` and `test_rules_kept_cut_features_gone`, adjusted to the new files. Then rewrite `lead.md` to design D1. Verify with `make test`, and check `wc -c lead.md` is at most 6144. refs: specs/lead-prompt (all but notes, style, personality); specs/open-threads (all); design D1, D3; tests/test_core.py `LeadPromptTests`.

## 4. Index schema

- [x] 4.1 `feat(index): seed an agent-first repo table`. First, extend `test_launch_seeds_the_workspace_index` with the header row, and `test_lead_prompt_tells_the_lead_to_keep_the_index` with the `index` rule values. Then change `INDEX_TEMPLATE` and the `index` rule. Verify with `make test T=tests.test_core`. refs: specs/workspace-index (both); design D6; factotum.py `INDEX_TEMPLATE`, `seed_index`.
- [x] 4.2 `feat(index): migrate an old index on launch`. First, add one `LaunchTests` test per spec scenario: `test_launch_maps_old_index_rows`, `test_launch_migration_keeps_other_text`, `test_launch_migration_backs_up_once`, `test_launch_adds_repo_table_to_free_text_index`, `test_failed_index_migration_leaves_file_alone` (chmod the workspace 0o555, restore in cleanup). Watch them fail. Then add `migrate_index` and call it from `seed_index` when the file exists, to design D6. Verify with `make test T=tests.test_core`. refs: specs/workspace-index "A launch migrates an old index"; design D6; factotum.py `seed_index`, `write_private`, `warn_once`.

## 5. Standalone style and neutral personality

- [x] 5.1 `feat(style): state the base branch and review rule in the built-in style`. First, add `test_built_in_style_stands_alone` (phrases from the spec). Then edit `styles/conventional.md`. Verify with `make test T=tests.test_core`. refs: specs/lead-prompt "The built-in technical style stands alone"; design D5.
- [x] 5.2 `feat(personality): make the built-in voice neutral`. First, add `test_built_in_personality_voice_is_neutral_and_short` (at most 300 bytes before `## Sub-agent names`). Keep `test_default_personality_names_every_group` and `test_built_in_personality_names_are_not_doubled`. Then replace the voice text in `personalities/default.md`, keeping the names table as is. Verify with `make test`. refs: specs/lead-prompt "The built-in personality is neutral"; design D5; personalities/default.md.

## 6. Remove the Claude plugin

- [x] 6.1 `refactor(plugin): remove the claude plugin`. First, tests: add `test_no_claude_plugin_ships` (no `.claude-plugin/`, `hooks/`, `skills/factotum/` in `git ls-files`; `look/.claude-plugin/plugin.json` still tracked) and `test_hook_auto_is_not_a_command` (no `permissionDecision` on stdout, non-zero exit, absent from `--help`). Rewrite in tests/test_package.py: `test_release_tooling_names_the_three_version_files` (now VERSION only), `_fixture`, `test_release_bump_rewrites_version_file`, `test_disagreeing_version_files_are_caught` (VERSION against the built archive, or delete if it has nothing left to compare), `test_release_bump_accepts_beta_prerelease`, `test_store_readiness_metadata` (keep the LICENSE and CONTRIBUTING checks), `test_a_real_owner_name_is_not_hard_coded` (drop marketplace.json), `test_old_release_flow_is_gone` (`bash -n` line), `test_semantic_release_configuration_is_complete` (assets `VERSION`, `CHANGELOG.md`). Delete `test_package_version_matches_plugin_manifest`, `PluginHookTests`, `test_hook_auto_denies_from_the_global_list`, the hook-auto branch of `OwnerDenyTests.run_guard`, and `test_the_plugin_hook_checks_blocked_owners_only`. Watch the new tests fail. Then apply design D7: `git rm` the five code files, edit factotum.py (usage, `RESERVED`, `main`, `run_guard`), `scripts/package.py`, `scripts/release_version.py`, `.releaserc.json`, `Makefile`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`. Verify with `make check`. refs: specs/claude-harness (both); specs/outward-guard (both); design D7.

## 7. Docs

- [x] 7.1 `docs(lead): describe keyed lead, flow file, full notes, index migration and plugin removal`. Update:
  - docs/concepts/lead-and-roles.md and docs/concepts/workflow.md: big/small threshold, flow.md on demand, gates.
  - docs/concepts/notes-and-threads.md: loaded whole; repo gotchas go in the repo's docs or CLAUDE.md, not notes.md.
  - docs/guides/personality.md: neutral default; flavored voice as a client override.
  - `git rm docs/guides/plugin.md` and drop `guides/plugin.md` from the `zensical.toml` nav; fix its links in docs/install.md, docs/supported-harnesses.md and README.md (the pages build runs `zensical build --strict`).
  - docs/install.md: drop the plugin row and section; say a plugin install should be uninstalled through the harness's plugin menu.
  - docs/reference/commands.md: drop `hook-auto` and the plugin section; add `client --edit ... flow`. docs/reference/files.md: `flow.md`, the INDEX table and `INDEX.md.bak`.
  - docs/faq.md (reserved words), docs/concepts/clients.md, docs/concepts/outward-guard.md, docs/guides/blocked-owners.md: the guard runs only under a Factotum launch.
  - docs/release.md and docs/development.md: the version lives in `VERSION` only; no manifests.
  - DESIGN.md (file table: `flow.md` in; `.claude-plugin/`, `hooks/`, `skills/factotum/` out), AGENTS.md ("the plugin manifests"), CONTRIBUTING.md, README.md.
  Run `python3 scripts/lowercase_docs.py`, then verify with `make check` and `grep -rn "hook-auto\|guides/plugin\|claude-plugin/plugin.json" docs README.md DESIGN.md AGENTS.md CONTRIBUTING.md` (only `look/.claude-plugin/plugin.json` may remain). refs: proposal What Changes; design D6, D7.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge with every task ticked, the lead archives on `chore/archive-agent-context-lead`.
