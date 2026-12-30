# Tasks

Read `brief.md` first. Base branch: `beta`. Every test lives in `tests/test_package.py` (class `PackageTest`).

## 1. Drop the beta formula seed from the repo

- [x] 1.1 Tests first, in `tests/test_package.py`:
  - Add `test_the_beta_formula_lives_only_in_the_tap`. It asserts `ROOT / "factotum-beta.rb"` does not exist and `ROOT / "factotum.rb"` does.
  - Switch the fixture in `test_formula_version_reads_the_url`, `test_formula_targets_cli_guards_the_beta_formula` and `test_homebrew_formula_update_accepts_beta_versions` from `factotum-beta.rb` to `factotum.rb`.
  - Delete `test_beta_formula_seed_matches_the_stable_seed`, `test_the_beta_formula_seed_is_not_packaged` and `test_the_beta_formula_seed_has_no_real_owner_name`.
  - Trim these tests to `factotum.rb` only: `test_both_formulas_link_both_commands`, `test_each_formula_declares_its_conflict` and `test_both_formula_tests_compare_fct_with_factotum`. In `test_formula_names_load_in_homebrew`, keep the `class_s("factotum-beta")` assertion and loop over `factotum.rb` only.
  - In `test_build_contains_installable_source_files`, drop the `factotum-beta.rb` assertion.

  Run `python3 -m unittest tests.test_package.PackageTest.test_the_beta_formula_lives_only_in_the_tap` and verify it fails because the file exists.
- [x] 1.2 `git rm factotum-beta.rb`, and remove `"factotum-beta.rb"` from `ARCHIVE_EXCLUDED_FILES` in `scripts/package.py`. Verify that `python3 -m unittest discover -s tests` passes and `python3 scripts/package.py --check` prints "metadata is consistent". Commit `build(homebrew): keep the beta formula only in the tap`.

## 2. Seed step fails clearly for a formula with no seed

- [x] 2.1 Test first. In `test_homebrew_job_routes_formulas_by_channel`, or in a new `test_seed_step_requires_a_tap_copy_or_a_seed`, assert three things about `.github/workflows/release.yml`:
  - the "Seed missing formulas" step contains `if [ -f "$target" ]; then`
  - it still contains `cp "$target" "homebrew-tap/$target"`
  - it contains `::error::homebrew-tap has no $target and this repository has no seed for it`

  Run the test and verify it fails on the missing `::error::` line.
- [x] 2.2 Change the seed step in the `homebrew` job (design.md, Decision 2). Inside the existing `if [ ! -f "homebrew-tap/$target" ]`, copy only when the seed exists, otherwise print the error and `exit 1`. Leave every other step alone. Verify the test from 2.1 and the full suite pass, then commit `ci(homebrew): fail clearly when a formula has no tap copy or seed`.

## 3. Caveats point at factotum setup

- [x] 3.1 Test first. Extend `test_homebrew_formula_is_a_valid_release_scaffold` to assert that `factotum.rb` contains ``Run `factotum setup` once to check the plugins factotum relies on.``, and keep the `2.1.295` assertion. Run the test and verify it fails.
- [x] 3.2 Add the line under `Factotum needs Claude Code 2.1.295 or newer.` in the `<<~EOS` caveats block of `factotum.rb`, at the same indentation. Verify the test passes and the full suite passes, then commit `build(homebrew): point the formula caveats at factotum setup`.

## 4. Docs

- [ ] 4.1 `docs/release.md`, "homebrew formulas" section, three edits:
  - Say that `factotum.rb` is the only seed in this repository and that `factotum-beta.rb` lives only in the tap, where the workflow updates it in place.
  - Say that a missing tap formula with no seed fails the job.
  - Replace the sentence about adding `conflicts_with "factotum-beta"` to the live `factotum.rb` by hand with a note that a change to a formula's shape (deps, install, caveats, test) has to be made in both tap formulas by hand.

  Keep the routing table. Keep the words `factotum-beta` and `X.Y.Z-beta.N` (`BetaChannelDocsTest` checks them).
- [ ] 4.2 `docs/development.md` layout table: change the row to `| \`factotum.rb\` | the stable homebrew formula seed (the tap holds the live formulas, and \`factotum-beta.rb\` lives only there) |`. Avoid a bare `factotum-beta.rb` cell.
- [ ] 4.3 Run `python3 scripts/lowercase_docs.py`, then `python3 scripts/lowercase_docs.py --check`. Run the full suite. Verify both pass, then commit `docs(release): note the beta formula lives only in the tap`.

## 5. Integration check

- [ ] 5.1 On the branch, verify that `git ls-files | grep -c factotum-beta.rb` prints 0, that `python3 -m unittest discover -s tests` and `python3 scripts/package.py --check` pass, and that `openspec validate move-beta-formula-to-tap` passes.

## Workflow follow-up

These are outside this repo and need the user's yes:

- Tap `antch57/homebrew-tap`: merge PR #37 (`factotum 0.1.1-beta.4`), and close #34, #35 and #36 as superseded. This is why the beta formula is at v0.1.0, and it is independent of this change.
- Tap `antch57/homebrew-tap`: one PR that does three things:
  - adds ``Run `factotum setup` once to check the plugins factotum relies on.`` to the caveats of both `factotum.rb` and `factotum-beta.rb`
  - replaces the placeholder comment in both formulas with "url, sha256 and homepage are rewritten by factotum's release workflow"
  - adds `brew install antch57/tap/factotum-beta` to `README.md`

  Open it after #37 is merged.
- After the merge into `beta`: archive the change with a `chore(openspec)` commit.
