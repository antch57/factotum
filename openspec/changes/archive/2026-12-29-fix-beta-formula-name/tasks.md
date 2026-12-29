# Tasks: fix-beta-formula-name

Branch `fix/beta-formula-name` from `origin/beta`. Two commits, tests first in each. Read `brief.md` before starting.

## 1. Rename the beta formula (commit `fix(homebrew): rename the beta formula to factotum-beta`)

- [x] 1.1 Tests first, in `tests/test_package.py`. Change every `factotum@beta.rb` to `factotum-beta.rb` and `FactotumATBeta` to `FactotumBeta` in the code tests: `test_build_contains_installable_source_files`, `test_beta_formula_seed_matches_the_stable_seed`, `test_both_formulas_link_both_commands`, `test_each_formula_declares_its_conflict` (expect `conflicts_with "factotum-beta"` in `factotum.rb`), `test_both_formula_tests_compare_fct_with_factotum`, `test_the_beta_formula_seed_is_not_packaged`, `test_the_beta_formula_seed_has_no_real_owner_name`, `test_formula_targets_route_by_channel`, `test_stable_release_updates_beta_formula_only_when_newer`, `test_formula_version_reads_the_url`, `test_formula_targets_cli_guards_the_beta_formula`, `test_formula_targets_cli_prints_one_target_per_line`, `test_homebrew_formula_update_accepts_beta_versions` and `test_homebrew_job_routes_formulas_by_channel`. In the last one, also add `assertNotIn("factotum@beta", workflow)`. Add `test_formula_names_load_in_homebrew` with a helper that copies Homebrew's `Formulary.class_s` rule. It asserts `factotum` -> `Factotum`, `factotum-beta` -> `FactotumBeta`, `factotum@beta` -> `Factotum@beta` and `factotum@2` -> `FactotumAT2`; that each seed declares `class <mapped stem> < Formula`; and that `factotum@beta.rb` is absent. Do not touch `BetaChannelDocsTest` yet. Verify: `python3 -m unittest tests.test_package` fails or errors only in the tests changed or added here, each because the repo still uses the old name.
- [x] 1.2 `git mv factotum@beta.rb factotum-beta.rb`. In it, change only `class FactotumATBeta < Formula` to `class FactotumBeta < Formula`. In `factotum.rb`, change only `conflicts_with "factotum@beta"` to `conflicts_with "factotum-beta"`. Verify: `git diff --cached -M --stat` shows a rename, and `git diff -M origin/beta -- factotum-beta.rb factotum.rb` shows exactly those two changed lines.
- [x] 1.3 In `scripts/update_homebrew_formula.py` `formula_targets`, change the three `"factotum@beta.rb"` literals to `"factotum-beta.rb"`. In `scripts/package.py`, set `ARCHIVE_EXCLUDED_FILES = {"factotum.rb", "factotum-beta.rb"}`. In `.github/workflows/release.yml`, step "Select formulas to update", change `--beta-formula homebrew-tap/factotum@beta.rb` to `--beta-formula homebrew-tap/factotum-beta.rb`. Verify: `git grep -n "factotum@beta" -- . ':!openspec' ':!tests' ':!README.md' ':!docs'` prints nothing, `python3 -m unittest discover -s tests` passes and `python3 scripts/package.py --check` passes. Then commit with the `Co-Authored-By:` trailer.

## 2. Document the new install name (commit `docs(release): install the beta as factotum-beta`)

