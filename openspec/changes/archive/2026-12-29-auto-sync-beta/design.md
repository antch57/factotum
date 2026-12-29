# Design: auto-sync-beta

## Context

I checked these facts read-only on 2026-12-29, against `origin/main` at cd04e72 and the GitHub API:

- **Triggers.** `sync-beta.yml` runs after every push-triggered `Release` run on `main` that was not cancelled, and on `workflow_dispatch`. It has `concurrency: sync-beta`. A `workflow_run` workflow runs from the default branch, so the script that runs is always `main`'s copy.
- **What the script does today.** `scripts/sync_beta.sh`:
  - fast-forwards `beta` with a plain push
  - does nothing when `beta` is equal to `main`, ahead of it, or missing
  - when the branches have diverged, opens or reuses a `main` -> `beta` pull request, warns, and exits 0. Nothing merges that pull request, which is the gap this change closes.
- **Branches.** `beta` and `main` are both at cd04e72. Three active rulesets:
  - `beta` and `main` forbid deletion and non-fast-forward pushes, require a pull request, and require the `validate` check. The admin role (`actor_id` 5) bypasses both. `beta` allows squash or merge; `main` allows merge only.
  - `protect-beta-from-deletion` has a single `deletion` rule on `refs/heads/beta` and no bypass actors.
- **Repository settings.** `delete_branch_on_merge: true` (it stays on) and `allow_auto_merge: false`.
- **Tokens.** The workflow uses `RELEASE_TOKEN || GITHUB_TOKEN` for both checkout and `gh`. A pull request opened with `GITHUB_TOKEN` starts no workflows. `ci.yml` runs `validate` on `pull_request`.
- **Version files.** semantic-release commits `chore(release): X.Y.Z [skip ci]` on `main` only. The beta config drops the changelog and git plugins, so `VERSION`, the manifests and `CHANGELOG.md` reach `beta` only through the sync.
- **Git version.** The runner has git 2.56, so `git merge-tree --write-tree` (git 2.38 or later) is available.

## Goals / Non-Goals

**Goals:** After each release run on `main`, `beta` equals or contains `main` with no human step, unless a real conflict needs one. Nothing is ever forced, squashed or merged past checks. A run that leaves `beta` lagging fails visibly instead of passing.

**Non-Goals:**

- Promoting `beta` to `main` automatically.
- Resolving conflicts automatically.
- Recreating a missing `beta`. It is now protected from deletion, so its missing-branch path stays as it is.
- Changing `delete_branch_on_merge` or the rulesets.
- Changing any GitHub setting from the build.

## Approaches

1. **Finish the diverged path in the existing script (chosen).** Keep the fast-forward. In the diverged case, either turn on auto-merge with a merge commit or fail on a conflict. This is the smallest change: it reuses the script, the tests and their fake `gh`, and the usual path after a promotion stays a quiet fast-forward.
2. **Always open a pull request and auto-merge it.** Every release would add a merge commit to `beta`, even when a fast-forward would do. The history gets noisier, the next promotion carries that merge commit back to `main`, and the sync waits on CI. None of that helps in the common case.
3. **Merge in the runner and push to `beta`.** The admin token would skip the pull request and `validate` rules, so code would land on `beta` untested. It also breaks the script's "never merges locally" rule. Rejected.

## Decisions

- **Pull request, not a push, when the branches have diverged.** The `beta` ruleset requires a pull request and `validate`. A push would get through only by the admin bypass, and so untested. A fast-forward stays a plain push: the commit is already on `main` and was tested there.
- **Auto-merge with a merge commit (`gh pr merge <n> --auto --merge`), not an immediate merge, never squash.**
  - A merge commit, because squashing would break the history that `beta` and `main` share. The next promotion would then conflict on every commit that had been squashed.
  - Auto-merge, because an immediate merge under the admin token could skip `validate`.
  - The script takes the number from the URL that `gh pr create` prints (`${url##*/}`). When it reuses a pull request, it takes the number from `gh pr list`.
