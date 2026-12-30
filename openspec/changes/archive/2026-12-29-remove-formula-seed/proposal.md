# Proposal

## Why

The root `factotum.rb` is a placeholder formula (`OWNER/REPO` homepage and url, an all-zero sha256) that no install ever reads. `antch57/homebrew-tap` already creates and owns both live formulas, `factotum.rb` and `factotum-beta.rb`, including the `fct` link, the conflict, the caveats and the test block. The seed, and the workflow step that copies it, only clutter the repository and confuse readers about where the formula lives. The user wants the repo clean of placeholders and finds the seed step excessive.

## What Changes

- Delete the root `factotum.rb`. The repository carries no formula file at all.
- `.github/workflows/release.yml`, `homebrew` job: remove the "Seed missing formulas" step outright, with no replacement step. "Update Homebrew formula" and "Open Homebrew formula pull request" read the list from "Select formulas to update" (`steps.targets.outputs.list`).
- `scripts/update_homebrew_formula.py` `main()`, `--targets` path: when `--beta-formula` names a missing file and the release is stable, print only `factotum.rb` and a one-line skip note on stderr. This keeps today's rule that a missing tap `factotum-beta.rb` cannot block a stable release, which the seed step used to enforce. `formula_targets()` and the `--formula` update path stay as they are.
- Keep the "Add the fct alias when missing" step unchanged: it links `Aliases/fct` to the tap's own `../factotum.rb` and never used the seed.
- `scripts/package.py`: drop `ARCHIVE_EXCLUDED_FILES = {"factotum.rb"}` (nothing left to exclude) and, in its own commit, the unused `ARCHIVE_EXCLUDED_TOP_LEVEL = {"Formula"}` (no `Formula/` folder exists). `package.py` itself stays: it builds the release archive and `--check` validates versions.
- `tests/test_package.py`: delete the tests that only guarded the seed's shape and the seed-step test, point the update-script tests at one inline fixture string, and cover the new skip.
- Docs: `docs/release.md` ("homebrew formulas" section), `docs/development.md` and `DESIGN.md` layout tables stop naming a seed.

No **BREAKING** change: installs, formula names, the `fct` alias and channel routing are unchanged.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `release-channels`: the requirements about the stable seed (its shape, caveats, class name and the seed step) are removed. They are replaced by requirements that the tap owns every formula, that a missing tap formula fails the update or is skipped by a stable release, that the tap formula names load in Homebrew, and that the docs name no seed.

## Impact

- Files: `factotum.rb` (deleted), `.github/workflows/release.yml`, `scripts/update_homebrew_formula.py`, `scripts/package.py`, `tests/test_package.py`, `docs/release.md`, `docs/development.md`, `DESIGN.md`.
- Release behavior: a stable release with no `factotum.rb` in the tap used to be seeded from the placeholder; it now fails in "Update Homebrew formula" with an error naming the missing file. A beta release missing `factotum-beta.rb` still fails, now in the same step instead of the seed step. A stable release still skips a missing `factotum-beta.rb`. The tap has both formulas today, so no current release path changes.
- Coverage: the shape of the live formulas (deps, install links, conflict, caveats, test block) is no longer checked from this repository; it is the tap's to keep. See design.md, Decision 4.
- Commits use `chore`, `ci`, `test` and `docs` types only, so the change cuts no release.
