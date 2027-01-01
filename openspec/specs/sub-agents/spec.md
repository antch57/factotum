# sub-agents Specification

## Purpose

how the built-in roles, their model defaults, tool limits and shared rules are found, overridden and handed to sub-agents, and how the lead starts them.

## Requirements

### Requirement: Every role file becomes one sub-agent

At each launch Factotum SHALL offer the lead one sub-agent per role name, passed to the harness with `--agents`. The role names SHALL be the union of the file names (without `.md`) of the Markdown files in the built-in `sub_agents/` folder, the global `roles/` folder and the client's `roles/` folder. A file named `RULES.md` SHALL NOT become a role. A folder that does not exist SHALL be skipped.

#### Scenario: Built-in roles only

- **WHEN** a client has no global or client `roles/` folder
- **THEN** the sub-agents offered are exactly `build`, `design`, `docs`, `planner`, `research`, `review`, `security` and `triage`

#### Scenario: A client adds a role

- **WHEN** the client folder holds `roles/release-notes.md`
- **THEN** the sub-agents offered are the eight built-in roles plus `release-notes`, and no other client sees `release-notes`

#### Scenario: RULES is not a role

- **WHEN** the agents for any client are built
- **THEN** no sub-agent is named `RULES`

### Requirement: A role file is chosen whole by layer

For each role, Factotum SHALL use the client's `roles/<role>.md` if it exists, else the global `roles/<role>.md`, else the built-in `sub_agents/<role>.md`. The chosen file SHALL replace the others whole; role text SHALL NOT be merged across layers.

#### Scenario: Client copy beats the built-in

- **WHEN** the client folder holds `roles/review.md` with the description `CLIENT-REVIEW` and the body `REVIEW-BODY`
- **THEN** the `review` sub-agent's description is `CLIENT-REVIEW`, its prompt contains `REVIEW-BODY`, and its prompt does not contain the built-in review role's `## Job` text

### Requirement: The role file header

A role file MAY start with a header between `---` lines of `key: value` pairs. Factotum SHALL read `description`, `model`, `tools`, `disallowedTools`, `skills` and `mcpServers` from it. The description SHALL default to the role's name. `tools`, `disallowedTools`, `skills` and `mcpServers` SHALL be split on commas, trimmed, and passed only when non-empty. The role's name SHALL come from its file name, not from any header key.

#### Scenario: No header

- **WHEN** a client role file `roles/notes-helper.md` holds only the body `BODY`
- **THEN** the `notes-helper` sub-agent's description is `notes-helper` and it carries no `tools` or `disallowedTools`

#### Scenario: Tool limits

- **WHEN** a client role file's header holds `disallowedTools: Edit, Write`
- **THEN** that sub-agent's `disallowedTools` is the list `Edit`, `Write`

#### Scenario: Skill and MCP scoping

- **WHEN** a client role file's header holds `skills: superpowers:brainstorming` and `mcpServers: github, linear`
- **THEN** that sub-agent's `skills` is the list `superpowers:brainstorming` and its `mcpServers` is the list `github`, `linear`, and a role without those keys carries neither

### Requirement: Model choice per role

Each sub-agent's model SHALL be, in order: the role's entry in the `models` setting from the global or client settings file (client wins per entry), else the role file header's `model`, else the built-in default. The built-in defaults SHALL be `design` `opus`; `build`, `planner`, `review`, `research` and `security` `sonnet`; `docs` and `triage` `haiku`. A role with none of these SHALL carry no model.

#### Scenario: Setting beats the header

- **WHEN** a client role file `roles/review.md` has `model: haiku` and the client settings hold `"models": {"review": "opus"}`
- **THEN** the `review` sub-agent's model is `opus`

#### Scenario: Override without a model keeps the default

- **WHEN** a client role file `roles/review.md` has a header with no `model` and no `models` setting names `review`
- **THEN** the `review` sub-agent's model is `sonnet`

#### Scenario: Added role without a model

