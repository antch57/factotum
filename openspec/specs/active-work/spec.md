# active-work Specification

## Purpose

Lets the user see every OpenSpec change in flight across a client's workspace and move the client's focus to another one, so blocked work can be parked and other work picked up without losing track of either.

## Requirements

### Requirement: The list shows every change in flight

`factotum list <client>` MUST read the client's resolved `workspace` and print one line per folder `<workspace>/projects/<project>/repos/<repo>/openspec/changes/<change>/`, skipping a `<change>` named `archive`, symlinks and anything that is not a folder. Lines MUST be sorted by project, then repo, then change, and the command MUST exit 0. With no such folder it MUST print `No changes in flight.` and exit 0.

#### Scenario: Changes across repos, archive skipped

- **GIVEN** client `acme`'s workspace holds change folders `projects/p/repos/r/openspec/changes/b-one`, `projects/p/repos/r/openspec/changes/a-one`, `projects/p/repos/r/openspec/changes/archive` and `projects/q/repos/s/openspec/changes/c-one`, none with a `tasks.md`, and the client has no focus file
- **WHEN** `factotum list acme` runs
- **THEN** it exits 0 and prints exactly `  p/r/a-one no tasks yet\n  p/r/b-one no tasks yet\n  q/s/c-one no tasks yet\n`

#### Scenario: Nothing in flight

- **GIVEN** client `acme`'s workspace has no change folder outside `archive`
- **WHEN** `factotum list acme` runs
- **THEN** it exits 0 and prints exactly `No changes in flight.\n`

### Requirement: Each line shows progress, the next task and the branch

Each line MUST read `<mark> <project>/<repo>/<change> <state>[ · <branch>]`. `<state>` MUST be `<done>/<total> · next <number> <title>` (`next <title>` without a number), `<done>/<total> · all done`, or `no tasks yet` when `tasks.md` is missing, not a regular file or has no boxes, read and cleaned as the plan row does. `<branch>` MUST be `<type>/<change>` for the first, in sorted order, folder `<workspace>/projects/<project>/worktrees/<repo>/<type>/<change>`, and left out when there is none.

#### Scenario: Progress and branch

- **GIVEN** client `acme`'s only change `projects/p/repos/r/openspec/changes/sms` has a `tasks.md` of `- [x] 1.1 Test\n- [ ] 1.2 Build it\n`, the folder `projects/p/worktrees/r/feat/sms` exists, and there is no focus file
- **WHEN** `factotum list acme` runs
- **THEN** it prints exactly `  p/r/sms 1/2 · next 1.2 Build it · feat/sms\n`

#### Scenario: All done without a worktree

- **GIVEN** client `acme`'s only change `projects/p/repos/r/openspec/changes/done` has a `tasks.md` of `- [x] 1 A\n`, no worktree folder and no focus file
- **WHEN** `factotum list acme` runs
- **THEN** it prints exactly `  p/r/done 1/1 · all done\n`

#### Scenario: An archive branch is not the change's branch

- **GIVEN** client `acme`'s only change is `projects/p/repos/r/openspec/changes/sms` with no `tasks.md`, the only worktree folder is `projects/p/worktrees/r/chore/archive-sms`, and there is no focus file
- **WHEN** `factotum list acme` runs
- **THEN** it prints exactly `  p/r/sms no tasks yet\n`

### Requirement: The list marks the change in focus

The line of the change the client's focus names MUST start with `*` instead of a space. A focus that names no listed change MUST mark nothing.

#### Scenario: Focus is marked

- **GIVEN** client `acme` has changes `p/r/a-one` and `p/r/b-one`, neither with a `tasks.md`, and its focus file names project `p`, repo `r`, change `b-one`
- **WHEN** `factotum list acme` runs
- **THEN** it prints exactly `  p/r/a-one no tasks yet\n* p/r/b-one no tasks yet\n`

#### Scenario: A stale focus marks nothing

- **GIVEN** client `acme` has the change `p/r/a-one` with no `tasks.md`, and its focus file names project `p`, repo `r`, change `gone`, which has no folder
- **WHEN** `factotum list acme` runs
- **THEN** it prints exactly `  p/r/a-one no tasks yet\n`

### Requirement: The list only reads

`factotum list` MUST NOT write any file, start any process or use the network, and MUST read at most the first 256 KiB of each `tasks.md`. A `tasks.md` that cannot be read MUST show `no tasks yet` for that change and not stop the list.

#### Scenario: Unreadable tasks.md

- **GIVEN** client `acme`'s only change `p/r/a-one` has a `tasks.md` with mode 000, and there is no focus file
- **WHEN** `factotum list acme` runs, not as root
- **THEN** it exits 0 and prints exactly `  p/r/a-one no tasks yet\n`

#### Scenario: No process, no write

- **GIVEN** client `acme` has the change `p/r/a-one` with a `tasks.md` of `- [ ] 1 Go\n`
- **WHEN** `factotum list acme` runs in-process with `subprocess.Popen` mocked
- **THEN** `Popen` is never called and no file under the client folder or the workspace is created or modified

### Requirement: Switch moves the focus to one change

`factotum switch <client> <name>` MUST accept `<change>`, `<repo>/<change>` or `<project>/<repo>/<change>`, matched against the changes `factotum list` shows. With exactly one match it MUST write `{"project": ..., "repo": ..., "change": ...}` to `state/focus.json` in the client folder, mode 0600, replacing any earlier focus, print that change's list line with the `*` mark, and exit 0.

#### Scenario: Switch by change name

