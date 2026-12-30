# claude-look Specification

## Purpose

How a Factotum launch dresses Claude Code itself when visuals are on: a purple and black custom theme shipped as a small theme-only plugin, Factotum spinner verbs and tips, and a session name for the tab title. Each piece steps aside when the client or the user already set it, and the one `visuals` switch (or `NO_COLOR`) turns every piece off.

## Requirements

### Requirement: A theme-only plugin ships the Factotum theme

The repository MUST contain a plugin folder `look/` with `look/.claude-plugin/plugin.json` holding `name` `factotum-look`, a `description`, no `version`, and `experimental.themes` set to `"./themes/"`, and a theme file `look/themes/factotum.json` with `name` `Factotum`, `base` `dark` and the `overrides` listed in design decision 13, every value a `#rrggbb` color. The folder MUST hold nothing else (no hooks, skills, agents or MCP servers).

#### Scenario: The theme file has the Factotum palette

- **GIVEN** the repository checkout
- **WHEN** `look/themes/factotum.json` is read as JSON
- **THEN** `name` is `Factotum`, `base` is `dark`, and `overrides` equals the token table of design decision 13, each value matching `^#[0-9a-f]{6}$`.

#### Scenario: The plugin manifest names the theme folder

- **GIVEN** the repository checkout
- **WHEN** `look/.claude-plugin/plugin.json` is read as JSON
- **THEN** `name` is `factotum-look`, `experimental.themes` is `"./themes/"`, there is no `version` key, and no `hooks`, `skills`, `agents`, `commands` or `mcpServers` key.

#### Scenario: The plugin folder holds only the theme

- **GIVEN** the repository checkout
- **WHEN** the files under `look/` are listed
- **THEN** they are exactly `look/.claude-plugin/plugin.json` and `look/themes/factotum.json`.

### Requirement: Visuals on selects the Factotum theme

When the look is on and neither the client's nor the user's Claude settings set `theme`, the launch settings MUST set `theme` to `custom:factotum-look:factotum`, and the launch command MUST carry `--plugin-dir` followed by the absolute path of the `look/` folder next to the running `factotum.py`.

#### Scenario: Theme and plugin folder by default

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings of its own, no user Claude settings, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `"theme": "custom:factotum-look:factotum"` and the argv holds `--plugin-dir` directly followed by the `look` folder beside `factotum.py`.

### Requirement: Factotum spinner verbs are added to Claude's own

When the look is on and neither the client's nor the user's Claude settings set `spinnerVerbs`, the launch settings MUST set `spinnerVerbs` to `{"mode": "append", "verbs": ["Delegating", "Briefing the crew", "Lining it up", "Checking the spec", "Rounding up the group"]}`.

#### Scenario: Verbs appended by default

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings of its own, no user Claude settings, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** `spinnerVerbs` is `{"mode": "append", "verbs": ["Delegating", "Briefing the crew", "Lining it up", "Checking the spec", "Rounding up the group"]}`.

### Requirement: Factotum tips carry the Factotum label

When the look is on and neither the client's nor the user's Claude settings set `spinnerTipsOverride`, the launch settings MUST set `spinnerTipsOverride` to an object with `label` `Factotum` and `tips` the three strings of design decision 14, with `<client>` replaced by the client name. It MUST NOT set `excludeDefault`, so Claude Code's own tips stay on, and it MUST NOT set `spinnerTipsEnabled`.

#### Scenario: Tips labelled Factotum, default tips kept

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings of its own, no user Claude settings, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** `spinnerTipsOverride` has exactly the keys `label` and `tips`, `label` is `Factotum`, `tips` is the three strings of design decision 14 with `acme` in place of `<client>`, and there is no `spinnerTipsEnabled` key.

### Requirement: The session is named for the client

When the look is on, the launch command MUST carry `--name factotum:<client>` (two arguments), with or without `--continue`.

#### Scenario: Name on a fresh launch

