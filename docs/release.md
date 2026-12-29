# How releases ship

For contributors: how a merge to `main` becomes a release. Commit conventions are in [Contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md); published versions are on the repository's Releases page on GitHub.

Releases are cut by [semantic-release](https://semantic-release.gitbook.io) from
Conventional Commits; nothing is tagged by hand and no release pull request is
opened.

## Two channels

| Channel | Branch | Version form | What a release is |
|---|---|---|---|
| Stable | `main` | `X.Y.Z` | A tag, a GitHub Release, and a release commit that updates `VERSION`, the plugin manifests and `CHANGELOG.md` |
| Beta | `beta` | `X.Y.Z-beta.N` | A tag and a GitHub prerelease only; no commit, no `CHANGELOG.md` entry, no change to `VERSION` or the manifests |

Work flows feature branch -> `beta` -> `main`:

1. **Feature pull requests target `beta`** and are merged by **squash**, so each
   one becomes a single Conventional Commit on `beta`. Every release-worthy
   commit on `beta` cuts the next `X.Y.Z-beta.N` (for example `0.2.0-beta.1`,
   then `0.2.0-beta.2`).
2. **Promote `beta` to `main` with a pull request merged by a merge commit**
   (never squash or rebase), so the commits that were already released as
   betas keep their identity and the promotion is a clean merge. The release
   on `main` then cuts the stable `X.Y.Z` from those commits.
3. **Hotfixes** go straight to `main` as a pull request, also by merge commit.
   After the stable release, `sync-beta.yml` brings the fix into `beta`.

`beta` is for trying changes before they are stable; nothing else about a beta
release differs from a stable one, and stable releases never come from `beta`.

## The baseline

A new repository starts at version `0.0.0` in `VERSION` and both plugin
manifests. The maintainer seeds the tag by hand once, on the first commit of
`main` (create `v0.0.0` and send it to the remote). From then on
semantic-release finds that tag, so the first `feat` commit releases `0.1.0`.
Nothing else is ever tagged by hand.

## Releases

Every push to `main` or `beta` runs `.github/workflows/release.yml`:

1. **Tests.** The workflow runs `scripts/package.py --check`, the unit tests,
   `bash -n` on the shell scripts and a JSON check.
2. **semantic-release.** It reads the commits since the last `v*` tag
   (configuration in `.releaserc.json`, packages pinned to exact versions in the
   workflow) and picks the bump:

   - `feat` -> MINOR
   - `fix`, `perf` -> PATCH
   - `!` or a `BREAKING CHANGE:` footer -> MAJOR
   - other types, such as `docs`, `chore`, `ci`, `refactor` and `test`, do not release

   On `beta` the workflow first rewrites `.releaserc.json` with
   `python3 scripts/release_config.py --branch beta --output .releaserc.json`
   so the changelog and git-commit plugins are left out: a beta release only
   tags, builds the archives and publishes a prerelease.

   On `main`, when something is release-worthy, it writes the new version into
   `VERSION`, `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (through
   `python3 scripts/release_version.py --set <version>`; the three must stay at
   the same `MAJOR.MINOR.PATCH`), builds the `.tar.gz` and `.zip` archives,
   updates `CHANGELOG.md`, commits those files as
   `chore(release): <version> [skip ci]`, tags `v<version>` and publishes a
   GitHub Release with the archives attached.
3. **Homebrew tap pull request.** After a release the `homebrew` job downloads
   the tarball, computes its SHA-256 and opens a pull request in
   `antch57/homebrew-tap` (the owner of the repository that released) that
   updates the formula for the channel (see [Homebrew formulas](#homebrew-formulas)),
   and adds the alias
   symlink `Aliases/fct` -> `../factotum.rb` when it is missing, so
   `brew install fct` installs the stable Factotum. It needs a fine-grained
   `HOMEBREW_TAP_TOKEN` secret with Contents and Pull requests read/write on
   that repository; no token is stored in the repository. Once the tap pull
   request is merged, `brew upgrade factotum` picks the release up.

The tap job runs once per release: from the release event when the optional
`RELEASE_TOKEN` made the release, otherwise from the push run (the default
`GITHUB_TOKEN` is enough for releases).

## Keeping `beta` in sync

After each push-triggered `Release` run on `main` that was not cancelled,
`.github/workflows/sync-beta.yml` runs `scripts/sync_beta.sh`. For recovery you
can also start it by hand (`workflow_dispatch`, **Run workflow**). It works with
the default `GITHUB_TOKEN`; a sync pull request opened with that token
does not trigger CI, so close and reopen it, or push to it, if checks are
needed.

The script compares `beta` with `main` and never forces anything:

- `beta` missing, or already equal to `main`: nothing to do.
- `beta` behind `main` (the usual case after a promotion or a hotfix): a plain
  push fast-forwards `beta` to `main`. If the push is rejected the script fails
  and does not retry.
- `beta` ahead of `main`: nothing to do.
- Diverged: it opens a pull request with base `beta` and head `main` titled
  `chore(beta): sync main into beta`, or reuses the one already open. Merge it
  with a **merge commit**; the next run finds `beta` ahead or equal.

## Environments

Each published release is recorded as a deployment, so the repository's
Deployments section and Environments page show the latest beta and stable
release. The `deployment` job of `release.yml` does this after the `release`
job: a release from `beta` goes to the `beta` environment, and a release from
`main` goes to the `stable` environment. The deployment's link opens the
release page (`<server>/<owner>/<repo>/releases/tag/<tag>`). The job runs only
for push runs that published a release. Runs that release nothing, the
`release` event and Homebrew retries started with **Run workflow** record no
deployment.

Each environment has one deployment branch policy: the `beta` environment only
takes deployments from `beta`, and the `stable` environment only from `main`.
Neither has required reviewers or a wait timer, and the secrets stay repository
secrets.

The maintainer sets the environments up once. GitHub creates a missing
environment on first use, but without the branch policy, so run these with
repository admin rights (the first command is safe to repeat; the second fails
harmlessly if the policy already exists):

```sh
gh api -X PUT repos/<owner>/<repo>/environments/beta \
  -F 'deployment_branch_policy[protected_branches]=false' \
  -F 'deployment_branch_policy[custom_branch_policies]=true'
gh api -X POST repos/<owner>/<repo>/environments/beta/deployment-branch-policies \
  -f name=beta -f type=branch
```

Then run the same two commands for `stable`, with `environments/stable` and
`name=main`.

## Branch protection (optional)

Branch protection is optional and off by default; with a single contributor it
is not needed, and releases and the sync workflow work with the default
`GITHUB_TOKEN`. If you want it, the repository carries
`scripts/branch-protection.sh`, which is never run automatically (not by the
build, CI or any workflow). Run it only with the maintainer's own go and
repository admin rights, after the remote `beta` branch exists:

```sh
bash scripts/branch-protection.sh <owner>/<repo>
```

It applies two rulesets. Both forbid deleting the branch and force pushes, and
require a pull request and the `validate` status check. `main` allows only
merge commits; `beta` allows squash and merge commits (merge commits are for
the sync pull request). The Repository admin role bypasses both rulesets, and
the script prints the resulting bypass actors so you can verify them.

`RELEASE_TOKEN` is only needed once rulesets are on. It is the owner's
fine-grained token with Contents and Pull requests read/write on this
repository, so that the release commit on `main` and the fast-forward of `beta`
can bypass the rules. `release.yml` and `sync-beta.yml` use it in place of
`GITHUB_TOKEN` when it is set. Tags are not covered by these rulesets.

Run the packaging checks locally (never run semantic-release by hand):

```sh
python3 scripts/package.py --check
python3 scripts/package.py --check --tag "v$(cat VERSION)"
python3 scripts/package.py --output-dir dist
```

If the GitHub Release is already published but the Homebrew job needs a retry,
use the `release.yml` **Run workflow** action and enter the existing
`release_tag` (for example, `v0.1.0` or `v0.2.0-beta.1`), run from `main`. That path downloads only that tagged
asset and opens or updates the formula pull request.

## Homebrew formulas

`factotum.rb` and `factotum-beta.rb` in this repository are only seeds for the
tap: the workflow copies each to `antch57/homebrew-tap/` when the tap lacks it,
then rewrites its `url`, `homepage` and checksum from the repository that made
the release (the `OWNER/REPO` in the seeds is a placeholder). The formulas are
excluded from the release archives because they belong in the tap. Each
installs the archive under `libexec`, exposes `bin/factotum` and the `fct`
alias, and its `test` block checks that `factotum --version` prints `Factotum`
and that `fct --version` prints the same output.

Releases route by channel (`scripts/update_homebrew_formula.py --targets`):

| Release | Formulas updated in the tap pull request |
|---|---|
| Beta `X.Y.Z-beta.N` | `factotum-beta.rb` only |
| Stable `X.Y.Z` | `factotum.rb`, and `factotum-beta.rb` only when the stable version is newer than the version in the beta formula |

So a beta user is never behind stable, and a hotfix older than the current
beta cannot roll `factotum-beta` back.

The two formulas declare `conflicts_with` each other, because both install
`factotum` and `fct`; see [Install and update](install.md) for switching. The
live `factotum.rb` in the tap needs the matching `conflicts_with
"factotum-beta"` and `fct` assertion added once by hand, because the workflow
only rewrites its `url`, `homepage` and checksum. For a local checksum of an archive built
from the same commit, use `shasum -a 256 dist/factotum-<version>.tar.gz`; the
tap update verifies the downloaded release asset on its own.
