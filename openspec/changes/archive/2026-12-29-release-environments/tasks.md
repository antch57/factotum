# Tasks

Branch `ci/release-environments` from `origin/beta`. One commit per group, types
`ci` and `docs` only (never `feat` or `fix`), so merging releases nothing. The PR
targets `beta` and is merged by squash. Read `brief.md` first.

## 1. Record each release as a deployment

Commit: `ci(release): record each release in the beta or stable environment`

- [x] 1.1 Write the failing tests first in `tests/test_package.py` `PackageTest`, next to `test_release_workflow_uses_new_release_tag_script_and_serializes_runs`, and verify they fail because the `deployment` job does not exist yet (`python3 -m unittest tests.test_package -k environment`):
  - `test_release_workflow_records_each_release_in_its_environment`: slice the job as `workflow.split("\n  deployment:\n", 1)[1]` (assert the split finds it); assert it contains `needs: release`, `if: github.event_name == 'push' && needs.release.outputs.tag != ''`, `name: ${{ github.ref_name == 'beta' && 'beta' || 'stable' }}` and `url: ${{ github.server_url }}/${{ github.repository }}/releases/tag/${{ needs.release.outputs.tag }}`; assert it contains no `permissions:` and no `secrets.`.
  - `test_only_the_deployment_job_declares_an_environment`: `release.yml` contains `environment:` exactly once and it sits after `\n  deployment:\n`; `sync-beta.yml` does not contain `environment:`.
- [x] 1.2 Append the `deployment` job from design.md Decision 1 at the end of `.github/workflows/release.yml` (after the `homebrew` job, two-space YAML indent, with its two-line comment), and verify the full suite passes: `python3 -m unittest discover -s tests -p 'test_*.py'` (baseline 164 + 2 new = 166 OK), including the unchanged `test_release_workflow_taps_homebrew_with_bounded_backoff` (still three `    permissions:` blocks) and `test_a_real_owner_name_is_not_hard_coded`. Also run `python3 scripts/package.py --check`.

## 2. Document the environments

Commit: `docs(release): describe the beta and stable environments`

- [x] 2.1 Write the failing test first in `tests/test_package.py` `BetaChannelDocsTest`, `test_release_docs_describe_the_environments`, and verify it fails on the current `docs/release.md`: `self.doc("docs", "release.md")` contains `## Environments`, `` `beta` environment ``, `` `stable` environment ``, `deployment branch polic`, `required reviewers`, `gh api -X PUT repos/<owner>/<repo>/environments/`, `deployment-branch-policies` and `releases/tag/`.
- [x] 2.2 Add a `## Environments` section to `docs/release.md`, after "Keeping `beta` in sync" and before "Branch protection (optional)", and verify `python3 -m unittest discover -s tests -p 'test_*.py'` passes (167 OK), including `test_docs_do_not_name_the_real_owner` and `test_every_nav_entry_exists`. The section says, in the file's plain style:
  - each published release is recorded by the `deployment` job of `release.yml` as a deployment to the `beta` environment (from `beta`) or the `stable` environment (from `main`), and its link opens the release page (`<server>/<owner>/<repo>/releases/tag/<tag>`); runs that release nothing, the `release` event and Homebrew retries record none;
  - each environment has one deployment branch policy (`beta` only from `beta`, `stable` only from `main`), no required reviewers and no wait timer; the secrets stay repository secrets;
  - one-time setup by the maintainer (GitHub creates a missing environment on first use, but without the branch policy), with `<owner>/<repo>` as placeholder:

    ```sh
    gh api -X PUT repos/<owner>/<repo>/environments/beta \
      -F 'deployment_branch_policy[protected_branches]=false' \
      -F 'deployment_branch_policy[custom_branch_policies]=true'
    gh api -X POST repos/<owner>/<repo>/environments/beta/deployment-branch-policies \
      -f name=beta -f type=branch
    ```

    and the same two commands for `stable` with `name=main`.

## Workflow follow-up

- Before the PR: run the `superpowers:requesting-code-review` skill and fix Critical and Important findings; rebase on `origin/beta` if `fix-beta-formula-name` merged first.
- After the PR is approved (merge waits for the user's yes), the lead creates the environments, ideally before the next releasing commit lands on `beta`. Exact commands (not run by the design or build):

  ```sh
  repo=antch57/factotum
  gh api -X PUT "repos/$repo/environments/beta" \
    -F 'deployment_branch_policy[protected_branches]=false' \
    -F 'deployment_branch_policy[custom_branch_policies]=true'
  gh api -X POST "repos/$repo/environments/beta/deployment-branch-policies" \
    -f name=beta -f type=branch
  gh api -X PUT "repos/$repo/environments/stable" \
    -F 'deployment_branch_policy[protected_branches]=false' \
    -F 'deployment_branch_policy[custom_branch_policies]=true'
  gh api -X POST "repos/$repo/environments/stable/deployment-branch-policies" \
    -f name=main -f type=branch
  ```

  Verify:

  ```sh
  gh api "repos/$repo/environments" --jq '.environments[] | {name, protection_rules, deployment_branch_policy}'
  gh api "repos/$repo/environments/beta/deployment-branch-policies" --jq '[.branch_policies[].name]'   # ["beta"]
  gh api "repos/$repo/environments/stable/deployment-branch-policies" --jq '[.branch_policies[].name]' # ["main"]
  ```

  Expect `protection_rules` to hold only a `branch_policy` entry (no `required_reviewers`, no `wait_timer`). Rerunning the POST for an existing policy fails harmlessly; the PUT is idempotent.
- After the next releasing commit on `beta`: confirm the run's `deployment` job succeeded and the repository sidebar shows `beta` with a link to the new Pre-release.
- Archive the change after merge.