- **GIVEN** a client `acme` with empty Factotum settings and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme` with `fresh` true
- **THEN** the argv holds `--name` directly followed by `factotum:acme`.

#### Scenario: Name on a continued launch

- **GIVEN** a client `acme` with empty Factotum settings, a saved chat for its workspace, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme` with `fresh` false
- **THEN** the argv holds `--continue`, and `--name` directly followed by `factotum:acme`.

### Requirement: A key already set by the client or the user is left alone

Each of `theme`, `spinnerVerbs` and `spinnerTipsOverride` MUST be left out of what Factotum adds when the client's Claude settings (`<client folder>/.claude/settings.json`) or the user's Claude settings (`~/.claude/settings.json`) hold that key with a non-null value; a client value stays in the launch settings as it is. When `theme` is left alone, `--plugin-dir` MUST be left out too. An unreadable or non-object user file counts as not set.

#### Scenario: Client theme kept, no plugin folder

- **GIVEN** a client `acme` whose Claude settings hold `"theme": "light"`, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `"theme": "light"` and the argv has no `--plugin-dir`.

#### Scenario: User theme kept, no plugin folder

- **GIVEN** a client `acme` with no Claude settings of its own, user Claude settings holding `"theme": "dark"`, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings have no `theme` key and the argv has no `--plugin-dir`.

#### Scenario: User spinner verbs kept

- **GIVEN** a client `acme` with no Claude settings of its own, user Claude settings holding `"spinnerVerbs": {"mode": "replace", "verbs": ["Pondering"]}`, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** they have no `spinnerVerbs` key, and still hold `theme` and `spinnerTipsOverride`.

#### Scenario: Client tips kept

- **GIVEN** a client `acme` whose Claude settings hold `"spinnerTipsOverride": {"tips": ["mine"]}`, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** `spinnerTipsOverride` is `{"tips": ["mine"]}`.

#### Scenario: A null or unreadable user value does not step aside

- **GIVEN** a client `acme` with no Claude settings of its own, `NO_COLOR` not set, and user Claude settings that are, in turn, `{"theme": null}` and the text `not json`
- **WHEN** the launch settings are written for `acme` each time
- **THEN** each time they hold `"theme": "custom:factotum-look:factotum"`.

### Requirement: One switch turns the whole look off

When `visuals` resolves to `false`, or `NO_COLOR` is set to a non-empty value at launch, the launch MUST add none of the theme, `--plugin-dir`, `spinnerVerbs`, `spinnerTipsOverride` or `--name`, and the status line MUST show the plain look. An empty `NO_COLOR` counts as not set. There is no separate switch per piece. These pieces are read at launch, so a change applies at the next launch.

#### Scenario: Visuals false gives no theme and no plugin folder

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings have no `theme` key and the argv has no `--plugin-dir`.

#### Scenario: Visuals false gives no spinner verbs or tips

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** they have no `spinnerVerbs` and no `spinnerTipsOverride` key.

#### Scenario: Visuals false gives no session name

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}` and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the argv has no `--name`.

#### Scenario: Visuals false gives the plain status line

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no connectors, no active change, and `NO_COLOR` not set
- **WHEN** `factotum status-line acme` runs
- **THEN** it prints exactly `factotum: acme` and a newline.

#### Scenario: NO_COLOR turns every launch piece off

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings anywhere, and `NO_COLOR` set to `1`
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings have no `theme`, `spinnerVerbs` or `spinnerTipsOverride` key, and the argv has no `--plugin-dir` and no `--name`.

#### Scenario: An empty NO_COLOR keeps the look

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings anywhere, and `NO_COLOR` set to the empty string
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `theme`, `spinnerVerbs` and `spinnerTipsOverride`, and the argv holds `--plugin-dir` and `--name`.

#### Scenario: Client true beats global false

- **GIVEN** global Factotum settings holding `{"visuals": false}`, a client `acme` whose Factotum settings hold `{"visuals": true}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `theme` and the argv holds `--name`.

#### Scenario: The status line still works with the look off

- **GIVEN** a client `acme` whose Factotum settings hold `{"visuals": false}`, no Claude settings anywhere, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** they still hold Factotum's `statusLine` and its `PreToolUse` hook.
