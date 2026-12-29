# Tasks: auto-sync-beta

Each numbered group is one commit on `ci/auto-sync-beta`. Write the tests first: write or change the test, watch it fail for the stated reason, then make it pass. The tests live in `tests/test_package.py` (`PackageTest`, plus `BetaChannelDocsTest` for the docs). The build never pushes, merges or calls the GitHub API.

## 1. Fail on a conflicting divergence

- [x] 1.1 Fail the run when the diverged branches would conflict.
  - Extend the `_sync_beta` helper so a setup can commit file content, not only empty commits.
  - Add `test_sync_beta_fails_on_a_conflicting_divergence`. In it, `beta` and `main` each change the same line of one file, and there is no open pull request. Expect: exit non-zero, `::error::` and `conflict` in the output, one `pr create` call, no `pr merge` call, and `before == after`.
  - It fails first, because today's script exits 0.
  - Then, in the diverged branch of `scripts/sync_beta.sh`, run `git merge-tree --write-tree "$beta_sha" "$main_sha"`. On a conflict, open or reuse the pull request as today, then exit 1. Run `git merge-tree` inside an `if` so that `set -e` does not end the script early.
  - Verify: `python3 -m unittest tests.test_package -k sync_beta`.
  - Commit: `ci(release): fail the beta sync on a conflicting divergence`.

## 2. Auto-merge a clean divergence

- [x] 2.1 Turn on auto-merge for a clean divergence.
  - In `_sync_beta`, teach the fake `gh`:
    - to print `https://github.com/acme/widget/pull/7` for `pr create` (real `gh pr create` prints the URL)
    - to exit 1 for `pr merge` when a new `merge_fails=True` option is set
  - Pass `SYNC_AUTO_MERGE=true` through a new `auto_merge=True` option. The helper builds a fresh `env`, so the variable stays unset by default, and the existing diverged tests keep covering that case.
  - Add four tests:
    - `test_sync_beta_arms_auto_merge_on_a_new_pull_request`: expects `pr merge 7 --auto --merge` and exit 0.
    - `test_sync_beta_rearms_auto_merge_on_a_reused_pull_request`: uses `open_pr="42\n"`, expects `pr merge 42 --auto --merge` and no `pr create`.
    - `test_sync_beta_leaves_the_pull_request_for_a_person_without_auto_merge`: expects no `pr merge`, a `::warning::`, `merge commit` in stdout, and exit 0.
    - `test_sync_beta_fails_when_auto_merge_is_refused`: expects exit non-zero, `::error::`, and `#7` in the output.
  - In the conflict test from 1.1, pass `auto_merge=True`. It must still make no `pr merge` call.
  - Update `test_sync_beta_script_never_forces_or_merges`:
    - Keep: the ban on `--force`, `--force-with-lease`, `+` refspecs, and `git merge` followed by a space or the end of the line. `git merge-tree` does not match that pattern.
    - Add: a ban on `--squash`, `--rebase` and `--admin`.
    - Remove: `gh pr merge` and `--auto` from the banned pattern.
    - Assert: every line containing `gh pr merge` also contains `--auto --merge`.
  - Then implement the change in `scripts/sync_beta.sh`, taking the pull request number from the URL with `${url##*/}`.
  - Verify: `python3 -m unittest tests.test_package -k sync_beta`.
- [x] 2.2 Give the workflow the `SYNC_AUTO_MERGE` switch.
  - In `test_sync_beta_workflow_runs_after_main_release_runs_only`, assert `SYNC_AUTO_MERGE: ${{ secrets.RELEASE_TOKEN != '' }}`. It fails first.
  - Then add it to the env of the `Sync beta to main` step in `.github/workflows/sync-beta.yml`, and update the job comment that says the script "only fast-forwards or opens a PR".
  - Verify: `python3 -m unittest tests.test_package -k sync_beta_workflow`.
  - Commit tasks 2.1 and 2.2 together as `ci(release): auto-merge the beta sync pull request by merge commit`.

## 3. Docs

- [x] 3.1 Document the auto-merging sync.
  - Add `test_release_docs_describe_the_auto_merging_sync` to `BetaChannelDocsTest`, following the spec scenario: the doc contains `--auto --merge`, `allow auto-merge` and `conflicting`. It fails first.
  - Then update the "keeping `beta` in sync" section of `docs/release.md` to cover:
    - a clean divergence is auto-merged with `--auto --merge` when `RELEASE_TOKEN` is set and the repository's allow auto-merge setting is on
    - without the token it opens the pull request and warns
    - a refused auto-merge fails the run
    - a conflicting divergence fails the run and leaves the pull request open
    - a sync merge can tag a new beta
  - Keep the strings that `test_release_docs_make_branch_protection_optional` asserts.
  - Update the Branches bullet in `AGENTS.md` that reads "fast-forward only; a PR on divergence; never forced" (auto-merge by merge commit; fail on a conflict).
  - Run `python3 scripts/lowercase_docs.py`, then `python3 scripts/lowercase_docs.py --check`.
  - Verify: `python3 -m unittest tests.test_package -k release_docs`.
  - Commit: `docs(release): describe the auto-merging beta sync`.

## 4. Integration check

- [x] 4.1 Run the full CI set on the branch:
  - `python3 -m unittest discover -s tests -p 'test_*.py'`: the baseline is 216 tests on cd04e72; with the new ones, all must pass.
  - `python3 scripts/package.py --check`
  - `bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh scripts/new_release_tag.sh scripts/sync_beta.sh scripts/branch-protection.sh`
  - `python3 scripts/lowercase_docs.py --check`

  Then confirm that `git log origin/main..` shows only `ci(release)` and `docs(release)` commits.

## Workflow follow-up

These are not part of the build. Each one waits for the user's explicit yes.

- Turn on the repository's "allow auto-merge" setting. `allow_auto_merge` is `false` today.
- Run `superpowers:requesting-code-review` before the pull request. The pull request targets `beta`.
- After the next promotion and the first real divergence, check that:
  - auto-merge waited for `validate`
  - `main` survived the sync merge
- After the merge, archive the change with a `chore(openspec)` commit.
