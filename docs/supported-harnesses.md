# harnesses

a **harness** is the agent program factotum launches: the thing that talks to a
model, runs tools and hosts sub-agents. factotum is harness agnostic by design.
it owns clients, settings, the lead's prompt, role files and the blocked-owners
check, and asks the harness only to run.

!!! info "status"
    **claude code is the only supported harness today.** every other harness is
    planned. none works yet, and factotum rejects any `harness` value other than
    `claude`.

## what a harness entry provides

each harness is one entry in a lookup table in `factotum.py`. an entry is two
functions:

| part | job |
|---|---|
| **the command** | given a client, build the argument list that starts the lead, and the workspace folder to start it in. this is where the settings, connectors, role files, notes, threads, personality and style are turned into the harness's own flags. |
| **a version check** | run before every launch. it refuses a harness that is too old to honor what factotum relies on, and only warns when the version cannot be read. |

a harness also needs a way to run the **deny hook** before each tool call, because
that is how [blocked owners](concepts/blocked-owners.md) are enforced. the hook
command is `factotum hook <client>`: it reads a JSON payload (`tool_name`,
`tool_input` and `cwd`) on standard input and prints a deny decision.

launch settings for the harness are written under the client's `state/` folder
at each launch, so the client's own files are never rewritten.

## claude code

claude code is the supported harness, with a minimum version of **2.1.295**.
the hook relies on its support for blocking a tool call when the hook itself
fails.

factotum starts it as:

```text
claude [--continue] --model=<model> [--autocompact 150k] --agents <json>
       --settings <state/claude-settings.json>
       [--plugin-dir <factotum folder>/look]
       [--mcp-config <global .mcp.json> <client .mcp.json>]
       --append-system-prompt <lead prompt>
```

| part | how factotum uses it |
|---|---|
| `--continue` | added unless you pass `fresh`, and only when claude code already has a saved chat for the workspace. |
| `--model` | the lead's `model` setting (default `sonnet`). |
| `--autocompact` | sets a 150k-token auto-compact window. left out when you have [chosen a size](reference/files.md#compact-window). |
| `--agents` | one agent per role file, built from the built-in, global and client layers, with `models` applied. |
| `--settings` | the client's `.claude/settings.json` plus the deny hook, the `plugins` setting, a status line with the client and its connectors, and (look on) the theme, spinner verbs and tips, written to `state/claude-settings.json`. |
| `--plugin-dir` | the `look/` theme plugin that ships with factotum, so the purple and black theme loads in factotum launches only. left out with the look off, or when a `theme` of yours or the client's wins. |
| `--mcp-config` | the global `.mcp.json` and the client's, when they exist. |
| `--append-system-prompt` | the lead, the technical style, the personality, plus the default sub-agent names when the personality has no `## Sub-agent names` section, then `notes.md` and `threads.md`. |

before launching, `claude --version` is checked. a missing `claude` stops with
`claude was not found on PATH`; an older version stops with `Claude Code <x> is
too old: Factotum needs 2.1.295 or later`; an unreadable version warns and
continues.

### the status line

factotum's status line is the factotum bar. it sits at the bottom of the claude
code screen. it has two looks with the same information:

- **themed** (the default): a purple badge, a colored state dot for each
  connector, short connector names, and a progress bar on the plan row.
- **plain**: the same rows as text only, with no color, dot or bar.

the plain look is used when `visuals` is `false` in a factotum settings file, or
when `NO_COLOR` is set to a non-empty value. the rows below are the plain look,
in up to three rows:

```text
factotum: acme
connectors: jira ok · github reauth · db not connected · notes ok +1 more
plan: plan-role 1/3 · next 1.2 Add the role file
```

- **row 1** is `factotum: <client>`. it shows on every launch, unless the status
  line steps aside (see below).
  - a client factotum does not know (an invalid name, or no client folder), or a
    run where reading the connector files fails unexpectedly, shows this row
    alone, with no row 2. the one-row fallback in the launch settings does the same.
- **row 2** lists the connectors from the global `.mcp.json` and the client's
  `.mcp.json`, in file order, without repeats. when there are none, row 2 reads
  `no connectors`, right-aligned like the connectors row; unlike the connectors
  row, it has no `connectors:` label. each name keeps letters, digits, `.`, `_`
  and `-`; any other run of characters becomes one `-`, and a name is cut to 24
  characters.
- **words.** up to four names are shown, each with its state word: `connected`
  shows `ok`, `needs-auth` shows `reauth`, and `failed` shows `not connected`.
  any other status, or a state not known yet, shows the name alone. names beyond
  the fourth are counted as ` +N more`.
  in the plain look the bar prints the words only, with no symbols.
- **width.** when claude code gives the terminal width in `COLUMNS`, row 2 is
  right-aligned to that width minus 4 columns, if it fits. otherwise, or when the
  width is not known, row 2 starts at the left.
- **row 3 (plan)** shows the active change's progress and its next task. it is
  left out when there is no active change, or when its `tasks.md` has no
  checkboxes. it is never right-aligned.
  - the active change is the `tasks.md` with the newest modification time among
    `<workspace>/projects/*/repos/*/openspec/changes/*/tasks.md`, where
    `<workspace>` is the client's `workspace` setting. a change folder named
    `archive` is skipped, and so is anything that is not a regular file.
    touching a `tasks.md` makes its change the active one.
  - the row reads `plan: <change> <done>/<total> · next <number> <title>`, for
    example `plan: plan-role 1/3 · next 1.2 Add the role file`. a box is done
    when it holds `x` or `X`. the number is the first word after the box when it
    is digits and dots; without one, the row reads `· next <title>`.
  - when every box is done, the row reads `plan: <change> <done>/<total> · all done`.
  - the change name keeps letters, digits, `.`, `_` and `-` (any other run becomes
    one `-`) and is cut to 40 characters. the title drops terminal escape codes
    and control characters and collapses spaces.
  - when the width is known, a row longer than the width minus 4 columns is cut
    so that it is exactly that many columns long, ending with `…`.
  - there is no setting for this row. `status_line` turns it off with the rest of
    the bar. the row reads files only; it starts no process and writes nothing.

### the themed look

the themed look shows the same three kinds of row, in purple and black with
state colors. the colors are the purple of the factotum docs site, with teal for
ok, amber for reauth and red for not connected. the text reads the same as the
plain look, except for these rules:

- **badge.** the first row starts with ` factotum ` in white on purple, then the
  client name in bold lavender. it is always the first row; with no connectors,
  `no connectors` goes on the row below it.
- **connectors.** each connector is a dot, then its short name, then its state
  word in the same color. a dot is `●` when the state is known, and a muted `○`
  with the name alone when it is not. entries are joined by two spaces, up to four
  are shown, and the rest are a muted `+N more`. the row has no `connectors:` label.
- **short names.** the short name is the cleaned name in lowercase, with one
  leading `plugin-` and then one leading `claude.ai-` removed, and each `_` as `-`.
  so `plugin:Linear` shows as `linear`, and `claude.ai Gmail` as `gmail`.
- **one row or two.** when the badge and the connectors fit in the width (`COLUMNS`
  minus 4 columns), they share one row. otherwise the connectors go on their own row,
  so the connectors row is then the second row.
- **no connectors.** a known client with no connectors gets a row of `no
  connectors` in muted lavender, with no dot or glyph, on its own row below the
  badge. it is left-padded to the width minus 4 columns when that fits, and cut
  with `…` when it does not. a client factotum does not know still shows the badge
  alone.
- **plan.** the plan row reads `plan <change> <bar> <done>/<total>`, with no colon
  after `plan`, and no next-task text. the bar is 10 cells: filled in purple for the done
  share, and dim for the rest. when every box is done the
  bar turns teal.
- **width.** no themed row is wider than the width minus 4 columns. a longer row is
  cut and ends with `…`.

with four connectors at `COLUMNS` 80, the connectors do not fit beside the badge,
so they take the second row. the themed look reads, with the colors removed:

```text
 factotum  acme
                ● jira ok  ● datadog reauth  ● github not connected  ○ slack
plan plan-role ███░░░░░░░ 1/3
```

the themed look starts no process and reads no file beyond the plain look does.
if building it fails for any reason, the plain rows are printed for that run.

**where the words come from.** the status line never runs claude code itself.
the words come from a check that factotum starts in the background:

- each time the status line runs (every 10 seconds, set by `refreshInterval`), it
  reads the client's `state/connectors.json` (see
  [files](reference/files.md)). the words show while that check is less than 180
  seconds old. after that the names show alone, until a newer check finishes.
