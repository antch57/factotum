# Spec Delta

## REMOVED Requirements

### Requirement: Release branch creation is idempotent and safe for concurrent runs
**Reason**: `scripts/release_branch.sh`, `semantic-version.yml` and `tag-release.yml` are gone (`test_old_release_flow_is_gone` asserts it); `release.yml` runs semantic-release directly.
**Migration**: The current release flow is specified in the `release-channels` and `release-environments` specs and described in `docs/release.md`.

### Requirement: Merged release PRs dispatch the release workflow
**Reason**: `scripts/release_branch.sh`, `semantic-version.yml` and `tag-release.yml` are gone (`test_old_release_flow_is_gone` asserts it); `release.yml` runs semantic-release directly.
**Migration**: The current release flow is specified in the `release-channels` and `release-environments` specs and described in `docs/release.md`.
