# Design

## Context

See proposal.md (Why). Today on `beta` (70896fa):

- `.github/workflows/release.yml` has three jobs. `test` and `release` run only on
  `push` to `main` or `beta`. `release` runs semantic-release and exposes
  `outputs.tag` (from `scripts/new_release_tag.sh`: empty when the run published
  nothing) and `outputs.pat`. `homebrew` runs on the `release` event, on a
  `workflow_dispatch` retry from `main`, or after a push release made with the
  default token. Top-level `permissions: {}`; each job grants its own (three
  `    permissions:` blocks, asserted by `test_release_workflow_taps_homebrew_with_bounded_backoff`).
- `.github/workflows/sync-beta.yml` runs on `workflow_run` of Release on `main`.
- Secrets `RELEASE_TOKEN` (optional) and `HOMEBREW_TAP_TOKEN` are repository secrets.
- No GitHub Environments exist. `v0.1.0-beta.1` is already published as a
  Pre-release; `v0.0.1` is the latest stable tag.

## Goals / Non-Goals

**Goals:**

- One deployment per published release, in the right environment, with a
  "View deployment" link to the GitHub Release.
- No deployment noise from runs that release nothing.
- Branch policies so each environment only takes deployments from its branch.

**Non-Goals:**

- Required reviewers, wait timers or environment secrets (single contributor).
- Moving `RELEASE_TOKEN` or `HOMEBREW_TAP_TOKEN` into environments.
- Changing release names, notes, assets, tags, the tap flow or the rulesets.
- Backfilling a deployment for the already published `v0.1.0-beta.1` (the next
  beta release creates the first `beta` deployment; see Open Questions).

## Decisions

### 1. A dedicated `deployment` job, not `environment:` on `release`

New job in `release.yml`, placed after `homebrew` at the end of the file:

```yaml
  deployment:
    # Records each new release as a deployment to its channel's environment,
    # linked to the GitHub Release. Skipped when the run published nothing.
    needs: release
    if: github.event_name == 'push' && needs.release.outputs.tag != ''
    runs-on: ubuntu-latest
    environment:
      name: ${{ github.ref_name == 'beta' && 'beta' || 'stable' }}
      url: ${{ github.server_url }}/${{ github.repository }}/releases/tag/${{ needs.release.outputs.tag }}
    steps:
      - name: Link the release
        env:
          TAG: ${{ needs.release.outputs.tag }}
          URL: ${{ github.server_url }}/${{ github.repository }}/releases/tag/${{ needs.release.outputs.tag }}
        run: echo "Released [$TAG]($URL)" >> "$GITHUB_STEP_SUMMARY"
```

- Alternative: `environment:` on the `release` job. Rejected: that job runs on
  every push, so every `docs`/`ci`/`chore` push would become a deployment with no
  URL and would replace the real release as the environment's latest
  deployment; this change's own merge would be one of them.
- Alternative: `environment:` on the `homebrew` job. Rejected: on the `release`
  event it runs on a tag ref (`refs/tags/v...`), which branch policies reject,
  and on a `workflow_dispatch` retry it would record a second deployment for an
  old release. It also opens a tap PR rather than publishing anything.
- The job grants no `permissions:` (it inherits `permissions: {}`); GitHub
  Actions creates environment deployments itself, without the job token. The
  three-block count in the existing test stays true.
- Placing it after `homebrew` keeps the existing `release` job slice in
  `test_release_workflow_derives_beta_config_before_semantic_release` unchanged.
- It depends only on `release`, so a failed tap job does not hide the deployment.

### 2. Environment names: `beta` and `stable`

They match the channel names used in `docs/release.md` ("Stable", "Beta") and
the formulas (`factotum`, `factotum@beta`). `production` was considered; it is
GitHub's conventional name but reads oddly for a CLI release channel.

### 3. Choose the environment by branch

`github.ref_name == 'beta' && 'beta' || 'stable'`. The job only runs on pushes,
and `release.yml` only triggers pushes on `main` and `beta`, so the ref is one
of the two; the branch policies (Decision 5) enforce the pairing even if that
ever changes.

### 4. URL built from the tag, not from semantic-release

semantic-release's CLI does not export the release URL to Actions outputs, while
`needs.release.outputs.tag` is already trusted (only a new tag on HEAD). The
release page URL `<server_url>/<repository>/releases/tag/<tag>` is deterministic
and names no owner, which keeps `test_a_real_owner_name_is_not_hard_coded` green.

### 5. Branch policies, no protection rules; created by the lead

Each environment uses `custom_branch_policies: true` with one branch policy
(`beta` -> `beta`, `stable` -> `main`), no reviewers, wait timer 0. If a workflow
deploys to an environment that does not exist, GitHub creates it with no
policies, so the lead should create both before the first release after merge.
Merging this change itself releases nothing (only `ci`/`docs` commits), so no
deployment happens until the next `feat`/`fix` on `beta`. The rulesets protect
branches, not environments, and are unaffected; `sync-beta.yml` deploys nothing
and gets no environment.

### 6. Releases page: no change needed

From `.releaserc.json` and `@semantic-release/github` defaults: release names
are the tag (`v0.1.0-beta.1`), `beta` is configured `prerelease: true` so betas
are marked Pre-release and never become "Latest", and the body is the
conventional-changelog notes (heading with compare link and date, then
Features / Bug Fixes). That is the standard semantic-release look and nothing is
clearly off, so this change leaves it alone. With the environments added, the
repository sidebar's Deployments section and the Environments page show the
live beta and stable releases, each linking to its Releases entry. (The Releases
page itself does not list deployments; the link runs from the deployment to the
release.)

## Risks / Trade-offs

- [Environments missing when the first release deploys] -> GitHub auto-creates
  them without branch policies; the follow-up commands are idempotent for the
  environment itself (PUT), so run them any time to add the policies.
- [A job with `permissions: {}` cannot create the deployment] -> Not expected
  (deployments are created by the Actions service); if the first run fails at
  "deployment", add `deployments: write` to that job in a follow-up `ci` fix and
  update the permissions-count assertion.
- [Branch policy blocks a legitimate run] -> Only pushes to `main`/`beta` reach
  the job, matching the policies; a mismatch fails only the `deployment` job, not
  the release or the tap PR.
- [Concurrent design `fix-beta-formula-name` may edit `release.yml` or
  `docs/release.md`] -> The new job is appended at the end and the docs section
  is new, so conflicts should be trivial; rebase on `origin/beta` before the PR.

## Migration Plan

1. Build on `ci/release-environments` from `origin/beta`; PR squash-merged into
   `beta` (no release, no deployment).
2. Lead creates the two environments and policies (tasks.md, Workflow follow-up).
3. The next releasing commit on `beta` shows the first `beta` deployment; the
   next promotion to `main` shows the first `stable` one.

Rollback: delete the `deployment` job; optionally delete the environments with
`gh api -X DELETE repos/<owner>/<repo>/environments/<name>`.

## Open Questions

- Backfill a `beta` deployment for the already published `v0.1.0-beta.1` (and a
  `stable` one for `v0.0.1`) through the Deployments API, so the sidebar is not
  empty until the next release? Deferrable; it changes no file in this change.
