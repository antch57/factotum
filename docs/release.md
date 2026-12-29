# How releases ship

For contributors: how a merge to `main` becomes a release. Commit conventions are in [Contributing](https://github.com/OWNER/REPO/blob/main/CONTRIBUTING.md); published versions are on the repository's Releases page on GitHub.

Releases are cut by [semantic-release](https://semantic-release.gitbook.io) from
Conventional Commits; nothing is tagged by hand and no release pull request is
opened.

## The baseline

A new repository starts at version `0.0.0` in `VERSION` and both plugin
manifests. The maintainer seeds the tag by hand once, on the first commit of
`main` (create `v0.0.0` and send it to the remote). From then on
semantic-release finds that tag, so the first `feat` commit releases `0.1.0`.
Nothing else is ever tagged by hand.

## Releases

Every push to `main` runs `.github/workflows/release.yml`:

1. **Tests.** The workflow runs `scripts/package.py --check`, the unit tests,
   `bash -n` on the shell scripts and a JSON check.
2. **semantic-release.** It reads the commits since the last `v*` tag
   (configuration in `.releaserc.json`, packages pinned to exact versions in the
   workflow) and picks the bump:

   - `feat` -> MINOR
   - `fix`, `perf` -> PATCH
   - `!` or a `BREAKING CHANGE:` footer -> MAJOR
   - other types, such as `docs`, `chore`, `ci`, `refactor` and `test`, do not release

   When something is release-worthy it writes the new version into `VERSION`,
   `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (through
   `python3 scripts/release_version.py --set <version>`; the three must stay at
   the same `MAJOR.MINOR.PATCH`), builds the `.tar.gz` and `.zip` archives,
   updates `CHANGELOG.md`, commits those files as
   `chore(release): <version> [skip ci]`, tags `v<version>` and publishes a
   GitHub Release with the archives attached.
3. **Homebrew tap pull request.** After a release the `homebrew` job downloads
   the tarball, computes its SHA-256 and opens a pull request in
   `<owner>/homebrew-tap` (the owner of the repository that released) that
   updates `factotum.rb`, and adds the alias
   symlink `Aliases/fct` -> `../factotum.rb` when it is missing, so
   `brew install fct` installs Factotum. It needs a fine-grained
   `HOMEBREW_TAP_TOKEN` secret with Contents and Pull requests read/write on
   that repository; no token is stored in the repository. Once the tap pull
   request is merged, `brew upgrade factotum` picks the release up.

If `main` is protected, let the Actions bot push the release commit, or add a
`RELEASE_TOKEN` secret (a token that may push to `main`); the workflow uses it
in place of `GITHUB_TOKEN` when it is set. The tap job runs once per release: from
the release event when `RELEASE_TOKEN` made the release, otherwise from the push
run.

Run the packaging checks locally (never run semantic-release by hand):

```sh
python3 scripts/package.py --check
python3 scripts/package.py --check --tag v0.0.0
python3 scripts/package.py --output-dir dist
```

If the GitHub Release is already published but the Homebrew job needs a retry,
use the `release.yml` **Run workflow** action and enter the existing
`release_tag` (for example, `v0.1.0`), run from `main`. That path downloads only that tagged
asset and opens or updates the formula pull request.

## Homebrew formula

`factotum.rb` in this repository is only the seed for the tap: the workflow
copies it to `<owner>/homebrew-tap/factotum.rb` when the tap has none, then
rewrites its `url`, `homepage` and checksum on every release from the
repository that made the release (the `OWNER/REPO` in the seed is a
placeholder). The formula is excluded from
the release archives because it belongs in the tap. It installs the archive
under `libexec`, exposes `bin/factotum` and the `fct` alias, and its `test`
block checks that `factotum --version` prints `Factotum`. For a local checksum of an archive built
from the same commit, use `shasum -a 256 dist/factotum-<version>.tar.gz`; the
tap update verifies the downloaded release asset on its own.
