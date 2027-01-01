# Factotum: design

Factotum is a small launcher for Claude Code. `factotum <client>` reads one
client's settings and starts a lead agent in that client's workspace, in your
own terminal. The lead plans work with OpenSpec and hands each piece to a
focused sub-agent group (design, planner, build, review, research, security, docs and
triage), then gives you a short readout.

## Principles

- One command, one terminal. The lead is a normal Claude Code session.
- A client is a folder, and only what differs from the global defaults lives
  there. Every file is optional.
- Settings are plain JSON with nine keys; unknown keys warn and are ignored.
- The guard is a hook that denies tool calls reaching an owner on the
  `blocked_owners` list. It is a seatbelt for mistakes, not a security
  boundary.
- Nothing is pushed, merged or published without the user's yes. The same hook
  enforces it: it denies outward calls by sub-agents and makes the harness ask
  the user for the lead's.

## Layout

```
~/.factotum/                     # global
  factotum.settings.json
  .mcp.json
  lead.md flow.md personality.md style.md RULES.md
  roles/<role>.md
~/.factotum/clients/<client>/    # one per client
  factotum.settings.json
  .mcp.json
  .claude/settings.json
  lead.md flow.md personality.md style.md RULES.md
  roles/<role>.md
  notes.md                       # you write it
  threads.md                     # the lead keeps it
  state/claude-settings.json     # written at each launch
```

For each markdown file the client's copy beats the global one, which beats the
built-in one. The global and client `.mcp.json` files both load.

## Source files

| Path | Role |
| --- | --- |
| `factotum.py` | The core: settings, launch, client commands, `use`, `upgrade`, the guard |
| `bin/factotum` | Launcher that resolves symlinks (so `fct` works) and runs the core |
| `lead.md` | The built-in lead prompt |
| `flow.md` | The built-in OpenSpec flow, switching and go mode, read from disk on demand |
| `sub_agents/` | `RULES.md` plus one markdown file per built-in role |
| `personalities/`, `styles/` | Built-in voices and commit styles |
| `scripts/` | Packaging and release helpers |
| `install.sh`, `uninstall.sh` | The macOS installer, which needs Homebrew and links `~/bin/factotum` to `bin/factotum` in this clone, and the uninstaller |
| `docs/` | The user and developer guides, published as the docs site |
| `openspec/` | Living specs and change history |

## Launch

1. Load the global and client settings and report where each value came from.
2. Check that Claude Code is new enough (2.1.295 or later).
3. Build the lead's system prompt from `lead.md`, style, personality (plus the
   default sub-agent names when it has no `## Sub-agent names` section), the
   client's `notes.md` and `threads.md` in full, and a `flow:` line with the path
   of `flow.md`. The OpenSpec flow text itself is not in the prompt: the lead reads
   it from that path when it plans, builds, finishes, archives or switches a change. Build each sub-agent's prompt from its
   role file, then the shared rules and style as written. The personality is
   not sent to sub-agents.
4. Write the client's Claude settings to `state/claude-settings.json` (the
   guard hook, the plugins the client enables, a status line with the
   client and its connectors, and deny rules that block Edit and Write on the
   Factotum settings file).
5. Start `claude` in the client's workspace with those files, and a 150k-token
   auto-compact window unless the user has chosen a size. `factotum
   <client> fresh` starts a new chat; otherwise the last chat continues.
6. The status line runs `factotum.py status-line <client>` every 10 seconds. It prints the
   client row and the connectors row from `state/connectors.json`. When that check
   is 45 seconds old or more and no check is running (`state/connectors.lock`), it
   starts `factotum.py connector-state <client>` detached and returns at once.
   After the connectors row, it adds a plan row (`plan:` in the plain look)
   from the newest `projects/*/repos/*/openspec/changes/*/tasks.md` under the
   client's workspace, skipping `archive`, with the change's done/total count
   (and next task in the plain look). The look is themed (purple badge,
   state dots, short names, a plan bar) unless `visuals` is false or `NO_COLOR`
   is set non-empty; the plain look is the rows above as text. The same switch
   governs the Claude look at launch: when visuals are on, the launch settings
   set the `theme`, `spinnerVerbs` and `spinnerTipsOverride` keys, and
   `--plugin-dir look/` loads the theme-only plugin. When visuals are off, factotum
   does not set those keys, but the launch settings start from the client's own
   `.claude/settings.json`, so any `theme` or `spinnerVerbs` set there still
   applies. Factotum reads the user's and client's Claude settings and never
   writes them.

## Where to read more

- [README](README.md) and the guides under `docs/`.
- `openspec/specs/` for the behavior each part promises.
