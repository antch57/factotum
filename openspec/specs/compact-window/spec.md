# compact-window Specification

## Purpose

Keeps long lead sessions small by starting them with a 150k-token auto-compact window, while leaving the user's own choice of size in charge.

## Requirements

### Requirement: Launches default to a 150k auto-compact window

When neither the client's own Claude settings nor the user's Claude settings (`~/.claude/settings.json`) choose an auto-compact window, the launch command MUST contain `--autocompact 150k`. The launch settings file MUST NOT gain a window, because one there would block `/autocompact` during the session.

#### Scenario: No window chosen

- **GIVEN** a client `acme`, and no Claude settings that choose a window
- **WHEN** the launch command for `acme` is built
- **THEN** it contains `--autocompact` followed by `150k`
- **AND** the launch settings have no `autoCompactWindow` key.

### Requirement: A chosen window replaces the default

A settings file chooses a window when it has a top-level `autoCompactWindow`, or an `autoCompactWindow` for any model under `modelSettings` (where `/autocompact` saves it). `auto` counts as a choice. When either file chooses one, the launch command MUST NOT contain `--autocompact`.

#### Scenario: The client's file sets a window

- **GIVEN** client `acme`'s own Claude settings are `{"autoCompactWindow": 300000}`
- **WHEN** the launch command for `acme` is built
- **THEN** it does not contain `--autocompact`
- **AND** the launch settings have `autoCompactWindow` `300000`.

#### Scenario: The user's file sets a window

- **GIVEN** the user's Claude settings are `{"autoCompactWindow": 300000}`
- **WHEN** the launch command for `acme` is built
- **THEN** it does not contain `--autocompact`.

#### Scenario: The slash command saved a size

- **GIVEN** the user's Claude settings are `{"modelSettings": {"claude-opus-5-6": {"autoCompactWindow": 300000}}}`
- **WHEN** the launch command for `acme` is built
- **THEN** it does not contain `--autocompact`.

#### Scenario: The slash command saved auto

- **GIVEN** the user's Claude settings are `{"modelSettings": {"claude-opus-5-6": {"autoCompactWindow": "auto"}}}`
- **WHEN** the launch command for `acme` is built
- **THEN** it does not contain `--autocompact`.

#### Scenario: Unrelated or unreadable settings keep the default

- **GIVEN** the user's Claude settings are `{"modelSettings": {"claude-opus-5-6": {"effortLevel": "high"}}}`, or are not valid JSON
- **WHEN** the launch command for `acme` is built
- **THEN** it contains `--autocompact` followed by `150k`.
