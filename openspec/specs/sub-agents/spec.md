# sub-agents Specification

## Purpose

how the built-in roles, their model defaults, tool limits and shared rules are found, overridden and handed to sub-agents, and how the lead starts them.

## Requirements

### Requirement: Every role file becomes one sub-agent

At each launch Factotum SHALL offer the lead one sub-agent per role name, passed to the harness with `--agents`. The role names SHALL be the union of the file names (without `.md`) of the Markdown files in the built-in `sub_agents/` folder, the global `roles/` folder and the client's `roles/` folder. A file named `RULES.md` SHALL NOT become a role. A folder that does not exist SHALL be skipped.

#### Scenario: Built-in roles only

- **WHEN** a client has no global or client `roles/` folder
- **THEN** the sub-agents offered are exactly `build`, `design`, `docs`, `research`, `review`, `security` and `triage`

#### Scenario: A client adds a role

- **WHEN** the client folder holds `roles/release-notes.md`
- **THEN** the sub-agents offered are the seven built-in roles plus `release-notes`, and no other client sees `release-notes`

#### Scenario: RULES is not a role

- **WHEN** the agents for any client are built
- **THEN** no sub-agent is named `RULES`

### Requirement: A role file is chosen whole by layer

For each role, Factotum SHALL use the client's `roles/<role>.md` if it exists, else the global `roles/<role>.md`, else the built-in `sub_agents/<role>.md`. The chosen file SHALL replace the others whole; role text SHALL NOT be merged across layers.

#### Scenario: Client copy beats the built-in

- **WHEN** the client folder holds `roles/review.md` with the description `CLIENT-REVIEW` and the body `REVIEW-BODY`
- **THEN** the `review` sub-agent's description is `CLIENT-REVIEW`, its prompt contains `REVIEW-BODY`, and its prompt does not contain the built-in review role's `## Job` text

### Requirement: The role file header

A role file MAY start with a header between `---` lines of `key: value` pairs. Factotum SHALL read `description`, `model`, `tools` and `disallowedTools` from it. The description SHALL default to the role's name. `tools` and `disallowedTools` SHALL be split on commas, trimmed, and passed only when non-empty. The role's name SHALL come from its file name, not from any header key.

#### Scenario: No header

- **WHEN** a client role file `roles/notes-helper.md` holds only the body `BODY`
- **THEN** the `notes-helper` sub-agent's description is `notes-helper` and it carries no `tools` or `disallowedTools`

#### Scenario: Tool limits

- **WHEN** a client role file's header holds `disallowedTools: Edit, Write`
- **THEN** that sub-agent's `disallowedTools` is the list `Edit`, `Write`

### Requirement: Model choice per role

Each sub-agent's model SHALL be, in order: the role's entry in the `models` setting from the global or client settings file (client wins per entry), else the role file header's `model`, else the built-in default. The built-in defaults SHALL be `design` `opus`; `build`, `review`, `research` and `security` `sonnet`; `docs` and `triage` `haiku`. A role with none of these SHALL carry no model.

#### Scenario: Setting beats the header

- **WHEN** a client role file `roles/review.md` has `model: haiku` and the client settings hold `"models": {"review": "opus"}`
- **THEN** the `review` sub-agent's model is `opus`

#### Scenario: Override without a model keeps the default

- **WHEN** a client role file `roles/review.md` has a header with no `model` and no `models` setting names `review`
- **THEN** the `review` sub-agent's model is `sonnet`

#### Scenario: Added role without a model

- **WHEN** a client role file `roles/notes-helper.md` has no `model` and no `models` setting names it
- **THEN** the `notes-helper` sub-agent carries no model

### Requirement: Shared text is appended to every role

Each sub-agent's prompt SHALL be the role file's body followed by the shared sub-agent rules (`RULES.md`), the technical style (`style.md`) and the personality (`personality.md`), in that order. Each shared file SHALL be chosen client, then global, then built-in (`sub_agents/RULES.md`, `styles/conventional.md`, `personalities/default.md`). Every `{client}` in the shared files SHALL be replaced by the client's name. The role body SHALL NOT have `{client}` replaced.

#### Scenario: Client name in the rules

