# Design

## Context

Checked against `origin/beta` (b7eb1ef).

- `factotum.rb` and `factotum-beta.rb` at the repo root are placeholder seeds (`OWNER/REPO`, `v0.0.0`, zero sha256). They are left out of the archives by `ARCHIVE_EXCLUDED_FILES` in `scripts/package.py`.
- `.github/workflows/release.yml`, job `homebrew`, runs in this order:
  1. Download the release asset and compute its sha256.
  2. Check out `<owner>/homebrew-tap` with `HOMEBREW_TAP_TOKEN`.
  3. Pick targets with `update_homebrew_formula.py --targets "$VERSION" --beta-formula homebrew-tap/factotum-beta.rb`.
  4. "Seed missing formulas": `cp "$target" "homebrew-tap/$target"` when the tap lacks a target.
  5. Add `Aliases/fct` when it is missing.
  6. Rewrite url, sha256 and homepage in each target with `update_formula_text`.
  7. Push branch `factotum/v$VERSION` and open a tap PR.
- The tap (`antch57/homebrew-tap`, public, default branch `main`, auto-merge off) holds `factotum.rb`, `factotum-beta.rb`, `Aliases/fct` and `README.md`. Both formulas are live (v0.1.0, real sha256), and both declare their `conflicts_with`. The beta formula still carries the seed's comment "placeholders that scripts/update_homebrew_formula.py rewrites", which is now misleading.
- **Why the beta formula is at v0.1.0.** The job did not fail and was not wrongly skipped. `RELEASE_TOKEN` is set, so on a `beta` push the job's condition `needs.release.outputs.pat != 'true'` skips it. The `release: published` event then runs it, and run 52649075133 shows `homebrew success`. That run opened tap PRs #34, #35, #36 and #37 (v0.1.1-beta.1..4), and all four are still **open**. Each touches only `factotum-beta.rb`, and #37 is MERGEABLE. The fix is to merge #37 and close #34-#36. Every PR branches from tap `main`, so #37 alone is enough. Moving the file does not change this.

## Goals / Non-Goals

**Goals:**
- The beta formula's only home is the tap. The repo drops its seed and every test, spec and doc line that assumes the seed.
- The `homebrew` job keeps working for both channels with no change in routing.
- One caveats line that points new installs at `factotum setup`.

**Non-Goals:**
- Moving `factotum.rb` out of the repo. The user asked only about the beta formula, and the stable seed is the test fixture for the formula-shape tests.
- Auto-merging tap PRs, or any change to who merges them.
- Changing `scripts/update_homebrew_formula.py`, the routing rules or the version guard.
- Promoting beta, or changing CI/CD triggers (parked by the user).

## Decisions

1. **Delete the repo copy instead of keeping it as a template.** A template nobody tests drifts silently. The tap copy is already the real one, and the workflow never reads the seed while the tap has the file. Alternative: keep it under `scripts/` or `docs/` as a reference. Rejected because that keeps the drift problem and adds a second place to look.
2. **Seed step: copy only an existing seed, otherwise fail loudly.** Keep the loop. Inside `if [ ! -f "homebrew-tap/$target" ]`, run `cp "$target" "homebrew-tap/$target"` only when `[ -f "$target" ]`. Otherwise, on a beta release (`$VERSION` contains `-beta.`), print `::error::homebrew-tap has no $target and this repository has no seed for it; add it to the tap by hand` and exit 1. On a stable release, print the same message as a `::warning::` ending `skipping it` and drop the target from the list, so a missing tap beta formula cannot block the `factotum.rb` update. The step has `id: seed` and writes the kept list to its `list` output, which the later update and pull request steps read instead of `steps.targets`. Alternative: silently skip a missing beta formula on every release. Rejected because a beta release would then publish nothing to Homebrew without anyone noticing. A bare failing `cp` (today's behavior once the seed is gone) works but gives an unclear error.
3. **The `--targets` CLI stays as it is.** When `--beta-formula` points at a missing file, it still lists both formulas for a stable version. The seed step then turns that into the clear error on a beta release, or a skip on a stable one. This keeps `test_formula_targets_cli_guards_the_beta_formula` as it is.
4. **Tests that read `factotum-beta.rb` as a fixture switch to `factotum.rb`.** `formula_version`, `update_formula_text` and the CLI guard do not look at the class name. Tests that only check the beta seed's shape are deleted: `test_beta_formula_seed_matches_the_stable_seed`, `test_the_beta_formula_seed_is_not_packaged`, `test_the_beta_formula_seed_has_no_real_owner_name`, and the beta halves of `test_both_formulas_link_both_commands`, `test_each_formula_declares_its_conflict`, `test_both_formula_tests_compare_fct_with_factotum` and `test_formula_names_load_in_homebrew`. Each of those loses its beta half and keeps its stable half. The `class_s("factotum-beta") == "FactotumBeta"` check stays.
5. **Caveats line in the stable seed, and in the live formulas through a tap PR.** `docs/install.md` already says "after installing, run the setup check once: `factotum setup`", and `factotum setup` exists (`factotum.py`, `RESERVED` and the `args[0] == "setup"` branch). Caveats are Homebrew's standard post-install hint, so the line belongs there. The workflow never rewrites caveats in the tap, so the line reaches users only when it is added to the tap's two formulas. That is one tap PR, which the user has to approve (Workflow follow-up in tasks.md).
6. **Commit types.** Use the precedent `build(homebrew)` / `ci(homebrew)` / `docs(release)`. None of them cuts a release.

## Risks / Trade-offs

- [The tap's beta formula drifts from stable: deps, install body or caveats.] → Today's parity test only compared two repo seeds, never the live tap files, so the real risk does not change. Mitigation: the docs note that a change to a formula's shape has to be made in both tap formulas by hand.
- [Someone deletes `factotum-beta.rb` from the tap.] → The next release's `homebrew` job fails with the clear error from Decision 2. The fix is to restore the file from tap history.
- [Tap PR #37 and the caveats tap PR both edit `factotum-beta.rb`.] → They touch different lines (url/sha256 vs caveats/comment). Merge #37 first.

## Migration Plan

1. Merge this change into `beta` with the usual squash PR. Nothing changes in the tap at merge time.
2. User action, independent of this change: merge tap PR #37 and close #34-#36, so `factotum-beta` reaches v0.1.1-beta.4.
3. After the user says yes: one tap PR adds the caveats line to `factotum.rb` and `factotum-beta.rb`. It also replaces the beta formula's placeholder comment with "url, sha256 and homepage are rewritten by factotum's release workflow", and adds `brew install antch57/tap/factotum-beta` to the tap README.
4. Rollback: revert the squash commit. The seed comes back, and the workflow ignores it while the tap has the file.
