Branch `refactor/drop-owner-repo-placeholders` from `origin/beta`; pull request into `beta`
(squash). Every task edits `tests/test_package.py`, so run them in order, one commit each. Verify
each task with `make check` plus the class command given. Read `brief.md` first.

## 1. Docs site: literal repository, no owner/repo arguments

- [x] 1.1 Test first in `DocsWorkflowTest`: in `test_docs_site_prepares_each_channel` expect
  `https://antch57.github.io/factotum/` and `.../beta/` (site URL, switcher, banner link) and
  `repo_url` `https://github.com/antch57/factotum`, with a page fixture that holds no placeholder;
  in `test_pages_workflow_deploys_both_channels_in_one_artifact` assert `pages.yml` has no
  `--owner`/`--repo` and `zensical.toml` has no `OWNER`/`REPO`; add one check that `main()` with
  `--owner o --repo r` raises `SystemExit` with a non-zero code. Drop `owner`/`repo` from the
  `prepare()` test helper. Delete `test_docs_site_substitutes_owner_and_repo_in_one_pass` and
  `test_docs_site_refuses_unsafe_owner_or_repo`. Watch them fail
  (`python3 -m unittest tests.test_package.DocsWorkflowTest`).
- [x] 1.2 `zensical.toml`: `site_url`, `repo_url`, `repo_name` and the two GitHub social links use
  `antch57/factotum`; delete the "pages workflow replaces OWNER and REPO" comment.
- [x] 1.3 `scripts/docs_site.py`: `prepare(channel, tree)` with a `STABLE_HOME` constant; remove
  the owner/repo check, the `OWNER|REPO` substitution and the `--owner`/`--repo` arguments; reword
  the module docstring. `.github/workflows/pages.yml`: drop the `OWNER`/`REPO` env and the flags.
  Commit `refactor(docs-site): name antch57/factotum, drop --owner and --repo`.

## 2. Delete the one-off branch-protection script

- [x] 2.1 Test first in `PackageTest.test_old_release_flow_is_gone`: add
  `scripts/branch-protection.sh` to the must-not-exist names, drop it from the `ci.yml` `bash -n`
  needle, and assert `release.yml` and `Makefile` do not contain `branch-protection`. Delete the
  `_branch_protection` helper and the nine `test_branch_protection_*` tests. Watch it fail
  (`make test T=tests.test_package.PackageTest`).
- [x] 2.2 `git rm scripts/branch-protection.sh`; remove it from the `bash -n` lines in
  `.github/workflows/ci.yml`, `.github/workflows/release.yml` and `Makefile`. Leave the live
  rulesets on GitHub and the archived changes alone. Commit
  `chore(repo): remove the one-off branch-protection script`.

## 3. Release workflow names the tap

- [x] 3.1 Test first: `test_release_workflow_taps_homebrew_with_bounded_backoff` expects
  `antch57/homebrew-tap` and no `github.repository_owner`; `test_homebrew_job_requires_the_tap_token`
  splits on `repository: antch57/homebrew-tap`; delete `test_a_real_owner_name_is_not_hard_coded`
  and the `assertNotIn("antch57", workflow)` in
  `test_sync_beta_workflow_runs_after_main_release_runs_only`. `FORMULA` and `VERSIONED_BASE` use
  `https://github.com/old/factotum`, and `test_homebrew_formula_update_rewrites_release_url_and_checksum`
  asserts `old/factotum` is gone in place of `OWNER`. Watch it fail.
- [x] 3.2 `.github/workflows/release.yml`: the four `${{ github.repository_owner }}/homebrew-tap`
  become `antch57/homebrew-tap`; leave `$GITHUB_REPOSITORY` and `github.repository`.
  `scripts/update_homebrew_formula.py`: `--repository` help reads
  `GitHub repository of the release, such as antch57/factotum`. Commit
  `ci(release): name the antch57 homebrew tap`.

## 4. Docs

- [x] 4.1 Test first in `BetaChannelDocsTest`: `test_release_docs_describe_the_environments`
  expects `gh api -X PUT repos/antch57/factotum/environments/` and
  `test_release_docs_make_branch_protection_optional` becomes
  `test_release_docs_describe_the_branch_rulesets`: it asserts `docs/release.md` has no
  `branch-protection` and still names `RELEASE_TOKEN` and `bypass`, dropping the script and
  "never run automatically" needles; `test_release_docs_describe_promotion_resync_and_rulesets`
  drops its `branch-protection.sh` needle; `DocsStyleTest` fixtures in
  `test_keeps_code_links_and_markup` and `test_zensical_text_values_are_lowercased` use
  `antch57/Factotum` in place of `OWNER/REPO`.
- [x] 4.2 `docs/development.md`: the site URLs read `https://antch57.github.io/factotum/`; drop
  "fills in the owner, the repository" and the placeholder sentence; the preview block drops
  `--owner o --repo r` and serves from `preview/factotum` at `http://localhost:8000/factotum/`.
  `docs/release.md`: the tap line drops "(the owner of the repository that released)"; the release
  link, the two `gh api` commands and the docs-site URLs name `antch57/factotum`; replace
  `## branch protection (optional)` with a short `## branch rulesets` section: the four rulesets
  live on the repository (`main`, `beta`, `protect-beta-from-deletion`,
  `protect-main-from-deletion`), what each forbids, the admin bypass, and when `RELEASE_TOKEN` is
  needed, all managed in the repository settings, with no script. Run `python3 scripts/lowercase_docs.py`, then
  `git grep -nE 'OWNER|<owner>' -- . ':!openspec' ':!tests'` returns nothing. Commit
  `docs(release): use antch57/factotum and drop the branch-protection script`.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After merge, with every task ticked, archive on its own `chore/archive-drop-owner-repo-placeholders`
  branch and pull request, as one `chore(openspec): archive drop-owner-repo-placeholders` commit.
