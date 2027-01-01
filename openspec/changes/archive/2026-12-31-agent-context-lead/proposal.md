## Why

The lead's always-on prompt is about 19 KB of prose (`lead.md` 19039 bytes on beta f787bee) plus style, personality, notes and threads. Most of it (the OpenSpec flow, finish, archive and go mode) is needed only at specific steps. Meanwhile `notes.md` is cut at 40 lines, so the facts the user wants loaded get dropped. Factotum ships as a standalone tool, so its built-in files must carry every rule themselves and stay neutral in voice.

## What Changes

- `notes.md` and `threads.md` load in full. The 40-line cut and its notice go away.
- `lead.md` is rewritten as agent-first `key: value` rules with stable keys, about 5 KB. The stale "imported by every client's harness profile" line goes. So do the contradictory "never read code" and "check it yourself" rules: the lead may do small verification reads, never research, drafting or building.
- New built-in `flow.md`, resolved client > global > built-in like the other markdown files, holds the OpenSpec flow, finish, archive, go mode and change switching. The lead prompt names its resolved path in one line, and the lead reads it only when a step needs it. `factotum client --edit <client> flow` opens it.
- OpenSpec is used only for big changes: behavior across more than one file or spec, a new setting, command or file, or anything touching a security or trust boundary. Small changes follow a no-OpenSpec path: brainstorm-lite, tests first, docs when behavior changes. The review and security groups still run before any pull request, and his yes still comes before any push.
- Five hard gates stay inline: approval before build; both reviews before push; outward actions only on his yes; one change at a time; never review your own work.
- The `INDEX.md` starter becomes an agent-first table, one row per repo: path, base, docs, test, lint, entry files, gotchas pointer. The lead fills it and reads it first.
- Existing `INDEX.md` files are migrated on launch: a one-time `INDEX.md.bak` backup, then an in-place, atomic rewrite that maps old `Repo` tables into the new table, keeps unknown columns as extra columns and keeps every other line verbatim. Idempotent: a file with the new header is never touched.
- `styles/conventional.md` owns the branch, commit and pull request rules without relying on a user's own instructions. The base is "the repo's base branch": beta for features, main for hotfixes.
- `personalities/default.md` becomes a neutral voice line plus the structural `## Sub-agent names` table. Flavored voices live only in client or global overrides and the optional `focused`/`playful` files.
- The Claude plugin is removed entirely: `.claude-plugin/` (plugin and marketplace manifests), `hooks/` (`hooks.json`, `factotum-hook.sh`), `skills/factotum/SKILL.md`, the `hook-auto` command and `docs/guides/plugin.md`. Release tooling keeps the version in `VERSION` alone. The guard now has one registration, the launch settings hook written by `write_launch_settings`, so it also stops running twice per call when the plugin was on. Bare (non-Factotum) Claude sessions lose guard coverage; that is accepted. A native Claude plugin, skill or mod is a separate, later piece of work, not designed here. The `look/` theme plugin is separate and stays.
- Docs: repo-specific gotchas belong in the repo's own docs or CLAUDE.md, not in the always-on `notes.md`.

## Capabilities

### New Capabilities

- `lead-prompt`: what the lead prompt is made of. Covers its rule-keyed size-bounded format, the on-demand flow file, the inline gates, the big/small change threshold, full notes and threads, the self-sufficient style and the neutral default personality.

### Modified Capabilities

- `open-threads`: thread rules are checked as rule keys in `lead.md`, and go-mode lines are checked in `flow.md`.
- `pre-push-review`: the finish, archive and go-mode text lives in `flow.md`. The push gate stays inline in `lead.md`.
- `workspace-index`: the starter index uses the agent-first schema, old indexes are migrated on launch, and the lead is told that schema.
- `claude-harness`: the version lives only in `VERSION`; Factotum ships no Claude plugin.
- `outward-guard`: the guard runs only as `hook <client>`; `hook-auto` is gone.
- `docs-style`: the untouched-file list names `look/.claude-plugin/plugin.json` and `flow.md` instead of the removed manifest.

## Impact

- Code: `factotum.py` (`NOTE_LINES`, `lead_prompt`, `EDIT_FILES`, `INDEX_TEMPLATE`, `seed_index` + new index migration, `run_guard`, `main`, `RESERVED`), `lead.md`, new `flow.md`, `styles/conventional.md`, `personalities/default.md`. Deleted: `.claude-plugin/`, `hooks/`, `skills/factotum/`, `docs/guides/plugin.md`. Release: `scripts/package.py`, `scripts/release_version.py`, `.releaserc.json`, `Makefile`, `.github/workflows/ci.yml` and `release.yml` (`bash -n` list).
- Tests: `tests/test_core.py` `LeadPromptTests`, `AgentsJsonTests` (roster and personality checks), `LaunchTests` index tests, `ClientManageTests` edit targets, `PluginHookTests` (deleted), hook-auto tests in `OwnerDenyTests` and `OutwardGuardTests` (deleted). `tests/test_package.py` version-file, store-readiness, release-config and `bash -n` tests.
- Docs: concepts (lead-and-roles, workflow, notes-and-threads), guides (personality; plugin page deleted), `docs/faq.md`, `docs/supported-harnesses.md`, `docs/release.md`, `docs/development.md`, `CONTRIBUTING.md`, `zensical.toml` nav, reference (files, commands), `docs/install.md`, `DESIGN.md`, `AGENTS.md`, `README.md` where they describe these files.
- Ordering: this change comes first of three (`agent-context-lead` → `agent-context-subagents` → `agent-context-guard`). Archive `task-switcher` first (merged as #97; its lead.md phrases move into `flow.md` here). Land `remove-harness-flag` before this change: both touch `lead.md`/`styles/conventional.md` wording and `factotum.py` `launch`. `drop-owner-repo-placeholders` and `docs-version-dropdown` touch `tests/test_package.py` and docs only, so there is no code overlap. `status-bar-opt-out` does not overlap.
- Existing workspaces get their `INDEX.md` migrated once on the next launch, with `INDEX.md.bak` kept beside it.
- Release risk: the next release commit carries only `VERSION` and `CHANGELOG.md`; the release workflow is checked by `test_semantic_release_configuration_is_complete` and `python3 scripts/package.py --check`.
- `drop-owner-repo-placeholders` also modifies docs-style "The docs set" and edits `tests/test_package.py`: land it first; this delta is written on top of its text.
