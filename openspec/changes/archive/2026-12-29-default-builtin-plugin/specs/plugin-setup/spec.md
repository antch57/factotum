## ADDED Requirements

### Requirement: A built-in Claude plugin is on in sessions by built-in default

Factotum's built-in `plugins` default SHALL set `cc-plugin-you-should-know@builtin` to `true`, and the generated launch settings SHALL map it to `true` in `enabledPlugins`, without the user editing any settings. Factotum SHALL write it only into the generated launch settings, never into the user's or the client's Claude settings files.

#### Scenario: The default shows as built-in

- **GIVEN** a client `acme` with no `plugins` in either settings file
- **WHEN** `factotum config acme` runs
- **THEN** it prints the row `plugins.cc-plugin-you-should-know@builtin` with value `true` and source `built-in`.

#### Scenario: The launch settings turn it on

- **GIVEN** a client `acme` with no `plugins` in either settings file
- **WHEN** the launch settings for `acme` are written
- **THEN** their `enabledPlugins` maps `cc-plugin-you-should-know@builtin` to `true`.

#### Scenario: The Claude settings files are left alone

- **GIVEN** a client `acme` whose `.claude/settings.json` holds `{"theme": "dark"}`
- **AND** a temporary home whose `.claude/settings.json` holds `{"theme": "dark"}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `enabledPlugins` maps `cc-plugin-you-should-know@builtin` to `true`
- **AND** both `.claude/settings.json` files still hold exactly `{"theme": "dark"}`.

### Requirement: The built-in plugin default is not changed by the star rule

A `"*"` entry in `plugins`, from the built-in default or from either settings file, SHALL NOT change the value of `cc-plugin-you-should-know@builtin`. Only an entry that names it SHALL change it.

#### Scenario: A star set to false leaves it on

- **GIVEN** the global settings set `plugins` to `{"*": false}`
- **AND** a client `acme` with no `plugins`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `enabledPlugins` maps `cc-plugin-you-should-know@builtin` to `true`.

### Requirement: The built-in plugin default can be overridden

A client's own Claude `enabledPlugins` entry for `cc-plugin-you-should-know@builtin` SHALL win over the built-in default, and a `plugins` entry for it in the global or client Factotum settings SHALL win over both.

#### Scenario: A Factotum setting turns it off

- **GIVEN** the client `acme` settings set `plugins` to `{"cc-plugin-you-should-know@builtin": false}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `enabledPlugins` maps `cc-plugin-you-should-know@builtin` to `false`.

#### Scenario: The client's own Claude choice beats the built-in default

- **GIVEN** a client `acme` with no `plugins` in either settings file
- **AND** its `.claude/settings.json` sets `enabledPlugins` to `{"cc-plugin-you-should-know@builtin": false}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `enabledPlugins` maps `cc-plugin-you-should-know@builtin` to `false`.

#### Scenario: A Factotum setting beats the client's own Claude choice

- **GIVEN** the global settings set `plugins` to `{"cc-plugin-you-should-know@builtin": true}`
- **AND** the client `acme` `.claude/settings.json` sets `enabledPlugins` to `{"cc-plugin-you-should-know@builtin": false}`
- **WHEN** the launch settings for `acme` are written
- **THEN** their `enabledPlugins` maps `cc-plugin-you-should-know@builtin` to `true`.
