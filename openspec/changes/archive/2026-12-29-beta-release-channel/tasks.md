# Tasks

Branch `ci/beta-release-channel` from current `main` after the separate baseline-test fix has merged. Tests first in every task: add or change the test in `tests/test_package.py`, watch it fail for the right reason, then change the code. One commit per task, types `build`/`ci`/`docs` only (merging must release nothing). See `brief.md`.

## 1. Accept beta versions in the release tooling

- [x] 1.1 Widen `SEMVER` in `scripts/release_version.py` and `scripts/package.py` to allow an optional `-beta.N` (no leading zeroes); `validate_tag`'s error still names `vMAJOR.MINOR.PATCH`. Tests: `update_metadata("0.2.0-beta.1")` on `_fixture` files reads back `0.2.0-beta.1`; `release_version.py --set` exits non-zero and changes nothing for `0.2.0-rc.1`, `0.2.0-beta`, `0.2.0-beta.01`, `0.2.0-alpha.1`; `package.validate_tag("v0.2.0-beta.1")` returns the version against a `0.2.0-beta.1` fixture; `1.2.3` still works. Verify with `python3 -m unittest tests.test_package`. Commit `build(release): accept beta prerelease versions`.
- [x] 1.2 Widen the tag filter in `scripts/new_release_tag.sh` to `vX.Y.Z` or `vX.Y.Z-beta.N`. Tests through `_new_release_tag`: a new `v0.2.0-beta.1` on `HEAD` is printed; `v0.2.0-beta.10` beats `v0.2.0-beta.9`; a new `v0.2.0-rc.1` prints nothing; existing `test_new_release_tag_*` still pass. Commit `build(release): detect new beta tags`.

## 2. Turn on the beta channel (tags and prereleases only)

- [x] 2.1 Add `scripts/release_config.py`: a pure function returning the config for `main` (unchanged) or `beta` (without `@semantic-release/changelog` and `@semantic-release/git`, other plugins and `prepareCmd` kept in order), refusing any other branch; CLI `--branch NAME --output PATH` that writes JSON with two-space indent and writes nothing on error. Tests cover the three cases plus the CLI error exit. Commit `ci(release): derive a tag-only config for beta`.
- [x] 2.2 Set `.releaserc.json` `branches` to `["main", {"name": "beta", "prerelease": true}]`; in `.github/workflows/release.yml` add `beta` under `on.push.branches` and, in the `release` job before "Run semantic-release", a step with `if: github.ref == 'refs/heads/beta'` running `python3 scripts/release_config.py --branch beta --output .releaserc.json`. Update `test_semantic_release_configuration_is_complete` and `test_release_workflow_tests_then_runs_pinned_semantic_release` and add a test for the guarded step. Verify with `python3 -m unittest tests.test_package` and the JSON-parse step. Commit `ci(release): publish beta prereleases from the beta branch`.

## 3. Homebrew beta formula and channel routing

- [x] 3.1 Add the seed `factotum@beta.rb` (class `FactotumATBeta`, same `depends_on`, caveats, `def install` with both `factotum` and `fct` links, and `test do`), declare `conflicts_with "factotum", because: ...` in it and `conflicts_with "factotum@beta", because: ...` in `factotum.rb`, add `assert_equal shell_output("#{bin}/factotum --version"), shell_output("#{bin}/fct --version")` to both test blocks, and add `factotum@beta.rb` to `ARCHIVE_EXCLUDED_FILES` in `scripts/package.py`. Tests: seeds match on dependencies, caveats, install and test blocks; each links both commands; each declares its conflict; both tests compare `fct` with `factotum`; neither seed is in the built tarball; no real owner name in the new seed. Commit `build(homebrew): add the factotum@beta formula seed`.
- [x] 3.2 In `scripts/update_homebrew_formula.py`, accept beta versions and add a pure function plus a CLI flag printing the formula targets (beta -> `factotum@beta.rb`; stable -> `factotum.rb` then `factotum@beta.rb`), keeping the `--formula` update path. Tests: targets for `0.2.0-beta.1` and `0.2.0`; `update_formula_text` on the beta seed with `0.2.0-beta.1` writes the `v0.2.0-beta.1/factotum-0.2.0-beta.1.tar.gz` url; invalid versions still raise. Commit `build(homebrew): route formula updates by channel`.
- [x] 3.3 In the `homebrew` job of `release.yml`: accept `vX.Y.Z-beta.N` in the `RELEASE_TAG` check (message still starts `release_tag must match vMAJOR.MINOR.PATCH`), loop over the targets to seed missing formulas from the repo seed of the same name, update each, and `git add` the targets plus `Aliases/fct`; the alias step still links `../factotum.rb`. Extend `test_release_workflow_taps_homebrew_with_bounded_backoff`; keep three `permissions:` blocks. Verify with `python3 -m unittest tests.test_package` and `bash -n` on a scratch copy of each changed `run:` block. Commit `ci(homebrew): tap beta and stable formulas by channel`.

