# Clients

A client is one body of work with its own settings, connectors, voice, notes
and workspace. It is a folder, and only what differs from your global defaults
needs to be in it.

## The tree

```text
~/.factotum/                     # global: applies to every client
  factotum.settings.json         # global settings
  .mcp.json                      # optional: connectors for every client
  lead.md personality.md style.md RULES.md    # optional overrides of the built-ins
  roles/<role>.md                # optional: override a built-in role or add one
  clients/
    acme/                        # one folder per client
      factotum.settings.json     # optional: this client's settings
      .mcp.json                  # optional: this client's connectors
      .claude/settings.json      # optional: the harness's own settings, see Files
      lead.md personality.md style.md RULES.md  # optional per-client overrides
      roles/<role>.md            # optional: override or add a role for this client only
      notes.md                   # optional: standing facts (you write it)
      threads.md                 # optional: open threads (the lead keeps it)
      state/                     # written at each launch; do not edit
```

Only the client folder itself is required. Every file inside it is optional.
Client folders always live in `~/.factotum/clients/`; there is no setting to
move them.

## Precedence

For each markdown file the **client's copy beats the global copy, which beats
the built-in one**. The winner replaces the others whole: there is no merging
of text.

```mermaid
flowchart LR
    C["client folder"] -->|else| G["global folder"]
    G -->|else| B["built-in"]
```

| File | Client | Global | Built-in |
|---|---|---|---|
| `lead.md` | yes | yes | yes |
| `personality.md` | yes | yes | yes (`personalities/default.md`) |
| `style.md` | yes | yes | yes (`styles/conventional.md`) |
| `RULES.md` (sub-agent rules) | yes | yes | yes (`sub_agents/RULES.md`) |
| `roles/<role>.md` | yes | yes | yes (`sub_agents/<role>.md`) |
| `notes.md`, `threads.md` | yes | no | no |

Settings follow the same direction (client over global over built-in) but
merge by key; see [Settings](../reference/settings.md).

!!! warning "Whole-file replace"
    If you create `lead.md` for a client, that file *is* the lead's role for
    that client. Start from a copy of the built-in one with
    `factotum client --edit acme lead`, then change what you need.

## The exception: `.mcp.json`

Connector files do not override each other. The global `.mcp.json` and the
client's `.mcp.json` **both load**, global first. Use the global file for
connectors every client shares and the client file for the ones that are
private to one client. See [Add a connector](../guides/connectors.md).

## A launch reads only one client

A launch reads that client's folder and the global files, and nothing from
any other client. That is the whole isolation model, and it is why switching
is just quit and relaunch. See [Switching clients](../switching.md).

## Managing clients

```sh
factotum client --new <name>             # four skippable questions
factotum client --edit <name> [file]     # settings (default), notes, threads, lead, personality, style, mcp
factotum client --delete <name>          # needs a terminal; type the name to confirm
factotum client --list                   # same as bare `factotum`
```

Names use letters, digits, `.`, `_` and `-`, start with a letter or digit, and
cannot be one of the words Factotum reserves: `client`, `config`, `fresh`,
`hook`, `hook-auto`, `help`, `version`. A client folder that is a symbolic
link is refused. Details are in [Commands](../reference/commands.md).
