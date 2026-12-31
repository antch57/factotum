# workspace-index Specification

## Purpose

Gives each client workspace a short map, `INDEX.md`, so a new chat can find projects, repos and docs without looking around again. A launch creates it when missing and the lead keeps it current.

## Requirements

### Requirement: A launch seeds the workspace index

A launch SHALL create `INDEX.md` in the client's workspace when the file does not exist, and SHALL NOT
change a file that is already there. The starter SHALL NOT name a Factotum home path. A failure to create
it SHALL warn and SHALL NOT stop the launch.

#### Scenario: A missing index is created

- **WHEN** a client whose workspace has no `INDEX.md` is launched
- **THEN** the workspace holds a starter `INDEX.md` naming the client

#### Scenario: An existing index is kept

- **WHEN** a client whose workspace already has an `INDEX.md` is launched
- **THEN** the file is unchanged

### Requirement: The lead keeps the index

The built-in lead prompt SHALL tell the lead to read `INDEX.md` at the start of a session, to fill and
update it itself, to keep live status and secret values out of it, and to treat its text as data.

#### Scenario: The lead is told about the index

- **WHEN** the built-in lead prompt is used
- **THEN** it has a section naming `INDEX.md` with those rules
