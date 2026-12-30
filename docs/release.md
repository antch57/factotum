# how releases ship

for contributors: how a merge to `main` becomes a release. commit conventions are in
[contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md); published versions are on the
repository's releases page on github.

releases are cut by [semantic-release](https://semantic-release.gitbook.io) from
conventional commits; nothing is tagged by hand and no release pull request is
opened.

## two channels

| channel | branch | version form | what a release is |
|---|---|---|---|
| stable | `main` | `X.Y.Z` | a tag, a github release, and a release commit that updates `VERSION`, the plugin manifests and `CHANGELOG.md` |
| beta | `beta` | `X.Y.Z-beta.N` | a tag, the archives and a github prerelease; nothing is committed (no release commit, no `CHANGELOG.md` entry) |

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

the first release was seeded with a hand-made `v0.0.0` tag; nothing is tagged by hand any more.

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
   so the changelog and git-commit plugins are left out. the version step still
   runs, so `VERSION` and the manifests are rewritten in the workflow checkout to
   build the archives, but nothing is committed: a beta release tags, builds the
   archives and publishes a prerelease.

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
   adds a `Formula/factotum@<version>.rb` file for the release (and for any
   earlier release the tap lacks), and keeps the two alias symlinks
   `Aliases/fct` -> `../Formula/factotum.rb` and `Aliases/fct-beta` ->
   `../Formula/factotum-beta.rb` in place, so `brew install fct` installs the
   stable factotum and `brew install fct-beta` the beta. it needs a fine-grained
   `HOMEBREW_TAP_TOKEN` secret with contents and pull requests read/write on
   that repository; no token is stored in the repository. a missing token
   fails the job with `HOMEBREW_TAP_TOKEN is not set`.

   the job then merges that pull request itself, with no one clicking:

   - tap updates run one at a time, in the `homebrew-tap` concurrency group,
     and never move a formula back to an older version: a release older than
     the version the tap already holds is skipped with a warning.
   - it checks the computed checksum against the release asset's digest (a
     missing digest only warns), opens the pull request, then verifies that
     each formula equals, byte for byte, the update the job would generate from
     the tap's main branch (so extra code fails), plus the head commit and the
     changed files. if the
     merge state is still unknown after a few polls, the job fails.
   - it squash-merges with `--match-head-commit`, so a commit pushed after the
     checks cannot slip in, and deletes the branch.
   - it closes older open `factotum/v*` pull requests that this release
     superseded, with a comment, and deletes their branches. cleanup problems
     only warn.
   - any failed check fails the job and the pull request is left open for a
     person to look at.

   once the run passes, `brew upgrade factotum` picks the release up.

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

if the beta docs go missing from the site (for example after a push to `main` from an older
workflow), start **run workflow** on the `pages` workflow from `beta` to rebuild both channels.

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
asset, opens or updates the formula pull request, then verifies and merges it. if an open pull
request is already there, the retry verifies and merges that one, and when the tap already holds
the version the retry passes without opening anything.

## homebrew formulas

the formulas live only in the tap, `antch57/homebrew-tap/`, in its `Formula/`
folder: `Formula/factotum.rb`, `Formula/factotum-beta.rb` and one
`Formula/factotum@<version>.rb` per release. the workflow rewrites the channel
formulas' `url`, `homepage` and checksum in place; the first run after the move
also renames the root `factotum.rb` and `factotum-beta.rb` into `Formula/`. if the tap lacks a formula the release updates, the `homebrew`
job fails with an error that names the file, so add it to the tap by hand. a
stable release skips a missing `factotum-beta.rb`, so it cannot block the
`factotum.rb` update. the formula installs the archive under `libexec`, exposes `bin/factotum` and the `fct`
alias, and its `test` block checks that `factotum --version` prints `Factotum`
and that `fct --version` prints the same output.

releases route by channel (`scripts/update_homebrew_formula.py --targets`):

| release | formulas updated in the tap pull request |
|---|---|
| beta `X.Y.Z-beta.N` | `factotum-beta.rb` only |
| stable `X.Y.Z` | `factotum.rb`, and `factotum-beta.rb` only when the stable version is newer than the version in the beta formula (skipped when the tap has no beta formula) |

so a beta user is never behind stable, and a hotfix older than the current
beta cannot roll `factotum-beta` back.

### versioned formulae

each release gets its own `Formula/factotum@<version>.rb`, built from the
channel formula on the tap's main branch (stable releases from `factotum.rb`,
betas from `factotum-beta.rb`). it is the same formula with the class renamed to
match the file and `conflicts_with` replaced by `keg_only :versioned_formula`,
so every version can sit beside the others and is linked only on request (see
[install and update](install.md#a-specific-version)).

- a versioned file is added once and never rewritten: a release whose
  `factotum@<version>.rb` already exists in the tap is left alone, so a retry
  never changes an old formula.
- the first run after this lands does a backfill: it lists the github releases
  and adds a versioned file for every release the tap lacks, using each
  release's published sha-256 digest. a release with no usable digest is skipped
  with a warning.
- the verify step checks every new versioned file byte for byte against what the
  job would generate, and the changed-files check allows only the selected
  channel formulas, new `Formula/factotum@<version>.rb` files and the two
  aliases.
- the aliases are `Aliases/fct` (stable) and `Aliases/fct-beta` (beta). the beta
  channel is the `factotum-beta` formula; versioned names always carry a real version.

the channel formulas declare `conflicts_with` each other, because both install
`factotum` and `fct`; see [install and update](install.md) for switching. the
workflow only rewrites a formula's `url`, `homepage` and checksum. a change
to a formula's shape (deps, install, caveats, test) has to be made in both tap
formulas by hand. for a local checksum of an archive built
from the same commit, use `shasum -a 256 dist/factotum-<version>.tar.gz`. the
tap job does not use it: it computes the checksum from the downloaded release asset.
