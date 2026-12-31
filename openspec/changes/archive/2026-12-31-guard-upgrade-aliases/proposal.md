# Proposal

## Why

The outward guard treats `factotum upgrade` and `fct upgrade` as installs (denied for sub-agents, asked for the lead), but the security review found three spellings that slip past it: `fct-beta upgrade`, `factotum-beta upgrade` and `python3 factotum.py upgrade`. A sub-agent that uses one of them can upgrade the user's install without a yes.

## What Changes

- The guard treats `upgrade` as outward when the program is `factotum-beta` or `fct-beta`, the same as `factotum` and `fct` today.
- The guard treats `python` or `python3` running a script named `factotum.py` (any path) with `upgrade` as its first plain word as outward. Running the script directly (`./factotum.py upgrade`) is caught by the same rule.
- Other calls of these programs (`--version`, `hook <client>`, launching a client) keep passing silently.
- Out of scope: any `--harness` form. That flag is being removed in a separate change, so this change neither covers nor tests it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `outward-guard`: the requirement "Factotum upgrades need the user" widens from `factotum`/`fct` to the beta names and the `python3 factotum.py` form.

## Impact

- `factotum.py`: the guard's program table (`OUTWARD_VERBS`) and `call_reason`.
- `tests/test_core.py`: `OutwardGuardTests.test_factotum_upgrade_needs_a_yes` gains one assertion per new form.
- No settings, commands or install steps change. The docs already say the guard "asks for the common forms" of an upgrade, so no doc update is needed.
