## REMOVED Requirements

### Requirement: Protected settings files are denied

**Reason**: Matching the settings file name anywhere in the call text blocks harmless calls (a commit message, Write content or an Agent prompt that mentions the file) and teaches agents to talk around the file instead of leaving it alone.
**Migration**: Replaced by "Protected settings paths are denied", which resolves the paths a call touches.

## ADDED Requirements

### Requirement: Protected settings paths are denied

The guard SHALL deny a call whose file tool path (`file_path`, `notebook_path` or `path`) or `Bash` word or redirect target resolves, after `~` and `$HOME` expansion against the payload `cwd`, to a protected path under the Factotum home: the global or a client's Factotum settings file, a client's Claude settings or MCP file, or the global MCP file. A shell word it cannot resolve SHALL fall back to the name match. Other text SHALL not be scanned.

#### Scenario: Writing a client Claude settings file is denied

- **GIVEN** the guard runs as `hook acme`
- **WHEN** a `Bash` payload running `sed -i s/a/b/` on a client's `.claude/settings.json` inside the Factotum home reaches the guard
- **THEN** the guard prints a `deny` decision that says settings are changed by the user.

#### Scenario: Reading the global Factotum settings file is denied

- **WHEN** a `Read` payload whose `file_path` is the global Factotum settings file reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A redirect into a client MCP file is denied

- **WHEN** a `Bash` payload running `cp x` into a client's MCP file, written with `~`, reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A commit message naming the file passes

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `git commit -m` with a message that names the Factotum settings file reaches the guard
- **THEN** the guard prints nothing and exits 0.

#### Scenario: Write content naming the file passes

- **WHEN** a `Write` payload to a file outside the Factotum home whose `content` names the Factotum settings file reaches the guard
- **THEN** the guard prints nothing and exits 0.

#### Scenario: The user's own Claude settings pass

- **WHEN** a `Bash` payload running `cat ~/.claude/settings.json` reaches the guard
- **THEN** the guard prints nothing and exits 0.

### Requirement: Agent calls with a name are denied

With a client given, the guard SHALL deny an `Agent` or `Task` call whose `tool_input` has a non-empty `name`, saying that a named agent stays alive and that helpers are launched without a name.

#### Scenario: A named agent is denied

- **GIVEN** a client is given
- **WHEN** an `Agent` payload with `name` set to `helper` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: An unnamed agent passes

- **GIVEN** a client is given
- **WHEN** an `Agent` payload with no `name` and a valid brief header reaches the guard
- **THEN** the guard prints nothing and exits 0.

### Requirement: Role briefs need the header

With a client given, when an `Agent` or `Task` call's `subagent_type` is one of the client's role names, the first line of its `prompt` SHALL match `subagent: <name> / repo: <repo|-> / change: <change|-> / task[ <n>]: <text>`, or the guard SHALL deny it and show the expected form. Other agent types SHALL not be checked.

#### Scenario: A role brief without the header is denied

- **GIVEN** a client is given
- **WHEN** an `Agent` payload with `subagent_type` `build` and a prompt starting `fix the bug` reaches the guard
- **THEN** the guard prints a `deny` decision that shows the header form.

#### Scenario: A non-role agent is not checked

- **GIVEN** a client is given
- **WHEN** an `Agent` payload with `subagent_type` `Explore` and a prompt with no header reaches the guard
- **THEN** the guard prints nothing and exits 0.
