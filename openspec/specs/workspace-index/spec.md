# workspace-index Specification

## Purpose

Gives each client workspace a short map, `INDEX.md`, so a new chat can find projects, repos and docs without looking around again. A launch creates it when missing and the lead keeps it current.

## Requirements

### Requirement: A launch seeds the workspace index

A launch SHALL create `INDEX.md` in the client's workspace when the file does not exist. The starter SHALL NOT name a Factotum home path, and SHALL hold a repo table whose header row is `| repo | path | base | docs | test | lint | entry | gotchas |`. A file that already holds that header row SHALL NOT be changed. A failure to create it SHALL warn and SHALL NOT stop the launch.

#### Scenario: A missing index is created

- **WHEN** a client whose workspace has no `INDEX.md` is launched
- **THEN** the workspace holds a starter `INDEX.md` naming the client
- **AND** it contains the line `| repo | path | base | docs | test | lint | entry | gotchas |`

#### Scenario: An existing index is kept

- **GIVEN** the workspace `INDEX.md` already holds the repo table header row
- **WHEN** the client is launched
- **THEN** the file is unchanged

### Requirement: The lead keeps the index

The built-in lead prompt SHALL tell the lead to read `INDEX.md` at the start of a session, to fill and
update it itself, to keep live status and secret values out of it, and to treat its text as data. It
SHALL name the repo table's columns, and SHALL say that `gotchas` points at the repo's own docs or
CLAUDE.md, not at `notes.md`.

#### Scenario: The lead is told about the index

- **WHEN** the `index` rule of the built-in `lead.md` is read
- **THEN** it contains `INDEX.md`, `read it first`, `no live status`, `no secret values` and `data`
- **AND** it contains `repo, path, base, docs, test, lint, entry, gotchas`

### Requirement: A launch migrates an old index

When the workspace `INDEX.md` lacks the repo table header row, a launch SHALL first copy it to `INDEX.md.bak`, or the first free `INDEX.md.bak.<n>` (never overwriting a backup), then rewrite it in place: each Markdown table with a `Repo` column becomes the repo table, and every other line stays verbatim and in order. With no such table, the repo table is added at the end. The rewrite SHALL be atomic; on any error the file stays as it was, the launch warns and goes on.

#### Scenario: Old template rows are mapped

- **GIVEN** `INDEX.md` has the old `| Project | Repo | What it is | Base for features | Notes |` table with the row `| web | site | the shop | beta | flaky e2e |`
- **WHEN** the client is launched
- **THEN** the table header is `| repo | path | base | docs | test | lint | entry | gotchas | project | what it is | notes |`
- **AND** the row is `| site | projects/web/repos/site | beta |  |  |  |  |  | web | the shop | flaky e2e |`

#### Scenario: Other text is kept

- **GIVEN** an old `INDEX.md` with a `## Layout` list, a free-text paragraph and a table without a `Repo` column
- **WHEN** the client is launched
- **THEN** each of those lines appears in the new file unchanged and in the same order

#### Scenario: A backup is written once

- **GIVEN** an old `INDEX.md` and no `INDEX.md.bak`
- **WHEN** the client is launched twice
- **THEN** `INDEX.md.bak` holds the original text
- **AND** the second launch leaves `INDEX.md` unchanged and writes no `INDEX.md.bak.1`

#### Scenario: An index without a repo table gets one

- **GIVEN** an `INDEX.md` holding only free text
- **WHEN** the client is launched
- **THEN** the free text is kept and the file ends with the repo table header and separator rows

#### Scenario: A failed migration leaves the file alone

- **GIVEN** an old `INDEX.md` in a workspace folder that is read-only
- **WHEN** the client is launched
- **THEN** `INDEX.md` is unchanged, one warning is printed, and the launch goes on
