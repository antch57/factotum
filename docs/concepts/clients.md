# clients

a client is one body of work with its own settings, connectors, voice, notes
and workspace. it is a folder, and only what differs from your global defaults
needs to be in it.

## the tree

```text
~/.factotum/                     # global: applies to every client
  factotum.settings.json         # global settings
  .mcp.json                      # optional: connectors for every client
  lead.md flow.md personality.md style.md RULES.md    # optional overrides of the built-ins
  roles/<role>.md                # optional: override a built-in role or add one
  clients/
    acme/                        # one folder per client
      factotum.settings.json     # optional: this client's settings
      .mcp.json                  # optional: this client's connectors
      .claude/settings.json      # optional: the harness's own settings, see files
      lead.md flow.md personality.md style.md RULES.md  # optional per-client overrides
      roles/<role>.md            # optional: override or add a role for this client only
      notes.md                   # optional: standing facts (you write it)
      threads.md                 # optional: open threads (the lead keeps it)
      state/                     # written at each launch; do not edit
```

only the client folder itself is required. every file inside it is optional.
client folders always live in `~/.factotum/clients/`; there is no setting to
move them.

## precedence

for each markdown file the **client's copy beats the global copy, which beats
the built-in one**. the winner replaces the others whole: there is no merging
of text.

```mermaid
flowchart LR
    C["client folder"] -->|else| G["global folder"]
    G -->|else| B["built-in"]
```

| file | client | global | built-in |
|---|---|---|---|
| `lead.md` | yes | yes | yes |
| `flow.md` | yes | yes | yes (`flow.md`, read on demand) |
| `personality.md` | yes | yes | yes (`personalities/default.md`) |
| `style.md` | yes | yes | yes (`styles/conventional.md`) |
| `RULES.md` (sub-agent rules) | yes | yes | yes (`sub_agents/RULES.md`) |
| `roles/<role>.md` | yes | yes | yes (`sub_agents/<role>.md`) |
| `notes.md`, `threads.md` | yes | no | no |

settings follow the same direction (client over global over built-in) but
merge by key; see [settings](../reference/settings.md).

!!! warning "whole-file replace"
    if you create `lead.md` for a client, that file *is* the lead's role for
    that client. start from a copy of the built-in one with
    `factotum client --edit acme lead`, then change what you need.

## the exception: `.mcp.json`

connector files do not override each other. the global `.mcp.json` and the
client's `.mcp.json` **both load**, global first. use the global file for
connectors every client shares and the client file for the ones that are
private to one client. see [add a connector](../guides/connectors.md).

## a launch reads only one client

a launch reads that client's folder and the global files, and nothing from
any other client. that is the whole isolation model, and it is why switching
is just quit and relaunch. see [switching clients](../switching.md).

## managing clients

```sh
factotum client --new <name>             # four skippable questions
factotum client --edit <name> [file]     # settings (default), notes, threads, lead, flow, personality, style, mcp
factotum client --delete <name>          # needs a terminal; type the name to confirm
factotum client --list                   # same as bare `factotum`
```

names use letters, digits, `.`, `_` and `-`, start with a letter or digit, and
cannot be one of the words factotum reserves: `client`, `config`, `connector-state`,
`fresh`, `help`, `hook`, `list`, `setup`, `status-line`, `switch`, `upgrade`, `use` or `version`. a client
folder that is a symbolic link is refused. details are in [commands](../reference/commands.md).