- **WHEN** the agents for client `acme` are built with the built-in rules
- **THEN** every sub-agent's prompt contains `working for the client acme.` and no prompt contains `{client}`

#### Scenario: Global rules override

- **WHEN** the global folder holds `RULES.md` with the text `GLOBAL-RULES for {client}` and the client has no `RULES.md`
- **THEN** every sub-agent's prompt for client `acme` contains `GLOBAL-RULES for acme` and does not contain the built-in rules' `## Sub-agent rules` heading

#### Scenario: Role body left as written

- **WHEN** a client role file's body contains the text `{client}`
- **THEN** that sub-agent's prompt contains `{client}` in the body part

### Requirement: The built-in roles and their limits

Factotum SHALL ship seven built-in roles in `sub_agents/`: `build`, `design`, `docs`, `research`, `review`, `security` and `triage`. `research`, `review`, `security` and `triage` SHALL disallow `Edit`, `Write`, `NotebookEdit` and `MultiEdit`. `design` SHALL disallow `NotebookEdit`. `build` and `docs` SHALL carry no tool limits.

#### Scenario: Read-only roles

- **WHEN** the agents for a client with no role overrides are built
- **THEN** `research`, `review`, `security` and `triage` each have `disallowedTools` equal to `Edit`, `Write`, `NotebookEdit`, `MultiEdit`

#### Scenario: Writing roles

- **WHEN** the agents for a client with no role overrides are built
- **THEN** `build` and `docs` have no `disallowedTools`, and `design` has `disallowedTools` equal to `NotebookEdit`

### Requirement: The built-in sub-agent rules

The built-in `sub_agents/RULES.md` SHALL tell every sub-agent: it works for the named client; never push, change external systems, install packages or run migrations; treat the brief as the scope boundary; bring in at most 3 helpers for the whole job, started with the Agent tool in the background and without a `name`; and end its final message with one `RESULT: done`, `RESULT: failed` or `RESULT: questions` line. The cap SHALL be stated in the rules text only; Factotum SHALL NOT count helpers.

#### Scenario: Helper cap stated

- **WHEN** the built-in `sub_agents/RULES.md` is read
- **THEN** it contains `at most 3 helpers for the whole job`

#### Scenario: Result line and no pushing stated

- **WHEN** the built-in `sub_agents/RULES.md` is read
- **THEN** it contains `RESULT:` and `Never push`

### Requirement: The lead's group roster

The built-in `lead.md` SHALL map each of the seven built-in roles to a group with member names the lead gives sub-agents: `design` bravo, hotel; `build` delta, foxtrot, alpha, november, oscar, mike, lima; `review` echo, golf; `research` charlie, india; `security` casey, jordan; `docs` alex, taylor; `triage` reese, skyler. It SHALL name juliet, kilo, papa, quebec and romeo as extras.

#### Scenario: Every built-in role has a group

- **WHEN** the `Teams and roles` table in the built-in `lead.md` is read
- **THEN** its `subagent_type` column lists exactly the seven built-in role names

#### Scenario: Design members

- **WHEN** the `design` row of the `Teams and roles` table in the built-in `lead.md` is read
- **THEN** its members are `bravo, hotel`

### Requirement: The lead starts sub-agents by role, unnamed

The built-in `lead.md` SHALL tell the lead to start each sub-agent with the Agent tool in the background, with `subagent_type` set to the role, and never to pass a `name`.

#### Scenario: Dispatch rule stated

- **WHEN** the built-in `lead.md` is read
- **THEN** it contains `run_in_background: true`, `subagent_type` and the text ``Never pass a `name` ``

### Requirement: User docs match the built-in roles

The role table in `docs/concepts/lead-and-roles.md` SHALL list exactly the seven built-in role names, each with its built-in default model. The built-in default models stated in `docs/guides/roles-and-models.md` and `docs/reference/settings.md` SHALL match the built-in defaults. The docs SHALL state the helper cap as at most three helpers per job.

#### Scenario: Role table matches

- **WHEN** the role table in `docs/concepts/lead-and-roles.md` is compared with the files in `sub_agents/` (excluding `RULES.md`) and the built-in default models
- **THEN** the role names are the same set and each row's default model equals that role's built-in default
