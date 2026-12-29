# Proposal: auto-sync-beta

## Why

The user wants `beta` to never lag `main` after a release. The `Sync beta` workflow already runs after every release run on `main`. It handles the common case, fast-forwarding `beta` to the release commit. When `beta` has diverged (it holds unpromoted work and `main` got a release commit or a hotfix), the workflow only opens a `main` -> `beta` pull request and stays green. Someone has to notice and merge it, so `beta` can lag `main` with nothing marking the run as a problem.

Context: after v0.1.0, `beta` was deleted by `delete_branch_on_merge` when promotion PR #30 merged, because the admin bypass let the deletion through. `beta` has since been restored at cd04e72, the same commit as `main`. A new ruleset, `protect-beta-from-deletion`, now forbids deleting it, with no bypass actors. So this change does not cover a missing `beta`: the script's "beta does not exist" path stays as it is.

## What Changes

- When `beta` has diverged from `main`, `scripts/sync_beta.sh` checks locally for conflicts (`git merge-tree --write-tree`). If the merge is clean, it opens or reuses the `main` -> `beta` pull request and turns on auto-merge with a merge commit (`gh pr merge <n> --auto --merge`). The pull request then merges by itself once the required `validate` check passes. The script never squashes, rebases, merges past checks or force-pushes.
- If the merge would conflict, the script opens or reuses the pull request, does not turn on auto-merge, and fails the run with an `::error::`. GitHub's usual failed-run notification tells the owner, and the pull request is the place to resolve it.
- Auto-merge is turned on only when the workflow has `RELEASE_TOKEN`: `.github/workflows/sync-beta.yml` sets `SYNC_AUTO_MERGE: ${{ secrets.RELEASE_TOKEN != '' }}`. A pull request opened with `GITHUB_TOKEN` starts no checks, so auto-merge would wait forever. Without the token, the script keeps today's behavior: open the pull request and warn.
- If GitHub refuses to turn on auto-merge (for example, because the repository setting is off), the run fails, naming the pull request.
- Unchanged: the fast-forward, equal, ahead and missing-`beta` paths, the triggers, and `concurrency`.
- `docs/release.md` and `AGENTS.md` describe the new behavior.
- The build pushes nothing, merges nothing and changes nothing on GitHub. One setting needs the user's yes, outside the build: turn on the repository's "allow auto-merge" (`allow_auto_merge` is `false` today).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `release-channels`: the "Beta is resynced to main after each release run" requirement makes three changes:
  - Its diverged-branch scenarios now hold only without conflicts and without auto-merge.
  - Its trigger wording now matches the workflow: any run that was not cancelled, not only a successful one.
  - It points to the new requirements.

  The new requirements cover auto-merging a clean divergence, failing on a conflicting one, limiting auto-merge to runs with the release token, keeping the script free of force, squash and bypass, and documenting the auto-merging sync.

## Impact

- Code: `scripts/sync_beta.sh` and `.github/workflows/sync-beta.yml` (one env var and the job comment).
- Tests: the sync and workflow tests in `PackageTest`, and one new docs test in `BetaChannelDocsTest`, all in `tests/test_package.py`.
- Docs: the "keeping `beta` in sync" section of `docs/release.md`, and the Branches bullets in `AGENTS.md`.
- Commits are typed `ci` and `docs`, so merging this change releases nothing.
- Takes effect on `main` only after it is promoted. `workflow_run` always runs `main`'s copy of the workflow and the script.
