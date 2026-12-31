## ADDED Requirements

### Requirement: Python interpreter options do not hide a factotum upgrade

The guard SHALL find the script of a `python`, `python3`, `python3.N` or free-threaded (`python3t`, `python3.Nt`) call by Python's own option rules, so an interpreter option or its value never stands in for the script, and SHALL pass the words after the script, by position, to the same check as a direct `factotum.py` call. A `factotum.py upgrade` found this way is outward; other `factotum.py` calls keep passing silently.

#### Scenario: A warning option value is not read as the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -W ignore /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: An implementation option value is not read as the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -X dev /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A clustered valued option is not read as the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -BW ignore /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A flag that other tools treat as valued does not hide the script

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -R /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A free-threaded interpreter is recognized

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3.13t /opt/factotum/factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A script word repeated as an option value is sliced by position

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -X factotum.py factotum.py upgrade` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: A harmless factotum.py call behind interpreter options still passes

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `python3 -W ignore /opt/factotum/factotum.py --version` with an `agent_id` reaches the guard
- **THEN** the guard prints nothing and exits 0.