- **GIVEN** client `acme` has the changes `p/r/a-one` and `p/r/b-one`, neither with a `tasks.md`
- **WHEN** `factotum switch acme b-one` runs
- **THEN** it exits 0 and prints exactly `* p/r/b-one no tasks yet\n`
- **AND** `state/focus.json` in the client folder parses to `{"project": "p", "repo": "r", "change": "b-one"}` and has mode 0600

#### Scenario: Switch by qualified name

- **GIVEN** client `acme` has the changes `p/r/sms` and `q/s/sms`
- **WHEN** `factotum switch acme s/sms` runs
- **THEN** it exits 0 and `state/focus.json` parses to `{"project": "q", "repo": "s", "change": "sms"}`

#### Scenario: The list follows the switch

- **GIVEN** client `acme` has the changes `p/r/a-one` and `p/r/b-one`, neither with a `tasks.md`, and its focus file names `p/r/b-one`
- **WHEN** `factotum switch acme a-one` runs, then `factotum list acme`
- **THEN** the list prints exactly `* p/r/a-one no tasks yet\n  p/r/b-one no tasks yet\n`

### Requirement: Switch refuses an unknown or ambiguous name

With no match, `factotum switch` MUST print `no change '<name>' in flight; see: factotum list <client>` to stderr and exit 1. With several, it MUST print `'<name>' matches several changes; name one of:` and then each match as `<project>/<repo>/<change>`, one per line, sorted, to stderr, and exit 1. Either way the focus file MUST stay as it was.

#### Scenario: Unknown name

- **GIVEN** client `acme` has the change `p/r/a-one` and a focus file naming `p/r/a-one`
- **WHEN** `factotum switch acme nope` runs
- **THEN** it exits 1, stderr is exactly `no change 'nope' in flight; see: factotum list acme\n`, and the focus file's bytes are unchanged

#### Scenario: Ambiguous name

- **GIVEN** client `acme` has the changes `p/r/sms` and `q/s/sms`, and no focus file
- **WHEN** `factotum switch acme sms` runs
- **THEN** it exits 1, stderr is exactly `'sms' matches several changes; name one of:\np/r/sms\nq/s/sms\n`, and no focus file exists

### Requirement: The commands check their arguments

`list` MUST take exactly a client and `switch` exactly a client and a name; other arguments MUST print `usage: factotum.py list <client> | switch <client> <change>` to stderr and exit 2. A client with no folder MUST print `No client '<name>'. Create it with: factotum client --new <name>` to stderr and exit 1. `list` and `switch` MUST be reserved client names.

#### Scenario: Missing client

- **WHEN** `factotum list` runs with no further arguments
- **THEN** it exits 2 and stderr is exactly `usage: factotum.py list <client> | switch <client> <change>\n`

#### Scenario: Missing change name

- **GIVEN** client `acme` exists
- **WHEN** `factotum switch acme` runs
- **THEN** it exits 2 and stderr is exactly `usage: factotum.py list <client> | switch <client> <change>\n`

#### Scenario: Unknown client

- **WHEN** `factotum list ghost` runs and no client `ghost` exists
- **THEN** it exits 1 and stderr is exactly `No client 'ghost'. Create it with: factotum client --new ghost\n`

#### Scenario: Reserved names

- **WHEN** `factotum client --new list` or `factotum client --new switch` runs
- **THEN** each exits 1 and creates no client folder

### Requirement: A damaged focus file is ignored

A focus file that is missing, not valid JSON, not an object, or whose `project`, `repo` or `change` is not a string matching `[A-Za-z0-9][A-Za-z0-9._-]*`, or whose `change` is `archive`, MUST be treated as no focus by `list`, `switch` and the status line, with no error.

#### Scenario: Path tricks in the focus file

- **GIVEN** client `acme` has the change `p/r/a-one` and a focus file holding `{"project": "..", "repo": "r", "change": "a-one"}`
- **WHEN** `factotum list acme` runs
- **THEN** it exits 0, prints exactly `  p/r/a-one no tasks yet\n` and writes nothing to stderr

#### Scenario: Focus file that is not JSON

- **GIVEN** client `acme` has the change `p/r/a-one` and a focus file holding `not json`
- **WHEN** `factotum list acme` runs
- **THEN** it exits 0, prints exactly `  p/r/a-one no tasks yet\n` and writes nothing to stderr

### Requirement: The lead shows the work in flight

The built-in `lead.md` SHALL tell the lead to run `factotum list <client>` and show it when the user asks what is in flight, and, when the active change is hard blocked, to say so in one line and offer the other changes in flight. Text checks compare with runs of whitespace collapsed to one space.

#### Scenario: The lead lists and offers

- **WHEN** the built-in `lead.md` is read with whitespace collapsed
- **THEN** it contains ``run `factotum list <client>` and show it``
- **AND** it contains `When the active change is hard blocked, say so in one line and offer the other changes in flight`

### Requirement: A switch parks the current change

The built-in `lead.md` SHALL tell the lead that moving to another change parks the current one as a detour switch does (running tasks finish, no new ones start, a line in `threads.md` saying why), then to run `factotum switch <client> <change>` and resume the chosen change where its `tasks.md` stands.

#### Scenario: Switch rule text

- **WHEN** the built-in `lead.md` is read with whitespace collapsed
- **THEN** it contains `park the current one as a detour switch does`
- **AND** it contains ``run `factotum switch <client> <change>` ``
- **AND** it contains ``resume the chosen change where its `tasks.md` stands``