- **Turn on auto-merge only with `RELEASE_TOKEN`.**
  - The workflow sets `SYNC_AUTO_MERGE: ${{ secrets.RELEASE_TOKEN != '' }}`, the same pattern as the `pat` output in `release.yml`.
  - Under `GITHUB_TOKEN`, the pull request starts no checks, so auto-merge would hang. The script keeps today's open-and-warn behavior instead.
  - Minimal scope: no new secret and no new permission. The job already has `contents: write` and `pull-requests: write`. `RELEASE_TOKEN` needs read and write on this repository's contents and pull requests, which it already has.
- **A refused auto-merge fails the run.** This happens, for example, while `allow_auto_merge` is off. A green run with a pull request that will never merge is exactly the silent lag this change removes.
- **Find conflicts locally, before turning on auto-merge.**
  - `git merge-tree --write-tree "$beta_sha" "$main_sha"` exits 1 on a conflict. It is deterministic and testable with real git, with no waiting on GitHub's asynchronous `mergeable` field.
  - On a conflict, the script still opens or reuses the pull request, so a person has a place to resolve it. It does not turn on auto-merge, and it exits 1 with an `::error::`, so the failed run notifies the owner.
  - Nothing is forced, and `beta` is never touched by the script in this path.
- **Idempotency.**
  - Equal or ahead: nothing to do. A fast-forwarded `beta` reads as equal on the next run.
  - A reused pull request gets auto-merge turned on again, which is safe to repeat.
  - A rerun after a conflict fails again until the pull request is resolved, which is correct.
  - `concurrency: sync-beta` already makes runs wait for each other.
- **No loops.**
  - The sync triggers only on `Release` runs on `main`. Pushes and merges to `beta` never start it, and nothing promotes automatically.
  - A fast-forward to the release commit pushes a head commit carrying `[skip ci]`, so no `Release` run starts on `beta`. That is right, because there is nothing new to tag.
  - A sync merge commit on `beta`, merged by auto-merge under the owner's token, does start the `beta` `Release` run. It may tag the next `X.Y.Z-beta.N` for `beta`'s own unreleased work, counted from the new stable tag. That is the point of resyncing: without it, `beta` keeps numbering below the stable release.
  - The script never writes `[skip ci]` itself.
- **Version files.** `beta` never edits `VERSION`, the manifests or `CHANGELOG.md`, because its config has no git plugin and AGENTS.md forbids editing them by hand. They arrive from `main` by fast-forward or merge, so they do not conflict.
- **Missing `beta`.** No change. The new ruleset stops `beta` from being deleted, and the user asked for no recreation path.

## Risks / Trade-offs

- [`gh pr merge --auto` under an admin token might merge at once instead of waiting for `validate`] → The `test` job in the `Release` workflow still runs on the resulting `beta` push. Watch the first real divergence, and note the result in the docs if it differs.
- [`allow_auto_merge` stays off] → The run fails with an `::error::` naming the pull request. That is visible, and the one-time setting fixes it.
- [When a sync pull request merges, `delete_branch_on_merge` will try to delete its head branch, `main`] → `main` is the default branch. GitHub does not auto-delete the default branch, and the `main` ruleset forbids deletion. The admin bypass applies to that ruleset, though, so this needs checking on the first sync merge. If it is a concern, a deletion-only, no-bypass ruleset for `main` would match the one for `beta` (see question 2 in the report).
- [`RELEASE_TOKEN` expires] → Auto-merge is not turned on. With an invalid token, the `gh` calls fail and the run fails loudly.

## Migration Plan

1. Build the change on `ci/auto-sync-beta` and open a pull request to `beta`, following the normal flow. The build pushes nothing.
2. Before the first divergence, and only with the user's yes, turn on the repository's "allow auto-merge" setting.
3. The change takes effect when `beta` is next promoted to `main`.
4. Rollback: revert the commits. With `SYNC_AUTO_MERGE` gone, the script goes back to open-and-warn.