- [x] 2.1 Tests first, in `tests/test_package.py` `BetaChannelDocsTest`. In `test_release_docs_describe_promotion_resync_and_rulesets`, change the needle `"factotum@beta"` to `"factotum-beta"` and add `assertNotIn("factotum@beta", text)`. In `test_install_docs_give_the_beta_install_and_the_switch`, expect `brew install <owner>/tap/factotum-beta`, `brew unlink factotum && brew link factotum-beta` and `brew unlink factotum-beta && brew link factotum`, and add `assertNotIn("factotum@beta", text)`. In `test_readme_names_the_beta_formula_and_links_the_install_docs`, expect `factotum-beta` and add `assertNotIn("factotum@beta", text)`. Verify: `python3 -m unittest tests.test_package.BetaChannelDocsTest` fails in exactly those three tests.
- [x] 2.2 Replace `factotum@beta` with `factotum-beta` in `README.md` (install section), `docs/install.md` (mode table, Beta channel commands, switch commands, closing paragraph, Update table, Uninstall) and `docs/release.md` ("Homebrew formulas" section: seed sentence, routing table, the rollback sentence, and the hand-added `conflicts_with "factotum-beta"` note). Keep the wording otherwise. Verify: `git grep -n "factotum@beta" -- . ':!openspec' ':!tests'` prints nothing, `python3 -m unittest discover -s tests` passes and `python3 scripts/package.py --check` passes. Then commit with the `Co-Authored-By:` trailer.

## Workflow follow-up

These steps are for the lead, not a build. They act on GitHub, Homebrew or the user's machine and are not tracked tasks.

- Run `superpowers:requesting-code-review` and fix the Critical and Important findings. Open a PR against `beta` titled `fix(homebrew): rename the beta formula to factotum-beta`, with the user's yes. Squash-merge it. The release run should cut `v0.1.0-beta.2`.
- **One-time tap fix** in `antch57/homebrew-tap`, with the user's yes. It can run before or after the merge (see design.md, Migration Plan). The commands:

  ```sh
  gh repo clone antch57/homebrew-tap "$TMPDIR/homebrew-tap" && cd "$TMPDIR/homebrew-tap"
  git switch -c fix/factotum-beta-name origin/main
  git mv factotum@beta.rb factotum-beta.rb
  sed -i '' 's/^class FactotumATBeta < Formula$/class FactotumBeta < Formula/' factotum-beta.rb
  sed -i '' 's/conflicts_with "factotum@beta"/conflicts_with "factotum-beta"/' factotum.rb
  grep -n '^class \|conflicts_with\|fct --version' factotum.rb factotum-beta.rb   # expect FactotumBeta, "factotum-beta", "factotum" and both fct assertions
  git status --short                                                              # expect R factotum@beta.rb -> factotum-beta.rb and M factotum.rb only
  git commit -am "factotum-beta: rename from factotum@beta so Homebrew can load it"
  git push -u origin fix/factotum-beta-name
  gh pr create --repo antch57/homebrew-tap --base main --head fix/factotum-beta-name \
    --title "factotum-beta: rename from factotum@beta" \
    --body "Homebrew maps factotum@beta to class Factotum@beta, so the formula never loaded. Rename to factotum-beta (class FactotumBeta) and point factotum.rb's conflicts_with at it."
  gh pr merge --repo antch57/homebrew-tap --squash --delete-branch
  ```

  Then check: `brew update && brew info antch57/tap/factotum-beta` shows `0.1.0-beta.1` (or `0.1.0-beta.2` once that tap PR is merged). `brew info antch57/tap/factotum` should print no `conflicts_with` warning.
- If the merge's release ran before the tap fix, its tap PR will have seeded `factotum-beta.rb` at beta.2. In that case the tap fix is only `git rm factotum@beta.rb` plus the `factotum.rb` `sed` line above.
- Merge the `factotum 0.1.0-beta.2` tap PR that the release opens. Check that it changes only `url`, `sha256` and `homepage` in `factotum-beta.rb`.
- **The user's machine.** They ran `brew unlink factotum`, so `brew link factotum` restores stable now. After the tap fix, to try the beta: `brew update`, then `brew unlink factotum && brew install antch57/tap/factotum-beta`, then `fct --version`. To go back: `brew unlink factotum-beta && brew link factotum`.
- Promote `beta` to `main` only after this fix is on `beta` (design.md, Risks).
- Archive `beta-release-channel` before archiving this change (`openspec validate` reports that the MODIFIED deltas need `release-channels` in `openspec/specs/`).
