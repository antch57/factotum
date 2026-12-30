# Proposal

## Why

Moving to a new release today means remembering `brew upgrade antch57/tap/factotum` or
`brew upgrade antch57/tap/factotum-beta`. Factotum already drives Homebrew for `factotum use`; one verb
for "get the latest" removes the lookup.

## What Changes

- New `factotum upgrade` (and `fct upgrade`): runs `brew upgrade factotum`, the stable formula only.
- New `--beta` flag: `factotum upgrade --beta` runs `brew upgrade factotum-beta`, the beta formula only.
- Neither form touches the other channel, pinned `factotum@<version>` formulae, or which formula is
  linked. A missing formula gets the `brew install antch57/tap/<formula>` hint and exit 1.
- `upgrade` becomes a reserved name, so no client can be called that.
- The outward guard treats `factotum upgrade` / `fct upgrade` like `brew upgrade`: sub-agents are denied
  and the lead must ask the user.
- Every doc that names `brew upgrade` or the beta install steps is updated in the same change (README,
  install page, command reference, outward-guard concept, development page, the launcher's usage text).

## Capabilities

### New Capabilities

- `version-upgrade`: how `factotum upgrade` picks the channel formula, calls Homebrew and reports
  failures.

### Modified Capabilities

- `outward-guard`: adds `factotum` / `fct` `upgrade` to the calls that need the user. (Added requirement
  only; the existing requirements are unchanged.)

## Impact

- Code: `factotum.py` (new `upgrade_command`, the installed-formula read shared with `use_command`,
  `RESERVED`, `OUTWARD_VERBS`, `main` dispatch, module usage text).
- Tests: `tests/test_core.py` (`UseTests`, `OutwardGuardTests`), `tests/test_package.py`
  (`VersionedFormulaDocsTest` needles).
- Docs: `README.md`, `docs/install.md`, `docs/reference/commands.md`, `docs/concepts/outward-guard.md`,
  `docs/development.md`. No new page, so the `zensical.toml` nav does not change.
- Overlap: `factotum use` (version-switch, merged in #75) keeps its behavior. The dev tap (#78, merged and
  archived in #80) installs formulae from `factotum-dev/tap`; upgrade uses bare formula names so it works
  against either tap.
- Users: a client folder named `upgrade` could no longer be launched by name (none exists on the user's
  machine today).
