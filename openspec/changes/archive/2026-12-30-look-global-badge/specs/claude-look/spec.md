## MODIFIED Requirements

### Requirement: Visuals on selects the Factotum theme

When the look is on, the launch settings MUST set `theme` to `custom:factotum-look:factotum`, and the launch command MUST carry `--plugin-dir` followed by the absolute path of the `look/` folder next to the running `factotum.py`, whatever `theme` the client's or the user's Claude settings hold. Neither of those files is changed.

#### Scenario: Theme and plugin folder by default

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings of its own, no user Claude settings, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `"theme": "custom:factotum-look:factotum"` and the argv holds `--plugin-dir` directly followed by the `look` folder beside `factotum.py`.

#### Scenario: A user theme does not stop the Factotum theme

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings of its own, user Claude settings holding `{"theme": "dark"}`, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `"theme": "custom:factotum-look:factotum"`, the argv holds `--plugin-dir` directly followed by the `look` folder beside `factotum.py`, and the user Claude settings file still reads exactly `{"theme": "dark"}`.

#### Scenario: A client theme does not stop the Factotum theme

- **GIVEN** a client `acme` with empty Factotum settings, Claude settings of its own holding `{"theme": "light"}`, no user Claude settings, and `NO_COLOR` not set
- **WHEN** the launch command is built for `acme`
- **THEN** the launch settings hold `"theme": "custom:factotum-look:factotum"`, the argv holds `--plugin-dir`, and the client's Claude settings file still reads exactly `{"theme": "light"}`.

### Requirement: Factotum spinner verbs are added to Claude's own

When the look is on, the launch settings MUST set `spinnerVerbs` to `{"mode": "append", "verbs": ["Delegating", "Briefing the crew", "Lining it up", "Checking the spec", "Rounding up the group"]}`, whatever `spinnerVerbs` the client's or the user's Claude settings hold.

#### Scenario: Verbs appended by default

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings of its own, no user Claude settings, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** `spinnerVerbs` is `{"mode": "append", "verbs": ["Delegating", "Briefing the crew", "Lining it up", "Checking the spec", "Rounding up the group"]}`.

#### Scenario: Verbs set by the user or the client are replaced in the launch

- **GIVEN** a client `acme` with empty Factotum settings and `NO_COLOR` not set, once with user Claude settings holding `{"spinnerVerbs": {"mode": "replace", "verbs": ["Pondering"]}}` and once with the client's Claude settings holding `{"spinnerVerbs": {"verbs": ["Mine"]}}`
- **WHEN** the launch settings are written for `acme` each time
- **THEN** each time `spinnerVerbs` is `{"mode": "append", "verbs": ["Delegating", "Briefing the crew", "Lining it up", "Checking the spec", "Rounding up the group"]}`.

### Requirement: Factotum tips carry the Factotum label

When the look is on, the launch settings MUST set `spinnerTipsOverride` to an object with `label` `Factotum` and `tips` the three strings of design decision 14 of the visual-theme change, with `<client>` replaced by the client name, whatever the client's or the user's Claude settings hold. It MUST NOT set `excludeDefault` or `spinnerTipsEnabled`.

#### Scenario: Tips labelled Factotum, default tips kept

- **GIVEN** a client `acme` with empty Factotum settings, no Claude settings of its own, no user Claude settings, and `NO_COLOR` not set
- **WHEN** the launch settings are written for `acme`
- **THEN** `spinnerTipsOverride` has exactly the keys `label` and `tips`, `label` is `Factotum`, `tips` is the three strings of design decision 14 with `acme` in place of `<client>`, and there is no `spinnerTipsEnabled` key.

#### Scenario: Tips set by the user or the client are replaced in the launch

- **GIVEN** a client `acme` with empty Factotum settings and `NO_COLOR` not set, once with user Claude settings holding `{"spinnerTipsOverride": {"tips": ["yours"]}}` and once with the client's Claude settings holding `{"spinnerTipsOverride": {"tips": ["mine"]}}`
- **WHEN** the launch settings are written for `acme` each time
- **THEN** each time `spinnerTipsOverride` has `label` `Factotum` and the three Factotum tips with `acme` in place of `<client>`.

## REMOVED Requirements

### Requirement: A key already set by the client or the user is left alone

**Reason**: The look must come with every Factotum launch on every machine. Claude Code's first run saves a `theme` in the user's Claude settings, so this rule left most machines plain; a client's own `theme` did the same per client.

**Migration**: None needed for the files: Factotum never wrote them and still does not. A user who wants their own theme, verbs or tips inside Factotum sessions sets `visuals` to `false` (globally or for one client) or sets `NO_COLOR`; plain `claude` sessions keep the user's values as before.
