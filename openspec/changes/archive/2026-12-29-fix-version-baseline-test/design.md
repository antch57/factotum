# Design

## Context

See proposal.md for the why. The failing test has two asserts:
- `VERSION == "0.0.0\n"`, which is now wrong.
- `"v0.0.0" in docs/release.md`, which is still true. The doc's "The baseline" section explains the hand-seeded `v0.0.0` tag, and that tag exists in git.

## Decisions

- **D1: Drop the version pin; keep the doc check.**
  - **Option A (chosen):** rename the test to `test_release_docs_describe_the_zero_baseline` and keep only the `docs/release.md` assert. The baseline is a one-time bootstrap fact, and that is what the doc records, so it is the stable part.
  - **Option B:** change `0.0.0` to `0.0.1`. It breaks again at the next release.
  - **Option C:** add a semver-and-agreement assert. This already exists as `test_package_version_matches_plugin_manifest` (strict semver regex on `VERSION`, equality with `plugin.json` and `marketplace.json`) and `test_release_metadata_is_consistent` (`package.py --check`). A copy adds no coverage.
- **D2: Commit type `test`.** semantic-release's commit analyzer (default rules in `.releaserc.json`) releases only on `feat`, `fix`, `perf` and breaking changes. A `test` commit makes no release, which fits the user's preference for grouped releases.

## Risks / Trade-offs

- [Nothing checks that a fresh repo starts at 0.0.0 any more] → That only matters before the first release, and it is past. The doc still says so, and the test keeps the doc honest.
- [The `docs/release.md` example `python3 scripts/package.py --check --tag v0.0.0` (line 59) now fails, because `VERSION` is 0.0.1] → This is a docs issue, not part of this change. It is raised as a question in the report.
