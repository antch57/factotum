# claude-harness Specification

## Purpose

Factotum runs on Claude Code only. This capability covers how the head launches, how the `harness` setting is validated, which settings and flags are retired, and how the old Copilot hook file is cleaned up.

## Requirements

### Requirement: The harness setting names Claude Code

The `harness` setting and its `--harness` flag MUST stay in the settings schema, `--help`, `config` and the settings docs, with default `claude`. `claude` MUST be the only accepted value. Any other value MUST stop the command with `invalid harness <value> from <source>: expected claude` when the setting is resolved: at flag parsing for `--harness`, and when a command reads the setting from a file (`config`, `harness`, the head launch).

#### Scenario: The default is claude

- **GIVEN** a client `acme` and no file or flag that sets `harness`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 0 and the `harness` row shows `claude` with source `built-in`.

#### Scenario: claude is accepted from a flag

- **GIVEN** a client `acme`
- **WHEN** `factotum.py --harness claude config acme` runs
- **THEN** it exits 0 and the `harness` row shows `claude` with source `--harness`.

#### Scenario: Another harness from a flag is refused

- **GIVEN** a client `acme`
- **WHEN** `factotum.py --harness copilot config acme` runs
- **THEN** it exits 1
- **AND** stderr has the line `invalid harness copilot from --harness: expected claude` and no `Traceback`.

#### Scenario: Another harness from a settings file is refused

- **GIVEN** client `acme`'s profile sets `"harness": "copilot"`
- **WHEN** `factotum.py config acme` runs
- **THEN** it exits 1
- **AND** stderr has one line starting `invalid harness copilot from acme profile` and ending `expected claude`.

#### Scenario: The harness command prints the harness

- **GIVEN** a client `acme`
- **WHEN** `factotum.py harness acme` runs
- **THEN** it prints `claude` and exits 0.

### Requirement: The head launches on Claude Code

The head of every client MUST start with the `claude` command. Factotum MUST NOT write Copilot agent files or touch a Copilot home, except to remove its own old hook file (see "The old Copilot hook file is removed").

#### Scenario: The launch command is Claude's

- **GIVEN** a client `acme` with a profile and a prompt file
- **WHEN** the head command for `acme` is built
- **THEN** its first word is `claude`
- **AND** it contains `--agents`, `--settings`, `--mcp-config` and `--append-system-prompt`.

#### Scenario: A retired harness command is not run

- **GIVEN** client `acme`'s profile sets `"harness_command": "my-ai {prompt}"`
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

### Requirement: The old Copilot hook file is removed

`install.sh` (except with `--check`, and before its macOS check) and `uninstall.sh` MUST delete `<copilot home>/hooks/agentdeck.json` (`$COPILOT_HOME`, else `~/.copilot`) when it exists and is AgentDeck's: its text names both `agentdeck.py` and `hook-auto`. They MUST leave any other file alone, including an `agentdeck.json` that is not AgentDeck's and `agentdeck.json.disable`. A missing file is not an error.

#### Scenario: uninstall.sh removes AgentDeck's Copilot hook file

- **GIVEN** a temporary `HOME` with no launcher link, and `COPILOT_HOME/hooks/agentdeck.json` holding a command `python3 /x/agentdeck.py hook-auto --copilot`
- **WHEN** `bash uninstall.sh --prefix <temp bin>` runs
- **THEN** it exits 0, the file is gone, and stdout names the removed path.

#### Scenario: install.sh removes AgentDeck's Copilot hook file

- **GIVEN** the same AgentDeck hook file under a temporary `COPILOT_HOME`, a temporary `HOME`, and a stub `uname` first on `PATH` that prints `Linux` (so the run stops at the macOS check)
- **WHEN** `bash install.sh --no-notifier --prefix <temp bin>` runs
- **THEN** the file is gone, whatever the exit code, and stdout names the removed path.

#### Scenario: install.sh --check removes nothing

- **GIVEN** the same AgentDeck hook file and stub `uname`
- **WHEN** `bash install.sh --check --prefix <temp bin>` runs
- **THEN** the file is unchanged.

#### Scenario: A foreign hook file is kept

