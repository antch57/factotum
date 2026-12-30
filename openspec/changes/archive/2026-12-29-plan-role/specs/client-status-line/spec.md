## ADDED Requirements

### Requirement: The active change is the newest tasks.md

The status line MUST take the client's workspace from its resolved `workspace` setting and pick the active change from the files `<workspace>/projects/*/repos/*/openspec/changes/<change>/tasks.md`, skipping any `<change>` named `archive` and any `tasks.md` that is not a regular file. The active change MUST be the one whose `tasks.md` has the newest modification time. When there is none, there is no active change.

#### Scenario: Newest tasks.md wins

- **GIVEN** client `acme`'s workspace holds `projects/p/repos/r/openspec/changes/old-one/tasks.md` and `projects/p/repos/r/openspec/changes/new-one/tasks.md`, the second modified later
- **WHEN** the status line runs
- **THEN** its plan row starts `plan: new-one `.

#### Scenario: The archive folder is never active

- **GIVEN** client `acme`'s workspace holds only `projects/p/repos/r/openspec/changes/archive/tasks.md`
- **WHEN** the status line runs
- **THEN** its output has no row starting `plan:`.

### Requirement: The plan row shows progress and the next task

When there is an active change, the status line MUST print a row `plan: <change> <done>/<total> · next <number> <title>`, or `plan: <change> <done>/<total> · all done` when every box is done. A checkbox is a line matching `^\s*- \[\s*[xX ]?\s*\]`; it is done when the brackets hold `x` or `X`. A `tasks.md` with no boxes MUST give no plan row.

#### Scenario: Grouped tasks with a next step

- **GIVEN** the active change `plan-role`'s `tasks.md` holds `## 1. Role`, `- [x] 1.1 Write the test`, `- [ ] 1.2 Add the role file` and `- [ ] 1.3 Update docs`, client `acme` has no connectors, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nplan: plan-role 1/3 · next 1.2 Add the role file\n`.

#### Scenario: Flat tasks with an upper-case X

- **GIVEN** the active change `flat`'s `tasks.md` holds `- [X] 1. First` and `- [ ] 2. Second`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row is exactly `plan: flat 1/2 · next 2 Second`.

#### Scenario: Every box ticked

- **GIVEN** the active change `done-one`'s `tasks.md` holds `- [x] 1.1 A` and `- [x] 1.2 B`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row is exactly `plan: done-one 2/2 · all done`.

#### Scenario: No boxes, no row

- **GIVEN** the active change's `tasks.md` holds only `## 1. Notes` and plain text
- **WHEN** the status line runs
- **THEN** its output has no row starting `plan:`.

### Requirement: The next task's number and title

The next task MUST be the first box not done. `<number>` MUST be the first word after the box when that word is digits and dots, with a trailing dot dropped, and `<title>` the rest of the line. When the first word is not a number, the row MUST read `· next <title>`.

#### Scenario: Next task without a number

- **GIVEN** the active change `loose`'s `tasks.md` holds `- [ ] Write the test`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row is exactly `plan: loose 0/1 · next Write the test`.

### Requirement: The plan row sits last and left-aligned

The plan row MUST come after the connectors row, or right after the first row when there are no connectors. It MUST NOT be padded. When `COLUMNS` is a positive whole number and the row is longer than `COLUMNS - 4`, the row MUST be cut to `COLUMNS - 5` characters followed by `…`. The connectors row keeps its own alignment.

#### Scenario: Third row under connectors

- **GIVEN** client `acme`'s only connector is `jira` with recent state `ok`, the active change `c`'s `tasks.md` holds `- [ ] 1 Go`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nconnectors: jira ok\nplan: c 0/1 · next 1 Go\n`.

#### Scenario: Cut to the terminal width

- **GIVEN** the active change `c`'s next task title is 100 characters long and `COLUMNS` is `40`
- **WHEN** the status line runs
- **THEN** its plan row is 36 characters long, starts `plan: c 0/1 · next `, and ends with `…`.

### Requirement: The plan row shows only clean text

The change name in the plan row MUST be cleaned like a connector name (characters outside `A-Z a-z 0-9 . _ -` become `-`) and cut to 40 characters. The task title MUST have, in order: terminal escape sequences removed, each run of whitespace turned into one space, every remaining character that is not printable removed, and the ends trimmed.

#### Scenario: Escape codes never reach the terminal

- **GIVEN** the active change's next task line is `- [ ] 1.1 Fix \x1b[31mred\x1b[0m\tthing\x07` (with a real escape, tab and bell character), and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** its plan row ends exactly `· next 1.1 Fix red thing`
- **AND** its output contains no escape (`\x1b`) or bell (`\x07`) character.

### Requirement: The plan row never breaks the status line

Reading the plan MUST NOT start any process, MUST NOT write any file, MUST NOT keep a cache, and MUST NOT add a setting: `status_line` stays the one switch for the whole bar. Any error while resolving the workspace or reading `tasks.md` (including a settings error or an unreadable file) MUST drop the plan row only, and the status line MUST still print its other rows and exit 0.

#### Scenario: Settings error keeps the first row

- **GIVEN** client `acme`'s Factotum settings file is not valid JSON and it has no connectors
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\n` and exits 0.

#### Scenario: Unreadable tasks.md drops only the plan row

- **GIVEN** the active change's `tasks.md` cannot be read (for example its mode is `000`) and client `acme` has no connectors
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\n` and exits 0.

#### Scenario: No process for the plan row

- **GIVEN** client `acme` has no connectors and an active change with an unticked box
- **WHEN** the status line runs
- **THEN** it prints a plan row and starts no subprocess.

#### Scenario: Status line off hides the plan row

- **GIVEN** client `acme`'s Factotum settings are `{"status_line": false}` and it has an active change
- **WHEN** the launch settings for `acme` are written
- **THEN** they have no `statusLine` key, so no plan row is shown.
