# Tasks

Read `brief.md` first. Base branch: `beta`. Every test lives in `tests/test_package.py` (class `PackageTest`). Each numbered group is one commit; write its test first and watch it fail for the stated reason.

## 1. Remove the placeholder formula

- [x] 1.1 Tests first, in `tests/test_package.py` (design.md, Decision 4):
  - Add the module constant `FORMULA` from design.md under the `release_config` loader lines, and use it in place of `(ROOT / "factotum.rb").read_text()` in `test_homebrew_formula_update_rewrites_release_url_and_checksum`, `test_formula_version_reads_the_url`, `test_formula_targets_cli_guards_the_beta_formula` and `test_homebrew_formula_update_accepts_beta_versions`.
  - Rename `test_the_beta_formula_lives_only_in_the_tap` to `test_the_tap_owns_every_formula`; its body becomes `self.assertEqual(sorted(ROOT.glob("*.rb")), [])`.
  - Delete `test_homebrew_formula_is_a_valid_release_scaffold`, `test_homebrew_formula_test_checks_the_version_output`, `test_homebrew_formula_links_factotum_and_the_fct_alias`, `test_seed_formula_links_both_commands`, `test_seed_formula_declares_its_conflict` and `test_seed_formula_test_compares_fct_with_factotum`.
  - In `test_formula_names_load_in_homebrew`, drop the `text = (ROOT / "factotum.rb")...` read, its `assertIn`, and the `factotum@beta.rb` existence check; keep the four `class_s` asserts.
  - Drop the `license "MIT"` line of `factotum.rb` from `test_store_readiness_metadata`, the `assertNotIn(root + "factotum.rb", nameset)` line from `test_build_contains_installable_source_files`, and `"factotum.rb"` from the list in `test_a_real_owner_name_is_not_hard_coded`.

  Run `python3 -m unittest tests.test_package.PackageTest.test_the_tap_owns_every_formula` and verify it fails listing `factotum.rb`.
- [x] 1.2 `git rm factotum.rb`, and remove `ARCHIVE_EXCLUDED_FILES` from `scripts/package.py` (the constant and its `name not in ARCHIVE_EXCLUDED_FILES` filter in `tracked_files`). Verify `python3 -m unittest discover -s tests` passes with 248 tests and `python3 scripts/package.py --check` prints "metadata is consistent". Commit 1.1 and 1.2 as one commit, `chore(homebrew): remove the placeholder formula seed`.

## 2. Drop the unused Formula archive exclusion

- [x] 2.1 In `scripts/package.py`, remove `ARCHIVE_EXCLUDED_TOP_LEVEL = {"Formula"}` and its filter in `tracked_files` (no `Formula/` folder is tracked; no test names it, so no new test). Verify the full suite still passes with 248 tests and `python3 scripts/package.py --check` passes, then commit `chore(package): drop the unused Formula archive exclusion`.

## 3. Keep the stable skip in the update script

- [x] 3.1 Tests first (design.md, Decision 2):
  - In `test_formula_targets_cli_guards_the_beta_formula`, the `missing` run (`--targets 0.2.1`, missing `--beta-formula`) now expects return code 0, stdout `"factotum.rb\n"` and `"skipping factotum-beta.rb"` in stderr. Add a run with `--targets 0.2.1-beta.1` and the same missing path expecting stdout `"factotum-beta.rb\n"`.
  - Add `test_formula_update_fails_on_a_missing_formula`: run the script with `--formula <tmp>/factotum.rb --version 0.2.1 --sha256 "a" * 64 --repository acme/factotum` on a missing file; assert a non-zero return code and that the path is in stderr. It passes on today's code: it pins the behavior design.md, Verified 1 relies on.

  Run `python3 -m unittest tests.test_package.PackageTest.test_formula_targets_cli_guards_the_beta_formula` and verify it fails because stdout still lists `factotum-beta.rb`.
- [x] 3.2 In `scripts/update_homebrew_formula.py` `main()`, apply the `--targets` change from design.md, Decision 2 (and `import sys`). Leave `formula_targets()` and the `--formula` path alone. Verify both tests and the full suite pass (249 tests at this point), then commit `ci(homebrew): skip a missing beta formula when listing targets`.

## 4. Remove the seed step

- [x] 4.1 Test first. Delete `test_seed_step_requires_a_tap_copy_or_a_seed`. In `test_homebrew_job_routes_formulas_by_channel`, replace `self.assertIn('cp "$target" "homebrew-tap/$target"', workflow)` with `self.assertNotIn('cp "$target"', workflow)`, and add `self.assertNotIn("seed", workflow.lower())` and `self.assertEqual(workflow.split("- name: Add the fct alias when missing", 1)[1].count("TARGETS: ${{ steps.targets.outputs.list }}"), 2)`. Run it and verify it fails on the `cp "$target"` assert.
- [x] 4.2 In the `homebrew` job of `.github/workflows/release.yml`, delete the "Seed missing formulas" step, change the two `steps.seed.outputs.list` lines to `steps.targets.outputs.list`, and change the "Select formulas to update" comment to `# Chosen once: a stable release leaves a newer beta formula alone.` Leave the alias step and every other step alone. Verify the full suite passes with 248 tests, then commit `ci(homebrew): drop the formula seed step`.

## 5. Docs

- [x] 5.1 Update three docs, then commit `docs(release): say the tap owns both homebrew formulas`:
  - `docs/release.md`, "homebrew formulas" section: open with "`factotum.rb` and `factotum-beta.rb` live only in the tap, `antch57/homebrew-tap/`, and the workflow rewrites their `url`, `homepage` and checksum in place." Replace the seed, copy and archive-exclusion sentences with: if the tap lacks a formula the release updates, the `homebrew` job fails with an error that names the file, so add it to the tap by hand; a stable release skips a missing `factotum-beta.rb`, so it cannot block the `factotum.rb` update. In the routing table's stable row, change "(or when the tap has no beta formula yet, which then follows the missing-formula rule above)" to "(skipped when the tap has no beta formula)". Keep what the formula installs, the `conflicts_with` paragraph and the words `factotum-beta` and `X.Y.Z-beta.N` (`BetaChannelDocsTest` checks them). Leave step 3 (the `Aliases/fct` -> `../factotum.rb` sentence) and the line-34 `v0.0.0` sentence as they are.
  - `docs/development.md`: delete the `factotum.rb` row from the "how it is organized" table.
  - `DESIGN.md`: delete the `factotum.rb` row from the layout table.

  Run `python3 scripts/lowercase_docs.py`, then verify `grep -nw seed docs/release.md` prints nothing, `grep -n "factotum.rb" docs/development.md DESIGN.md` prints nothing, `python3 scripts/lowercase_docs.py --check` passes, and `python3 -m unittest discover -s tests` passes.

## Workflow follow-up

- Before the pull request: the `review` and `security` groups run in parallel once; fix Critical and Important findings.
- After merge, archive on `chore/archive-remove-formula-seed` as one `chore(openspec): archive remove-formula-seed` commit.
