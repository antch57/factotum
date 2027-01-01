# claude-harness Specification

## Purpose

Factotum runs on Claude Code only. This capability covers how the head launches, how the `harness` setting is validated, which settings and flags are retired.

## Requirements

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

### Requirement: The Copilot entry points are gone

`factotum.py install-hooks` MUST NOT be a command. `install.sh` MUST NOT install a Copilot hook.

#### Scenario: install-hooks is not a command

- **GIVEN** `COPILOT_HOME` points at an empty temporary folder
- **WHEN** `factotum.py install-hooks` runs
- **THEN** it exits 1
- **AND** stderr has no `Traceback`
- **AND** the `COPILOT_HOME` folder is still empty.

#### Scenario: The installer installs no Copilot hook

- **WHEN** `install.sh` is read
- **THEN** it does not contain `install-hooks`, and it runs no `copilot` command.

### Requirement: Plugins resolve from Claude's plugin folder

Sub-agent plugin skills MUST be found under Claude's plugin folder (`~/.claude/plugins`) only. A Copilot plugin folder MUST NOT be searched.

#### Scenario: A skill reference points at Claude's copy

- **GIVEN** `superpowers` is installed both in a temporary `~/.claude/plugins` cache and in a temporary `COPILOT_HOME/installed-plugins`
- **WHEN** `{skill:superpowers:brainstorming}` is rendered for client `acme`
- **THEN** the text names the `SKILL.md` path under the Claude cache
- **AND** it names no path under `COPILOT_HOME`.

#### Scenario: A Copilot-only plugin is not found

- **GIVEN** `superpowers` is installed only in a temporary `COPILOT_HOME/installed-plugins`
- **WHEN** `{skill:superpowers:brainstorming}` is rendered for client `acme`
- **THEN** the text names no path under `COPILOT_HOME`.

### Requirement: The technical style names no harness trailer

The technical style in every role prompt MUST say to keep any co-author trailer the harness adds. It MUST NOT name a Copilot trailer.

#### Scenario: The role prompt has the plain trailer line

- **GIVEN** a client `acme`
- **WHEN** `acme`'s role prompt is built
- **THEN** it contains `Keep any co-author trailer the harness adds.`
- **AND** it does not contain `Co-authored-by: Copilot`.

### Requirement: Claude Code is the only harness

Factotum MUST always launch Claude Code and MUST offer no way to pick another harness: no `--harness` flag, no `harness` setting, no `harness` row in `config`, and no `harness` command. Neither `--help` nor the usage line MUST mention `--harness`.

#### Scenario: Help does not mention a harness flag

- **WHEN** `factotum.py --help` runs
- **THEN** it exits 0 and stdout does not contain `--harness`.

#### Scenario: Config shows no harness row

- **GIVEN** a client `acme` with no settings files
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and stdout has no row whose key is `harness`.

#### Scenario: There is no harness command

- **GIVEN** a client `acme`
- **WHEN** `factotum.py harness acme` runs
- **THEN** it prints the usage line to stderr and exits 2
- **AND** the usage line does not contain `--harness`.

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
