## MODIFIED Requirements

### Requirement: Formula updates point at the tagged release archive

Updating a formula to a version MUST rewrite its `url` to `https://github.com/<repo>/releases/download/v<version>/factotum-<version>.tar.gz`, its `sha256` and its `homepage`, for stable and beta versions alike.

#### Scenario: A beta version rewrites the beta seed

- **WHEN** a formula whose url and homepage point at `https://github.com/old/factotum` at `v0.0.0` is updated to `0.2.0-beta.1` with a valid checksum for `acme/factotum`
- **THEN** its url is `https://github.com/acme/factotum/releases/download/v0.2.0-beta.1/factotum-0.2.0-beta.1.tar.gz`
- **AND** its homepage is `https://github.com/acme/factotum`, its sha256 is the given checksum, and `old/factotum` no longer appears.

### Requirement: The channel flow and beta install are documented

The release docs MUST describe the flow feature branch -> `beta` -> `main`, the merge-commit promotion, the automatic resync of `beta`, and the branch rulesets with their `RELEASE_TOKEN` bypass, and MUST NOT show a hard-coded `--tag v0.0.0` check. The install docs and README MUST give the beta install and the unlink/link switch between formulas.

#### Scenario: Release docs describe promotion, resync and rulesets

- **WHEN** `docs/release.md` is read
- **THEN** it names the `beta` branch, the `X.Y.Z-beta.N` version form, the merge-commit promotion to `main`, `sync-beta.yml`, and that `RELEASE_TOKEN` is only needed once the rulesets are on
- **AND** it names the beta formula `factotum-beta` and does not contain `factotum@beta`.

#### Scenario: The tag check example follows VERSION

- **WHEN** `docs/release.md` is read
- **THEN** it does not contain `--check --tag v0.0.0`
- **AND** it contains `--check --tag "v$(cat VERSION)"`.

#### Scenario: Install docs give the beta install and the switch

- **WHEN** `docs/install.md` is read
- **THEN** it contains `brew install antch57/tap/factotum-beta`
- **AND** it contains `brew unlink factotum && brew link factotum-beta` and `brew unlink factotum-beta && brew link factotum`
- **AND** it does not contain `factotum@beta`.

#### Scenario: README names the beta formula

- **WHEN** the README install section is read
- **THEN** it contains `factotum-beta` and links to the install docs for switching
- **AND** it does not contain `factotum@beta`.

## ADDED Requirements

### Requirement: The release workflow names the tap literally

The release workflow MUST name the Homebrew tap as `antch57/homebrew-tap` and MUST NOT derive it from `github.repository_owner`.

#### Scenario: The tap is written out

- **WHEN** `.github/workflows/release.yml` is read
- **THEN** it contains `antch57/homebrew-tap` and does not contain `github.repository_owner`.

### Requirement: The repository carries no one-off ruleset script

The repository MUST NOT carry `scripts/branch-protection.sh`, and no workflow, `Makefile` or release doc MUST name it. The branch rulesets live in the repository's GitHub settings; the release docs describe them without pointing at a script.

#### Scenario: The script and its references are gone

- **WHEN** the repository tree, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `Makefile` and `docs/release.md` are read
- **THEN** `scripts/branch-protection.sh` does not exist and none of those files contains `branch-protection`.
