# files and folders

where every file lives, who writes it and what it does.

## global: `~/.factotum/`

| path | written by | purpose |
|---|---|---|
| `factotum.settings.json` | you | global [settings](settings.md). |
| `.mcp.json` | you | connectors for every client. loads together with the client's file. |
| `lead.md` | you | replaces the built-in lead for every client without its own. |
| `flow.md` | you | replaces the built-in openspec flow for every client without its own. read from disk when the lead needs it. |
| `personality.md` | you | voice, tone and sub-agent names for the lead, for every client without its own. sub-agents get no personality. |
| `style.md` | you | technical style for the lead and every sub-agent, for every client without its own. |
| `RULES.md` | you | replaces the built-in sub-agent rules, which are keyed and state the result footer. sent to every sub-agent. |
| `roles/<role>.md` | you | overrides a built-in role, or adds a role, for every client. |

all are optional, and so is the folder: factotum treats missing files as empty.

## one client: `~/.factotum/clients/<client>/`

| path | written by | purpose |
|---|---|---|
| `factotum.settings.json` | `client --new`, you | this client's settings. `{}` when nothing differs from the global file. |
| `.mcp.json` | you | this client's connectors. |
| `.claude/settings.json` | you | claude code's own settings for this client (permissions, environment, extra hooks). never rewritten by factotum. |
| `lead.md`, `flow.md`, `personality.md`, `style.md`, `RULES.md` | you | per-client overrides. |
| `roles/<role>.md` | you | override or add a role for this client only. |
| `notes.md` | you | standing facts. see [notes and threads](../concepts/notes-and-threads.md). |
| `threads.md` | the lead | open threads. read at the start of every session. |
| `state/claude-settings.json` | factotum | written at each launch. do not edit. |
| `state/connectors.json` | factotum | the last connector check, written by the status line's background check: connector names and words only, owner-only (0600). the status line reads it. do not edit. |
| `state/focus.json` | factotum | the change in focus: `{"project", "repo", "change"}`, written only by `factotum switch`, owner-only (0600). the status line and `factotum list` read it. a missing or damaged file means no focus. do not edit. |
| `state/connectors.lock` | factotum | present only while a connector check runs. do not edit. |

only the client folder is required. `notes.md` and `threads.md` exist only per
client.