- **GIVEN** `COPILOT_HOME/hooks/agentdeck.json` holding `{"hooks": {}}`, and `COPILOT_HOME/hooks/agentdeck.json.disable` holding an AgentDeck hook command
- **WHEN** `bash uninstall.sh --prefix <temp bin>` runs
- **THEN** it exits 0 and both files are unchanged.

#### Scenario: No hook file is not an error

- **GIVEN** an empty temporary `COPILOT_HOME`
- **WHEN** `bash uninstall.sh --prefix <temp bin>` runs
- **THEN** it exits 0 and the `COPILOT_HOME` folder is still empty.

### Requirement: Hook payloads are read in Claude Code's shape

The hook MUST read Claude Code's snake_case payload fields (`hook_event_name`, `tool_name`, `tool_input`, `agent_id`, `agent_type`, `session_id`). It MUST NOT translate Copilot envelopes (`toolCalls`, `toolName`, `toolArgs`) or camelCase top-level keys.

#### Scenario: A Copilot envelope is not translated

- **GIVEN** a client `acme` with an empty event log
- **WHEN** `factotum.py hook acme` reads `{"hookEventName": "preToolUse", "toolName": "bash", "toolArgs": "{\"command\": \"pytest\"}", "sessionId": "s1"}`
- **THEN** it exits 0 and prints nothing
- **AND** the event log is still empty.

### Requirement: Sub-agent identity comes only from Claude's agent ids

A sub-agent MUST be identified only by the `agent_id` in the payload, or by an agent id nested in a tool response (such as the `Agent` tool's `agentId`). Factotum MUST NOT derive an agent from a session id or synthesize a `copilot-N` id. A `SubagentStart` or `SubagentStop` with no agent id MUST be ignored.

#### Scenario: An identifier-less start is ignored

- **GIVEN** a client `acme` with one `launch` event in its log
- **WHEN** `factotum.py hook acme` reads a `SubagentStart` payload with `hook_event_name`, `session_id` and `agent_type` `build` but no agent id anywhere in it
- **THEN** it prints nothing
- **AND** the event log still holds only the `launch` event.

#### Scenario: An identifier-less stop is ignored

- **GIVEN** a client `acme` whose only running sub-agent is `x1` (its `SubagentStart` with `agent_id` `x1` was handled)
- **WHEN** `factotum.py hook acme` reads a `SubagentStop` payload with `hook_event_name`, `session_id` and a `last_assistant_message`, but no agent id anywhere in it
- **THEN** it prints nothing
- **AND** no `stop` event is appended, and `x1`'s row is still running.

#### Scenario: A nested agent id in the Agent tool response is still read

- **GIVEN** a client `acme` whose head launched `subagent: delta / repo: api / change: c / task 1: a`
- **WHEN** `factotum.py hook acme` reads the head's `PostToolUse` for `Agent`, with no top-level `agent_id` and a `tool_response` holding `{"agentId": "x1"}`
- **THEN** a `bind` event with `agent` `x1` and an empty `parent` is appended.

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

### Requirement: The version comes from a root VERSION file

The package version MUST live in a root `VERSION` file: one line, `MAJOR.MINOR.PATCH`, then a newline. A Homebrew install (which copies `Dir["*"]`) and a checkout both carry it. `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` MUST carry the same version. The repository MUST NOT ship the Copilot plugin files.

#### Scenario: The Copilot plugin files are gone

- **WHEN** the repository's tracked files are listed
- **THEN** none of `plugin.json` (at the root), `hooks.json` (at the root), `.github/plugin/marketplace.json`, `agents/agentdeck.agent.md` and `docs/harnesses.md` is among them
- **AND** `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `hooks/hooks.json` are.

#### Scenario: VERSION matches the Claude plugin manifests

- **WHEN** the root `VERSION` file and the two `.claude-plugin` manifests are read
- **THEN** `VERSION` is one semantic version line
- **AND** it equals the `version` in `.claude-plugin/plugin.json` and in `.claude-plugin/marketplace.json`.

#### Scenario: The version prints from VERSION

- **WHEN** `factotum.py --version` runs
- **THEN** it prints `Factotum <version>`, where `<version>` is the content of `VERSION` without its newline.

#### Scenario: The release tooling uses the three version files

- **WHEN** the version-file lists of `scripts/package.py` and `scripts/release_version.py` and the `git add` line of `scripts/release_branch.sh` are read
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
