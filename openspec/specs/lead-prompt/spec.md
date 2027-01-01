# lead-prompt Specification

## Purpose

States what goes into the lead's always-on prompt and what is loaded only on demand, so the lead carries its gates and thread rules in a small, rule-keyed form that works with no user instructions at all.

## Requirements

### Requirement: Notes and threads load whole

The lead prompt SHALL carry the client's `notes.md` and `threads.md` whole, with no line or byte cap and no cut notice. An absent `notes.md` SHALL still be left out, and an absent or empty `threads.md` SHALL keep its `No open threads yet` line.

#### Scenario: A long notes file is not cut

- **GIVEN** client `acme`'s `notes.md` holds 200 lines `N1` to `N200`
- **WHEN** the lead prompt for `acme` is built
- **THEN** it contains `N1` and `N200`
- **AND** it does not contain `was cut at`

#### Scenario: A long threads file is not cut

- **GIVEN** client `acme`'s `threads.md` holds 50 lines `T1` to `T50`
- **WHEN** the lead prompt for `acme` is built
- **THEN** it contains `T50`
- **AND** it does not contain `was cut at`

### Requirement: The built-in lead file is rule-keyed and small

The built-in `lead.md` SHALL be at most 6144 bytes. Apart from headings and the `Teams and roles` table, its rules SHALL be lines of the form `<key>: <value>`, where `<key>` is lowercase letters, digits, `.` and `-`, and each key appears once. It SHALL NOT mention a harness profile importing it.

#### Scenario: Size bound

- **WHEN** the built-in `lead.md` is read
- **THEN** its length is at most 6144 bytes

#### Scenario: Keys are unique

- **WHEN** the `<key>: <value>` lines of the built-in `lead.md` are parsed
- **THEN** no key appears twice
- **AND** the keys include `gate.approve`, `gate.review`, `gate.outward`, `gate.one-change`, `gate.self-review`, `size.big`, `size.small`, `flow`, `verify`, `index` and `personality.reach`

#### Scenario: No harness profile line

- **WHEN** the built-in `lead.md` is read
- **THEN** it does not contain `harness profile`

### Requirement: The hard gates stay in the lead prompt

The built-in `lead.md` SHALL state five gates inline: nothing is built before his approval; no push before both reviews are clear; outward actions only on his yes; one change at a time; never review your own work. The review gate SHALL also apply to small changes.

#### Scenario: Gate values

- **WHEN** the gate keys of the built-in `lead.md` are read
- **THEN** `gate.approve` contains `nothing is built`
- **AND** `gate.review` contains `review`, `security` and `parallel`
- **AND** `gate.outward` contains `his yes`
- **AND** `gate.one-change` contains `one change at a time`
- **AND** `gate.self-review` contains `never review`

### Requirement: OpenSpec is for big changes only

The built-in `lead.md` SHALL define a big change as one that changes behavior across more than one file or spec, adds a setting, command or file, or touches a security or trust boundary. Big changes SHALL use the OpenSpec flow. Other changes SHALL skip OpenSpec and keep tests first, docs when behavior changes, both reviews and his yes before a push.

#### Scenario: Threshold stated

- **WHEN** `size.big` in the built-in `lead.md` is read
- **THEN** it contains `more than one file or spec`, `setting, command or file` and `security or trust boundary`

#### Scenario: Small path keeps the gates

- **WHEN** `size.small` in the built-in `lead.md` is read
- **THEN** it contains `no OpenSpec`, `test first` and `gate.review`

### Requirement: The flow file is loaded on demand

Factotum SHALL ship a built-in `flow.md` holding the OpenSpec flow, finish, archive, go mode and change switching. It SHALL be chosen client, then global, then built-in. The lead prompt SHALL NOT carry its text. It SHALL carry one `flow:` line naming the chosen file's full path.

#### Scenario: Built-in flow path named

- **GIVEN** no client or global `flow.md`
- **WHEN** the lead prompt for `acme` is built
- **THEN** it contains a line starting `flow:` with the full path of the built-in `flow.md`
- **AND** it does not contain the `flow.md` heading `## Go mode`

#### Scenario: Client flow wins

- **GIVEN** client `acme` has its own `flow.md` and a global `flow.md` exists
- **WHEN** the lead prompt for `acme` is built
- **THEN** the `flow:` line names the client's `flow.md`

#### Scenario: The flow file can be edited

- **WHEN** `factotum client --edit acme flow` runs with a stub editor
- **THEN** the editor opens client `acme`'s `flow.md`, first copied from the built-in file

### Requirement: The lead verifies but does not do the work

The built-in `lead.md` SHALL let the lead make small verification reads and forbid it to research, draft or build. Examples of verification reads: a pull request's merge state, `tasks.md` ticks, a branch log.

#### Scenario: Verify rule

- **WHEN** `verify` in the built-in `lead.md` is read
- **THEN** it contains `gh pr view`, `tasks.md` and `never research, draft or build`
- **AND** the built-in `lead.md` does not contain `no reading code`

### Requirement: The built-in technical style stands alone

The built-in `styles/conventional.md` SHALL state the branch, commit, pull request and review rules without relying on any user instruction file. Feature branches start from the repo's base branch (beta), hotfixes from main.

#### Scenario: Base branch wording

- **WHEN** the built-in `styles/conventional.md` is read with whitespace collapsed
- **THEN** it contains `the repo's base branch`
- **AND** it contains `Conventional Commits`, `never amend` and `pull request`

### Requirement: The built-in personality is neutral

The built-in `personalities/default.md` SHALL hold at most 300 bytes before its `## Sub-agent names` section, in a neutral voice. Flavored voices SHALL come only from client or global `personality.md` files or the other built-in personality files.

#### Scenario: Neutral voice size

- **WHEN** the built-in `personalities/default.md` is read
- **THEN** the text before `## Sub-agent names` is at most 300 bytes
