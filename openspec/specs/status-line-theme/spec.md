# status-line-theme Specification

## Purpose

Gives Factotum's status line its own look (the purple and black palette of the Factotum docs site, a client badge, connector state dots and a plan progress bar) while keeping one switch, and `NO_COLOR`, that brings back the plain rows exactly.

## Requirements

### Requirement: The look is themed or plain

The status line MUST use the plain look when the resolved `visuals` setting is `false`, when the `NO_COLOR` environment variable is set to a non-empty value, when the client name is not valid, or when the settings cannot be resolved. Otherwise it MUST use the themed look, whether or not the client folder exists. Requirements of `client-status-line` that give exact rows describe the plain look.

#### Scenario: Themed by default

- **GIVEN** client `acme` with no Factotum settings files, no connectors, no active change, and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its output contains `\x1b[`
- **AND** with escape sequences removed it reads exactly ` factotum  acme\nno connectors\n`.

#### Scenario: visuals false gives the plain look

- **GIVEN** client `acme`'s Factotum settings are `{"visuals": false}`, it has no connectors and no active change, and `NO_COLOR` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: NO_COLOR gives the plain look

- **GIVEN** client `acme` with no Factotum settings files, no connectors and no active change
- **WHEN** the status line runs with `NO_COLOR=1`
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: An empty NO_COLOR is ignored

- **GIVEN** client `acme` with no Factotum settings files, no connectors and no active change
- **WHEN** the status line runs with `NO_COLOR` set to the empty string
- **THEN** its output contains `\x1b[`.

#### Scenario: Unreadable settings give the plain look

- **GIVEN** client `acme`'s Factotum settings file holds `{not json`, and it has no connectors
- **WHEN** the status line runs with `NO_COLOR` not set
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

#### Scenario: The global file turns it off, the client file back on

- **GIVEN** the global Factotum settings are `{"visuals": false}`, client `acme`'s are `{"visuals": true}`, it has no connectors and no active change, and `NO_COLOR` is not set
- **WHEN** the status line runs
- **THEN** its output contains `\x1b[`.

#### Scenario: A client with no folder gets the badge

