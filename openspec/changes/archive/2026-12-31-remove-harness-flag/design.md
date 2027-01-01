# Design: remove the --harness flag and the harness setting

## Context

See proposal.md for why. On `origin/beta` (4b6ea7d) the harness choice runs through `factotum.py` like this:

- `main` strips `--harness <name>` from anywhere in argv before dispatch (printing `--harness needs a name`, exit 2, when the name is missing), then passes it to `show_config` and `launch`.
- `resolve(client, harness_flag)` reads the nearest `harness` value, lets the flag win, refuses anything not in `HARNESSES` with `invalid harness <value> from <source>: expected claude`, and emits the first config row `harness`.
- `HARNESSES = {"claude": (claude_launch, check_claude_version)}`; `launch` and `lead_command` look up the pair by the resolved name.
- `load_settings` warns once and drops any key not in `KEYS`; `STRING_KEYS` type-checks `harness`.

Factotum is pre-release: the user wants the flag and the setting gone, with no backward compatibility and no mention left in the docs.

## Goals / Non-Goals

**Goals:**
- No trace of `--harness` or the `harness` setting in code paths, usage text, `config` output or docs.

**Non-Goals:**
- Any special message for a leftover `--harness` or `harness` key.
- Renaming or deleting `docs/supported-harnesses.md`, or rewording the generic word "harness" across docs, `lead.md`, `DESIGN.md` or `install.sh`.
- Any outward-guard change.
- Any change to the `-beta` aliases (`factotum-beta`, `fct-beta`): they run the same `bin/factotum` and `factotum.py`, so they lose the flag the same way.

## Decisions

**D1. The flag just goes.** Delete the parse at the top of `main` and the `harness` argument threaded to `show_config` and `launch`. `--harness` then behaves like any unrecognized word: `factotum --harness claude acme` gives the existing usage line (exit 2); `factotum --harness` alone looks for a client named `--harness` and gives the existing unknown-client message (exit 1).
- Alternative: a named "was removed" refusal. Rejected by the user: pre-release, no compatibility handling.

**D2. The settings key falls into the unknown-key path.** Drop `harness` from `KEYS` and `STRING_KEYS`. The existing `load_settings` warning covers a leftover key; no new code.

**D3. Collapse the dispatch table.** Remove `HARNESSES`; `launch(client, fresh=False)` calls `check_claude_version()` and `lead_command(client, fresh)`; `lead_command` calls `claude_launch` directly; `resolve(client)` and `show_config(client)` lose their flag parameter and the harness row. Existing tests already call `lead_command(client, fresh)` and `launch("acme")`.
- Alternative: keep `HARNESSES` as an extension point. Rejected: YAGNI.

**D4. No guard change.** Today `fct --harness claude upgrade` is not asked (`plain_words` reads `claude` as the subcommand) yet runs the upgrade, because `main` strips the flag. With the flag gone, that line is a usage error (`args[0]` is `--harness`, three words) and `fct upgrade --harness` is rejected by `upgrade_command`'s `[] / ["--beta"]` check, so no form runs brew. The gap closes by itself.

**D5. Keep `docs/supported-harnesses.md`** and its nav title. It holds the Claude Code launch line, version check and status-line reference that other pages link to (`#the-status-line`). Only its status box changes, to say factotum launches claude code. No nav edit, so `test_every_nav_entry_exists` is untouched.

**D6. Commit type.** One code commit `feat(cli): remove the --harness flag and the harness setting`, without `!` (a `!` would make semantic-release cut `1.0.0` from `0.x`). The user has not answered this point; this is the default.

**D7. Specs land through archive.** The delta specs update `openspec/specs/claude-harness` and `openspec/specs/settings` when the change is archived.

## Risks / Trade-offs

- [task-switcher edits `main`, the usage text and the same three docs] → build only after task-switcher merges into `beta`; branch from fresh `origin/beta` and find code by name.
- [A leftover `--harness` in someone's script now fails with the generic usage line] → accepted: pre-release.
- [Hidden callers of `resolve(client, harness)`] → `grep -n harness factotum.py` after the code task must come back empty.

## Migration Plan

None (pre-release). Rollback: revert the squash commit; no data or file format changes.
