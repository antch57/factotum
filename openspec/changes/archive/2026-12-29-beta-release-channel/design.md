# Design

## Context

See proposal.md for the why. Today:

- `.releaserc.json` has `"branches": ["main"]`. semantic-release 24.2.9 runs from `release.yml` on every push to `main`, writes the version through `scripts/release_version.py --set`, builds archives with `scripts/package.py`, commits `VERSION`, both `.claude-plugin` manifests and `CHANGELOG.md` as `chore(release): <v> [skip ci]`, tags `v<v>` and publishes a GitHub Release.
- Every version check is strict `MAJOR.MINOR.PATCH`: `SEMVER` in `release_version.py`, `package.py` and `update_homebrew_formula.py`, the `grep -E` in `new_release_tag.sh`, and the `RELEASE_TAG` regex in the `homebrew` job. A beta release today would fail in `prepareCmd`.
- The `homebrew` job seeds `factotum.rb` and `Aliases/fct` into `<owner>/homebrew-tap` only when missing, rewrites url/sha256/homepage, and opens a PR on branch `factotum/v<version>`. The live tap holds `factotum.rb`, `Aliases/` and `README.md`.
- `ci.yml` runs on every `pull_request` (any base); its job `validate` is the check to require.
- The repository is public, with no rulesets and no classic branch protection today. `release.yml` already uses `secrets.RELEASE_TOKEN || secrets.GITHUB_TOKEN` and documents `RELEASE_TOKEN` for a protected `main`.
- `fix/tap-job-new-release-only` holds the same fixes already on `main`; it needs nothing from this change.
- Dependency: the separate baseline-test fix lands first (see proposal).

## Goals / Non-Goals

**Goals:** grouped feature releases through `beta` prereleases that leave `beta`'s history untouched; a Homebrew beta whose `factotum` and `fct` always run the same version, even with both formulas installed; automatic resync of `beta`; branch protection that does not block automation.

**Non-Goals:** a beta channel for the Claude plugin marketplace (it reads the default branch); `alpha`/`rc` channels; deciding whether stable keeps `CHANGELOG.md` (open question below); editing the live tap, secrets or rulesets from the build.

## Decisions

### 1. A `beta` prerelease branch in semantic-release

`"branches": ["main", {"name": "beta", "prerelease": true}]`, semantic-release's documented prerelease recipe: `beta` publishes `X.Y.Z-beta.N` on the `beta` channel as GitHub prereleases; merging `beta` into `main` publishes `X.Y.Z`. Alternatives: a non-prerelease `next` branch (no `-beta.N` versions); manual dispatch releases (loses automation).

### 2. Beta config derived in CI: tags and prereleases only

semantic-release has no per-branch plugin lists. `.releaserc.json` stays the single, committed, stable config. A new standard-library script `scripts/release_config.py` holds a pure function returning the config for a branch: `main` -> unchanged; `beta` -> the same minus `@semantic-release/changelog` and `@semantic-release/git`; anything else -> error. In the `release` job a step guarded by `if: github.ref == 'refs/heads/beta'` runs `python3 scripts/release_config.py --branch beta --output .releaserc.json` in the throwaway CI checkout before semantic-release.

On `beta`, `prepareCmd` still sets the version in the working tree before packaging, so the archive carries `0.2.0-beta.N`, but nothing is committed: the tag points at the merged commit and `beta`'s files keep the last stable version. Promotion to `main` therefore never conflicts on `VERSION` or `CHANGELOG.md`.

Alternatives: a `release.config.cjs` branching on `GITHUB_REF_NAME` (works, but JS the Python suite cannot test, and `.releaserc.json` would have to go); a second committed beta JSON (drift between two copies).

### 3. Version format: `-beta.N` only

`(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(-beta\.(0|[1-9]\d*))?` in every check. Strict rather than full SemVer prerelease grammar, so an unplanned channel fails loudly. Error texts keep naming `vMAJOR.MINOR.PATCH` and add `[-beta.N]`.

### 4. `factotum@beta` formula; `factotum` and `fct` always from one keg

A second seed `factotum@beta.rb` (class `FactotumATBeta`) with the same body as `factotum.rb`, including both `bin.install_symlink` lines. In each formula, `fct` is a link to that same keg's `libexec/bin/factotum`, never to the other formula.

**What Homebrew does with both formulas.** Homebrew links a keg's `bin` links into the prefix all together or not at all (`brew link`/`brew unlink` act on the whole keg). So whichever formula is linked provides both `factotum` and `fct`, and they cannot split across formulas or versions.

