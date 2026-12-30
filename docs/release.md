# how releases ship

for contributors: how a merge to `main` becomes a release. commit conventions are in [contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md); published versions are on the repository's releases page on github.

releases are cut by [semantic-release](https://semantic-release.gitbook.io) from
conventional commits; nothing is tagged by hand and no release pull request is
opened.

## two channels

| channel | branch | version form | what a release is |
|---|---|---|---|
| stable | `main` | `X.Y.Z` | a tag, a github release, and a release commit that updates `VERSION`, the plugin manifests and `CHANGELOG.md` |
| beta | `beta` | `X.Y.Z-beta.N` | a tag and a github prerelease only; no commit, no `CHANGELOG.md` entry, no change to `VERSION` or the manifests |

work flows feature branch -> `beta` -> `main`:

1. **feature pull requests target `beta`** and are merged by **squash**, so each
   one becomes a single conventional commit on `beta`. every release-worthy
   commit on `beta` cuts the next `X.Y.Z-beta.N` (for example `0.2.0-beta.1`,
   then `0.2.0-beta.2`).
2. **promote `beta` to `main` with a pull request merged by a merge commit**
   (never squash or rebase), so the commits that were already released as
   betas keep their identity and the promotion is a clean merge. the release
   on `main` then cuts the stable `X.Y.Z` from those commits.
3. **hotfixes** go straight to `main` as a pull request, also by merge commit.
   after the stable release, `sync-beta.yml` brings the fix into `beta`.

`beta` is for trying changes before they are stable; nothing else about a beta
release differs from a stable one, and stable releases never come from `beta`.

## the baseline

a new repository starts at version `0.0.0` in `VERSION` and both plugin
manifests. the maintainer seeds the tag by hand once, on the first commit of
`main` (create `v0.0.0` and send it to the remote). from then on
semantic-release finds that tag, so the first `feat` commit releases `0.1.0`.
nothing else is ever tagged by hand.

## releases

every push to `main` or `beta` runs `.github/workflows/release.yml`:

1. **tests.** the workflow runs `scripts/package.py --check`, the unit tests,
   `bash -n` on the shell scripts and a JSON check.
2. **semantic-release.** it reads the commits since the last `v*` tag
   (configuration in `.releaserc.json`, packages pinned to exact versions in the
   workflow) and picks the bump:

   - `feat` -> MINOR
   - `fix`, `perf` -> PATCH
   - `!` or a `BREAKING CHANGE:` footer -> MAJOR
   - other types, such as `docs`, `chore`, `ci`, `refactor` and `test`, do not release

   on `beta` the workflow first rewrites `.releaserc.json` with
   `python3 scripts/release_config.py --branch beta --output .releaserc.json`
   so the changelog and git-commit plugins are left out: a beta release only
   tags, builds the archives and publishes a prerelease.

   on `main`, when something is release-worthy, it writes the new version into
   `VERSION`, `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (through
   `python3 scripts/release_version.py --set <version>`; the three must stay at
   the same `MAJOR.MINOR.PATCH`), builds the `.tar.gz` and `.zip` archives,
   updates `CHANGELOG.md`, commits those files as
   `chore(release): <version> [skip ci]`, tags `v<version>` and publishes a
   github release with the archives attached.
3. **homebrew tap pull request.** after a release the `homebrew` job downloads
   the tarball, computes its SHA-256 and opens a pull request in
   `antch57/homebrew-tap` (the owner of the repository that released) that
   updates the formula for the channel (see [homebrew formulas](#homebrew-formulas)),
   and adds the alias
   symlink `Aliases/fct` -> `../factotum.rb` when it is missing, so
   `brew install fct` installs the stable factotum. it needs a fine-grained
   `HOMEBREW_TAP_TOKEN` secret with contents and pull requests read/write on
   that repository; no token is stored in the repository. once the tap pull
   request is merged, `brew upgrade factotum` picks the release up.

the tap job runs once per release: from the release event when the optional
`RELEASE_TOKEN` made the release, otherwise from the push run (the default
`GITHUB_TOKEN` is enough for releases).

## keeping `beta` in sync

after each push-triggered `Release` run on `main` that was not cancelled,
`.github/workflows/sync-beta.yml` runs `scripts/sync_beta.sh`. for recovery you
can also start it by hand (`workflow_dispatch`, **run workflow**). it works with
the default `GITHUB_TOKEN`, but a sync pull request opened with that token
does not trigger CI. auto-merge is therefore armed only when the
`RELEASE_TOKEN` secret is set (the workflow sets `SYNC_AUTO_MERGE` from it).
without the token, close and reopen the pull request, or push to it, if
checks are needed.

the script compares `beta` with `main` and never forces anything:

- `beta` missing, or already equal to `main`: nothing to do.
- `beta` behind `main` (the usual case after a promotion or a hotfix): a plain
  push fast-forwards `beta` to `main`. if the push is rejected the script fails
  and does not retry.
- `beta` ahead of `main`: nothing to do.
- diverged: it opens a pull request with base `beta` and head `main` titled
  `chore(beta): sync main into beta`, or reuses the one already open. what
  happens next depends on whether the two branches conflict and on `RELEASE_TOKEN`:
  - **clean merge, `RELEASE_TOKEN` set**: it runs `gh pr merge <n> --auto --merge`.
    the pull request then merges by **merge commit** once its required checks
    pass. this needs the repository's **allow auto-merge** setting to be on. if
    github refuses auto-merge (for example, because that setting is off), the
    run fails with an error that names the pull request.
  - **clean merge, no `RELEASE_TOKEN`**: auto-merge is not armed. the run
    passes with a warning, and a person merges the pull request with a
    **merge commit**.
  - **conflicting**: the run fails with an error and leaves the pull request
    open. resolve the conflict on that pull request by hand, then merge it with
    a **merge commit**.
  - **check failed**: if git itself cannot check for a conflict (any failure
    other than a plain conflict), the run fails with a separate error before it
    opens a pull request.

  the script never squashes, rebases, merges with `--admin` or force-pushes. a
  sync merge is a push to `beta`, so the `beta` `Release` run can tag a new
  `X.Y.Z-beta.N` when the commits it brings in are release-worthy. after the
  merge, the next run finds `beta` ahead or equal.

## environments

each published release is recorded as a deployment, so the repository's
deployments section and environments page show the latest beta and stable
release. the `deployment` job of `release.yml` does this after the `release`
job: a release from `beta` goes to the `beta` environment, and a release from
`main` goes to the `stable` environment. the deployment's link opens the
release page (`<server>/<owner>/<repo>/releases/tag/<tag>`). the job runs only
for push runs that published a release. runs that release nothing, the
`release` event and homebrew retries started with **run workflow** record no
deployment.

each environment has one deployment branch policy: the `beta` environment only
takes deployments from `beta`, and the `stable` environment only from `main`.
neither has required reviewers or a wait timer, and the secrets stay repository
secrets.

a third environment, `docs`, is used by the pages deploy of the docs site and
allows deployments from `main` and `beta`.

the maintainer sets the environments up once. github creates a missing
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

then run the same two commands for `stable`, with `environments/stable` and
`name=main`.

## docs site

the docs site is published by `.github/workflows/pages.yml` as two channels in one
github pages site:

- **stable** is built from `main` and served at the root, `https://<owner>.github.io/<repo>/`.
- **beta** is built from `beta` and served under `/beta/`, at `https://<owner>.github.io/<repo>/beta/`.
  its pages carry a banner saying they describe unreleased changes, and a `noindex` tag so search
  engines skip them.

every page of both channels has a version switcher in the header, with the entries `stable` and
`beta`. the entry for the channel you are reading is marked as current. choosing the other channel
opens the same page there when that page exists, and otherwise opens the home page of that channel.
with javascript off, the two entries are plain links to the two home pages.

the workflow runs on every push to `main` or `beta` and on **run workflow**. each run checks out both
branches, builds both channels strictly with `zensical build --clean --strict`, combines the results
and makes one deployment through the `docs` environment. the stable and beta parts are always rebuilt
together, so a run on either branch publishes the current state of both.

because both channels are rebuilt on every run, a missing `beta` branch, or a beta tree that fails the
strict build, fails the whole run. stable is then not deployed either, and the site stays as it was
until beta is fixed.

the first deployment happens when the change that adds this workflow is merged into `beta`: that push
runs the new workflow from `beta` and publishes both channels. check `/beta/` and the switcher on
both channels afterwards.

until `beta` is promoted to `main`, `main` still runs its older workflow, which publishes only the
stable docs. a push to `main` before promotion therefore drops `/beta/` and the switcher. to restore
the beta docs, start **run workflow** on the `pages` workflow from `beta`. this ends at promotion,
when `main` gets the same workflow.

a sync push made with the default `GITHUB_TOKEN` does not start any workflow, so it does not
rebuild the docs either. after such a sync, the next push to `beta` or a manual **run workflow** on
`beta` brings the beta docs up to date.

## branch protection (optional)

branch protection is optional and off by default; with a single contributor it
is not needed, and releases and the sync workflow work with the default
`GITHUB_TOKEN`. if you want it, the repository carries
`scripts/branch-protection.sh`, which is never run automatically (not by the
build, CI or any workflow). run it only with the maintainer's own go and
repository admin rights, after the remote `beta` branch exists:

```sh
bash scripts/branch-protection.sh <owner>/<repo>
```

it applies four rulesets. the first two, `main` and `beta`, both forbid
deleting the branch and force pushes, and require a pull request and the
`validate` status check. `main` allows only merge commits; `beta` allows squash
and merge commits (merge commits are for the sync pull request). the repository
admin role bypasses the main and beta rulesets, and the script prints the
resulting bypass actors so you can verify them. before it writes anything it
checks that no ruleset name is duplicated.

the script also manages two small rulesets, `protect-beta-from-deletion` and
`protect-main-from-deletion`. each is active, targets one branch (`beta` or
`main`), has only the `deletion` rule and no bypass actors, so nobody, admins
included, can delete those branches. the script creates them if missing and
updates them otherwise, so rerunning it is safe. deleting `main` or `beta` now
requires disabling or removing the matching deletion ruleset first. the
repository's "delete branch on merge" setting is not touched: it only removes
feature branches after their pull request merges.

`RELEASE_TOKEN` is only needed once rulesets are on. it is the owner's
fine-grained token with contents and pull requests read/write on this
repository, so that the release commit on `main` and the fast-forward of `beta`
can bypass the rules. `release.yml` and `sync-beta.yml` use it in place of
`GITHUB_TOKEN` when it is set. tags are not covered by these rulesets.

run the packaging checks locally (never run semantic-release by hand):

```sh
python3 scripts/package.py --check
python3 scripts/package.py --check --tag "v$(cat VERSION)"
python3 scripts/package.py --output-dir dist
```

if the github release is already published but the homebrew job needs a retry,
use the `release.yml` **run workflow** action and enter the existing
`release_tag` (for example, `v0.1.0` or `v0.2.0-beta.1`), run from `main`. that path downloads only that tagged
asset and opens or updates the formula pull request.

## homebrew formulas

`factotum.rb` is the only formula seed in this repository. `factotum-beta.rb`
lives only in the tap, `antch57/homebrew-tap/`, and the workflow updates it in
place. when the tap lacks a formula, the workflow copies its seed from this
repository, then rewrites its `url`, `homepage` and checksum from the repository
that made the release (the `OWNER/REPO` in the seed is a placeholder). if the tap
lacks a formula and this repository has no seed for it, a beta release fails the
`homebrew` job with an error that names the formula; add the formula to the tap by
hand. a stable release skips that formula with a warning, so a missing tap
`factotum-beta.rb` cannot block the `factotum.rb` update. the
seed is excluded from the release archives because it belongs in the tap. the
formula installs the archive under `libexec`, exposes `bin/factotum` and the `fct`
alias, and its `test` block checks that `factotum --version` prints `Factotum`
and that `fct --version` prints the same output.

releases route by channel (`scripts/update_homebrew_formula.py --targets`):

| release | formulas updated in the tap pull request |
|---|---|
| beta `X.Y.Z-beta.N` | `factotum-beta.rb` only |
| stable `X.Y.Z` | `factotum.rb`, and `factotum-beta.rb` only when the stable version is newer than the version in the beta formula |

so a beta user is never behind stable, and a hotfix older than the current
beta cannot roll `factotum-beta` back.

the tap formulas declare `conflicts_with` each other, because both install
`factotum` and `fct`; see [install and update](install.md) for switching. the
workflow only rewrites a formula's `url`, `homepage` and checksum. a change
to a formula's shape (deps, install, caveats, test) has to be made in both tap
formulas by hand. for a local checksum of an archive built
from the same commit, use `shasum -a 256 dist/factotum-<version>.tar.gz`; the
tap update verifies the downloaded release asset on its own.
