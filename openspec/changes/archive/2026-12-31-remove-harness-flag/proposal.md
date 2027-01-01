# Proposal: remove the --harness flag and the harness setting

## Why

Factotum runs on Claude Code only, yet it still carries a `--harness <name>` flag and a `harness` settings key whose only accepted value is `claude`. They add a usage branch, a config row, an error path and a docs section for a choice that does not exist. Factotum is pre-release, so they simply go: no compatibility shim, no removal notice.

## What Changes

- `--harness` is gone. It gets no special handling: it is an unrecognized argument like any other, and the command line falls to the existing usage error or unknown-client message.
- `harness` is no longer a settings key. A file that still sets it gets the existing `warning: <path>: ignoring unknown key harness`, like any unknown key.
- `factotum config <client>` no longer prints a `harness` row, and `--harness` is no longer a possible source.
- The usage text in `--help` and in the final usage error drops `[--harness <name>]`.
- The `invalid harness <value> from <source>: expected claude` and `--harness needs a name` errors are gone.
- Docs no longer mention the flag or the setting anywhere: `docs/reference/commands.md`, `docs/reference/settings.md`, `docs/faq.md`, `docs/supported-harnesses.md` (kept, with its nav title; it says only that factotum launches claude code). No nav change.
- No outward-guard change (see design D4).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `claude-harness`: "The harness setting accepts only claude" is replaced by "Claude Code is the only harness": no flag, no setting, no `harness` command.
- `settings`: config rows drop `harness`; the key list becomes nine keys; `harness` leaves the string-typed keys; "--harness is the only flag" becomes "There are no settings flags".

## Impact

- `factotum.py`: module usage docstring, `KEYS`, `STRING_KEYS`, `resolve`, `HARNESSES`, `lead_command`, `launch`, `show_config`, `main` (flag parse and final usage line).
- `tests/test_core.py`: `test_another_harness_from_the_flag_is_refused` is deleted; `test_wrong_typed_settings_give_one_line_errors` drops its `{"harness": 5}` case; one small test that no harness choice is offered.
- Docs listed above.
- Merge order: builds after `task-switcher` merges into `beta`; both edit `main`, the usage text, `docs/reference/commands.md`, `docs/reference/settings.md` and `docs/supported-harnesses.md`.
- No new dependency, no network, no migration. The main specs update through the change's archive.
