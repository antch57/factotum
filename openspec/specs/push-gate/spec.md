# push-gate Specification

## Purpose

The guard's check that a change branch was reviewed (code review and security review, run in parallel once) before the lead pushes it, backed by a marker the lead writes in git config.

## Requirements

### Requirement: The lead records the review marker

After the review and security review of a change branch, the lead SHALL run `git config branch.<branch>.fct-reviewed "<sha> <base>"`, where `<sha>` is the reviewed HEAD and `<base>` the base branch. The built-in lead rules SHALL state this in the `gate.review` key.

#### Scenario: The lead rules name the marker

- **WHEN** the lead prompt is built for a client with no overrides
- **THEN** it contains `git config branch.<branch>.fct-reviewed`.

### Requirement: A lead push needs the marker

With a client given, for a lead `git push` (no `agent_id`) of a branch, the guard SHALL read the pushed branch (the refspec source, else the current branch, honoring `-C`) and its marker. If the marker sha is HEAD or an ancestor of HEAD, the guard SHALL ask as today. If the marker is missing, or its sha is not an ancestor, the guard SHALL deny and give the marker command. A failing or slow git call SHALL deny.

#### Scenario: A reviewed branch is asked

- **GIVEN** a client is given and branch `feat/x` has a marker whose sha is HEAD
- **WHEN** a lead `Bash` payload running `git push -u origin feat/x` reaches the guard
- **THEN** the guard prints an `ask` decision.

#### Scenario: A fix pushed after the review is asked

- **GIVEN** a client is given and the marker sha of `feat/x` is the parent of HEAD
- **WHEN** a lead `Bash` payload running `git push` on `feat/x` reaches the guard
- **THEN** the guard prints an `ask` decision.

#### Scenario: An unreviewed branch is denied

- **GIVEN** a client is given and branch `feat/x` has no marker
- **WHEN** a lead `Bash` payload running `git push -u origin feat/x` reaches the guard
- **THEN** the guard prints a `deny` decision that contains `fct-reviewed`.

#### Scenario: A rebased branch is denied

- **GIVEN** a client is given and the marker sha of `feat/x` is not an ancestor of HEAD
- **WHEN** a lead `Bash` payload running `git push` on `feat/x` reaches the guard
- **THEN** the guard prints a `deny` decision.

### Requirement: Some pushes skip the marker

The marker check SHALL skip a push of tags (`--tags` or a `refs/tags/` refspec), a delete (`--delete`, `-d` or a refspec starting with `:`), and a branch named `chore/archive-*`. Those pushes SHALL be asked as today.

#### Scenario: An archive branch push is asked without a marker

- **GIVEN** a client is given and branch `chore/archive-x` has no marker
- **WHEN** a lead `Bash` payload running `git push -u origin chore/archive-x` reaches the guard
- **THEN** the guard prints an `ask` decision.

#### Scenario: A branch delete is asked without a marker

- **GIVEN** a client is given
- **WHEN** a lead `Bash` payload running `git push origin --delete feat/x` reaches the guard
- **THEN** the guard prints an `ask` decision.

### Requirement: Sub-agents cannot write the marker

With a client given, the guard SHALL deny a sub-agent call (the payload has an `agent_id`) whose shell command runs `git config` with a key ending in `.fct-reviewed`.

#### Scenario: A sub-agent marker write is denied

- **GIVEN** a client is given
- **WHEN** a `Bash` payload with an `agent_id` running `git config branch.feat/x.fct-reviewed "abc beta"` reaches the guard
- **THEN** the guard prints a `deny` decision.
