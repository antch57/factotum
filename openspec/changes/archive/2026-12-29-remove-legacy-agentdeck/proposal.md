# Proposal

## Why

AgentDeck has been removed from every machine, so the code that cleaned up after it, and the docs and specs that describe that cleanup, are dead weight. They clutter the installer, the hook merge and the guide, and make readers wonder whether AgentDeck still matters.

## What Changes

- `install.sh` and `uninstall.sh` stop deleting `<copilot home>/hooks/agentdeck.json`, and their header and usage text stop mentioning it.
- The launch settings merge drops only old `factotum.py ... hook` groups; it no longer also drops `agentdeck.py ... hook` groups (see design.md, Risks, for what that means for a client file that still has one).
- Tests that asserted the removed behavior go: the seven hook-file cleanup tests and the `test_copilot_plugin_files_are_gone` guard. The two unrelated installer tests in the same class stay, in a renamed class.
- Docs: `docs/install.md`, `docs/reference/files.md` and `DESIGN.md` lose the AgentDeck and "what is gone" history; `AGENTS.md` (and `CLAUDE.md`, its symlink) lists one exported-tree baseline error instead of two.
- No **BREAKING** change: no command, flag, setting or output a current user relies on changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `claude-harness`: drop the old Copilot hook file requirement, the exception for it in "The head launches on Claude Code", and the Copilot plugin files scenario (and its sentence) in the VERSION requirement.
- `claude-settings`: the launch settings merge drops only old `factotum.py` hook groups.
- `settings`: drop the scenario about the old `AGENTDECK_HARNESS` variable (it has no code or test behind it).

## Impact

- Code: `install.sh`, `uninstall.sh`, `factotum.py` (`is_factotum_hook_group`).
- Tests: `tests/test_package.py` (`CopilotHookCleanupTest`, `PackageTest.test_copilot_plugin_files_are_gone`), `tests/test_core.py` (`test_user_hooks_kept_factotum_hook_added_once` fixture).
- Docs: `docs/install.md`, `docs/reference/files.md`, `DESIGN.md`, `AGENTS.md`.
- Test count on `origin/beta` goes from 254 to 246; on an exported tree one test errors instead of two.
- No release: commits are `chore`, `test` and `docs`.
