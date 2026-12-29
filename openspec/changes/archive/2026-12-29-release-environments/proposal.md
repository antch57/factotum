# Proposal

## Why

Releases on `beta` and `main` publish tags and GitHub Releases, but the
repository has no GitHub Environments, so the sidebar and the Environments page
show nothing about what is live on each channel. The maintainer wants each
release to appear as a deployment to a `beta` or `stable` environment, linked to
the release it created, so the channels read clearly from the repository page.

## What Changes

- `.github/workflows/release.yml` gets one small new job, `deployment`, that runs
  only after the `release` job published a new tag on a push. It targets the
  `beta` environment on the `beta` branch and the `stable` environment on `main`,
  and its environment URL is the GitHub Release page of the new tag. Pushes that
  release nothing create no deployment.
- The `release`, `homebrew` and `sync-beta.yml` jobs stay as they are: no
  `environment:`, and the secrets (`RELEASE_TOKEN`, `HOMEBREW_TAP_TOKEN`) stay
  repository secrets.
- Text assertions in `tests/test_package.py` cover the new job and the docs.
- `docs/release.md` gains an Environments section with the one-time setup
  commands.
- After the build, the lead creates the two environments with deployment branch
  policies (`beta` only from `beta`, `stable` only from `main`), no required
  reviewers and no wait timer, using `gh api` (listed under Workflow follow-up in
  tasks.md).
- Release names, prerelease flags and release notes are left unchanged: the
  current semantic-release configuration already names releases after the tag
  and marks betas as Pre-release (see design.md, Decision 6).
- All commits use `ci` and `docs` types, so merging releases nothing.

## Capabilities

### New Capabilities

- `release-environments`: how each published release is recorded as a
  deployment to the channel's GitHub Environment, and which branches may deploy
  to each environment.

### Modified Capabilities

None. The beta channel requirements live in the unarchived
`beta-release-channel` change (`release-channels`), and this change does not
alter them.

## Impact

- Code: `.github/workflows/release.yml` (new `deployment` job only),
  `tests/test_package.py`, `docs/release.md`.
- GitHub settings (lead, after the build): two environments, `beta` and
  `stable`, each with one custom deployment branch policy.
- No new secrets, dependencies or permissions. No change to tags, release
  assets, the Homebrew tap or the rulesets.