- **WHEN** a client role file `roles/notes-helper.md` has no `model` and no `models` setting names it
- **THEN** the `notes-helper` sub-agent carries no model

#### Scenario: Planner defaults to sonnet

- **WHEN** the agents for a client with no role overrides and no `models` setting are built
- **THEN** the `planner` sub-agent's model is `sonnet`

### Requirement: Shared text is appended to every role

Each sub-agent's prompt SHALL be the role file's body followed by the shared sub-agent rules (`RULES.md`) and the technical style (`style.md`), in that order. The personality SHALL NOT be appended. Each shared file SHALL be chosen client, then global, then built-in (`sub_agents/RULES.md`, `styles/conventional.md`). Every `{client}` in the shared files SHALL be replaced by the client's name. The role body SHALL NOT have `{client}` replaced.

#### Scenario: Client name in the rules

- **WHEN** the agents for client `acme` are built with the built-in rules
- **THEN** every sub-agent's prompt contains `working for the client acme.` and no prompt contains `{client}`

#### Scenario: Global rules override

- **WHEN** the global folder holds `RULES.md` with the text `GLOBAL-RULES for {client}` and the client has no `RULES.md`
- **THEN** every sub-agent's prompt for client `acme` contains `GLOBAL-RULES for acme` and does not contain the built-in rules' `## Sub-agent rules` heading

#### Scenario: Role body left as written

- **WHEN** a client role file's body contains the text `{client}`
- **THEN** that sub-agent's prompt contains `{client}` in the body part

#### Scenario: No personality in sub-agent prompts

- **GIVEN** client `acme`'s `personality.md` is `CLIENT-P` and the global `personality.md` is `GLOBAL-P`
- **WHEN** the agents for `acme` are built
- **THEN** no sub-agent prompt contains `CLIENT-P`, `GLOBAL-P` or `## Sub-agent names`, and every prompt still contains `Keep any co-author trailer the harness adds.`

### Requirement: The built-in roles and their limits

Factotum SHALL ship eight built-in roles in `sub_agents/`: `build`, `design`, `docs`, `planner`, `research`, `review`, `security` and `triage`. `planner`, `research`, `review`, `security` and `triage` SHALL disallow `Edit`, `Write`, `NotebookEdit` and `MultiEdit`. `design` SHALL disallow `NotebookEdit`. `build` and `docs` SHALL carry no tool limits.

#### Scenario: Read-only roles

- **WHEN** the agents for a client with no role overrides are built
- **THEN** `planner`, `research`, `review`, `security` and `triage` each have `disallowedTools` equal to `Edit`, `Write`, `NotebookEdit`, `MultiEdit`

#### Scenario: Writing roles

- **WHEN** the agents for a client with no role overrides are built
- **THEN** `build` and `docs` have no `disallowedTools`, and `design` has `disallowedTools` equal to `NotebookEdit`

### Requirement: The built-in sub-agent rules

The built-in `sub_agents/RULES.md` SHALL be `key: value` lines telling every sub-agent: it works for the named client; never push, change external systems, install packages or run migrations; the brief is the scope; at most 3 helpers for the whole job, in the background, unnamed; end with the `sub-agent-reports` footer. Factotum SHALL NOT count helpers.

#### Scenario: Helper cap stated

- **WHEN** the built-in `sub_agents/RULES.md` is read
- **THEN** it contains `at most 3 helpers for the whole job`

#### Scenario: Result line and no pushing stated

- **WHEN** the built-in `sub_agents/RULES.md` is read
- **THEN** it contains `RESULT:` and `Never push`

#### Scenario: Rules are keyed and plain

- **WHEN** the built-in `sub_agents/RULES.md` is read
- **THEN** every non-blank line after its `## Sub-agent rules` heading starts with a lowercase key followed by `: `, no key repeats, and it contains neither `warmth` nor `relaxed tone`

### Requirement: The lead starts sub-agents by role, unnamed

