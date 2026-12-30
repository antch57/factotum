# Spec Delta

## Purpose

The Factotum bar shows the client and its connectors' state in Claude Code. This delta adds the bottom-right corner cell beside the prompt in fullscreen, with the row above the prompt as the fallback.

## ADDED Requirements

### Requirement: The corner cell draws the client and a connector summary

When `FACTOTUM_BAR` parses, the mod MUST draw a cell beside the prompt in the terminal, if it fits: the text `factotum: <client>`, then a summary text when the summary is not empty. On any other surface, or when `FACTOTUM_BAR` is missing or invalid, the mod MUST draw no cell.

#### Scenario: Wide corner after a check

- **GIVEN** `FACTOTUM_BAR` names connectors `jira`, `datadog`, `github`, `slack` for client `acme`, and a check answered `jira` connected, `datadog` needs-auth and `github` failed
- **WHEN** the terminal asks for the cell beside the prompt with 80 columns to spare
- **THEN** the cell holds the text `factotum: acme` and the text `1 ok, datadog reauth, github not connected`.

#### Scenario: No variable, no cell

- **GIVEN** `FACTOTUM_BAR` is not set
- **WHEN** the terminal asks for the cell beside the prompt with 80 columns to spare
- **THEN** the mod draws no cell of its own.

### Requirement: The summary counts what is ok and names what needs attention

The summary MUST be `<n> ok` when n connectors are connected (left out when n is 0), then up to two connectors whose state is needs-auth or failed, in connector order, as `<name> reauth` or `<name> not connected`, joined with `, `, then ` +N more` when such names are left out. Connectors with no state, or any other state, MUST NOT appear. With nothing to show the summary MUST be empty.

#### Scenario: All connected

- **GIVEN** connectors `a`, `b`, `c`, `d`, all connected
- **WHEN** the summary is made
- **THEN** it is exactly `4 ok`.

#### Scenario: More than two need attention

- **GIVEN** connectors `a` connected, `b` needs-auth, `c` failed and `d` needs-auth
- **WHEN** the summary is made
- **THEN** it is exactly `1 ok, b reauth, c not connected +1 more`.

#### Scenario: No state yet

- **GIVEN** connectors `jira` and `datadog`, and no check has answered
- **WHEN** the summary is made
- **THEN** it is empty, and the corner cell holds only the text `factotum: <client>`.

### Requirement: The corner cell fits the room it is given

The mod MUST draw the full cell only when its width (client text, one blank, summary) fits within `maxColumns`. Otherwise it MUST draw only `factotum: <client>` when that fits. When even that does not fit, it MUST pass and draw no cell.

#### Scenario: Room for the client only

- **GIVEN** the client is `acme` and the summary is not empty
- **WHEN** the terminal asks for the cell with 14 columns to spare
- **THEN** the cell holds the text `factotum: acme` and no summary text.

#### Scenario: No room

- **GIVEN** the client is `acme`
- **WHEN** the terminal asks for the cell with 5 columns to spare
- **THEN** the mod draws no cell of its own.

### Requirement: The row steps aside while the corner cell shows

In the terminal, while the mod's last answer for the corner was a cell, the row above the prompt MUST draw nothing of its own. When the last answer was no cell, or the corner has not been asked for this session, the row MUST draw as before. A change in that answer MUST redraw the row.

#### Scenario: Fullscreen with room shows only the corner

- **GIVEN** `FACTOTUM_BAR` parses and the corner was last drawn as a cell
- **WHEN** the band above the prompt is drawn in the terminal
- **THEN** it holds no text starting `factotum: `.

#### Scenario: Corner passed, row comes back

- **GIVEN** `FACTOTUM_BAR` names client `acme` and the corner was last asked with 5 columns to spare
- **WHEN** the band above the prompt is drawn in the terminal
- **THEN** it holds the text `factotum: acme`.

#### Scenario: Main screen keeps the row

- **GIVEN** `FACTOTUM_BAR` names client `acme` and the corner has not been asked for since the session started
- **WHEN** the band above the prompt is drawn in the terminal
- **THEN** it holds the text `factotum: acme` and its connector text, as before this change.

### Requirement: The corner shows in a real fullscreen session

A lead started with `factotum <client>` on Claude Code 2.1.331 or later MUST show the bar in the bottom-right corner under `/tui fullscreen`, and in the row above the prompt on the main screen, never both at once.

#### Scenario: Manual check in fullscreen and on the main screen

- **GIVEN** a scratch client `scratch` with a client connector file holding a server `broken` whose command does not exist
- **WHEN** a person runs `factotum scratch fresh`, switches with `/tui fullscreen`, waits a minute, then quits and starts `CLAUDE_CODE_NO_FLICKER=0 factotum scratch`
- **THEN** in fullscreen the corner right of the prompt shows `factotum: scratch` and then `broken not connected`, with no bar row above the prompt
- **AND** on the main screen the row above the prompt shows `factotum: scratch` and `connectors: broken not connected`, with no corner cell.
