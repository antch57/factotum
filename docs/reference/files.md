# Files and folders

Where every file lives, who writes it and what it does.

## Global: `~/.factotum/`

| Path | Written by | Purpose |
|---|---|---|
| `factotum.settings.json` | You | Global [settings](settings.md). |
| `.mcp.json` | You | Connectors for every client. Loads together with the client's file. |
| `lead.md` | You | Replaces the built-in lead for every client without its own. |
| `personality.md` | You | Voice for every client without its own. |
| `style.md` | You | Technical style for every client without its own. |
| `RULES.md` | You | Replaces the built-in sub-agent rules. |
| `roles/<role>.md` | You | Overrides a built-in role, or adds a role, for every client. |

All are optional, and so is the folder: Factotum treats missing files as empty.

## One client: `~/.factotum/clients/<client>/`

| Path | Written by | Purpose |
|---|---|---|
| `factotum.settings.json` | `client --new`, you | This client's settings. `{}` when nothing differs from the global file. |
| `.mcp.json` | You | This client's connectors. |
| `.claude/settings.json` | You | Claude Code's own settings for this client (permissions, environment, extra hooks). Never rewritten by Factotum. |
| `lead.md`, `personality.md`, `style.md`, `RULES.md` | You | Per-client overrides. |
| `roles/<role>.md` | You | Override or add a role for this client only. |
| `notes.md` | You | Standing facts. See [Notes and threads](../concepts/notes-and-threads.md). |
| `threads.md` | The lead | Open threads. Read at the start of every session. |
| `state/claude-settings.json` | Factotum | Written at each launch. Do not edit. |

Only the client folder is required. `notes.md` and `threads.md` exist only per
client.

!!! note "Claude Code"
    `state/claude-settings.json` is the settings file passed to Claude Code at
    launch. It is the client's `.claude/settings.json` plus Factotum's one
    deny hook and the `plugins` setting. Hook groups left by older Factotum or
    AgentDeck installs are dropped from it. A client's own file is only read.

    The file also sets a status line, `factotum: <client>`, at the bottom of the
    screen. A `statusLine` object in the client's own Claude settings
    (`.claude/settings.json` in the client folder) is kept as it is. If your own
    Claude Code settings (`~/.claude/settings.json`) set a `statusLine` object,
    Factotum leaves yours showing and prints one `note:` line at launch. Only an
    object counts as a status line: a `null` or other non-object `statusLine`
    in either file is ignored.

    `status_line: false` in a Factotum settings file turns off Factotum's line
    and that note. A client's own `statusLine` is still passed through.

    A `statusLine` in the workspace's own `.claude/settings*.json` is hidden by
    Factotum's line, because `--settings` outranks project settings. To keep
    it, set `statusLine` in the client's own Claude settings, or set
    `status_line: false`.

### Compact window

Claude Code compacts (summarizes) older conversation when the context nears the
auto-compact window. Factotum starts the lead with a window of 150k tokens
unless you have chosen a size. To choose one:

- Run `/autocompact 300k` in the session. It applies at once, and Claude Code
  saves it in `~/.claude/settings.json` for later launches.
- Or set `"autoCompactWindow": 300000` in the client's `.claude/settings.json`
  for one client, or in `~/.claude/settings.json` for every session.

A size in the client's file outranks `/autocompact`: the command saves your
size, but the session keeps the file's. Change or remove it in the file.

`/autocompact` saves a size per model, and so can Claude Code's own prompt about
its 400k default. Once either file holds a size for any model, Factotum's
default is off, and models without a saved size use Claude Code's own default.
A top-level `autoCompactWindow` covers every model. `/autocompact auto` also
counts as a choice; to get Factotum's 150k back, remove the saved
`autoCompactWindow` entries.

Factotum's default hides a size in the workspace's own `.claude/settings*.json`
or in managed settings. Once the default is off, those sizes apply again and
outrank `/autocompact`.

## Built-ins in the install

These ship with Factotum and are used when neither the client nor the global
folder has its own copy. They are read-only for you; copy one to override it.

| Path (in the install) | Purpose |
|---|---|
| `lead.md` | The lead's role. |
| `sub_agents/RULES.md` | The shared sub-agent rules. |
| `sub_agents/<role>.md` | The seven role files: `design`, `build`, `review`, `research`, `security`, `docs`, `triage`. |
| `personalities/default.md`, `focused.md`, `playful.md` | The built-in voices. |
| `styles/conventional.md` | The built-in technical style. |
| `mods/factotum-bar/` | The Claude Code mod that draws the [Factotum bar](../harness.md). A Factotum launch loads it with `--plugin-dir` when `bar` is on. Other Claude Code sessions do not load it. |

The bar's folder is not an override: copy nothing into it. It is loaded only
by a Factotum launch.

The bar also uses one environment variable, `FACTOTUM_BAR`, which Factotum sets
for the session when the bar is on. It is a JSON object with the client name,
the cleaned connector names and the command that checks their state. It holds
no URL, header, environment value or token from a connector entry. Factotum
does not write it to any file.

On Homebrew the install is under `$(brew --prefix factotum)/libexec`; on a
source clone it is the checkout.

## Your workspaces

The folder named by `workspace` (default `~/factotum/<client>`) is where the
lead runs. Its layout is described in
[The lead and its roles](../concepts/lead-and-roles.md). Factotum creates the
folder at launch if it is missing and touches nothing else in it.

## Minimum harness version

| Harness | Minimum |
|---|---|
| Claude Code | 2.1.295 |

Factotum checks it at every launch. See [Harnesses](../harness.md).
