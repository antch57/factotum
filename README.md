# factotum

<p align="center"><img src="docs/assets/logo.svg" width="64" alt="factotum logo"></p>
<p align="center">
  <b><a href="https://antch57.github.io/factotum/">docs site</a></b> ·
  <a href="docs/install.md">install</a> ·
  <a href="https://github.com/antch57/factotum/releases">releases</a>
</p>

factotum is a command-line tool. it loads one client's settings
and launches an agent harness in that client's workspace, in your terminal. the
agent it starts is a lead that hands work to focused sub-agent groups (design, planner,
build, review, research, security, docs and triage) and gives you a concise readout.

factotum launches claude code.

## quick start

**1. install.** you need:

- [claude code](https://claude.com/claude-code) 2.1.295 or later
- [openspec](https://github.com/Fission-AI/OpenSpec), the `openspec` CLI, on node
  22.20 or later: `npm install -g @fission-ai/openspec@latest` (factotum is tested
  with openspec 2.x)
- python 3 and git

then install factotum and run its setup check once:

```sh
brew install antch57/tap/factotum
factotum setup
```

`factotum setup` reports the plugins factotum relies on and the `openspec` CLI.
if something is missing it shows the exact commands and asks before it runs
them. factotum never runs `npm` itself.

once the tap is tapped, `brew install fct` works too: the tap carries an alias.
to try prereleases, install the beta formula `factotum-beta` (or `fct-beta`)
instead (it conflicts with the stable one). every release also has a keg-only
`factotum@<version>` formula for pinning an older one (`factotum use <version>` installs and links it); see [install and update](docs/install.md) for
switching between them. `factotum upgrade` upgrades the stable formula and `factotum upgrade --beta` only the beta one. factotum is MIT licensed.

(no homebrew? `./install.sh` in a clone of the repository needs homebrew too, and runs on
macos only; see [install and update](docs/install.md).)

**2. start a client.** a client is one body of work with its own settings, notes
and workspace. everything lives under `~/.factotum/clients/<client>/`; only the
folder is required, every file in it is optional.

```sh
factotum client --new acme
factotum acme          # or the short form: fct acme
```

**3. talk to the lead.** ask for something in plain words, for example:

> add a `--json` flag to the export command in the acme-api repo.

the lead sends the design group to plan it with openspec, then asks you to
approve the proposal. after you approve, the build group works through the
tasks, a code review and a security review run once in parallel before the pull
request opens, and nothing is pushed until you say yes.

## commands

```sh
factotum                  # list clients
factotum <client>         # start the lead, continuing the last chat
factotum <client> fresh   # start with a brand-new chat
factotum config <client>  # every setting, its value and where it came from
factotum list <client>    # list the changes in flight, * on the one in focus
factotum switch <client> <change>  # move the focus to one change in flight
factotum setup            # check the relied-on plugins and openspec; installs missing plugins after you say yes
fct <client>              # the same command, shorter
```

## layout

```
~/.factotum/                     # global
  factotum.settings.json         # global settings
  .mcp.json                      # optional: MCP servers for every client
  lead.md flow.md personality.md style.md RULES.md   # optional global overrides of the built-ins
  roles/<role>.md                # optional: override a built-in role or add one
~/.factotum/clients/<client>/    # one per client; the only place client files live
  factotum.settings.json         # optional: client overrides
  .mcp.json                      # optional: client MCP servers
  .claude/settings.json          # optional: the client's own Claude settings
  lead.md flow.md personality.md style.md RULES.md   # optional per-client overrides
  roles/<role>.md                # optional: made only to override or add a role
  notes.md                       # optional: standing facts and lessons (you write it)
  threads.md                     # optional: open threads (the lead keeps it)
  state/claude-settings.json     # written at each launch
  state/focus.json               # written by factotum switch: the change in focus
```

for each markdown file the client's copy beats the global one, which beats the
built-in one. `.mcp.json` is the exception: the global and the client file both
load. see [clients](docs/concepts/clients.md) for details.

## switching between clients

each launch reads only that client's folder plus the global files, so switching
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

`fct` is installed by homebrew as a link to `factotum`; a checkout install
(`install.sh`) links only `factotum`.

edits to `lead.md`, `notes.md` or `threads.md` reach the lead after
`factotum <client> fresh`. `flow.md` is read from disk when the lead needs it. a continued chat may keep the system prompt it was
first given.

## learn more

the full docs site is published on github pages at
`https://antch57.github.io/factotum/`. the pages below are the same files.

- [getting started](docs/getting-started.md) and [install and update](docs/install.md)
- concepts: [clients](docs/concepts/clients.md), [the lead and its roles](docs/concepts/lead-and-roles.md),
  [notes and threads](docs/concepts/notes-and-threads.md),
  [blocked owners](docs/concepts/blocked-owners.md) (keep agents out of github accounts you list),
  [how work flows](docs/concepts/workflow.md),
  [the outward guard](docs/concepts/outward-guard.md)
- [switching clients](docs/switching.md)
- guides: [connectors](docs/guides/connectors.md), [roles and models](docs/guides/roles-and-models.md),
  [personality](docs/guides/personality.md), [blocking owners](docs/guides/blocked-owners.md)
- reference: [commands](docs/reference/commands.md), [settings](docs/reference/settings.md),
  [files](docs/reference/files.md)
- [harnesses](docs/supported-harnesses.md), [security](docs/security.md) and [FAQ](docs/faq.md)
- [how releases ship](docs/release.md), [development](docs/development.md) and
  [contributing](CONTRIBUTING.md)
