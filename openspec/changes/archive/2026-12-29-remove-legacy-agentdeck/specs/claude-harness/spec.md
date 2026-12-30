## MODIFIED Requirements

### Requirement: The head launches on Claude Code

The head of every client MUST start with the `claude` command. Factotum MUST NOT write Copilot agent files or touch a Copilot home.

#### Scenario: The launch command is Claude's

- **GIVEN** a client `acme` with a connector file
- **WHEN** the head command for `acme` is built
- **THEN** its first word is `claude`
- **AND** it contains `--agents`, `--settings`, `--mcp-config` and `--append-system-prompt`.

#### Scenario: No connector file, no --mcp-config

- **GIVEN** a client `acme` and no global or client connector file
- **WHEN** the head command for `acme` is built
- **THEN** its first word is `claude` and it does not contain `--mcp-config`.

#### Scenario: A retired harness command is not run

- **GIVEN** client `acme`'s settings file sets `"harness_command": "my-ai {prompt}"`
- **WHEN** the head command for `acme` is built
- **THEN** its first word is `claude` and it does not contain `my-ai`.

## REMOVED Requirements

### Requirement: The old Copilot hook file is removed

**Reason**: AgentDeck has been removed from every machine, so no AgentDeck Copilot hook file is left to clean up.

**Migration**: None. Anyone who still has `~/.copilot/hooks/agentdeck.json` can delete it by hand; Factotum never reads it.

### Requirement: The version comes from a root VERSION file

**Reason**: Replaced by the same requirement without the Copilot plugin files sentence and its scenario, which only guarded against re-adding AgentDeck-era files.

**Migration**: None. The VERSION rules are unchanged; see the ADDED requirement "The version lives in a root VERSION file".

## ADDED Requirements

### Requirement: The version lives in a root VERSION file

The package version MUST live in a root `VERSION` file: one line, `MAJOR.MINOR.PATCH`, then a newline. A Homebrew install (which copies `Dir["*"]`) and a checkout both carry it. `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` MUST carry the same version.

#### Scenario: VERSION matches the Claude plugin manifests

- **WHEN** the root `VERSION` file and the two `.claude-plugin` manifests are read
- **THEN** `VERSION` is one semantic version line
- **AND** it equals the `version` in `.claude-plugin/plugin.json` and in `.claude-plugin/marketplace.json`.

#### Scenario: The version prints from VERSION

- **WHEN** `factotum.py --version` runs
- **THEN** it prints `Factotum <version>`, where `<version>` is the content of `VERSION` without its newline.

#### Scenario: The release tooling uses the three version files

- **WHEN** the version-file lists of `scripts/package.py` and `scripts/release_version.py` are read
- **THEN** each names `VERSION`, `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, and none names a root `plugin.json` or `.github/plugin/marketplace.json`
- **AND** `python3 scripts/package.py --check` exits 0.

#### Scenario: A release bump rewrites VERSION

- **GIVEN** a temporary copy of the three version files at `0.1.0`, with `release_version.py`'s version-file list pointed at it
- **WHEN** its metadata update applies version `0.1.1`
- **THEN** `VERSION` reads `0.1.1` plus a newline, and both `.claude-plugin` manifests carry `0.1.1`.

#### Scenario: Version files that disagree are caught

- **GIVEN** `VERSION` says `9.9.9` while the `.claude-plugin` manifests say `0.8.2` (in a temporary copy)
- **WHEN** the package version check runs
- **THEN** it fails with a `version mismatch` error naming `VERSION`.

#### Scenario: The release archive carries VERSION

- **WHEN** `scripts/package.py` builds the release archives
- **THEN** both the tarball and the zip contain `factotum-<version>/VERSION`.
