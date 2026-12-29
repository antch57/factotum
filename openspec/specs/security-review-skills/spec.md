# security-review-skills Specification

## Purpose

Gives the security group a small, capped set of pinned, security-specific review skills and local scans that ship as Factotum's defaults, keeps skill bodies out of its context until a task needs them, and keeps third-party skill content from reaching an agent unless it matches the reviewed version.

## Requirements

### Requirement: Only the security group is told to use the security review skills

The built-in `security` agent's prompt SHALL name the `security-review` and `sharp-edges` skills. No other built-in agent's prompt SHALL name either.

#### Scenario: The security prompt names both skills

- **GIVEN** a temporary home with no client role overrides
- **WHEN** the agents JSON is built for client `acme`
- **THEN** the `security` prompt contains `security-review` and `sharp-edges`.

#### Scenario: No other group is told to use them

- **GIVEN** a temporary home with no client role overrides
- **WHEN** the agents JSON is built for client `acme`
- **THEN** the prompts of `build`, `design`, `docs`, `research`, `review` and `triage` contain neither `security-review` nor `sharp-edges`.

### Requirement: The security skills section stays within its cap

The `## Skills and scans` section of the built-in security role SHALL have at most 150 words and SHALL name at most 3 skills, counting each `{skill:` reference and the built-in `security-review`.

#### Scenario: Section within the word cap

- **WHEN** the `## Skills and scans` section of `sub_agents/security.md` is read, up to the next `## ` heading
- **THEN** it has at most 150 whitespace-separated words.

#### Scenario: At most three skills named

- **WHEN** the same section is read
- **THEN** the number of `{skill:` references, plus one if it contains `security-review`, is at most 3.

### Requirement: No skill body enters a prompt at launch

A rendered agent prompt SHALL contain only the path to a resolved skill's `SKILL.md`, never that file's content.

#### Scenario: Skill text stays on disk

- **GIVEN** a temporary cache holding `sharp-edges/1.0/skills/sharp-edges/SKILL.md` whose text is `BODY-MARKER-7f3a`
- **AND** a client role whose body holds `{skill:sharp-edges:sharp-edges@sha256-<D>}`, where `<D>` is that folder's digest
- **WHEN** the agents JSON is built for that client
- **THEN** that role's prompt names the `SKILL.md` path
- **AND** does not contain `BODY-MARKER-7f3a`.

### Requirement: Third-party skill references in the security role are content-pinned

Every `{skill:...}` reference in the built-in security role SHALL carry a `@sha256-` pin of 64 lowercase hex characters.

#### Scenario: Each skill reference in the security role has a pin

- **WHEN** `sub_agents/security.md` is read
- **THEN** it holds at least one `{skill:...}` reference
- **AND** each matches `{skill:<plugin>:<skill>@sha256-<64 lowercase hex>}`.

### Requirement: A pinned skill reference resolves only to matching content

When a role holds a pinned reference and the installed skill folder's digest equals the pin, the rendered prompt SHALL name that skill's `SKILL.md` path and SHALL keep no `{skill:` text.

#### Scenario: Matching content gives the path

- **GIVEN** a temporary `~/.claude/plugins` cache holding `sharp-edges/1.0/skills/sharp-edges/SKILL.md` and a reference file beside it
- **AND** a client role whose body holds `{skill:sharp-edges:sharp-edges@sha256-<D>}`, where `<D>` is the digest of that skill folder
- **WHEN** the agents JSON is built for that client
- **THEN** that role's prompt names the `SKILL.md` path
- **AND** contains no `{skill:`.

### Requirement: A pinned skill with changed content is refused

When the installed skill folder's digest differs from the pin, the rendered prompt SHALL NOT name the skill's path. It SHALL say that the installed skill is not the reviewed version and must not be used, and name the first 12 hex characters of the expected digest.

#### Scenario: One changed byte refuses the skill

- **GIVEN** the matching setup above, after which one byte of the reference file is changed
- **WHEN** the agents JSON is built for that client
- **THEN** that role's prompt does not contain the skill folder's path
- **AND** contains `not the reviewed version`
- **AND** contains the first 12 hex characters of the pinned digest.

#### Scenario: An added file refuses the skill

- **GIVEN** the matching setup above, after which a new file is added inside the skill folder
- **WHEN** the agents JSON is built for that client
- **THEN** that role's prompt does not contain the skill folder's path
- **AND** contains `not the reviewed version`.

### Requirement: A pinned skill that is not installed is reported missing

When no installed copy of a pinned skill is found, the rendered prompt SHALL say that the skill is not available, SHALL name `factotum setup` as the way to install it, and SHALL NOT name a path.

#### Scenario: Plugin absent

- **GIVEN** a temporary home with no `~/.claude/plugins` folder
- **AND** a client role whose body holds `{skill:sharp-edges:sharp-edges@sha256-<64 zeros>}`
- **WHEN** the agents JSON is built for that client
- **THEN** that role's prompt contains `not available here`
- **AND** contains `factotum setup`
- **AND** contains no `{skill:`.

### Requirement: Unpinned skill references are unchanged

A reference without a pin SHALL render as before: the `SKILL.md` path when the skill is installed, otherwise the not-available note.

#### Scenario: Superpowers reference still resolves without a pin

- **GIVEN** a temporary cache holding `market/superpowers/1.0/skills/brainstorming/SKILL.md`
- **WHEN** the agents JSON is built for client `acme`
- **THEN** the `design` prompt names that `SKILL.md` path
- **AND** contains no `{skill:`.

### Requirement: The security role states its usage rules

The `## Skills and scans` section of the built-in security role SHALL state its selection, read-only and scan rules in its own words. These are checked in review and in the live run, not by wording tests.

#### Scenario: A reviewer finds each rule in the section

- **GIVEN** the branch's `sub_agents/security.md`
- **WHEN** the reviewer reads its `## Skills and scans` section
- **THEN** it says to pick from the brief, two skills at most, never all, opening references only for the topic at hand
- **AND** it says a skill's file output goes into the report, its plugin sub-agents are not started, and a skill that is not available is reported while the group carries on
- **AND** it names `gitleaks` with `--redact` and `osv-scanner` only when the brief allows network access, runs a scanner only if already installed, never installs one, reports a missing one as not run, and reports only the summary
- **AND** the section stays within the cap.
