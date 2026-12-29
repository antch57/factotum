# Harnesses

A **harness** is the agent program Factotum launches: the thing that talks to a
model, runs tools and hosts sub-agents. Factotum is harness agnostic by design.
It owns clients, settings, the lead's prompt, role files and the blocked-owners
check, and asks the harness only to run.

!!! info "Status"
    **Claude Code is the only supported harness today.** Every other harness is
    planned. None works yet, and Factotum rejects any `harness` value other than
    `claude`.

## What a harness entry provides

Each harness is one entry in a lookup table in `factotum.py`. An entry is two
functions:

| Part | Job |
|---|---|
| **The command** | Given a client, build the argument list that starts the lead, and the workspace folder to start it in. This is where the settings, connectors, role files, notes, threads, personality and style are turned into the harness's own flags. |
| **A version check** | Run before every launch. It refuses a harness that is too old to honor what Factotum relies on, and only warns when the version cannot be read. |

A harness also needs a way to run the **deny hook** before each tool call, because
that is how [blocked owners](concepts/blocked-owners.md) are enforced. The hook
command is `factotum hook <client>`: it reads a JSON payload (`tool_name`,
`tool_input` and `cwd`) on standard input and prints a deny decision.

Launch settings for the harness are written under the client's `state/` folder
at each launch, so the client's own files are never rewritten.

## Claude Code

Claude Code is the supported harness, with a minimum version of **2.1.295**.
The hook relies on its support for blocking a tool call when the hook itself
fails.

Factotum starts it as:

```text
claude [--continue] --model <model> [--autocompact 150k] --agents <json>
       --settings <state/claude-settings.json>
       [--mcp-config <global .mcp.json> <client .mcp.json>]
       --append-system-prompt <lead prompt>
```

| Part | How Factotum uses it |
|---|---|
| `--continue` | Added unless you pass `fresh`, and only when Claude Code already has a saved chat for the workspace. |
| `--model` | The lead's `model` setting (default `sonnet`). |
| `--autocompact` | Sets a 150k-token auto-compact window. Left out when you have [chosen a size](reference/files.md#compact-window). |
| `--agents` | One agent per role file, built from the built-in, global and client layers, with `models` applied. |
| `--settings` | The client's `.claude/settings.json` plus the deny hook, the `plugins` setting and a status line with the client and its connectors, written to `state/claude-settings.json`. |
| `--mcp-config` | The global `.mcp.json` and the client's, when they exist. |
| `--append-system-prompt` | The lead, the technical style, the personality, then `notes.md` and `threads.md`. |

Before launching, `claude --version` is checked. A missing `claude` stops with
`claude was not found on PATH`; an older version stops with `Claude Code <x> is
too old: Factotum needs 2.1.295 or later`; an unreadable version warns and
continues.

### The status line

Factotum's status line is the Factotum bar. It sits at the bottom of the Claude
Code screen in two rows:

```text
factotum: acme
connectors: jira ok · github reauth · db not connected · notes ok +1 more
```

- **Row 1** is `factotum: <client>`. It shows on every launch, unless the status
  line steps aside (see below).
- **Row 2** lists the connectors from the global `.mcp.json` and the client's
  `.mcp.json`, in file order, without repeats. It is left out when there are no
  connectors. Each name keeps letters, digits, `.`, `_` and `-`; any other run of
  characters becomes one `-`, and a name is cut to 24 characters.
- **Words.** Up to four names are shown, each with its state word: `connected`
  shows `ok`, `needs-auth` shows `reauth`, and `failed` shows `not connected`.
  Any other status, or a state not known yet, shows the name alone. Names beyond
  the fourth are counted as ` +N more`.
  The bar prints the words only. The `●` ok, `◐` reauth and `○` not connected glyphs
  in the [connector guide](guides/connectors.md) are just a legend.
- **Width.** When Claude Code gives the terminal width in `COLUMNS`, row 2 is
  right-aligned to that width minus 4 columns, if it fits. Otherwise, or when the
  width is not known, row 2 starts at the left.

**Where the words come from.** The status line never runs Claude Code itself.
The words come from a check that Factotum starts in the background:

- Each time the status line runs (every 10 seconds, set by `refreshInterval`), it
  reads the client's `state/connectors.json` (see
  [Files](reference/files.md)). The words show while that check is less than 180
  seconds old. After that the names show alone, until a newer check finishes.
- When the saved check is 45 seconds old or more, and no check is running, the
  status line starts `connector-state <client>` as a detached process and returns
  at once. The status line does not wait for it.
- The check opens a quiet `claude -p` session with the same connector files. Hooks
  are off, there is no saved session, and the check is stopped after 25 seconds at
  most. It keeps names and words only, and writes them to `state/connectors.json`
  with owner-only permissions (0600). No URL, header or environment value is written.
- Only one check runs per client. A `state/connectors.lock` file marks a running
  check. A lock older than 30 seconds is treated as left over and replaced.
- Checks run only while a session of that client is open and shows the status
  line. With no session open, the words age out after three minutes.

A new check starts about 45 seconds after the last one was saved, so a change in
a connector's state usually shows within about a minute, and within about two
minutes at most.

**Stepping aside.** Factotum adds its line only when no status line is set:

- A `statusLine` object in the client's own Claude settings is kept, and Factotum
  adds none.
- A `statusLine` object in your own Claude Code settings also means Factotum adds
  none. When `status_line` is on, Factotum prints one `note:` line at launch.
- `status_line: false` turns off both rows. See [Settings](reference/settings.md).

An old `bar` key does nothing. It is ignored with the unknown-key warning, printed
once.

**Check it.** To see the rows on a live machine, use a client with a connector
that fails to start, for example a `broken` server whose `command` is a program
that does not exist. Run `factotum <client>`, do not type, and wait about a
minute. Row 2 should show `broken not connected`. Fix the connector and wait
again: its word changes within about a minute. If row 2 stays at the left, Claude
Code may be trimming the leading spaces of the row. The rest works the same.

You can also install the repository as a Claude Code plugin; see
[Use as a plugin](guides/plugin.md).

## Add a harness

Adding one is a small, contained change in `factotum.py`:

1. Write a launch function that returns the harness's argument list and the
   workspace folder, using `resolve(client)` for settings and the same lead
   prompt and role files.
2. Write a version check that raises a settings error when the harness is too
   old or missing.
3. Add one line to the `HARNESSES` table, keyed by the harness name.
4. Make the harness run `factotum hook <client>` before tool calls, so blocked
   owners are enforced.
5. Add tests in `tests/` (they use a stub program on `PATH`, never the real
   harness), and update this page. See [Development](development.md) and
   [Contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md).

Until a second harness is added and tested, this page is the only place that
says what "supported" means: **Claude Code only**.

## Planned

Other harnesses are planned. The names are not listed here on purpose: nothing
listed is promised, and none of them works today.