- The two formulas declare `conflicts_with` each other. Homebrew checks only the formula being installed, so the conflict goes in both directions.
- With `factotum` installed and linked, `brew install <owner>/tap/factotum@beta` stops before installing. Homebrew says the formulas conflict and to run `brew unlink factotum` first. The same happens the other way round.
- Both can stay installed side by side, with exactly one linked. To install the beta alongside stable: `brew unlink factotum && brew install <owner>/tap/factotum@beta`. To switch back: `brew unlink factotum@beta && brew link factotum`. To switch to the beta again: `brew unlink factotum && brew link factotum@beta`.
- No race: the linked keg wins, and only one can be linked. `brew upgrade` keeps each keg's link state, so an upgraded unlinked keg stays unlinked.
- Without `conflicts_with`, the second install would still fail, at link time ("Could not symlink bin/factotum"). The keg would be installed but unlinked, and the message would be confusing. The declaration only gives the clear message up front.

Both `test do` blocks gain `assert_equal shell_output("#{bin}/factotum --version"), shell_output("#{bin}/fct --version")`, so `brew test` catches a missing or stale `fct`.

The tap alias `Aliases/fct` is a different thing: a formula name, so `brew install fct` means `brew install factotum`. It stays on stable. A beta alias (`fct@beta`) adds a name nobody asked for.

