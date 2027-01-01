## Why

The guard protects Factotum's settings by substring. It denies any call whose tool input merely names the Factotum settings file, or names the Factotum home folder together with a client Claude settings or MCP file name. So a commit message, a doc edit, a `Write` whose content mentions the file, or a design note that puts a branch config key beside a settings path is denied. The denial costs a retry and teaches agents to talk around the file. The lead prompt also spends sentences on rules the guard could enforce itself: never pass a `name` to the Agent tool, the brief header format, and no push before review and security.

## What Changes

- Settings protection becomes path-based. File tools are denied when their path resolves to a protected file. Bash is denied when a word or redirect target resolves to one (with `~`, `$HOME`, the call's cwd and symlinks resolved), when a word's basename is exactly the Factotum settings file name, or when interpreter inline code names a protected file. Words with other `$` expansions or glob characters fall back to the old substring check. MCP tool inputs keep the substring check. Text that only mentions a file (commit messages, `Write` content, Agent prompts) is no longer denied.
- In client launches the guard denies Agent or Task calls that pass a non-empty `name`. For Factotum role types it denies a prompt whose first line is not a valid brief header.
- In client launches a lead `git push` of a change branch needs a review marker. The lead records `git config branch.<branch>.fct-reviewed "<sha> <base>"` after review and security both come back clean. The push is asked when the marker's sha is HEAD or an ancestor of HEAD, so fix pushes after review pass. Otherwise it is denied with the command to run. Tags, deletes and `chore/archive-*` branches are exempt. Sub-agents may not write the marker.
- No plugin work here. The guard used to run twice per call when the Factotum plugin was on; that double run disappears because `agent-context-lead` removes the plugin and `hook-auto`, leaving the launch hook (`hook <client>`) as the only registration. Bare Claude sessions lose guard coverage (accepted there).
- `lead.md` drops the sentences the guard now enforces, keeping one short line each, and its review gate names the marker command.

## Capabilities

### New Capabilities

- `push-gate`: the review marker, when a lead push is asked or denied, the exemptions, and the marker-write rule for sub-agents.

### Modified Capabilities

- `outward-guard`: settings protection is path-based (replaces "Protected settings files are denied"). New: Agent `name` denial and brief header check.

## Impact

- Code: `factotum.py` `names_settings_file` (replaced by a path resolver plus a narrowed substring fallback), `owner_deny`, `run_guard`, `git_reason` (push target), and `lead.md` (`subagent.launch`, `gate.review`).
- Tests: `tests/test_core.py` `GuardHardeningTests.test_settings_files_are_protected_even_without_owners` (cases kept, new allowed cases), new guard tests in `OutwardGuardTests`.
- Docs: docs/concepts/outward-guard.md, docs/concepts/workflow.md (the marker step), docs/reference/files.md if it lists guard behavior.
- Ordering: third of three, after `agent-context-lead` (creates the rule keys this edits and removes `hook-auto`, so `run_guard` always has a client) and `agent-context-subagents`. `remove-harness-flag` edits `main` next to the `hook` dispatch, so land it first. `task-switcher`, `drop-owner-repo-placeholders` and `docs-version-dropdown` do not touch the guard.
- Not a security boundary: the marker is a reminder the lead writes itself. The real gate for pushes stays the user's yes on the `ask` prompt.
