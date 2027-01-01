# commands

every command and flag. `fct` is a link to `factotum` and behaves identically
for every argument (homebrew installs both; a checkout install links only
`factotum`).

## at a glance

```sh
factotum                                   # list clients
factotum <client>                          # start the lead, continuing the last chat
factotum <client> fresh                    # start with a brand-new chat
factotum config <client>                   # every setting, its value and its source
factotum list <client>                     # list the changes in flight, * on the one in focus
factotum switch <client> <change>          # move the focus to one change in flight
factotum setup                             # check the relied-on plugins and openspec; install missing plugins on yes
factotum use [stable | beta | <version>]   # list or switch the installed homebrew formula
factotum upgrade [--beta]                  # upgrade the stable (or beta) homebrew formula
factotum client --new <name>               # create a client
factotum client --edit <name> [file]       # edit one of a client's files
factotum client --delete <name>            # delete a client (terminal only)
factotum client --list                     # list clients
factotum --harness <name> <client>         # override the harness for one run
factotum --version                         # print the version
factotum --help                            # print usage
factotum hook <client>                     # the deny hook (reads a payload on stdin)
factotum hook-auto                         # the deny hook, global list only
```

## start a client

```sh
factotum acme
factotum acme fresh
```

in order, a launch:

1. stops with exit 1 and `No client 'acme'. Create it with: factotum client --new acme`
   if the folder `~/.factotum/clients/acme/` does not exist; nothing is started;
2. checks the harness: for claude code it runs `claude --version`, refuses a
   version older than 2.1.295, and only warns if it cannot read the version;
3. builds the lead's command from the client's settings, role files, notes and
   threads, and writes `state/claude-settings.json` in the client folder;
   with `visuals` on, it also passes `--plugin-dir <factotum folder>/look`
   to `claude`, and sets the look in the launch settings whatever a theme of
   yours or the client's says;
4. creates the workspace folder and a starter `INDEX.md` in it if they are
   missing, changes into the folder and replaces itself with the harness.

the last chat continues unless you pass `fresh`, or the workspace has no saved
chat yet. edits to `lead.md`, `notes.md` or `threads.md` reach the lead after
`fresh`.

## `config`

```sh
factotum config acme
factotum --harness claude config acme
```

prints one row per setting: the key, the value and its source (a client name,
`global`, `built-in` or `--harness`). the client must already have a folder: for
a missing one it prints `No client '<name>'. Create it with: factotum client --new <name>`
and exits 1. see [settings](settings.md) for sample output.

## `client`

```sh
factotum client --new acme
factotum client --edit acme            # settings is the default file
factotum client --edit acme notes
factotum client --delete acme
factotum client --list
```

| form | what it does |
|---|---|
| `--new <name>` | four skippable questions (workspace folder, a one-line note, copy personality and style, add an empty MCP file). writes only what you asked for plus `factotum.settings.json`. stops with exit 1 if the client already exists. ends with how to start and switch clients and a reminder to keep secrets out. |
| `--edit <name> [file]` | opens one file in `$VISUAL`, else `$EDITOR`, else `vi`. `file` is one of `settings` (the default), `notes`, `threads`, `lead`, `personality`, `style` or `mcp`. an unknown file or client exits 1 before the editor opens. a missing file is created first: `lead`, `personality` and `style` copy the global file or the built-in one; `settings` starts as `{}`, `mcp` as `{"mcpServers": {}}`, and `notes` and `threads` start empty. otherwise the exit code is the editor's. |
| `--delete <name>` | needs a terminal and the exact client name typed back; there is no option to skip it, so it will not run from a pipe. removes the whole client folder. |
| `--list` | the same list as bare `factotum`: one client name per line. with no clients it prints a hint to stderr. |

!!! danger "`--delete` is permanent"
    deleting a client removes its folder, including `notes.md`, `threads.md`
    and any settings or connectors in it. there is no undo. it does not touch
    the client's workspace.

names match `[A-Za-z0-9][A-Za-z0-9._-]*` and cannot be `client`, `config`,
`connector-state`, `fresh`, `help`, `hook`, `hook-auto`, `list`, `setup`,
`status-line`, `switch`, `upgrade`, `use` or `version`. a client folder that is a symbolic link, or outside
`~/.factotum/clients/`, is refused. a wrong `client` form prints
`usage: factotum client --new <name> | --edit <name> [file] | --delete <name> | --list`
and exits 2.

## `setup`

```sh
factotum setup
```

checks the two plugins the groups rely on and the `openspec` CLI, and prints
what it finds. with everything present it prints one line per plugin and runs
nothing:

```text
superpowers: missing, used by design, build, review
sharp-edges: missing, used by security
openspec 2.4.1
```

when a plugin is missing, `setup` prints the exact commands it would run and
asks:

```text
Setup would run:
  claude plugin marketplace add trailofbits/skills
  claude plugin install sharp-edges@trailofbits
...
Install now (this also enables the plugins for plain claude)? [y/N]
```

- only `y` or `yes` installs. anything else prints `Nothing was installed.` and exits 0.
- a marketplace already known to claude is not added again.
- each command runs as a plain argument list, with no shell. a command that runs
  and fails stops `setup`, names it and exits with its code. a command that cannot
  start (for example `claude` is not on PATH) prints the command, the error and a
  hint to check that `claude` is on your PATH, then exits 1.
- `claude plugin install` enables a plugin at user scope, so plain `claude`
  sessions load it too. factotum sessions keep the relied-on plugins off by
  default, and the groups read them from disk. the you-should-know builtin
  (`cc-plugin-you-should-know@builtin`) is on by default in factotum sessions and needs no install.
- `setup` never runs `npm`. a missing `openspec` gets the command
  `npm install -g @fission-ai/openspec@latest` printed for you to run; it does
  not change the exit code.
- without a terminal it prints the plan, `Setup needs a terminal; nothing was
  installed.`, and exits 1.
- the `sharp-edges` copy is checked against the reviewed bytes. it prints
  `sharp-edges: verified (sha256 <12 hex>)`, or `installed copy is not the reviewed
  version` with the command to remove it, and exits 1. see
  [security](../security.md#security-review-skills).

exit codes: 0 for a clean check or a declined install; 1 for a missing terminal
with something to install, an install command that cannot start or a plugin copy
that is not the reviewed version; the command's own code for an install command
that runs and fails; 2 when extra arguments follow `setup`.

`setup` is a reserved word, so `factotum client --new setup` exits 1 and creates
nothing. use another name.

## `use`

```sh
factotum use
factotum use <version>
factotum use beta
factotum use stable
```

switches which homebrew formula supplies `factotum` and `fct`. it only drives
homebrew, and needs `brew` on `PATH`.

| command | what it does |
|---|---|
| `factotum use` | lists the installed factotum formulas, `*` marking the linked one. |
| `factotum use <version>` | installs `antch57/tap/factotum@<version>` if it is missing, unlinks the linked formula, then runs `brew link --force factotum@<version>`. |
| `factotum use beta` | unlinks the linked formula, then, if `factotum-beta` is installed, runs `brew link factotum-beta`; if it is not installed, runs `brew install antch57/tap/factotum-beta` instead. |
| `factotum use stable` | unlinks the linked formula, then, if `factotum` is installed, runs `brew link factotum`; if it is not installed, runs `brew install antch57/tap/factotum` instead. |

`<version>` is a plain semver such as `0.3.0` or `0.4.0-beta.2`, with no `v`
prefix. a target that is already linked changes nothing. before anything is
unlinked, the command prints the `brew unlink` and `brew link` commands that go back
to the previous formula. a failed switch tries to relink the previous formula; if
that also fails, it prints the `brew link` command to run by hand.

exit codes: 0 on success, 1 when homebrew is missing or a brew step fails, 2 for a
bad target or extra arguments. a client folder named `use` can no longer be
launched as `factotum use`; the name is reserved.

## `list` and `switch`

```sh
factotum list <client>
factotum switch <client> <change>
```

`list` prints one line per openspec change in flight in the client's workspace:
every folder under `<workspace>/projects/<project>/repos/<repo>/openspec/changes/`
except `archive`, a symbolic link or a file, sorted by project, then repo, then
change. it only reads: it writes no file, starts no process and uses no network,
and reads at most the first 256 kib of each `tasks.md`.

```text
  acme/api/sms-retry 3/7 · next 2.1 Add the backoff · feat/sms-retry
* acme/web/login-fix 1/2 · next 1.2 Ship it
  acme/web/theme no tasks yet
```

each line reads `<mark> <project>/<repo>/<change> <state>[ · <branch>]`. the mark
is `*` on the change in focus and a space on the others. the state is
`<done>/<total> · next <number> <title>`, `<done>/<total> · all done`, or
`no tasks yet` when `tasks.md` is missing, unreadable or has no checkboxes. the
branch is `<type>/<change>` of the first worktree folder found at
`<workspace>/projects/<project>/worktrees/<repo>/<type>/<change>`, and is left out
when there is none. with nothing in flight it prints `No changes in flight.`.

`switch` moves the client's focus to one change in flight. `<change>` may be
`<change>`, `<repo>/<change>` or `<project>/<repo>/<change>`, matched against the
changes `list` shows. with one match it records the focus in
`state/focus.json` in the client folder (owner-only, 0600), replacing any earlier
focus, and prints that change's line with the `*` mark. it does not move
files, branches or worktrees: the focus only says which change the status line
shows. with no match it prints
`no change '<name>' in flight; see: factotum list <client>` to stderr; with several
it prints `'<name>' matches several changes; name one of:` and each match as
`<project>/<repo>/<change>`. either way it exits 1 and leaves the focus as it was.

a focus file that is missing, not valid JSON or names a path trick (or `archive`)
is treated as no focus, with no error. see the
[status line](#status-line) for how the focus picks the plan row.

exit codes: 0 on success, 1 for an unknown client (`No client '<name>'. Create it
with: factotum client --new <name>`) or a refused `switch`, 2 for a wrong number of
arguments (`usage: factotum.py list <client> | switch <client> <change>`). a client
folder named `list` or `switch` can no longer be launched by name; both names are
reserved.

## `upgrade`

```sh
factotum upgrade
factotum upgrade --beta
```

runs `brew update`, then upgrades one homebrew formula. it only drives homebrew, and needs `brew` on `PATH`. `brew update` refreshes every tap; brew's own side effects (dependencies, relinking the upgraded keg) still apply.

| command | what it does |
|---|---|
| `factotum upgrade` | `brew update`, then only `brew upgrade factotum`: the stable formula. |
| `factotum upgrade --beta` | `brew update`, then only `brew upgrade factotum-beta`: the beta formula. |

the other channel, pinned `factotum@<version>` formulas are never named;
switching stays with `factotum use`. the formula you ask for must already be installed:
if it is not, the command prints this message to stderr and runs nothing:
`factotum is not installed; install it with: brew install antch57/tap/factotum`
(or `factotum-beta`).

if `brew update` fails, nothing is upgraded. if `brew upgrade` fails, the message
names the formula.

an upgrade is an install, so the outward guard asks for the common forms (see
[the outward guard](../concepts/outward-guard.md)).

exit codes: 0 on success, 1 when homebrew is missing, its formula list cannot be read, the
formula is not installed or the update or upgrade fails, 2 for any other argument. a client folder
named `upgrade` can no longer be launched as `factotum upgrade`; the name is reserved.

## `--harness`

```sh
factotum --harness claude acme
```

overrides the `harness` setting for that one run. it may appear anywhere in the
arguments. without a name it prints `--harness needs a name` and exits 2.
`claude` is the only accepted value; anything else stops with
`invalid harness <value> from --harness: expected claude`. see
[harnesses](../supported-harnesses.md).

## `--version` and `--help`

```sh
factotum --version      # Factotum <version>
factotum --help         # usage; also -h and help
```

`version` works as a word too: `factotum version`.

## `hook` and `hook-auto`

internal commands that the harness runs before each tool call. they read one
JSON payload on standard input and print a deny decision when the call reaches a
blocked owner. `hook <client>` also applies the
[outward guard](../concepts/outward-guard.md): deny for a sub-agent, ask for the
lead. otherwise they print nothing.

| command | reads |
|---|---|
| `factotum hook <client>` | the global and that client's `blocked_owners` and `guard_allow`. written into each launch's settings for you. |
| `factotum hook-auto` | the global `blocked_owners` only. used by the plugin. |

one rule does not depend on the owner lists: `hook <client>` denies every tool
call whose text names a factotum settings file (`factotum.settings.json`), or
names the `.factotum` folder together with a claude `.claude/settings.json` or a
`.mcp.json`. it applies to the lead and to sub-agents alike, even when
`blocked_owners` is empty. change those files yourself in your own terminal, not
through the agent.

you can run them by hand to test a list; see
[block github owners](../guides/blocked-owners.md). details of the check are in
[blocked owners](../concepts/blocked-owners.md).

<a id="status-line"></a>

two more internal commands serve the status line. claude code runs
`factotum status-line <client>` every 10 seconds; it prints the status line rows
from the client's cached connector check (a `no connectors` row for a known
client with none; one row alone for a client it does not know), adds a plan row
for the active change when there is one (the change in focus, see `switch`, while its
folder exists; otherwise the newest `tasks.md` in the client's workspace), and starts
a background check when the cache is stale. it prints the themed look unless `visuals` is
`false` or `NO_COLOR` is set to a non-empty value; then it prints the plain rows. the background check runs `factotum connector-state <client>`,
which writes `state/connectors.json`. you do not run either by hand. see
[harnesses](../supported-harnesses.md#the-status-line).

## exit codes

| code | meaning |
|---|---|
| 0 | success, including a hook that allows or denies the call (a deny is a printed decision, not a failure). |
| 1 | a client, settings or version error: no such client, an unreadable settings file, an invalid harness, a harness that is not installed or is too old, or a `client`, `setup`, `use`, `upgrade`, `list` or `switch` action that failed. |
| 2 | a usage error (an unrecognized command line or a missing `--harness` name), or a hook that denied but could not print its decision, in which case the reason goes to stderr. |

when a launch succeeds, `factotum` is replaced by the harness, so the exit code
you see is the harness's own.