The job never re-seeds the live tap `factotum.rb`, so its conflict line and `fct` test need a one-time tap edit (maintainer's go).

Alternatives: beta `keg_only` with its own switch command. It was not needed, because linking already guarantees `factotum` == `fct`. It would also mean the beta is never on `PATH` without manual links. Also rejected: a `head "...", branch: "beta"` block (`brew install --HEAD`: an untagged branch tip, with no version or checksum), the name `factotum-beta` (`@` is Homebrew's convention for an alternate line), and a separate beta tap (more setup for no gain).

### 5. Channel routing lives in a tested script

`update_homebrew_formula.py` gains a pure function returning the formula targets for a version (beta -> `factotum@beta.rb`; stable -> `factotum.rb`, `factotum@beta.rb`) and a CLI flag printing them one per line. The workflow loops over that output to seed each missing target from the repo seed of the same name, update it and `git add` it. The alias step is unchanged. A stable release moving the beta formula means testers never trail stable; its tap PR touches two files.

### 6. Branch flow

- Feature and fix PRs target `beta` and are squash-merged (one Conventional Commit per PR).
- `beta` reaches `main` by a merge commit, never squash, so the analyzer sees each `feat`/`fix` and the `-beta.N` tags stay ancestors of `main`.
- Hotfix PRs may target `main` directly (merge commit) for a patch release.
- After the stable release, `sync-beta.yml` resyncs `beta` (decision 7).

### 7. Automatic resync: `sync-beta.yml` and `scripts/sync_beta.sh`

Trigger: `workflow_run` on workflow `Release`, `types: [completed]`, `branches: [main]`, plus `workflow_dispatch`. The job runs when dispatched, or when `github.event.workflow_run.conclusion == 'success'` and `github.event.workflow_run.event == 'push'` (skipping the tap-only `release` and retry runs). Unlike the `release` event, `workflow_run` fires even when the Release run used `GITHUB_TOKEN`. It runs after every successful main push run, whether or not it released. Syncing then is harmless, and it also covers hotfixes. Concurrency group `sync-beta`, no cancel.

Checkout uses `RELEASE_TOKEN || GITHUB_TOKEN`, `fetch-depth: 0`. `scripts/sync_beta.sh [remote]`:

1. Fetch `main` and `beta`. If there is no remote `beta`, print a notice and exit 0 (this change merges before `beta` exists).
2. Equal: print "in sync", exit 0.
3. `beta` is an ancestor of `main`: run `git push <remote> <main-sha>:refs/heads/beta` without force. Git refuses a non-fast-forward on its own, so a race fails safely: exit non-zero naming `beta`, no retry.
4. `main` is an ancestor of `beta` (normal while new betas are pending): exit 0.
5. Diverged (for example a hotfix on `main` while `beta` has new work): never force, never auto-merge. Open a PR with base `beta`, head `main`, title `chore(beta): sync main into beta`, and a body saying to merge with a merge commit; reuse an open one. Emit `::warning::`, exit 0.

The fast-forwarded head is usually the `chore(release): X.Y.Z [skip ci]` commit, so the push starts no beta release. If it is an ordinary commit, the beta Release run finds only commits already released as `vX.Y.Z` and publishes nothing.

The PR is opened with `RELEASE_TOKEN`: a PR made with `GITHUB_TOKEN` does not trigger `ci.yml`, so its required check would never report.

### 8. Branch rulesets for `main` and `beta`

These are repository rulesets, not classic protection, because rulesets carry a bypass list and allowed merge methods. The script is `branch-protection.sh` in this change folder. It takes `<owner>/<repo>` and is idempotent (it updates a ruleset with the same name, else creates one). Nobody runs it in this change.

| Rule | `main` | `beta` |
|---|---|---|
| Restrict deletion | yes | yes |
| Block force pushes (`non_fast_forward`) | yes | yes |
| Require PR, 0 approvals (solo maintainer cannot approve their own PR) | yes | yes |
| Allowed merge methods | `merge` only | `squash`, `merge` (merge only for the sync PR) |
| Required status check | `validate` | `validate` |
| Bypass | Repository admin role, mode `always` | same |

The bypass mechanism is `RELEASE_TOKEN`: a fine-grained PAT of the repository owner (admin) with Contents and Pull requests read/write on this repository. Pushes made with it bypass the rulesets: the stable release commit to `main` and the `beta` fast-forward. Tags are outside these branch rulesets, so beta and stable tags are unaffected.

Once the rulesets are on, `RELEASE_TOKEN` is required: with only `GITHUB_TOKEN`, the push of the stable release commit to `main` is rejected. The token also makes the release event fire, which already routes the tap job (the existing `pat` output).

Rejected: adding the GitHub Actions bot as a bypass actor (not reliably supported for personal repositories), and a dedicated GitHub App (more setup than one solo maintainer needs). Trade-off: the admin role can also push directly, which is acceptable for a solo repository.

### 9. Docs land last, in their own commit

One final task updates the docs in a single `docs(release): ...` commit. `docs` makes no release. It covers `docs/release.md` (channels, flow, sync, rulesets, `RELEASE_TOKEN`, and the beta formula), and replaces the stale `python3 scripts/package.py --check --tag v0.0.0` example with `--tag "v$(cat VERSION)"`. It also covers `docs/install.md` (beta install, the unlink/link switch, upgrade), the README install section, and `CONTRIBUTING.md` (feature PRs target `beta`). Doc tests ride in the same commit. The earlier tasks keep code and tests only, at the lead's request.

## Risks / Trade-offs

- [`RELEASE_TOKEN` missing or expired once rulesets are on] -> stable releases fail at the push, and the sync falls back to `GITHUB_TOKEN` and is rejected. Mitigation: the docs list it as required, and the failure names the push.
- [Squash-merging `beta` into `main`] -> prevented by the `main` ruleset (merge only).
- [Sync PR squash-merged into `beta`] -> breaks ancestry. Mitigation: the PR body and docs say merge commit; the ruleset cannot tell PRs apart.
- [A user runs `brew install --force` or `brew link --overwrite` with both formulas] -> Homebrew may overwrite some links. `brew link` still acts per keg, but `--overwrite` could leave mixed links. Mitigation: the docs give only the unlink/link commands; `brew test` checks `fct` matches `factotum`.
- [Homebrew misreads `0.2.0-beta.1` from the url] -> wrong `brew outdated` ordering. Mitigation: Homebrew treats `beta` as a prerelease token; if `brew audit` disagrees, add an explicit `version` line to the beta seed. Verifying needs a real tap install (maintainer's go).
- [Concurrent `main` and `beta` runs both touching `factotum@beta.rb` in tap PRs] -> one tap PR conflicts. Mitigation: re-run it with the existing `workflow_dispatch` retry.
- [`actor_id: 5` assumed to be the admin role] -> check the bypass list with `gh api repos/<repo>/rulesets/<id>` after applying.

## Migration Plan

1. The baseline-test fix merges to `main`.
2. This change merges to `main` (`build`/`ci`/`docs` commits: no release). `sync-beta.yml` runs and exits 0 because `beta` does not exist yet.
3. The maintainer, with each step needing their go: set `RELEASE_TOKEN`; create `beta` from `main`; run `branch-protection.sh <owner>/<repo>`; edit the live tap `factotum.rb` once.
4. The first `feat`/`fix` merged into `beta` publishes `X.Y.Z-beta.1` and opens the tap PR that seeds `factotum@beta.rb`. The maintainer merges it and checks the install.

Rollback: set `branches` back to `["main"]`, drop `beta` from the triggers, disable `sync-beta.yml`, and delete the rulesets if wanted.

## Open Questions

- Stable `CHANGELOG.md` is not decided here, and the answer does not change this change's specs or tasks. Dropping it would take:
  - remove `@semantic-release/changelog` from `.releaserc.json` and its pin from `release.yml`;
  - remove `CHANGELOG.md` from the git plugin's assets;
  - freeze `CHANGELOG.md` with a pointer to GitHub Releases, or delete it;
  - update `test_semantic_release_configuration_is_complete`, `test_release_workflow_tests_then_runs_pinned_semantic_release` and `docs/release.md`;
  - simplify `release_config.py`'s beta branch so it drops only the git plugin.

  The stable release commit would still carry `VERSION` and both manifests. That is a follow-up `ci(release)` change of about one task.