## 4. Automatic beta resync

- [x] 4.1 Add `scripts/sync_beta.sh [remote]` per design decision 7 (missing beta, equal, behind -> plain push, ahead, diverged -> PR with base `beta` head `main` or reuse, rejected push -> non-zero, never force). Tests in `tests/test_package.py` use a local bare repo as the remote and a fake `gh` on `PATH` that records arguments and answers `pr list`; one test per spec scenario, plus a check that the script has no `--force`. Add the script to the `bash -n` lists in `release.yml` and `ci.yml` and update `test_old_release_flow_is_gone`'s expected `ci.yml` line. Commit `ci(release): add the beta sync script`.
- [x] 4.2 Add `.github/workflows/sync-beta.yml`: `workflow_run` on `Release`, `types: [completed]`, `branches: [main]`, plus `workflow_dispatch`; job guard `github.event_name == 'workflow_dispatch' || (github.event.workflow_run.conclusion == 'success' && github.event.workflow_run.event == 'push')`; concurrency `sync-beta`, `cancel-in-progress: false`; `permissions: contents: read`; checkout `fetch-depth: 0` with `token: ${{ secrets.RELEASE_TOKEN || secrets.GITHUB_TOKEN }}`; git identity as in `release.yml`; `GH_TOKEN` set to the same token; run `bash scripts/sync_beta.sh origin`. Text tests assert trigger, guard, token and the script call, and no owner name. Commit `ci(release): sync beta to main after each release run`.

## 5. Integration check

- [x] 5.1 Run the full suite, `python3 scripts/package.py --check`, `bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh scripts/new_release_tag.sh scripts/sync_beta.sh`, the JSON-parse step, and `python3 scripts/package.py --output-dir <scratch dir>`; all green, test count up from the baseline in `brief.md`.

## 6. Documentation (final, own commit)

- [x] 6.1 In one `docs(release): document the beta channel` commit update `docs/release.md` (two channels, `X.Y.Z-beta.N`, tag-only betas, feature PRs -> `beta` by squash, `beta` -> `main` by merge commit, hotfixes, `sync-beta.yml` and the diverged PR, the rulesets and the `RELEASE_TOKEN` bypass, the beta formula and routing; replace `python3 scripts/package.py --check --tag v0.0.0` with `--check --tag "v$(cat VERSION)"`), `docs/install.md` (beta install, `brew unlink factotum && brew link factotum@beta`, `brew unlink factotum@beta && brew link factotum`, upgrade, why `factotum` and `fct` always match), the README install section (name `factotum@beta`, link to install docs), and `CONTRIBUTING.md` (target `beta`; `main` takes promotions and hotfixes). Add the doc tests from the spec's docs requirement. Verify with the full suite, including `DocsSiteTest`.

## 7. Code review fixes

- [x] 7.1 Harden the workflows and scripts after review: `sync-beta.yml` job-level `contents: write` and `pull-requests: write`; a stable release updates `factotum@beta.rb` only when newer than the version in the beta formula (tested pure function in `update_homebrew_formula.py`); sync runs after any non-cancelled push-triggered Release run; `sync_beta.sh` ignores fork PRs; error and help texts say `vMAJOR.MINOR.PATCH[-beta.N]`. Commit `ci(release): harden the beta workflows after review`.
- [x] 7.2 Move `branch-protection.sh` into the repo as `scripts/branch-protection.sh` and harden it.
- [x] 7.3 Document the fixes (own `docs` commit), with branch protection made optional.

## Workflow follow-up

Each needs the maintainer's go; none is part of the build. Branch protection is skipped (single contributor), so the first two protection-related items are optional:
- Optional: set or refresh the `RELEASE_TOKEN` secret, only needed if rulesets are turned on (owner's fine-grained PAT, Contents and Pull requests read/write on this repository).
- Create the remote `beta` branch from `main`.
- Optional, off by default: apply the rulesets with `bash scripts/branch-protection.sh <owner>/<repo>`, then check bypass actors with `gh api repos/<owner>/<repo>/rulesets`.
- Edit the live `factotum.rb` in `<owner>/homebrew-tap` once: add `conflicts_with "factotum@beta"` and the `fct` assertion.
- Merge the first tap PR that seeds `factotum@beta.rb`; then check `brew install <owner>/tap/factotum@beta` (after `brew unlink factotum`), `factotum --version` and `fct --version`.
- Archive the change after review.
