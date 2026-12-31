# Proposal

## Why

The outward guard denies `python3 /path/factotum.py upgrade` for sub-agents (PR #92), but it finds the script with the shared option table `VALUED`, which does not know Python's own options. So `python3 -W ignore factotum.py upgrade` and `python3 -X dev factotum.py upgrade` read the option value as the script and pass silently, `python3 -R factotum.py upgrade` skips the script because `-R` is listed as valued for other tools, the free-threaded `python3.13t` is not seen as an interpreter, and a script word repeated as an earlier option value mis-slices the call. Each is a sub-agent path to an unapproved upgrade.

## What Changes

- The guard reads a Python interpreter call with Python's own option rules: `-W`, `-X`, `-c`, `-m` and `--check-hash-based-pycs` take the next word (also at the end of a short cluster such as `-BW ignore`), attached forms such as `-Wignore` take nothing, every other option takes nothing, and `--` ends the options. The first word left is the script.
- The arguments passed to the script are taken by the script word's position, not by searching for its text.
- Free-threaded interpreter names (`python3t`, `python3.13t`) count as Python interpreters.
- No change to the shared `VALUED` table, the `python -m` branch, other programs, or any `--harness` form.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `outward-guard`: adds one requirement, that Python interpreter options do not hide a `factotum.py upgrade` call.

## Impact

- `factotum.py`: the interpreter check and the `factotum.py` branch in `call_reason`, plus one small helper next to `plain_words`.
- `tests/test_core.py`: assertions added to `OutwardGuardTests.test_factotum_upgrade_needs_a_yes`; no new test methods.
- No docs change: `docs/concepts/outward-guard.md` and `docs/reference/commands.md` name only `fct upgrade` style examples and stay true.
