## MODIFIED Requirements

### Requirement: Other calls pass silently

A call that is not outward, including reads, SHALL print nothing and exit 0. The guard SHALL run only as `factotum.py hook <client>`; there is no client-less mode.

#### Scenario: A read passes silently

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `gh pr view` reaches the guard
- **THEN** the guard prints nothing and exits 0.

## ADDED Requirements

### Requirement: There is no plugin guard command

`factotum.py hook-auto` SHALL NOT be a command, and `hook-auto` SHALL NOT be a reserved word. The usage text SHALL NOT mention it.

#### Scenario: hook-auto no longer runs the guard

- **WHEN** `factotum.py hook-auto` runs with a `Bash` payload naming a blocked owner on stdin
- **THEN** it prints no `permissionDecision` and exits non-zero

#### Scenario: The usage text drops it

- **WHEN** `factotum.py --help` runs
- **THEN** its output does not contain `hook-auto`
