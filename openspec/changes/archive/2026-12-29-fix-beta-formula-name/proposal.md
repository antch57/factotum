# Proposal: fix-beta-formula-name

## Why

`brew install antch57/tap/factotum@beta` cannot work. Homebrew derives a formula's class name from its file name (`Formulary.class_s`), and it only turns `@` into `AT` when a digit follows (`name@2` -> `NameAT2`). `factotum@beta` therefore maps to the class `Factotum@beta`, which no Ruby file can declare, so the seed's `class FactotumATBeta` is never found:

```
No available formula with the name "antch57/tap/factotum@beta".
Expected to find class Factotum@beta, but only found: FactotumATBeta.
```

The beta channel has no working install, and the stable `factotum.rb` declares `conflicts_with "factotum@beta"`, a name Homebrew cannot load. On every stable install or upgrade Homebrew warns `'conflicts_with "factotum@beta"' should be removed`.

## What Changes

- Rename the beta formula seed from `factotum@beta.rb` (class `FactotumATBeta`) to `factotum-beta.rb` (class `FactotumBeta`). The install command becomes `brew install <owner>/tap/factotum-beta`.
- `factotum.rb` declares `conflicts_with "factotum-beta"`. The beta seed keeps `conflicts_with "factotum"`.
- `scripts/update_homebrew_formula.py` `formula_targets` routes to `factotum-beta.rb`. The `homebrew` job in `.github/workflows/release.yml` reads `homebrew-tap/factotum-beta.rb` for `--beta-formula`. The seed, update and PR steps already loop over the target list, so no other step changes.
- `scripts/package.py` `ARCHIVE_EXCLUDED_FILES` leaves out `factotum-beta.rb` instead.
- New guard: a test that applies Homebrew's class-name rule to each seed's file name and checks that the result matches the class the seed declares, so a name that cannot load fails CI.
- Docs (`README.md`, `docs/install.md`, `docs/release.md`) name `factotum-beta`. `CONTRIBUTING.md` does not name the formula, so it does not change.
- The live tap (`antch57/homebrew-tap`) needs a one-time fix that the lead runs: rename the file and class, and fix the stable formula's conflict name (see tasks.md, Workflow follow-up).
- This is not a breaking change: the old name never installed, so nobody has it installed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-channels`: the beta formula name changes from `factotum@beta` to `factotum-beta`, and a new requirement says each seed's file name must map to its declared class under Homebrew's naming rule. This capability is still in the unarchived `beta-release-channel` change. Archive that change before this one.

## Impact

- Code: `factotum@beta.rb` -> `factotum-beta.rb`, `factotum.rb`, `scripts/update_homebrew_formula.py`, `scripts/package.py`, `.github/workflows/release.yml`, `tests/test_package.py`.
- Docs: `README.md`, `docs/install.md`, `docs/release.md`.
- Release: the `fix(homebrew)` commit on `beta` cuts `v0.1.0-beta.2`, and its tap PR updates or seeds `factotum-beta.rb`.
- External, run by the lead and not by a build: a one-time rename in `antch57/homebrew-tap`, and a local `brew link factotum` for the user who ran `brew unlink factotum`.