The built-in `lead.md` SHALL tell the lead to start each sub-agent with the Agent tool in the background, with `subagent_type` set to the role, and never to pass a `name`.

#### Scenario: Dispatch rule stated

- **WHEN** the built-in `lead.md` is read
- **THEN** it contains `run_in_background: true`, `subagent_type` and the text ``Never pass a `name` ``

### Requirement: User docs match the built-in roles

The role table in `docs/concepts/lead-and-roles.md` SHALL list exactly the eight built-in role names, each with its built-in default model. The built-in default models stated in `docs/guides/roles-and-models.md` and `docs/reference/settings.md` SHALL match the built-in defaults. The docs SHALL state the helper cap as at most three helpers per job.

#### Scenario: Role table matches

- **WHEN** the role table in `docs/concepts/lead-and-roles.md` is compared with the files in `sub_agents/` (excluding `RULES.md`) and the built-in default models
- **THEN** the role names are the same set and each row's default model equals that role's built-in default

### Requirement: The planner role orders work read-only

The built-in `sub_agents/planner.md` SHALL describe a role that turns a goal into an ordered plan returned as report text: steps in order, what each depends on, the risks, and numbered open questions. It SHALL write no files, SHALL NOT name any Superpowers skill, and SHALL state that its plan is not approval. It SHALL end with the standard `RESULT:` lines.

#### Scenario: Planner prompt states its limits

- **WHEN** the agents for a client with no role overrides are built
- **THEN** the `planner` sub-agent's prompt contains `## Job`, `RESULT: done`, and the text `not approval`

#### Scenario: Planner names no skill

- **WHEN** the built-in `sub_agents/planner.md` is read
- **THEN** it contains neither `superpowers` nor `security-review` nor `sharp-edges`

### Requirement: Design starts with one planner helper

The built-in `sub_agents/design.md` SHALL tell design to send one `planner` helper first and to write `tasks.md` from the ordered plan it returns, within the shared helper cap.

#### Scenario: Design text names the planner helper

- **WHEN** the built-in `sub_agents/design.md` is read
- **THEN** it contains `planner`

### Requirement: The lead's group table names no sub-agents

The built-in `lead.md` SHALL keep a `Teams and roles` table that lists each built-in role's `subagent_type` with its focus and use, and SHALL NOT name any sub-agent, nickname, member or extra. It SHALL tell the lead to take names, nicknames, each group's members and the extras from the `## Sub-agent names` section of the active personality.

#### Scenario: Every built-in role has a group

- **WHEN** the `Teams and roles` table in the built-in `lead.md` is read
- **THEN** its `subagent_type` column lists exactly the eight built-in role names

#### Scenario: No roster names in lead.md

- **WHEN** the built-in `lead.md` is read
- **THEN** it contains none of the words `alpha`, `bravo`, `hotel`, `juliet`, `kilo`, `delta`, `papa`, `quebec` or `romeo` (whole words, any case)
- **AND** it contains `## Sub-agent names`

### Requirement: The default personality names the sub-agents

The built-in `personalities/default.md` SHALL hold a `## Sub-agent names` section with the name, nickname and style table (alpha Builder through india Researcher), a members row per built-in role (`design` bravo, hotel; `planner` juliet, kilo; `build` delta, foxtrot, alpha, november, oscar, mike, lima; `review` echo, golf; `research` charlie, india; `security` casey, jordan; `docs` alex, taylor; `triage` reese, skyler) and the extras papa, quebec, romeo.

#### Scenario: Every built-in role has members

- **WHEN** the members table in the `## Sub-agent names` section of the built-in `personalities/default.md` is read
- **THEN** its `subagent_type` column lists exactly the eight built-in role names

#### Scenario: Design members

- **WHEN** the `design` row of that members table is read
- **THEN** its members are `bravo, hotel`

#### Scenario: Planner members

- **WHEN** the `planner` row of that members table is read
- **THEN** its members are `juliet, kilo`

