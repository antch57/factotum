# Spec Delta

## MODIFIED Requirements

### Requirement: The active change is the newest tasks.md

The status line MUST use the client's resolved `workspace`. When the client's focus names a change whose folder `projects/<p>/repos/<r>/openspec/changes/<c>/` exists and is not a symlink, that is the active change (no plan row if its `tasks.md` has no boxes). Otherwise the active change MUST be the `projects/*/repos/*/openspec/changes/<c>/tasks.md` with the newest modification time, skipping `<c>` named `archive` and non-regular files. With none, there is no active change.

#### Scenario: Newest tasks.md wins

- **GIVEN** client `acme`'s workspace holds `projects/p/repos/r/openspec/changes/old-one/tasks.md` and `projects/p/repos/r/openspec/changes/new-one/tasks.md`, the second modified later, and the client has no focus file
- **WHEN** the status line runs
- **THEN** its plan row starts `plan: new-one `.

#### Scenario: The archive folder is never active

- **GIVEN** client `acme`'s workspace holds only `projects/p/repos/r/openspec/changes/archive/tasks.md`
- **WHEN** the status line runs
- **THEN** its output has no row starting `plan:`.

#### Scenario: The focused change wins over a newer tasks.md

- **GIVEN** client `acme`'s workspace holds `projects/p/repos/r/openspec/changes/old-one/tasks.md` of `- [ ] 1 Old\n` and a later-modified `projects/p/repos/r/openspec/changes/new-one/tasks.md`, and its focus file names project `p`, repo `r`, change `old-one`
- **WHEN** the status line runs with `NO_COLOR=1`
- **THEN** its plan row is exactly `plan: old-one 0/1 · next 1 Old`.

#### Scenario: A focus without tasks shows no plan row

- **GIVEN** client `acme`'s focus file names project `p`, repo `r`, change `draft`, whose folder `projects/p/repos/r/openspec/changes/draft` exists with no `tasks.md`, and `projects/p/repos/r/openspec/changes/new-one/tasks.md` holds `- [ ] 1 Go\n`
- **WHEN** the status line runs
- **THEN** its output has no row starting `plan:`.

#### Scenario: A stale focus falls back to the newest tasks.md

- **GIVEN** client `acme`'s focus file names project `p`, repo `r`, change `gone`, which has no folder, and `projects/p/repos/r/openspec/changes/new-one/tasks.md` holds `- [ ] 1 Go\n`
- **WHEN** the status line runs
- **THEN** its plan row starts `plan: new-one `.

#### Scenario: The status line ignores a damaged focus file

- **GIVEN** client `acme`'s focus file holds `{"project": "..", "repo": "r", "change": "x"}` and `projects/p/repos/r/openspec/changes/new-one/tasks.md` holds `- [ ] 1 Go\n`
- **WHEN** the status line runs
- **THEN** its plan row starts `plan: new-one ` and nothing is written to stderr.
