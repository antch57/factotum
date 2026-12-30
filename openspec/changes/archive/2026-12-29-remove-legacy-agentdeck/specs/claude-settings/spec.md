## MODIFIED Requirements

### Requirement: The launch settings file is rebuilt at every launch

At every head launch Factotum MUST write `clients/<client>/state/claude-settings.json` from the client's `.claude/settings.json` (an empty object when missing). It MUST keep every user hook group, drop every group that runs `factotum.py` `hook`, then add its guard group once. It MUST drop `disableAllHooks`. The stored client file MUST NOT be rewritten.

#### Scenario: User hooks kept, Factotum hook added once

- **GIVEN** client `acme`'s `.claude/settings.json` has a user `PreToolUse` group with matcher `Bash`, a user `Stop` hook, and an old group running `python3 /old/factotum.py hook acme`
- **WHEN** the head command for `acme` is built twice
- **THEN** the launch settings' `PreToolUse` is the user group followed by one Factotum guard group, `Stop` is unchanged, and the output contains no `/old/factotum.py`
- **AND** the client's `.claude/settings.json` is unchanged.

#### Scenario: Hooks cannot be switched off

- **GIVEN** client `acme`'s `.claude/settings.json` sets `"disableAllHooks": true`
- **WHEN** the head command for `acme` is built
- **THEN** the launch settings file has no `disableAllHooks` key.
