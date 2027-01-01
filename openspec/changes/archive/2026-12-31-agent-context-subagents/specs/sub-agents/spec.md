## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: A personality without names keeps the default names

**Reason**: Sub-agents no longer get the personality, so the scenario "Sub-agents get the personality as written" no longer holds. The lead-side rule moves to "A voice-only personality keeps the default names in the lead".

**Migration**: None. Client and global personalities still reach the lead; they simply stop reaching sub-agents.

## ADDED Requirements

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