- when the saved check is 45 seconds old or more, and no check is running, the
  status line starts `connector-state <client>` as a detached process and returns
  at once. the status line does not wait for it.
- the check opens a quiet `claude -p` session with the same connector files. hooks
  are off, there is no saved session, and the check is stopped after 25 seconds at
  most. it keeps names and words only, and writes them to `state/connectors.json`
  with owner-only permissions (0600). no URL, header or environment value is written.
- only one check runs per client. a `state/connectors.lock` file marks a running
  check. a lock older than 30 seconds is treated as left over and replaced.
- checks run only while a session of that client is open and shows the status
  line. with no session open, the words age out after three minutes.

a new check starts about 45 seconds after the last one was saved, so a change in
a connector's state usually shows within about a minute, and within about two
minutes at most.

**stepping aside.** factotum adds its line only when no status line is set:

- a `statusLine` object in the client's own claude settings is kept, and factotum
  adds none.
- a `statusLine` object in your own claude code settings also means factotum adds
  none. when `status_line` is on, factotum prints one `note:` line at launch.
- `status_line: false` turns off all rows. see [settings](reference/settings.md).

an old `bar` key does nothing. it is ignored with the unknown-key warning, printed
once.

**check it.** to see the rows on a live machine, use a client with a connector
that fails to start, for example a `broken` server whose `command` is a program
that does not exist. run `factotum <client>`, do not type, and wait about a
minute. row 2 should show `broken not connected`. fix the connector and wait
again: its word changes within about a minute. if row 2 stays at the left, claude
code may be trimming the leading spaces of the row. the rest works the same.

you can also install the repository as a claude code plugin; see
[use as a plugin](guides/plugin.md).

## add a harness

adding one is a small, contained change in `factotum.py`:

1. write a launch function that returns the harness's argument list and the
   workspace folder, using `resolve(client)` for settings and the same lead
   prompt and role files.
2. write a version check that raises a settings error when the harness is too
   old or missing.
3. add one line to the `HARNESSES` table, keyed by the harness name.
4. make the harness run `factotum hook <client>` before tool calls, so blocked
   owners are enforced.
5. add tests in `tests/` (they use a stub program on `PATH`, never the real
   harness), and update this page. see [development](development.md) and
   [contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md).

until a second harness is added and tested, this page is the only place that
says what "supported" means: **claude code only**.

## planned

other harnesses are planned. the names are not listed here on purpose: nothing
listed is promised, and none of them works today.
