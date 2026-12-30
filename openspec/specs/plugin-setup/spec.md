# plugin-setup Specification

## Purpose

Ships the defaults for the Claude Code plugins Factotum's groups rely on, and gives the user one explicit, consent-gated `factotum setup` that checks those plugins and the OpenSpec CLI and installs only the missing plugins, so nobody has to assemble their own groups.

## Requirements

### Requirement: Relied-on plugins are off in sessions by built-in default

Factotum's built-in `plugins` default SHALL set `superpowers@claude-plugins-official` and `sharp-edges@trailofbits` to `false`, alongside `"*": false`, without the user editing any settings.

#### Scenario: The defaults show as built-in

- **GIVEN** a client `acme` with no `plugins` in either settings file
- **WHEN** `factotum config acme` runs
- **THEN** it prints rows `plugins.superpowers@claude-plugins-official` and `plugins.sharp-edges@trailofbits`, each with value `false` and source `built-in`.

#### Scenario: The defaults hold under a global star

- **GIVEN** both plugins are listed in a temporary `installed_plugins.json`
- **AND** the global settings set `plugins` to `{"*": true}`
- **WHEN** the client `acme` is launched with a stub `claude`
- **THEN** the launch settings' `enabledPlugins` maps both plugins to `false`.

#### Scenario: The user can still name one on

- **GIVEN** the same installed plugins
- **AND** the client settings set `plugins` to `{"sharp-edges@trailofbits": true}`
- **WHEN** the client `acme` is launched with a stub `claude`
- **THEN** the launch settings' `enabledPlugins` maps `sharp-edges@trailofbits` to `true`
- **AND** `superpowers@claude-plugins-official` to `false`.

### Requirement: A missing relied-on plugin points to setup

When a role's skill reference names a plugin Factotum relies on and no installed copy is found, the rendered note SHALL name `factotum setup`.

#### Scenario: Missing superpowers names setup

- **GIVEN** a temporary home with no `~/.claude/plugins` folder
- **WHEN** the agents JSON is built for client `acme`
- **THEN** the `design` prompt contains `not available here`
- **AND** contains `factotum setup`.

### Requirement: Setup reports every relied-on plugin and the OpenSpec CLI

`factotum setup` SHALL print one status line for each relied-on plugin (installed with its version, or missing) and one for the `openspec` CLI (its version, or missing with the install command).

#### Scenario: Everything present

- **GIVEN** both plugins are in `installed_plugins.json`, with versions
- **AND** an `openspec` stub on `PATH` that prints `2.4.1` for `--version`
- **WHEN** `factotum setup` runs
- **THEN** it prints a line naming `superpowers` with its version, a line naming `sharp-edges`, and a line naming `openspec 2.4.1`
- **AND** runs no `claude plugin` command and asks nothing.

#### Scenario: OpenSpec missing

- **GIVEN** no `openspec` on `PATH`
- **WHEN** `factotum setup` runs
- **THEN** it prints `openspec: not found`
- **AND** prints `npm install -g @fission-ai/openspec@latest`
- **AND** runs no `npm` command.

### Requirement: Setup never installs the OpenSpec CLI

`factotum setup` SHALL only print the OpenSpec install command. It SHALL NOT run `npm` or any other package manager.

#### Scenario: A yes for plugins does not install OpenSpec

- **GIVEN** `sharp-edges@trailofbits` and `openspec` are both missing, and stdin is a terminal
- **WHEN** `factotum setup` runs and the user answers `y`
- **THEN** the commands it runs are only `claude plugin` commands.

### Requirement: Setup installs missing plugins only after a yes on a terminal

`factotum setup` SHALL print the exact `claude plugin` commands it would run, SHALL run them only when stdin is a terminal and the user answers `y` or `yes`, and SHALL never change a settings file.

#### Scenario: No terminal installs nothing

- **GIVEN** `sharp-edges@trailofbits` is not installed
- **AND** stdin is not a terminal
- **WHEN** `factotum setup` runs
- **THEN** it prints `claude plugin install sharp-edges@trailofbits`
- **AND** runs no command
- **AND** exits 1 saying nothing was installed.

#### Scenario: A declined prompt installs nothing

- **GIVEN** `sharp-edges@trailofbits` is not installed and stdin is a terminal
- **WHEN** `factotum setup` runs and the user answers `n`
- **THEN** it runs no command
- **AND** exits 0 saying nothing was installed.

#### Scenario: A yes runs exactly the missing commands

- **GIVEN** the `claude-plugins-official` marketplace is known, `superpowers@claude-plugins-official` is not installed, the `trailofbits` marketplace is not known, and stdin is a terminal
- **WHEN** `factotum setup` runs and the user answers `y`
- **THEN** it runs, in order, `claude plugin marketplace add trailofbits/skills`, `claude plugin install superpowers@claude-plugins-official` and `claude plugin install sharp-edges@trailofbits`, each as an argument list
- **AND** runs no other command.

#### Scenario: Nothing missing runs nothing

- **GIVEN** both plugins are in `installed_plugins.json`
- **WHEN** `factotum setup` runs
- **THEN** it runs no `claude plugin` command and asks nothing.

### Requirement: Setup verifies pinned plugins against their pin

For each relied-on plugin with a pinned reference in a built-in role, `factotum setup` SHALL compare the installed skill folder's digest with the pin and report `verified` or `not the reviewed version`. A plugin without a pin SHALL be reported as installed with its version and commit, without a digest check.

#### Scenario: Matching copy is verified

- **GIVEN** an installed `sharp-edges` skill folder whose digest equals the built-in pin
- **WHEN** `factotum setup` runs
- **THEN** it prints `verified` on the `sharp-edges` line
- **AND** exits 0.

#### Scenario: Differing copy is reported and refused

- **GIVEN** an installed `sharp-edges` skill folder whose digest differs from the built-in pin
- **WHEN** `factotum setup` runs
- **THEN** it prints `not the reviewed version`
- **AND** exits 1.

#### Scenario: Superpowers is reported without a digest check

- **GIVEN** `superpowers@claude-plugins-official` is in `installed_plugins.json` with version `7.0.2` and a `gitCommitSha`
- **WHEN** `factotum setup` runs
- **THEN** its line names `7.0.2` and the first 7 characters of the commit
- **AND** contains neither `verified` nor `not the reviewed version`.

### Requirement: Setup is a reserved word

`setup` SHALL NOT be accepted as a client name.

#### Scenario: A client named setup is refused

- **WHEN** `factotum client --new setup` runs
- **THEN** it exits 1
- **AND** creates no client folder.

### Requirement: The design group stops when OpenSpec is missing

The built-in design role SHALL tell the agent that when `openspec` is not on `PATH`, it stops, writes no change folder by hand, and reports the install command and `factotum setup`.

#### Scenario: The role states the stop rule

- **WHEN** `sub_agents/design.md` is read
- **THEN** it says to stop when `openspec` is not on `PATH`
- **AND** it names `npm install -g @fission-ai/openspec@latest`
- **AND** it says not to hand-write a change folder.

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
