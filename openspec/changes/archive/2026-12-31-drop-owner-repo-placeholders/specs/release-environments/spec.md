## MODIFIED Requirements

### Requirement: The deployment links to the release it created
The deployment's environment URL SHALL be the GitHub Release page of the new tag, built from the run's server URL and repository, which for this repository is `https://github.com/antch57/factotum`.

#### Scenario: The environment URL opens the release page
- **WHEN** a Release run in `antch57/factotum` records a deployment for the tag `v0.2.0-beta.1`
- **THEN** the deployment's URL is `https://github.com/antch57/factotum/releases/tag/v0.2.0-beta.1`

#### Scenario: The workflow names no owner
- **WHEN** `.github/workflows/release.yml` is read
- **THEN** the `deployment` job's environment URL uses `github.server_url` and `github.repository`

### Requirement: The release docs describe the environments
`docs/release.md` SHALL explain the `beta` and `stable` environments, which job records a deployment and when, and give the one-time setup commands for `antch57/factotum`, with no owner or repository placeholder.

#### Scenario: Docs cover the environments
- **WHEN** `docs/release.md` is read
- **THEN** it has an Environments section that names `beta`, `stable`, the deployment branch policies and the `gh api` setup commands on `repos/antch57/factotum/environments/`, and it does not contain `<owner>`
