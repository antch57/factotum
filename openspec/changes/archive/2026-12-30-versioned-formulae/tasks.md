## 1. Generate versioned formulae (`ci(homebrew): generate versioned formulae from the channel formula`)

- [x] 1.1 Write failing tests in `tests/test_package.py` (`PackageTest`, next to `test_formula_names_load_in_homebrew`): `test_versioned_class_names_match_homebrew` (the script's class for `0.2.0` and `0.2.0-beta.6` equals the test's class-name rule), `test_versioned_formula_stable_and_beta`, `test_versioned_text_requires_conflicts_with`, `test_versioned_write_refuses_a_mismatched_name`, `test_versioned_write_is_once_only`. Extend `test_formula_names_load_in_homebrew` with `factotum@0.2.0` and `factotum@0.2.0-beta.6`.
- [x] 1.2 In `scripts/update_homebrew_formula.py`, add `versioned_class_name` and `versioned_formula_text`, built on `update_formula_text`:
  - the class line follows the name rule
  - the first `conflicts_with` line becomes `  keg_only :versioned_formula`, and other `conflicts_with` lines are dropped
  - raise `ValueError` naming `conflicts_with` when there is none, or when a `conflicts_with` line ends in `,`
- [x] 1.3 Add the `--versioned` write mode with `--base`:
  - refuse a name other than `factotum@V.rb`
  - no-op on identical content
  - fail naming the file on different content
  - fix the required-args message near the end of `main` so it no longer says only `--targets` is exempt
- [x] 1.4 Run `python3 -m unittest tests.test_package.PackageTest`, then commit

## 2. Verify versioned formulae (`ci(homebrew): verify versioned formulae byte for byte`)

- [x] 2.1 Write failing tests:
  - `test_versioned_verify_accepts_the_generated_file`
  - `test_versioned_verify_rejects_wrong_sha` (stderr has `sha256` and the path)
  - `test_versioned_verify_rejects_extra_line` (stderr has `formula`)
  - `test_versioned_verify_rejects_a_wrong_name` (stderr has `name`)
- [x] 2.2 Add `verify_versioned_text` and a `--verify --versioned` branch before the plain `--verify` code. It checks the basename, then url and sha256, then byte equality with the generated text.
- [x] 2.3 Run `PackageTest`, then commit

## 3. Select missing versions (`ci(homebrew): select the versioned formulae missing from the tap`)

- [x] 3.1 Write failing subprocess tests that use stdin and a temp `--tap` dir:
  - `test_missing_versions_lists_current_first`
  - `test_missing_versions_skips_versions_in_the_tap`
  - `test_missing_versions_prints_nothing_when_current_is_present`
  - `test_missing_versions_warns_without_a_digest`
  - `test_missing_versions_ignores_other_tags`
- [x] 3.2 Add `--missing-versions VERSION SHA256 --tap DIR` to the early-return mode chain of `main`, before the required-args check:
  - keep only tags that fully match `v` + `SEMVER`
  - strip `sha256:`
  - dedupe against the current version
  - print `<version>:<sha256>`
- [x] 3.3 Run `PackageTest`, then commit

## 4. Move the tap formulae into Formula/ (`ci(homebrew): move the tap formulas into Formula/ and add the fct-beta alias`)

- [x] 4.1 Write failing `test_homebrew_job_moves_formulas_into_formula_dir`. The "Move the formulas into Formula/" step must:
  - come after the tap checkout, with no `if:`
  - run `mkdir -p` on `Formula`
  - run `git mv` for each of `factotum.rb` and `factotum-beta.rb`, guarded by `[ -f`
  - run `ln -sfn ../Formula/factotum.rb` for `Aliases/fct` and `ln -sfn ../Formula/factotum-beta.rb` for `Aliases/fct-beta`
  - and the workflow must no longer have "Add the fct alias when missing"
- [x] 4.2 Update the existing asserts on purpose:
  - `test_release_workflow_taps_homebrew_with_bounded_backoff`: `../Formula/factotum.rb` in place of `../factotum.rb`, and `../factotum.rb` absent
  - `test_homebrew_job_routes_formulas_by_channel`:
    - split on `- name: Select formulas to update` and keep the `TARGETS` count at 4
    - expect `--beta-formula homebrew-tap/Formula/factotum-beta.rb` and `--formula "homebrew-tap/Formula/$target"`
  - `test_homebrew_job_updates_the_tap_one_release_at_a_time`: `--stable-formula homebrew-tap/Formula/factotum.rb`
  - add a `Formula/` paths case to `test_homebrew_check_files_allows_only_targets_and_alias`, so a root `factotum-beta.rb` fails against `Formula/` names
- [x] 4.3 Edit `.github/workflows/release.yml`:
  - add the move step
  - drop the alias step
  - use `homebrew-tap/Formula/...` in "Select formulas to update" and "Update Homebrew formula"
- [x] 4.4 Run `PackageTest` and `ruby -ryaml -e 'YAML.load_file(".github/workflows/release.yml")'`, then commit

## 5. Rebuild the tap branch from main and check the move (`ci(homebrew): rebuild the tap branch from main and verify moved formulas`)

- [x] 5.1 Write failing `test_homebrew_pr_step_rebuilds_from_main`, for the "Open Homebrew formula pull request" step:
  - `git add -A Formula Aliases`
  - `git reset --soft` onto the remote branch when it exists, after fetching that ref
  - no `git switch --track` and no `git push --force`
