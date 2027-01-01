# outward-guard Specification

## Purpose

The PreToolUse guard (`factotum.py hook <client>`) that backs up the instruction not to change anything outside the machine without the user's yes: it denies calls that reach a blocked owner or name a protected settings file, and for a launched client it refuses a sub-agent's outward call or makes the harness ask the user about the lead's.

## Requirements

### Requirement: Blocked owners are matched in the call text

The guard SHALL deny the call when the tool name plus the JSON of its `tool_input` contains any entry of `blocked_owners`, matched case-insensitively and also against the percent-decoded text. The entries SHALL be the union of the global settings file and, when a client is given, that client's settings file.

#### Scenario: A call naming a blocked owner is denied

- **GIVEN** `blocked_owners` lists `blockedco`
- **WHEN** a payload whose `tool_input` mentions `BlockedCo/repo` reaches the guard
- **THEN** the guard prints a `deny` decision naming the owner.

### Requirement: A blocked owner in the repository remote is denied

For a `Bash` call, the guard SHALL also deny when the `git remote -v` output of the repository holding the payload's `cwd` contains a blocked owner. A `cwd` outside a git repository SHALL add nothing.

#### Scenario: A repository remote naming a blocked owner is denied

- **GIVEN** `blocked_owners` lists `blockedco` and the `cwd` repository has a remote naming it
- **WHEN** a `Bash` payload that does not itself name the owner reaches the guard
- **THEN** the guard prints a `deny` decision naming the remote's owner.

### Requirement: Outward calls are denied for sub-agents and asked for the lead

When a client is given and the call is not denied for an owner, the guard SHALL check `mcp__` tools by name, and tool input with a string `command` by the shell command, for a change outside the machine or one that is hard to undo. A match SHALL be denied for a sub-agent (the payload has an `agent_id`), telling it to put the exact action in its report, and SHALL produce an `ask` decision for the lead (no `agent_id`).

#### Scenario: A sub-agent's push is denied

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `git push` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: The lead's push is asked

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `git push` with no `agent_id` reaches the guard
- **THEN** the guard prints an `ask` decision.

### Requirement: Other calls pass silently

A call that is not outward, including reads, SHALL print nothing and exit 0. The guard SHALL run only as `factotum.py hook <client>`; there is no client-less mode.

#### Scenario: A read passes silently

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `gh pr view` reaches the guard
- **THEN** the guard prints nothing and exits 0.

### Requirement: guard_allow lets named connector tools through

`guard_allow` SHALL be a list of connector tool names, each starting with `mcp__`, where `*` matches anything, taken from the global and the client settings files together. A connector tool matching an entry SHALL not be treated as outward, for the lead and for sub-agents. Shell commands SHALL not be listable.

#### Scenario: An allowed connector write passes

- **GIVEN** `guard_allow` lists `mcp__memory__save`
- **WHEN** a payload for the tool `mcp__memory__save` reaches the guard
- **THEN** the guard prints nothing and exits 0.

### Requirement: The guard fails closed

If the guard cannot do its job, it SHALL print a `deny` decision that gives the error and says not to retry. That includes an invalid client name, a settings file that cannot be read or has a wrongly typed `blocked_owners` or `guard_allow`, a payload that is not a JSON object, a `cwd` that is not a string, and a failing `git remote -v`. If the decision cannot be printed, the guard SHALL write the reason to stderr and exit 2.

#### Scenario: Invalid input is denied

- **WHEN** the guard receives a payload that is not valid JSON
- **THEN** it prints a `deny` decision whose reason starts with "the guard hit an error".

### Requirement: Factotum upgrades need the user

The guard SHALL treat a shell call whose program is `factotum`, `fct`, `factotum-beta` or `fct-beta`, or `python`/`python3` running a script named `factotum.py`, and whose first plain word is `upgrade` as outward, like `brew upgrade`: denied for a sub-agent and asked for the lead. Other factotum calls, such as ``fct --version``, SHALL keep passing silently.

#### Scenario: A sub-agent's fct upgrade is denied

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `fct upgrade --beta` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: The lead's factotum upgrade is asked

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `factotum upgrade` with no `agent_id` reaches the guard
- **THEN** the guard prints an `ask` decision.

#### Scenario: Other factotum calls still pass

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `fct --version` reaches the guard
- **THEN** the guard prints nothing and exits 0.

#### Scenario: A sub-agent's fct-beta upgrade is denied

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `fct-beta upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A sub-agent's factotum-beta upgrade is denied

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `factotum-beta upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A sub-agent's python3 factotum.py upgrade is denied

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -u /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

### Requirement: Python interpreter options do not hide a factotum upgrade

The guard SHALL find the script of a `python`, `python3`, `python3.N` or free-threaded (`python3t`, `python3.Nt`) call by Python's own option rules, so an interpreter option or its value never stands in for the script, and SHALL pass the words after the script, by position, to the same check as a direct `factotum.py` call. A `factotum.py upgrade` found this way is outward; other `factotum.py` calls keep passing silently.

#### Scenario: A warning option value is not read as the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -W ignore /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: An implementation option value is not read as the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -X dev /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A clustered valued option is not read as the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -BW ignore /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A flag that other tools treat as valued does not hide the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -R /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A free-threaded interpreter is recognized

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3.13t /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A script word repeated as an option value is sliced by position

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -X factotum.py factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A harmless factotum.py call behind interpreter options still passes

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -W ignore /opt/factotum/factotum.py --version` with an `agent_id` reaches the guard
- **THEN** the guard prints nothing and exits 0.

### Requirement: There is no plugin guard command

`factotum.py hook-auto` SHALL NOT be a command, and `hook-auto` SHALL NOT be a reserved word. The usage text SHALL NOT mention it.

#### Scenario: hook-auto no longer runs the guard

- **WHEN** `factotum.py hook-auto` runs with a `Bash` payload naming a blocked owner on stdin
- **THEN** it prints no `permissionDecision` and exits non-zero

#### Scenario: The usage text drops it

- **WHEN** `factotum.py --help` runs
- **THEN** its output does not contain `hook-auto`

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