- **GIVEN** no client folder for `ghost`, no global Factotum settings file, and `NO_COLOR` not set
- **WHEN** `factotum status-line ghost` runs
- **THEN** it prints exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253mghost\x1b[0m\n`, starts no subprocess and exits 0.

#### Scenario: An invalid client name stays plain

- **GIVEN** `NO_COLOR` not set
- **WHEN** `factotum status-line "bad name"` runs
- **THEN** it prints exactly `factotum: bad name\n` and exits 0.

### Requirement: The plain look is today's output byte for byte

In the plain look the status line MUST print exactly the rows the `client-status-line` requirements give for the same client, connectors, states, active change and `COLUMNS`, with no escape sequence, no dot, no bar and no shortened name.

#### Scenario: All three plain rows

- **GIVEN** client `acme`'s Factotum settings are `{"visuals": false}`, its connectors are `Claude.ai_Gmail` with recent state `ok` and `jira` with no state, the active change `c`'s `tasks.md` holds `- [ ] 1 Go`, and `COLUMNS` is not set
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nconnectors: Claude.ai_Gmail ok · jira\nplan: c 0/1 · next 1 Go\n`.

#### Scenario: Plain right-alignment is unchanged

- **GIVEN** client `acme`'s Factotum settings are `{"visuals": false}`, its only connector is `jira` with recent state `ok`, and `COLUMNS` is `80`
- **WHEN** the status line runs
- **THEN** its rows are exactly `factotum: acme` and `connectors: jira ok` left-padded with spaces to 76 characters.

### Requirement: The switch takes effect at the next refresh

`visuals` MUST be read each time the status line runs, so a changed value shows at the next refresh with no relaunch. `visuals` MUST NOT change the launch settings: the written `statusLine` MUST be the same for `true` and `false`.

#### Scenario: Turning it off between two runs

- **GIVEN** client `acme` with no connectors, no active change, `NO_COLOR` not set, and Factotum settings `{"visuals": true}`
- **WHEN** the status line runs, then the client's settings are changed to `{"visuals": false}`, then the status line runs again
- **THEN** the first output contains `\x1b[`
- **AND** the second output is exactly `factotum: acme\nno connectors\n`.

#### Scenario: Same launch settings either way

- **GIVEN** a client `acme` with no Claude settings of its own and no user Claude settings
- **WHEN** the launch settings are written once with `{"visuals": true}` and once with `{"visuals": false}` as `acme`'s Factotum settings
- **THEN** both have the same `statusLine`.

### Requirement: Only color codes, and no color bleeds

In the themed look every escape sequence in the output MUST be an SGR color code matching `\x1b\[[0-9;]*m`, using only these 24-bit colors: ok `20;184;166`, warning `245;158;11`, error `239;68;68` (connector states and the all-done bar only), brand `109;40;217`, heading `196;181;253`, active `139;92;246`, muted `169;159;201`, dim `91;75;128`, and white `255;255;255` for badge text. Every row MUST end in `\x1b[0m` when it holds any escape.

#### Scenario: No hyperlinks or other escapes

- **GIVEN** client `acme` with connectors `jira` (`ok`), `datadog` (`reauth`) and `github` (`not connected`), an active change with an unticked box, `COLUMNS` `200` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** every `\x1b` in its output starts a match of `\x1b\[[0-9;]*m`
- **AND** its output contains no `\x1b]` and no `\x07`
- **AND** every row that contains `\x1b` ends with `\x1b[0m`.

#### Scenario: No emoji

- **GIVEN** the same client as in "No hyperlinks or other escapes"
- **WHEN** the status line runs
- **THEN** every non-ASCII character in its output is one of `●`, `○`, `█`, `░`, `…` and `·`.

### Requirement: The client badge

The themed first row MUST start with the badge: ` factotum ` in bold white on the brand purple (`\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m`), one space, then the client name in bold heading lavender (`\x1b[1;38;2;196;181;253m<client>\x1b[0m`). With no connectors the first row MUST be exactly the badge and the client name.

#### Scenario: The badge bytes

- **GIVEN** client `acme` with no connectors, no active change and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its first row is exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m`.

### Requirement: Connector entries carry a colored state dot

Each themed connector entry MUST be a dot, a space and the short name, then a space and the state word when a recent state is known. A known state MUST show `●` and the word, both in its color (ok teal, reauth amber, not connected red); no known state MUST show a muted `○` and no word. Entries MUST be joined by two spaces; the first 4 are shown, then a muted `+N more`. There MUST be no `connectors:` label.

#### Scenario: Dots and words in their colors

- **GIVEN** client `acme` with connectors `jira` (`ok`), `datadog` (`reauth`), `github` (`not connected`) and `slack` (no state), `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its second row, with escapes removed, is exactly `● jira ok  ● datadog reauth  ● github not connected  ○ slack`
- **AND** it contains `\x1b[38;2;20;184;166m●\x1b[0m jira \x1b[38;2;20;184;166mok\x1b[0m`
- **AND** it contains `\x1b[38;2;245;158;11m●\x1b[0m datadog \x1b[38;2;245;158;11mreauth\x1b[0m`
- **AND** it contains `\x1b[38;2;239;68;68m●\x1b[0m github \x1b[38;2;239;68;68mnot connected\x1b[0m`
- **AND** it contains `\x1b[38;2;169;159;201m○\x1b[0m slack`.

#### Scenario: More than four connectors

- **GIVEN** client `acme` with connectors `a` to `f`, all `ok`, `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its second row, with escapes removed, is exactly `● a ok  ● b ok  ● c ok  ● d ok  +2 more`
- **AND** it ends with `\x1b[38;2;169;159;201m+2 more\x1b[0m`.

### Requirement: Short connector names

The themed look MUST show each connector by a short name made from its cleaned name: lowercased, one leading `plugin-` removed, then one leading `claude.ai-` removed, then each `_` turned into `-`. States MUST still be matched by the cleaned name, and two connectors whose short names are the same MUST both be shown.

#### Scenario: Prefixes, case and underscores

- **GIVEN** client `acme` with connectors `plugin:Linear`, `claude.ai Gmail` with recent state `ok` (cached under its cleaned name `claude.ai-Gmail`), and `My_Server`, with `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its second row, with escapes removed, is exactly `○ linear  ● gmail ok  ○ my-server`.

### Requirement: Badge and connectors share a row when they fit

When `COLUMNS` is a positive whole number and the badge row's visible width plus 2 plus the connectors' visible width is at most `COLUMNS - 4`, the themed look MUST print one row: the badge row, spaces, then the connectors, `COLUMNS - 4` visible characters wide. Otherwise it MUST print the badge row, then the connectors on their own row, left-padded to `COLUMNS - 4` visible characters when they fit and cut when they do not.

#### Scenario: One row when wide enough

- **GIVEN** client `acme` with connector `jira` (`ok`), `COLUMNS` `80` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it prints one row whose text with escapes removed is 76 characters long, starts ` factotum  acme ` and ends `● jira ok`.

#### Scenario: Two rows when too narrow

- **GIVEN** client `acme` with connectors `jira` (`ok`) and `datadog` (`reauth`), `COLUMNS` `40` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it prints two rows whose texts with escapes removed are exactly ` factotum  acme` and `● jira ok  ● datadog reauth` left-padded with spaces to 36 characters.

#### Scenario: Two rows when the width is unknown

- **GIVEN** client `acme` with connector `jira` (`ok`) and `NO_COLOR` not set
- **WHEN** the status line runs once with `COLUMNS` not set and once with `COLUMNS` `wide`
- **THEN** each time it prints two rows whose texts with escapes removed are exactly ` factotum  acme` and `● jira ok`.

### Requirement: Themed rows fit by visible width

When `COLUMNS` is a positive whole number, no themed row MUST be wider than `COLUMNS - 4` visible characters, counted with escape sequences removed. A longer row MUST keep its first `COLUMNS - 5` visible characters, then `…`, then `\x1b[0m`; no escape sequence MUST be cut in half.

#### Scenario: A long connectors row is cut cleanly

- **GIVEN** client `acme` with connectors `aaaaaaaaaaaaaaaaaaaa`, `bbbbbbbbbbbbbbbbbbbb`, `cccccccccccccccccccc` and `dddddddddddddddddddd`, all `ok`, `COLUMNS` `30` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its second row with escapes removed is 26 characters long and ends with `…`
- **AND** the row ends with `\x1b[0m`
- **AND** every `\x1b` in it starts a match of `\x1b\[[0-9;]*m`.

### Requirement: The plan row carries a progress bar

The themed plan row MUST read, with escapes removed, `plan <change> <bar> <done>/<total>`, with no next-task text and no `·`, and the same change cleaning as the plain row. `<bar>` MUST be 10 cells: `done * 10 // total` filled `█` in the active purple (ok color when all done), the rest `░` in the dim color. `plan` MUST be muted, the change name in the heading color.

#### Scenario: A part-done plan

- **GIVEN** client `acme` with no connectors, the active change `c`'s `tasks.md` holds `- [x] 1.1 A`, `- [x] 1.2 B`, `- [ ] 1.3 C` and `- [ ] 1.4 D`, `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its plan row with escapes removed is exactly `plan c █████░░░░░ 2/4`
- **AND** it contains `\x1b[38;2;139;92;246m█████\x1b[0m\x1b[38;2;91;75;128m░░░░░\x1b[0m`
- **AND** it does not contain `next`.

#### Scenario: All done turns the bar to the ok color

- **GIVEN** the active change `d`'s `tasks.md` holds `- [x] 1 A`, `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its plan row with escapes removed is exactly `plan d ██████████ 1/1`
- **AND** it contains `\x1b[38;2;20;184;166m██████████\x1b[0m`.

#### Scenario: Cut to the terminal width

- **GIVEN** the active change `c` has one open task, `COLUMNS` `20` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its plan row with escapes removed is 16 characters long, starts `plan c ░░░░░░░░` and ends with `…`.

### Requirement: The themed look never breaks the status line

Building the themed look MUST NOT start any process, write any file or read any file beyond what the plain look reads. Any error while building it MUST fall back to the plain look for that run, and the status line MUST still exit 0.

#### Scenario: No process for the look

- **GIVEN** client `acme` with connector `jira`, a cache checked 10 seconds ago saying `ok`, an active change with an unticked box, and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it exits 0 and starts no subprocess.

#### Scenario: A failure while theming falls back to plain

- **GIVEN** client `acme` with no connectors and no active change, `NO_COLOR` not set, and the themed row builder made to raise for the test
- **WHEN** the status line runs
- **THEN** it prints exactly `factotum: acme\nno connectors\n` and exits 0.

### Requirement: The themed look says when there are no connectors

When the plain look would print the `no connectors` row, the themed look MUST print it on its own row right after the badge row, in the muted color (`\x1b[38;2;169;159;201mno connectors\x1b[0m`), with no glyph. It MUST never share the badge row. With a usable `COLUMNS` it MUST be left-padded to `COLUMNS - 4` visible characters, or cut as any themed row when it does not fit. The plan row, when there is one, MUST follow it unchanged.

#### Scenario: The muted row under the badge

- **GIVEN** client `acme` with no connectors, no active change, `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it prints exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m\n\x1b[38;2;169;159;201mno connectors\x1b[0m\n`.

#### Scenario: Right-aligned on its own row when wide

- **GIVEN** client `acme` with no connectors, no active change, `COLUMNS` `80` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** it prints two rows
- **AND** the first row is exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m`
- **AND** the second row is 63 spaces followed by `\x1b[38;2;169;159;201mno connectors\x1b[0m`.

#### Scenario: Cut cleanly when too narrow

- **GIVEN** client `acme` with no connectors, no active change, `COLUMNS` `15` and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its second row with escapes removed is exactly `no connect…`
- **AND** it ends with `\x1b[0m` and every `\x1b` in it starts a match of `\x1b\[[0-9;]*m`.

#### Scenario: The plan row comes after it

- **GIVEN** client `acme` with no connectors, the active change `c`'s `tasks.md` holds `- [x] 1.1 A`, `- [x] 1.2 B`, `- [ ] 1.3 C` and `- [ ] 1.4 D`, `COLUMNS` not set and `NO_COLOR` not set
- **WHEN** the status line runs
- **THEN** its rows with escapes removed are exactly ` factotum  acme`, `no connectors` and `plan c █████░░░░░ 2/4`.

#### Scenario: No themed row for a client whose connector names cannot be read

- **GIVEN** client `acme` with no active change, `NO_COLOR` not set, and reading its connector names made to raise for the test
- **WHEN** the status line runs
- **THEN** it prints exactly `\x1b[1;38;2;255;255;255;48;2;109;40;217m factotum \x1b[0m \x1b[1;38;2;196;181;253macme\x1b[0m\n`.
