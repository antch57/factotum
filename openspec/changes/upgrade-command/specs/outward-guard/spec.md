## ADDED Requirements

### Requirement: Factotum upgrades need the user

The guard SHALL treat a shell call whose program is `factotum` or `fct` and whose first plain word is `upgrade` as outward, like `brew upgrade`: denied for a sub-agent and asked for the lead. Other factotum calls, such as ``fct --version``, SHALL keep passing silently.

#### Scenario: A sub-agent's fct upgrade is denied

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `fct upgrade --beta` with an `agent_id` reaches the guard
- **THEN** the guard prints a `deny` decision.

#### Scenario: The lead's factotum upgrade is asked

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `factotum upgrade` with no `agent_id` reaches the guard
- **THEN** the guard prints an `ask` decision.

#### Scenario: Other factotum calls still pass

- **GIVEN** a client is given
- **WHEN** a `Bash` payload running `fct --version` reaches the guard
- **THEN** the guard prints nothing and exits 0.
