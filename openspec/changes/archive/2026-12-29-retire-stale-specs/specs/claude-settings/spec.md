# Spec Delta

## ADDED Requirements

### Requirement: The launch settings file is rebuilt at every launch

At every head launch Factotum MUST write `clients/<client>/state/claude-settings.json` from the client's `.claude/settings.json` (an empty object when missing). It MUST keep every user hook group, drop every group that runs `factotum.py` or `agentdeck.py` `hook`, then add its guard group once. It MUST drop `disableAllHooks`. The stored client file MUST NOT be rewritten.

#### Scenario: User hooks kept, Factotum hook added once

- **GIVEN** client `acme`'s `.claude/settings.json` has a user `PreToolUse` group with matcher `Bash`, a user `Stop` hook, and an old group running `python3 /old/agentdeck.py hook acme`
- **WHEN** the head command for `acme` is built twice
- **THEN** the launch settings' `PreToolUse` is the user group followed by one Factotum guard group, `Stop` is unchanged, and the output contains no `/old/agentdeck.py`
- **AND** the client's `.claude/settings.json` is unchanged.

#### Scenario: Hooks cannot be switched off

- **GIVEN** client `acme`'s `.claude/settings.json` sets `"disableAllHooks": true`
- **WHEN** the head command for `acme` is built
- **THEN** the launch settings file has no `disableAllHooks` key.

### Requirement: Launch settings deny edits to Factotum's settings files

The launch settings MUST add `Edit(...)` and `Write(...)` deny rules for every Factotum settings file under the Factotum home folder, keep the user's other deny rules, and remove `defaultMode` when it is `bypassPermissions`.

#### Scenario: Deny rules added once

- **GIVEN** client `acme`'s `.claude/settings.json` has `permissions.deny` of `["Bash(rm *)"]` and `defaultMode` `bypassPermissions`
- **WHEN** the head command for `acme` is built twice
- **THEN** `permissions.deny` is `Bash(rm *)` followed by one `Edit(/<factotum home>/**/<settings file>)` rule and one matching `Write(...)` rule
- **AND** `permissions` has no `defaultMode`.

### Requirement: The launch settings file is private

The launch settings file MUST be written with mode 0600 in a `state` folder with mode 0700.

#### Scenario: File and folder modes

- **GIVEN** a client `acme`
- **WHEN** the head command for `acme` is built
- **THEN** `clients/acme/state/claude-settings.json` has mode 0600 and `clients/acme/state` has mode 0700.

### Requirement: Malformed Claude settings stop the launch with one line

When the client's `.claude/settings.json` is not valid JSON, is not an object, has `hooks` that do not map each event to a list, or has `permissions` that is not an object with a `deny` list, the launch MUST stop with exit code 1 and one stderr line naming the file, without a traceback.

#### Scenario: Wrong-typed hooks

- **GIVEN** client `acme`'s `.claude/settings.json` sets `"hooks": []`, and a stub `claude` first on `PATH` that reports a supported version
- **WHEN** `factotum.py acme` runs
- **THEN** it exits 1, stderr has one line naming the file and saying hooks must map each event to a list, and stderr has no `Traceback`.

### Requirement: Launch settings carry one Factotum guard hook

The launch settings file MUST hold Factotum's guard as exactly one `PreToolUse` group in Claude Code's nested format: `{"matcher": "*", "hooks": [{"type": "command", "command": "python3 <factotum script> hook <client>", "timeout": 5, "onFailure": "block"}]}`, with the script path shell-quoted. Factotum MUST add no hook for any other event.

#### Scenario: One guard group

- **GIVEN** a client `acme` with no `.claude/settings.json`
- **WHEN** the head command for `acme` is built
- **THEN** the launch settings file's `hooks` has only the key `PreToolUse`, holding one group with matcher `*`
- **AND** that group's single entry has `type` `command`, a command ending `hook acme`, `timeout` 5 and `onFailure` `block`.

### Requirement: The guard hook path survives a Homebrew upgrade

When Factotum runs from a versioned Homebrew path `<prefix>/Cellar/<formula>/<version>/<rest>`, for any formula (such as `factotum` or `factotum-beta`), and `<prefix>/opt/<formula>/<rest>` resolves to the same file, every script path Factotum writes into the launch settings and prompts MUST use the `opt` path. Otherwise the resolved path MUST be used unchanged. The launch settings file is rewritten at every launch, so none keeps a stale versioned path.

#### Scenario: Cellar path maps to opt

- **GIVEN** a temp prefix with `Cellar/factotum/9.9.9/libexec/factotum.py` and `opt/factotum` symlinked to `../Cellar/factotum/9.9.9`
- **WHEN** the stable script path for that Cellar path is computed
- **THEN** it is `<prefix>/opt/factotum/libexec/factotum.py`.

#### Scenario: The beta formula maps too

- **GIVEN** a temp prefix with `Cellar/factotum-beta/9.9.9/libexec/factotum.py` and `opt/factotum-beta` symlinked to `../Cellar/factotum-beta/9.9.9`
- **WHEN** the stable script path for that Cellar path is computed
- **THEN** it is `<prefix>/opt/factotum-beta/libexec/factotum.py`.

#### Scenario: Non-Homebrew path unchanged

- **GIVEN** a checkout path such as `<tmp>/factotum/factotum.py`, or a Cellar path with no matching `opt` link
- **WHEN** the stable script path is computed
- **THEN** it is the resolved input path.

## MODIFIED Requirements

### Requirement: Generated settings load in Claude Code

A launch settings file produced by Factotum MUST load in the real Claude Code CLI (the minimum version Factotum checks) without a settings error.

#### Scenario: Manual check with the claude CLI

- **GIVEN** a launch settings file generated for a scratch client
- **WHEN** `claude --settings <file> -p "reply with ok"` is run
- **THEN** the output contains no settings validation error (such as "Hook matcher 'hooks' must be an array of hook entries" or a "settings did not load" notice).

## REMOVED Requirements

### Requirement: New Claude profiles omit Write permission rules
**Reason**: `init_client` and its generated allow rules are gone; `client --new` writes no `.claude/settings.json` at all.
**Migration**: The deny rules Factotum adds are specified in "Launch settings deny edits to Factotum's settings files".

### Requirement: Factotum hooks and command rule are regenerated at every Claude launch
**Reason**: `launch_settings`, `profile_hooks` and the `Bash(python3 <factotum.py> *)` rule are gone.
**Migration**: See "The launch settings file is rebuilt at every launch".

### Requirement: Fresh and restart launch when nothing is running
**Reason**: Factotum no longer uses tmux and has no `restart` command; `factotum <client> fresh` starts a new Claude Code session directly.
**Migration**: None.

### Requirement: Generated Claude hooks use Claude Code's format
**Reason**: Factotum no longer writes six hook events, the active flags or profile hooks; the launch settings carry a single PreToolUse guard group.
**Migration**: See "Launch settings carry one Factotum guard hook".

### Requirement: Generated paths survive a Homebrew upgrade
**Reason**: The only generated Factotum path left is the guard hook command; permission rules, prompts and self-edit roots no longer carry it.
**Migration**: See "The guard hook path survives a Homebrew upgrade".
