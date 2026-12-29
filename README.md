# Factotum

Factotum is an agent-agnostic command-line tool. It loads one client's settings
and launches an agent harness in that client's workspace, in your terminal. The
agent it starts is a lead that hands work to focused sub-agent groups (design,
build, review, research, QA, security and more) and gives you a concise readout.

Claude Code is the only supported harness today. Another harness later is one
more entry in a lookup, not a rewrite.

## Quick start

**1. Install.** You need:

- [Claude Code](https://claude.com/claude-code) 2.1.295 or later
- [OpenSpec](https://github.com/Fission-AI/OpenSpec), the `openspec` CLI, on Node
  22.20 or later: `npm install -g @fission-ai/openspec@latest` (Factotum is tested
  with OpenSpec 2.x)
- Python 3 and Git

Then install Factotum and run its setup check once:

```sh
brew install antch57/tap/factotum
factotum setup
```

`factotum setup` reports the plugins Factotum relies on and the `openspec` CLI.
If something is missing it shows the exact commands and asks before it runs
them. Factotum never runs `npm` itself.

Once the tap is tapped, `brew install fct` works too: the tap carries an alias.
To try prereleases, install the beta formula `factotum-beta` instead (it
conflicts with the stable one); see [Install and update](docs/install.md) for
switching between them. Factotum is MIT licensed.

(No Homebrew? Clone the repository, run `./install.sh`, then run `factotum setup`;
see [Install and update](docs/install.md).)

**2. Start a client.** A client is one body of work with its own settings, notes
and workspace. Everything lives under `~/.factotum/clients/<client>/`; only the
folder is required, every file in it is optional.

```sh
factotum client --new acme
factotum acme          # or the short form: fct acme
```

**3. Talk to the lead.** Ask for something in plain words, for example:

> Add a `--json` flag to the export command in the acme-api repo.

The lead sends the design group to plan it with OpenSpec, then asks you to
approve the proposal. After you approve, the build group works through the
tasks, a review runs, and nothing is pushed until you say yes.

## Commands

```sh
factotum                  # list clients
factotum <client>         # start the lead, continuing the last chat
factotum <client> fresh   # start with a brand-new chat
factotum config <client>  # every setting, its value and where it came from
factotum setup            # check the relied-on plugins and openspec; installs missing plugins after you say yes
fct <client>              # the same command, shorter
```

## Layout

```
~/.factotum/                     # global
  factotum.settings.json         # global settings
  .mcp.json                      # optional: MCP servers for every client
  lead.md personality.md style.md RULES.md   # optional global overrides of the built-ins
  roles/<role>.md                # optional: override a built-in role or add one
~/.factotum/clients/<client>/    # one per client; the only place client files live
  factotum.settings.json         # optional: client overrides
  .mcp.json                      # optional: client MCP servers
  .claude/settings.json          # optional: the client's own Claude settings
  lead.md personality.md style.md RULES.md   # optional per-client overrides
  roles/<role>.md                # optional: made only to override or add a role
  notes.md                       # optional: standing facts and lessons (you write it)
  threads.md                     # optional: open threads (the lead keeps it)
  state/claude-settings.json     # written at each launch
```

For each markdown file the client's copy beats the global one, which beats the
built-in one. `.mcp.json` is the exception: the global and the client file both
load. See [Clients](docs/concepts/clients.md) for details.

## Switching between clients

Each launch reads only that client's folder plus the global files, so switching
is quit and relaunch.

```sh
factotum client --new acme        # workspace ~/code/acme, a note "Uses Jira", MCP file: y
factotum client --new personal    # workspace ~/code/personal, copy personality: y
factotum client --edit acme mcp       # add acme's connectors, tokens as ${ACME_JIRA_TOKEN}
factotum client --edit acme settings  # {"blocked_owners": ["othercorp"], "models": {"security": "opus"}}
factotum client --edit personal personality   # a more casual voice
factotum acme       # Jira connector, othercorp blocked, security on opus, default voice, in ~/code/acme
# quit, then:
factotum personal   # no Jira, global blocked list only, default models, casual voice, in ~/code/personal
# the short alias does the same:
fct acme
```

`fct` is installed by Homebrew as a link to `factotum`; a checkout install
(`install.sh`) links only `factotum`.

Edits to `lead.md`, `notes.md` or `threads.md` reach the lead after
`factotum <client> fresh`. A continued chat may keep the system prompt it was
first given.

## Learn more

The full docs site is published on GitHub Pages at
`https://antch57.github.io/factotum/`. The pages below are the same files.

- [Getting started](docs/getting-started.md) and [Install and update](docs/install.md)
- Concepts: [clients](docs/concepts/clients.md), [the lead and its roles](docs/concepts/lead-and-roles.md),
  [notes and threads](docs/concepts/notes-and-threads.md),
  [blocked owners](docs/concepts/blocked-owners.md) (keep agents out of GitHub accounts you list),
  [how work flows](docs/concepts/workflow.md)
- [Switching clients](docs/switching.md)
- Guides: [connectors](docs/guides/connectors.md), [roles and models](docs/guides/roles-and-models.md),
  [personality](docs/guides/personality.md), [blocking owners](docs/guides/blocked-owners.md),
  [the plugin](docs/guides/plugin.md)
- Reference: [commands](docs/reference/commands.md), [settings](docs/reference/settings.md),
  [files](docs/reference/files.md)
- [Harnesses](docs/harness.md), [Security](docs/security.md) and [FAQ](docs/faq.md)
- [How releases ship](docs/release.md), [Development](docs/development.md) and
  [Contributing](CONTRIBUTING.md)