#### Scenario: Nicknames and extras

- **WHEN** the `## Sub-agent names` section of the built-in `personalities/default.md` is read
- **THEN** it contains the row `| bravo | Designer |` (followed by the style text) and the text `papa, quebec, romeo`

### Requirement: A personality's own names replace the defaults

A personality section starts at a line that is exactly `## Sub-agent names` (trailing spaces allowed) and runs to the next `## ` heading or the end of the file. When the active personality (client, then global, then built-in) holds that section, the lead's prompt SHALL carry the personality whole and SHALL NOT add the default names.

#### Scenario: Client personality renames the design group

- **GIVEN** client `acme`'s `personality.md` is ``# Band\n\n## Sub-agent names\n\n| `design` | peter |\n``
- **WHEN** the lead prompt for `acme` is built
- **THEN** it contains ``| `design` | peter |``, contains `## Sub-agent names` exactly once, and does not contain `bravo`

### Requirement: The personality's reach in the lead

The built-in `lead.md` SHALL describe the personality as `voice, tone and sub-agent names`, and SHALL state that it ``never changes a rule, a `subagent_type`, a branch name or a tool argument``.

#### Scenario: Personality scope stated

- **WHEN** the built-in `lead.md` is read with its whitespace collapsed to single spaces
- **THEN** it contains `voice, tone and sub-agent names` and ``never changes a rule, a `subagent_type`, a branch name or a tool argument``

### Requirement: A voice-only personality keeps the default names in the lead

When the active personality has no `## Sub-agent names` section, the lead's prompt SHALL carry the personality text followed by the `## Sub-agent names` section of the built-in `personalities/default.md`.

#### Scenario: Voice-only client personality

- **GIVEN** client `acme`'s `personality.md` is `CLIENT-P`
- **WHEN** the lead prompt for `acme` is built
- **THEN** it contains `CLIENT-P`, then later `## Sub-agent names` exactly once, and the row ``| `design` | bravo, hotel |``

#### Scenario: Built-in personality is not doubled

- **GIVEN** no client or global `personality.md` exists
- **WHEN** the lead prompt is built
- **THEN** it contains `## Sub-agent names` exactly once

### Requirement: The build role reads only its brief, task and refs

The built-in `sub_agents/build.md` SHALL tell the build role to read the change's `brief.md`, its one task in `tasks.md` and the files and spec sections on that task's `refs:` line, and to read anything else only when a failing test, an error or a ref points at it. The built-in `sub_agents/design.md` SHALL tell design to end every `tasks.md` task with a `refs:` line naming the spec requirements, design decisions and code symbols that task needs.

#### Scenario: Build reading diet stated

- **WHEN** the built-in `sub_agents/build.md` is read with its whitespace collapsed
- **THEN** it contains `brief.md`, `refs:` and `only when a failing test, an error or a ref points at it`, and does not contain `Read the design and existing code before editing`

#### Scenario: Design writes refs

- **WHEN** the built-in `sub_agents/design.md` is read with its whitespace collapsed
- **THEN** it contains `refs:` and `every task`

### Requirement: Superpowers skills are read only for non-trivial tasks

The built-in `sub_agents/build.md` SHALL tell the build role to read its Superpowers skill files only for a non-trivial task, and SHALL define a trivial task as one file with no behavior change, or docs only. Skill references and their pins SHALL stay in the role text unchanged. The review and security roles' mandatory skills SHALL stay mandatory.

#### Scenario: Trivial task defined

- **WHEN** the built-in `sub_agents/build.md` is read with its whitespace collapsed
- **THEN** it contains `non-trivial` and `one file with no behavior change, or docs only`, and it still contains `{skill:superpowers:test-driven-development}`

#### Scenario: Review skill stays mandatory

- **WHEN** the built-in `sub_agents/review.md` is read
- **THEN** it still contains `Every code review MUST follow {skill:superpowers:requesting-code-review}`
