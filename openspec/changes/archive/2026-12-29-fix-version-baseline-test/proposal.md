# Proposal

## Why

`test_package.PackageTest.test_the_baseline_is_zero_zero_zero` asserts that `VERSION` reads `0.0.0`. semantic-release rewrites `VERSION` at every release, and the 0.0.1 release (0444f68) already did. So the test fails on `main` today. The `test` job in `.github/workflows/release.yml` runs the full suite, so this failure blocks every future release. Changing the pin to `0.0.1` would break again at the next release.

## What Changes

- Remove the hardcoded version check from that test. Nothing in the suite pins a version value that semantic-release bumps any more.
- Keep the part that still holds: `docs/release.md` documents the hand-seeded `v0.0.0` baseline tag. The test is renamed to `test_release_docs_describe_the_zero_baseline`.
- No new version checks. `test_package_version_matches_plugin_manifest` already asserts that `VERSION` is one strict semver line and that it agrees with both `.claude-plugin` manifests. `test_release_metadata_is_consistent` already runs `scripts/package.py --check`. `test_release_tag_matches_package_version` already checks the tag against `VERSION`. Adding another copy would duplicate them.
- One commit, type `test`, so semantic-release makes no release for it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This changes a test only; no product behavior changes. The change sets `skip_specs: true`.

## Impact

- `tests/test_package.py`: one test rewritten.
- CI: the `test` job in `ci.yml` and `release.yml` goes green again.
- Users: none. No release.
