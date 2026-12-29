# files and folders

where every file lives, who writes it and what it does.

## global: `~/.factotum/`

| path | written by | purpose |
|---|---|---|
| `factotum.settings.json` | you | global [settings](settings.md). |
| `.mcp.json` | you | connectors for every client. loads together with the client's file. |
| `lead.md` | you | replaces the built-in lead for every client without its own. |
| `personality.md` | you | voice for every client without its own. |
| `style.md` | you | technical style for every client without its own. |
| `RULES.md` | you | replaces the built-in sub-agent rules. |
| `roles/<role>.md` | you | overrides a built-in role, or adds a role, for every client. |

all are optional, and so is the folder: factotum treats missing files as empty.

## one client: `~/.factotum/clients/<client>/`

| path | written by | purpose |
|---|---|---|
| `factotum.settings.json` | `client --new`, you | this client's settings. `{}` when nothing differs from the global file. |
| `.mcp.json` | you | this client's connectors. |
| `.claude/settings.json` | you | claude code's own settings for this client (permissions, environment, extra hooks). never rewritten by factotum. |
| `lead.md`, `personality.md`, `style.md`, `RULES.md` | you | per-client overrides. |
| `roles/<role>.md` | you | override or add a role for this client only. |
| `notes.md` | you | standing facts. see [notes and threads](../concepts/notes-and-threads.md). |
| `threads.md` | the lead | open threads. read at the start of every session. |
| `state/claude-settings.json` | factotum | written at each launch. do not edit. |
| `state/connectors.json` | factotum | the last connector check, written by the status line's background check: connector names and words only, owner-only (0600). the status line reads it. do not edit. |
| `state/connectors.lock` | factotum | present only while a connector check runs. do not edit. |

only the client folder is required. `notes.md` and `threads.md` exist only per
client.

!!! note "claude code"
    `state/claude-settings.json` is the settings file passed to claude code at
    launch. it is the client's `.claude/settings.json` plus factotum's one
    deny hook and the `plugins` setting. hook groups left by older factotum or
    agentdeck installs are dropped from it. a client's own file is only read.

    the file also sets a status line at the bottom of the screen: `factotum:
    <client>`, then a row with the connectors and their states, read from
    `state/connectors.json`. a `statusLine` object in the client's own claude settings
    (`.claude/settings.json` in the client folder) is kept as it is. if your own
    claude code settings (`~/.claude/settings.json`) set a `statusLine` object,
    factotum leaves yours showing and prints one `note:` line at launch. only an
    object counts as a status line: a `null` or other non-object `statusLine`
    in either file is ignored.

    `status_line: false` in a factotum settings file turns off both rows
    and that note. a client's own `statusLine` is still passed through.

    a `statusLine` in the workspace's own `.claude/settings*.json` is hidden by
    factotum's line, because `--settings` outranks project settings. to keep
    it, set `statusLine` in the client's own claude settings, or set
    `status_line: false`.

### compact window

claude code compacts (summarizes) older conversation when the context nears the
auto-compact window. factotum starts the lead with a window of 150k tokens
unless you have chosen a size. to choose one:

- run `/autocompact 300k` in the session. it applies at once, and claude code
  saves it in `~/.claude/settings.json` for later launches.
- or set `"autoCompactWindow": 300000` in the client's `.claude/settings.json`
  for one client, or in `~/.claude/settings.json` for every session.

a size in the client's file outranks `/autocompact`: the command saves your
size, but the session keeps the file's. change or remove it in the file.

`/autocompact` saves a size per model, and so can claude code's own prompt about
its 400k default. once either file holds a size for any model, factotum's
default is off, and models without a saved size use claude code's own default.
a top-level `autoCompactWindow` covers every model. `/autocompact auto` also
counts as a choice; to get factotum's 150k back, remove the saved
`autoCompactWindow` entries.

factotum's default hides a size in the workspace's own `.claude/settings*.json`
or in managed settings. once the default is off, those sizes apply again and
outrank `/autocompact`.

## built-ins in the install

these ship with factotum and are used when neither the client nor the global
folder has its own copy. they are read-only for you; copy one to override it.

| path (in the install) | purpose |
|---|---|
| `lead.md` | the lead's role. |
| `sub_agents/RULES.md` | the shared sub-agent rules. |
| `sub_agents/<role>.md` | the seven role files: `design`, `build`, `review`, `research`, `security`, `docs`, `triage`. |
| `personalities/default.md`, `focused.md`, `playful.md` | the built-in voices. |
| `styles/conventional.md` | the built-in technical style. |

on homebrew the install is under `$(brew --prefix factotum)/libexec`; on a
source clone it is the checkout.

## your workspaces

the folder named by `workspace` (default `~/factotum/<client>`) is where the
lead runs. its layout is described in
[the lead and its roles](../concepts/lead-and-roles.md). factotum creates the
folder at launch if it is missing and touches nothing else in it.

## minimum harness version

| harness | minimum |
|---|---|
| claude code | 2.1.295 |

factotum checks it at every launch. see [harnesses](../harness.md).
