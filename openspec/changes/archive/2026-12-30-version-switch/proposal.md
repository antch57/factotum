# Proposal

## Why

Every release has a keg-only tap formula, `factotum@<version>`. Homebrew installs it but never links it,
so after `brew install antch57/tap/factotum@0.2.0-beta.7` the `factotum` and `fct` on `PATH` are still
the channel formula's. Switching takes two brew commands that users have to know (`brew unlink <linked>`,
then `brew link --force factotum@<version>`). Going back takes two more. Homebrew has no setting that
links a keg-only formula on install, and the published versioned formulae are never rewritten, so the
formula side cannot fix this.

## What Changes

- New `factotum use` subcommand (and `fct use`, the same launcher):
  - `factotum use`: lists the installed factotum formulae and marks the one on `PATH`. Read-only.
  - `factotum use <version>`: installs `antch57/tap/factotum@<version>` if missing, unlinks whichever
    factotum formula is linked, and runs `brew link --force factotum@<version>`.
  - `factotum use stable` / `factotum use beta`: links (installing if missing) `factotum` or
    `factotum-beta` again. This is the way back.
- Every brew call is a fixed argument list. The version must match the release version pattern
  (`X.Y.Z` or `X.Y.Z-beta.N`) or nothing runs. A failed link puts the previous formula back.
- `use` becomes a reserved name, so it can no longer be a client name.
- Docs: the install page explains keg-only, `factotum use`, how to go back, and that versions released
  before this change have no `use` (the printed brew command still works). The commands reference and
  README pick up the new subcommand.

## Capabilities

### New Capabilities

- `version-switch`: putting an installed factotum formula (a pinned version, stable or beta) on `PATH`
  through the launcher, and listing which one is there.

### Modified Capabilities

(none)

## Impact

- `factotum.py`: new subcommand, `RESERVED` gains `use`, module usage text.
- `tests/test_core.py`: a stubbed-`brew` test class. `tests/test_package.py`: the existing versioned
  formula docs test checks for `factotum use`.
- `docs/install.md`, `docs/reference/commands.md`, `README.md`.
- Calls the user's `brew` only when they run `factotum use`; no new dependency, no change to the tap,
  the formulae or the release workflow.
