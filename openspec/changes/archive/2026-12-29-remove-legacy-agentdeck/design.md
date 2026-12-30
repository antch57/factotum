# Design

## Context

See proposal.md for why. On `origin/beta` (77d98e8) the AgentDeck leftovers are:

- `install.sh` (header lines 6-7, usage line 15, block at lines 45-52) and `uninstall.sh` (header line 5, block at lines 44-51) delete `${COPILOT_HOME:-$HOME/.copilot}/hooks/agentdeck.json` when it is a regular file naming both `agentdeck.py` and `hook-auto`.
- `factotum.py` `is_factotum_hook_group` matches `(?:factotum|agentdeck)\.py'?\s(?:.*\s)?hook\b`; `write_launch_settings` uses it to drop stale groups before adding the guard group.
- `tests/test_package.py` `CopilotHookCleanupTest` holds seven cleanup tests plus two unrelated installer tests (`test_check_reports_a_missing_claude`, `test_installer_installs_no_copilot_hook`). `PackageTest.test_copilot_plugin_files_are_gone` runs `git ls-files` and errors on an exported tree.
- `tests/test_core.py` `test_user_hooks_kept_factotum_hook_added_once` uses an `agentdeck.py hook` group as its stale-group fixture.
- Docs: `docs/install.md` (installer bullet, uninstall paragraph), `docs/reference/files.md` ("older factotum or agentdeck installs"), `DESIGN.md` (paragraph on the tmux dashboard, notifier and self-update being gone), `AGENTS.md` (exported-tree baseline names `test_copilot_plugin_files_are_gone`; `CLAUDE.md` is a symlink to it).

## Goals / Non-Goals

**Goals:** after the change, `git grep -n -i agentdeck -- . ':!openspec'` finds nothing, and no test or doc describes the removed cleanup.

**Non-Goals:**

- The `harness` setting, the "Copilot entry points are gone" requirement and its two guards (`install-hooks` is not a command; the installer installs no Copilot hook), the Copilot plugin-folder and trailer requirements.
- `test_tmux_notifier_and_self_update_are_gone` and the formula `tmux` assert: these guards stay as they are.
- `zensical.toml`, `scripts/package.py`, and the user's own Claude settings.

## Decisions

1. **Delete the hook-file cleanup outright.** No deprecation step: the user confirmed AgentDeck is gone everywhere, and the only file left on this machine is `~/.copilot/hooks/agentdeck.json.disable`, which the cleanup never touched. Alternative (keep it, it is harmless) rejected: it is the clutter the user asked to remove.
2. **Keep the two unrelated installer tests** by renaming `CopilotHookCleanupTest` to `InstallScriptTest` and trimming its `setUp` to `home`, `prefix` and `stubs` (`test_check_reports_a_missing_claude` writes its own stubs, `uname` included). `run_script`, the `uname` stub in `setUp`, `copilot`, `hook`, `disabled` and `OURS` go.
3. **Delete `test_copilot_plugin_files_are_gone`.** It is the last test naming AgentDeck files, it guards against re-adding files nobody will re-add, and it is one of the two exported-tree baseline errors. Its positive half is covered elsewhere: `test_package_version_matches_plugin_manifest` reads both `.claude-plugin` manifests and `test_core.py` reads `hooks/hooks.json`. Alternative (keep it as a small guard) rejected for those reasons; the tmux/notifier guard stays because it is out of scope.
4. **Hook merge matches `factotum\.py` only.** The test fixture becomes `python3 /old/factotum.py hook acme`, so the test still proves stale Factotum groups are dropped. The fixture also gains the user `PreToolUse` group with matcher `Bash` that the spec scenario already names, and asserts `PreToolUse` is that group followed by the guard group, so the scenario passes as written.
5. **Specs:** requirements that lose a scenario are REMOVED and re-ADDED under a new name ("The version lives in a root VERSION file", "Settings come only from two files"); OpenSpec refuses one name in both sections.
6. **No new absence guards.** A removal needs no new failing test; the tests that asserted the removed behavior are deleted or adjusted first, and each task verifies with the suite plus a `git grep`.

## Risks / Trade-offs

- **Runtime change in the hook merge.** Before: a group in a client's `.claude/settings.json` running `agentdeck.py ... hook` is dropped from the launch settings. After: it is kept like any user group, so Claude Code runs it on every matching tool call. If that script is gone, `python3` exits 2, and a `PreToolUse` exit 2 blocks the tool call. → Only AgentDeck wrote such groups, and the user says it is removed everywhere. The clients' `.claude` folders could not be read during design (the guard stops the call), so the user should grep them for `agentdeck` once before merge; no hit means nobody is affected. The generated launch file is rebuilt at every launch, so only the client's own file matters. The user's `~/.claude/settings.json` was never cleaned by this code, so nothing changes there.
- **Installer change.** A machine that still has an AgentDeck `agentdeck.json` keeps it. → Inert unless Copilot runs; the REMOVED requirement's Migration says to delete it by hand.
- **Other in-flight changes.** `remove-formula-seed` and `visual-theme` briefs list two exported-tree errors; after this merges there is one. `remove-formula-seed` also edits `DESIGN.md` and `tests/test_package.py`; expect small rebase conflicts only.

## Migration Plan

Merge to `beta` as usual; nothing releases (`chore`, `test`, `docs`). Rollback is a revert of the squash commit. At archive, drop "and how the old Copilot hook file is cleaned up" from the `claude-harness` Purpose (a delta cannot change a Purpose).