- [x] 5.2 Update `test_homebrew_job_passes_a_rerun_the_tap_already_holds` so the skip check is `git diff --quiet origin/main HEAD` with no path list. Keep `already at v$VERSION` and `skipped=true`.
- [x] 5.3 Write failing `test_homebrew_merge_step_verifies_a_moved_formula`. The merge step must:
  - read the base from `origin/main:Formula/` and fall back to the root path
  - pass `Formula/$target` to `--verify --formula`
  - add the root and `Formula/` channel paths plus `Aliases/fct-beta` to `--check-files` while main has the root layout
  - `cmp` each moved non-target channel formula with main's root copy, and on a difference emit an `::error::` naming the pull request, then `exit 1`, before `gh pr merge`
- [x] 5.4 Edit both steps to match. Every `::error::` line still names the pull request and exits 1.
- [x] 5.5 Before committing, run one throwaway local check in a temp dir. Build a bare "tap" repo with root formulae and an existing `factotum/v<version>` branch, run the step's git lines against a clone, and confirm a rerun fast-forwards the branch. Do not commit this check.
- [x] 5.6 Run `PackageTest`, the YAML check and `bash -n` on the extracted step scripts, then commit

## 6. Versioned selection step and step conditions (`ci(homebrew): add the versioned selection step and widen step conditions`)

- [x] 6.1 Write failing `test_homebrew_job_selects_versioned_formulas`. The step must:
  - have `id: versioned`, come after "Move the formulas into Formula/" and before "Select formulas to update", and have no `if:`
  - use `gh api --paginate` with `GH_TOKEN: ${{ github.token }}`, and skip drafts
  - pass `--missing-versions "$VERSION" "$SHA256" --tap homebrew-tap/Formula`
  - write `list=` to `$GITHUB_OUTPUT`
  - on a failed listing, warn without `exit 1`
- [x] 6.2 Update two asserts:
  - `test_homebrew_job_updates_the_tap_one_release_at_a_time`: later steps contain `steps.targets.outputs.list != '' || steps.versioned.outputs.list != ''`, except "Close superseded Homebrew pull requests"
  - the exact merge `if:` in `test_homebrew_job_verifies_then_merges_the_tap_pr`: `(steps.targets.outputs.list != '' || steps.versioned.outputs.list != '') && steps.pr.outputs.skipped != 'true'`
- [x] 6.3 Edit `.github/workflows/release.yml`:
  - add the step
  - widen the update, pull request and merge conditions
  - keep `--targets` once and `TARGETS: ${{ steps.targets.outputs.list }}` four times
- [x] 6.4 Run `PackageTest` and the YAML check, then commit

## 7. Versioned files in the tap pull request (`feat(homebrew): add every release as a versioned tap formula`)

- [x] 7.1 Write failing `test_homebrew_job_writes_versioned_files_in_the_pr_step`:
  - `VERSIONED: ${{ steps.versioned.outputs.list }}`
  - `--versioned --formula "Formula/factotum@$version.rb"`, with its base from `git show` of `origin/main` (the `Formula/` path, or the root path on the moving run), before `git add -A Formula Aliases`
- [x] 7.2 Write failing `test_homebrew_job_verifies_versioned_files_before_merge`. All of these come before `gh pr merge`:
  - `--check-files` gets each `Formula/factotum@<version>.rb`
  - `--verify --versioned` runs once per version
  - `git cat-file -e "origin/main:Formula/factotum@`, followed by an `::error::` naming the pull request and `exit 1`
- [x] 7.3 Edit the "Open Homebrew formula pull request" and "Verify and merge the Homebrew pull request" steps to match
- [x] 7.4 Run `PackageTest`, the YAML check and `bash -n` on the extracted step scripts, then commit

## 8. Docs (`docs(release): document versioned formulae, the Formula/ folder and fct-beta`)

- [x] 8.1 Write failing `VersionedFormulaDocsTest`, next to `BetaChannelDocsTest`:
  - `docs/install.md` has `factotum@`, `keg-only`, `brew --prefix`, `brew link --force` and `fct-beta`
  - `docs/release.md` has `Formula/`, `factotum@<version>.rb`, `keg_only :versioned_formula`, `backfill`, `never rewritten` and `Aliases/fct-beta`
  - `README.md` has `factotum@`
- [x] 8.2 Update these docs. Never write `factotum@beta`:
  - `docs/install.md`, homebrew section: install, run and link a specific version; `fct-beta`; shared `~/.factotum` state
  - `docs/release.md`: releases step 3 (the alias text at about line 70) and "homebrew formulas"
  - `README.md`: tap paragraph
  - `CLAUDE.md`: the Releases bullet on tap formulas (`Formula/`, versioned files, `fct-beta`)
- [x] 8.3 Run `python3 scripts/lowercase_docs.py`, then `python3 scripts/lowercase_docs.py --check`, then commit

## 9. Verify

- [x] 9.1 `python3 -m unittest discover -s tests` passes in a git checkout (baseline 274 plus the new tests)
- [x] 9.2 `python3 scripts/package.py --check` and `ruby -ryaml -e 'YAML.load_file(".github/workflows/release.yml")'` pass
- [x] 9.3 `openspec validate versioned-formulae --strict` passes

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens, and fix the Critical and Important findings.
- Push `feat/versioned-formulae` and open the pull request into `beta`, titled `feat(homebrew): add every release as a versioned tap formula`, only after the user's yes.
- The tap `README.md` edit (`fct-beta`, `factotum@<version>`, `Formula/`) is for the user, after the first tap run. The job's file check forbids that edit.
- After the next beta release:
  - check that the tap pull request moved both formulae, set both aliases, added every versioned file, and merged
  - try `brew install antch57/tap/factotum@<version>` and `brew install antch57/tap/fct-beta` once
- After merge, with every task ticked, archive on `chore/archive-versioned-formulae` as one `chore(openspec): archive versioned-formulae` commit.