!!! note "claude code"
    `state/claude-settings.json` is the settings file passed to claude code at
    launch. it is the client's `.claude/settings.json` plus factotum's one
    deny hook and the `plugins` setting. hook groups left by older factotum
    installs are dropped from it. a client's own file is only read.

    the same file also gets: a `permissions.deny` entry for `Edit` and for
    `Write` on factotum's settings file (so the lead cannot change it); the
    `disableAllHooks` key removed; and `permissions.defaultMode` removed when it
    is `bypassPermissions`. the other `permissions` entries are kept.

    the deny hook checks paths by where a file resolves to, not by its name in
    the text of a call. see [the outward guard](../concepts/outward-guard.md#settings-files-are-checked-by-path).

    the file also sets a status line at the bottom of the screen: `factotum:
    <client>`, then a row with the connectors and their states, read from
    `state/connectors.json` (or `no connectors` when a known client has none; a
    client factotum does not know, and the one-row fallback, show the first row
    alone), then a plan row for the active change: the one
    `factotum switch` put in focus (`state/focus.json`) while its folder exists,
    otherwise the newest `tasks.md` of an open change in the client's workspace
    (its `projects/*/repos/*/openspec/changes/` folders, `archive` skipped), read live from that file. a `statusLine` object in the client's own claude settings
    (`.claude/settings.json` in the client folder) is kept as it is. only an
    object counts as a status line: a `null` or other non-object `statusLine`
    there is ignored. a `statusLine` in your own claude code settings
    (`~/.claude/settings.json`) or in the workspace's `.claude/settings.json` or
    `.claude/settings.local.json` does not stop factotum's line from showing in
    factotum launches.

    `status_line: false` in a factotum settings file turns off all rows, so
    connector states are not shown either. a client's own `statusLine` is still
    passed through.
    the rows are themed by default; `visuals: false` in a factotum settings
    file, or `NO_COLOR` set to a non-empty value, prints the plain rows. with
    the look on, the launch settings always hold a `theme`
    (`custom:factotum-look:factotum`), `spinnerVerbs` and `spinnerTipsOverride`,
    whatever the client's or your claude settings hold; the hook and status line
    are written either way. the theme comes from the `look/` folder next to
    `factotum.py`.

    factotum's line wins only in factotum launches: `--settings` outranks your
    user and workspace settings, and factotum never writes `~/.claude` or the
    workspace's `.claude` folder, so a plain `claude` session keeps your own
    status line. to show another line in factotum launches, set `statusLine` in
    the client's own claude settings, or set `status_line: false`.

### compact window

claude code compacts (summarizes) older conversation when the context nears the
auto-compact window. factotum starts the lead with `--autocompact 150k` unless
your claude settings already choose a size.

factotum reads two files, and only these two:

- the client's `.claude/settings.json`, in the client folder;
- your `~/.claude/settings.json`.

in each file it looks for an `autoCompactWindow` value, at the top level or in
any entry of `modelSettings` (`/autocompact` saves its size there, per model).
a value counts as a choice when it is not `null`. if either file has one,
factotum passes no `--autocompact` flag, and claude code uses the size it finds.
factotum does not decide which file wins; it only checks that a choice exists.

factotum does not read the workspace's own settings or managed settings, so a
size set only there does not stop the default.

to choose a size, run `/autocompact <size>` in the session, or set
`autoCompactWindow` at the top level of the client's `.claude/settings.json`.
to get factotum's 150k back, remove the saved `autoCompactWindow` entries from
those two files.

## built-ins in the install

these ship with factotum and are used when neither the client nor the global
folder has its own copy. copy one into your folder to override it.

| path (in the install) | purpose |
|---|---|
| `lead.md` | the lead's role: the keyed rules (gates, size, threads, dispatch). |
| `flow.md` | the openspec flow, switching and go mode. read from disk when the lead needs it. |
| `sub_agents/RULES.md` | the shared sub-agent rules: one keyed rule per line, with the result footer. sent to every sub-agent with the role body and the style. |
| `sub_agents/<role>.md` | the eight role files: `design`, `planner`, `build`, `review`, `research`, `security`, `docs`, `triage`. |
| `personalities/default.md`, `focused.md`, `playful.md` | the built-in voices. `default.md` also holds the default sub-agent names (`## Sub-agent names`), which the lead uses when a personality has no such section. |
| `styles/conventional.md` | the built-in technical style. |

on homebrew the install is under `$(brew --prefix factotum)/libexec`; on a
source clone it is the checkout.

## your workspaces

the folder named by `workspace` (default `~/factotum/<client>`) is where the
lead runs. its layout is described in
[the lead and its roles](../concepts/lead-and-roles.md). factotum creates the
folder and a starter `INDEX.md` at launch if they are missing. an existing
`INDEX.md` is not rewritten, with one exception: an `INDEX.md` from an older
factotum, whose repo table has the old header (for example `| Project | Repo |
What it is | Base for features | Notes |`), is migrated at launch to the current
table. the migration keeps every row and its base, appends the extra columns
(project, what it is, notes) after `gotchas`, and saves the original as
`INDEX.md.bak` (then `INDEX.md.bak.1`, and so on) with mode `0600`. if the
migration fails, factotum warns and leaves the file alone. a table that already
has the current header is left as it is, so a second launch changes nothing.
the lead keeps the file current (a client with its own `lead.md` gets the file
without that instruction).

## minimum harness version

| harness | minimum |
|---|---|
| claude code | 2.1.295 |

factotum checks it at every launch. see [harnesses](../supported-harnesses.md).
