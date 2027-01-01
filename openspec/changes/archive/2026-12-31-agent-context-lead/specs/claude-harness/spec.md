## REMOVED Requirements

### Requirement: The version lives in a root VERSION file

**Reason**: The Claude plugin is removed, so `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` no longer exist to carry the version.
**Migration**: Replaced by "The version lives only in the root VERSION file". Release tooling reads and writes `VERSION` alone.

## ADDED Requirements

### Requirement: The version lives only in the root VERSION file

The package version MUST live in a root `VERSION` file: one line, `MAJOR.MINOR.PATCH` or a `-beta.N` prerelease, then a newline. A Homebrew install (which copies `Dir["*"]`) and a checkout both carry it. The version-file lists of `scripts/package.py` and `scripts/release_version.py` MUST name only `VERSION`, and the semantic-release git assets MUST be `VERSION` and `CHANGELOG.md`.

#### Scenario: The version prints from VERSION

- **WHEN** `factotum.py --version` runs
- **THEN** it prints `Factotum <version>`, where `<version>` is the content of `VERSION` without its newline.

#### Scenario: The release tooling uses VERSION only

- **WHEN** the version-file lists of `scripts/package.py` and `scripts/release_version.py` are read
- **THEN** each is exactly `VERSION`
- **AND** `python3 scripts/package.py --check` exits 0.

#### Scenario: A release bump rewrites VERSION

- **GIVEN** a temporary `VERSION` at `0.1.0`, with `release_version.py`'s version-file list pointed at it
- **WHEN** its metadata update applies version `0.1.1`
- **THEN** `VERSION` reads `0.1.1` plus a newline.

#### Scenario: The release commit carries VERSION and the changelog

- **WHEN** `.releaserc.json` is read
- **THEN** the `@semantic-release/git` assets are exactly `VERSION` and `CHANGELOG.md`.

#### Scenario: The release archive carries VERSION

- **WHEN** `scripts/package.py` builds the release archives
- **THEN** both the tarball and the zip contain `factotum-<version>/VERSION`.

### Requirement: Factotum ships no Claude plugin

The repository SHALL NOT contain `.claude-plugin/`, `hooks/` or `skills/factotum/`. The guard SHALL be registered only by the launch settings hook. The `look/` theme plugin, loaded with `--plugin-dir`, SHALL stay.

#### Scenario: Plugin files are gone

- **WHEN** the tracked files are listed
- **THEN** none starts with `.claude-plugin/`, `hooks/` or `skills/factotum/`
- **AND** `look/.claude-plugin/plugin.json` is still tracked

#### Scenario: The launch hook is the only registration

- **WHEN** the launch settings for a client are written
- **THEN** `hooks.PreToolUse` holds one Factotum entry whose command runs `factotum.py` with `hook <client>`
