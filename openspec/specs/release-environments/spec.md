# release-environments Specification

## Purpose

Shows what is live on each release channel by recording every published release
as a deployment to the channel's GitHub Environment (`beta` or `stable`), linked
to its GitHub Release, and limits which branch may deploy to each environment.

## Requirements

### Requirement: A published release is recorded in its channel's environment
When a push to `beta` or `main` publishes a new release tag, the Release workflow SHALL record one deployment: to the `beta` environment for a push to `beta`, and to the `stable` environment for a push to `main`.

#### Scenario: A beta release deploys to the beta environment
- **WHEN** a push to `beta` publishes the tag `v0.2.0-beta.1`
- **THEN** the Release run records one deployment to the `beta` environment

#### Scenario: A stable release deploys to the stable environment
- **WHEN** a push to `main` publishes the tag `v0.2.0`
- **THEN** the Release run records one deployment to the `stable` environment

### Requirement: The deployment links to the release it created
The deployment's environment URL SHALL be the GitHub Release page of the new tag, built from the run's server URL and repository, which for this repository is `https://github.com/antch57/factotum`.

#### Scenario: The environment URL opens the release page
- **WHEN** a Release run in `antch57/factotum` records a deployment for the tag `v0.2.0-beta.1`
- **THEN** the deployment's URL is `https://github.com/antch57/factotum/releases/tag/v0.2.0-beta.1`

#### Scenario: The workflow names no owner
- **WHEN** `.github/workflows/release.yml` is read
- **THEN** the `deployment` job's environment URL uses `github.server_url` and `github.repository`

### Requirement: Runs that publish nothing record no deployment
The Release workflow SHALL NOT record a deployment when no new release tag was published by the run, including pushes whose commits do not release and runs started by the `release` event or by `workflow_dispatch`.

#### Scenario: A push that releases nothing
- **WHEN** a push to `beta` contains only `docs`, `ci` or `chore` commits and semantic-release publishes no tag
- **THEN** the Release run records no deployment

#### Scenario: A Homebrew retry or release-event run
- **WHEN** the Release workflow runs from the `release` event or from `workflow_dispatch` with a `release_tag`
- **THEN** the run records no deployment, and the Homebrew job behaves as before

### Requirement: Only the deployment record uses an environment
Only the job that records the deployment SHALL declare an environment. The `test`, `release` and `homebrew` jobs and the Sync beta workflow SHALL declare none, and `RELEASE_TOKEN` and `HOMEBREW_TAP_TOKEN` SHALL stay repository secrets.

#### Scenario: One environment declaration in the Release workflow
- **WHEN** `.github/workflows/release.yml` is read
- **THEN** it declares `environment:` exactly once, in the deployment job, and that job declares no secrets and no `permissions:` block

#### Scenario: Sync beta needs no environment
- **WHEN** `.github/workflows/sync-beta.yml` is read
- **THEN** it declares no `environment:`

### Requirement: Each environment accepts deployments only from its own branch
The `beta` environment SHALL accept deployments only from the `beta` branch and the `stable` environment only from `main`, through custom deployment branch policies. Neither SHALL have required reviewers or a wait timer.

#### Scenario: Branch policies after setup
- **WHEN** the deployment branch policies of each environment are listed through the GitHub API
- **THEN** `beta` lists only the branch `beta` and `stable` lists only the branch `main`

#### Scenario: No approval gate
- **WHEN** the environments are read through the GitHub API
- **THEN** neither has a `required_reviewers` or `wait_timer` protection rule

### Requirement: The release docs describe the environments
`docs/release.md` SHALL explain the `beta` and `stable` environments, which job records a deployment and when, and give the one-time setup commands for `antch57/factotum`, with no owner or repository placeholder.

#### Scenario: Docs cover the environments
- **WHEN** `docs/release.md` is read
- **THEN** it has an Environments section that names `beta`, `stable`, the deployment branch policies and the `gh api` setup commands on `repos/antch57/factotum/environments/`, and it does not contain `<owner>`
