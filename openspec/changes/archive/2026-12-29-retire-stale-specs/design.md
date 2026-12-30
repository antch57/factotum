## Context

The OpenSpec specs on `beta` (d2e6f4e, plus the open PRs antch57/factotum#43, which archives the
last changes, and antch57/factotum#44, which updates the docs) have drifted from the code. Some
describe features that have been removed: the board layout, group usage, self-update, open
threads, the sub-agent pane and the old release-branch flow. Others describe an older settings
model, with more keys, profile files and a Copilot harness. Today the code has nine settings
keys, two settings files and one harness, Claude Code. The docs-site spec still has the
connector-glyph legend and the old landing page. This change changes specs only. Code, tests and
user docs stay as they are.

## Goals / Non-Goals

**Goals:**
- Every spec under `openspec/specs/` describes how the `beta` code behaves today, and every scenario can be checked on its own.
- Remove specs for features that no longer exist, along with their folders.
- Make the archive step mechanical and safe.

**Non-Goals:**
- No change to `factotum.py`, tests, docs, workflows or formulas.
- No new behaviour. Gaps found while checking (see Open Questions) are only flagged here; this change does not fix them.
- Do not edit the `## Purpose` text through deltas. OpenSpec cannot do that (see Decision 4).

## Decisions

1. **Retire specs with REMOVED deltas and `retire_capabilities: true`.** Every requirement of the six obsolete specs is REMOVED, each with a Reason and a Migration. On a scratch copy, `openspec archive` aborts when a change empties a spec, unless the change's `.openspec.yaml` sets `retire_capabilities: true`. With that flag set, it deletes the spec folder. Deleting the folders by hand was the alternative, but then the archive would not record why each spec went.
2. **MODIFIED when the name still fits, otherwise REMOVED plus ADDED.** A MODIFIED block repeats the existing header exactly and carries the full new text. If the old name no longer describes the behaviour (for example "Minimal landing page content"), or a scenario has to go, the requirement is REMOVED and replaced by a new name. OpenSpec 2.4 refuses a MODIFIED block that drops one of the base scenarios, and it has no syntax for removing a single scenario. An ADDED header never reuses a REMOVED name.
3. **Name behaviour, not internals.** Scenarios name commands, files, exit codes and visible messages. Function names stay out of the specs; `brief.md` lists them for the build. The settings files are called the "global settings file" and the "client settings file". This matches the docs and keeps the Factotum guard from blocking tool calls during the build.
4. **Purpose text is fixed by hand.** The docs-site Purpose still mentions "a three-line terminal snippet". Deltas cannot change Purpose, so after archiving, the build edits that sentence by hand in the same `chore(openspec)` commit (task 4.2).
5. **Archive where the base has every spec.** `openspec validate --strict` passes in the main checkout even though `main` has no docs-site spec. It only prints an INFO line ("docs-site: target spec does not exist"). The archive must run in the build worktree created from `origin/beta`, after #43 and #44 are merged into it.

## Verification of every spec (beta + #43 + #44)

| Spec | Verdict | Action here |
|---|---|---|
| board-layout, group-usage, self-update, open-threads, subagent-pane | feature removed | retire |
| release-automation | old release-branch flow removed (`test_old_release_flow_is_gone`) | retire |
| settings | wrong key set and files | add 6, modify 1, remove 8 |
| claude-harness | mostly current | add 1, modify 3, remove 3 |
| claude-settings | describes the old init and hooks | add 6, modify 1, remove 5 |
| docs-site | glyph legend and old landing page | modify 6, add 1, remove 2 |
| client-status-line, compact-window, docs-beta-site, docs-style | current | none |
| plugin-setup, release-channels | current, with small gaps | none (Q5, Q3) |
| security-review-skills, release-environments | current, wording doubts | none (Q2, Q4) |

## Risks / Trade-offs

- [The archive runs against a base without #43 or #44] → It refuses the docs-site delta ("target spec does not exist"). Task 4.1 checks that the base has `openspec/specs/docs-site/` first.
- [A REMOVED requirement still describes live code] → Each Reason was checked against `factotum.py` and the tests on beta. Reviewers can follow each Migration line to the code.
- [The settings scenarios were checked by reading code, not by live runs] → The Factotum guard blocks tool calls that write a settings file, so live probes were not possible. The behaviour comes from `load_settings` and `resolve` and from the existing tests in `tests/test_core.py`.

## Migration Plan

A trial archive on a scratch clone of beta + #43 + #44 applied cleanly: six specs retired, 12 left, and `openspec validate --specs --strict` passed for all 12.


Build in the worktree created from `origin/beta`: copy the change folder in, validate, commit by
theme, then archive (tasks.md group 4). Roll back with `git revert` of the commits. Nothing
outside `openspec/` changes.

## Open Questions

Listed in the handoff report as numbered questions for the lead. None of them blocks this change.
