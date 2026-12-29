# Design: fix-beta-formula-name

## Context

See proposal.md, Why. Three facts, each checked:

- Homebrew's rule is `Formulary.class_s` in `Library/Homebrew/formulary/load.rb`: `name.capitalize`, then `gsub(/[-_.\s][a-zA-Z0-9]/)` upper-cases the character after a separator and drops the separator, then `tr("+", "x")`, then `sub(/(.)@(\d)/, "\\1AT\\2")`. `factotum@beta` comes out as `Factotum@beta`, which is exactly the class the error says it expected. `factotum-beta` comes out as `FactotumBeta`.
- On `origin/beta` (70896fa, tagged `v0.1.0-beta.1`), only these tracked files outside `openspec/` contain `factotum@beta`: `factotum@beta.rb`, `factotum.rb`, `scripts/update_homebrew_formula.py` (`formula_targets`), `scripts/package.py` (`ARCHIVE_EXCLUDED_FILES`), `.github/workflows/release.yml` (the "Select formulas to update" step), `tests/test_package.py`, `README.md`, `docs/install.md` and `docs/release.md`. `CHANGELOG.md` and `CONTRIBUTING.md` do not.
- In the `homebrew` job, "Seed missing formulas", "Update Homebrew formula" and "Open Homebrew formula pull request" all loop over `steps.targets.outputs.list`. Only the `--beta-formula homebrew-tap/factotum@beta.rb` argument names the file. `update_formula_text` rewrites only `url`, `sha256` and `homepage`, so it never fixes a formula's class or its `conflicts_with` line in the tap.

## Goals / Non-Goals

**Goals:** a beta formula that Homebrew can load; a CI guard that stops an unloadable name from coming back; a tap migration that leaves no stale or broken file.

**Non-Goals:** no change to channel routing, version precedence, the `fct` alias (it still points at `factotum.rb`), or the release flow itself. No `formula_renames.json` in the tap (see Open Questions). No changes to other OpenSpec changes, and no edits to `CHANGELOG.md`.

## Decisions

1. **Name it `factotum-beta`.** Homebrew then gives the class `FactotumBeta`, and `brew install <owner>/tap/factotum-beta` reads as "the beta of factotum". Alternatives considered:
   - `factotum@0` or `factotum@0.1` (valid `AT` forms): these mean a pinned major or minor version, so they would mislead users and need renaming at every version bump.
   - A cask (`@beta` is allowed for casks): this is a CLI built from a source archive, so a cask is the wrong artifact type.
   - `devel`/`head` specs on `factotum.rb`: Homebrew removed `devel`, and `head` builds from a branch, not a tagged prerelease.
   - `factotum-dev` or `factotum-prerelease`: these work too, but "beta" matches the branch, the `-beta.N` versions and the docs.
2. **Rename the file in the repo with `git mv`, change only the class line in the seed, and change only the conflict line in `factotum.rb`.** All other lines stay byte-identical. `test_beta_formula_seed_matches_the_stable_seed` keeps that true.
3. **Guard with a test, not a runtime check.** A small helper in `tests/test_package.py` copies Homebrew's `class_s` rule in Python. The test checks that each seed's file stem maps to the class it declares, and that the rule gives `Factotum@beta` for the old name and `FactotumAT2` for `factotum@2`. This runs in CI without Homebrew installed.
4. **Keep the `--beta-formula` CLI flag; change only its path in the workflow.** The script has no default path, so the only rename is the file name in `formula_targets`.
5. **Fix the tap once, by hand, instead of adding permanent migration code to the workflow.** A `git rm` of the legacy file plus a `conflicts_with` rewrite in `release.yml` would run on every release to handle a one-time state. The lead runs the commands in tasks.md, Workflow follow-up.
6. **Two commits on one branch, `fix/beta-formula-name` from `origin/beta`.** The first is `fix(homebrew): rename the beta formula to factotum-beta` (code and code tests, test first). The second is `docs(release): install the beta as factotum-beta` (docs and docs tests, test first). Each commit leaves the suite green: the docs tests read the docs, which the fix commit does not touch. The PR title is `fix(homebrew): rename the beta formula to factotum-beta`, so the squash into `beta` still cuts `v0.1.0-beta.2`.

## Risks / Trade-offs

- [A stable release from `main` before this fix reaches `main` would run the old workflow. With no `factotum@beta.rb` in the tap, the old code would re-seed that broken file.] → Promote `beta` to `main` only after this fix is on `beta`, since the promotion carries it. If it happens anyway, `git rm factotum@beta.rb` in the tap again.
- [Old code may still run while the tap fix is in place, for example if the fix PR stalls.] → The only release before the fix lands is the fix itself, and that run uses the new code. Nothing else is queued on `beta`.
- [Squashing the PR loses the separate `docs(release)` commit.] → The PR title carries `fix(homebrew)`, so the release notes are right either way. See Open Questions if the lead wants two commits on `beta`.
- [`openspec archive` refuses the MODIFIED deltas while `release-channels` exists only in the unarchived `beta-release-channel` change.] → Archive `beta-release-channel` first.
- [Other in-flight work also edits `.github/workflows/release.yml` and `tests/test_package.py`: branch `origin/fix/tap-job-new-release-only` and change `release-environments`.] → The edits here are small, line-local renames. This change builds and merges first; `release-environments` rebases onto it after. Rebase on `origin/beta` before opening the PR.

## Migration Plan

1. Lead, any time (independent of the code): run the one-time tap fix (tasks.md, Workflow follow-up). `factotum-beta` 0.1.0-beta.1 then installs right away, and the stable formula stops warning.
2. Merge the PR into `beta`. The release run cuts `v0.1.0-beta.2`. Its tap job sees `factotum-beta.rb` (beta.1), targets only that file, updates it in place and opens a `factotum 0.1.0-beta.2` PR in the tap. If step 1 has not happened yet, the job seeds `factotum-beta.rb` from the repo instead. The lead then still has to delete `factotum@beta.rb` and fix the conflict line in `factotum.rb` in the tap.
3. Rollback: revert the `fix(homebrew)` commit and rename the tap file back. Do not expect the old name to work again; it is broken either way.

## Open Questions

None that change the specs or tasks. Choices for the lead are in the report.
