# Commands

Every command and flag. `fct` is a link to `factotum` and behaves identically
for every argument (Homebrew installs both; a checkout install links only
`factotum`).

## At a glance

```sh
factotum                                   # list clients
factotum <client>                          # start the lead, continuing the last chat
factotum <client> fresh                    # start with a brand-new chat
factotum config <client>                   # every setting, its value and its source
factotum setup                             # check the relied-on plugins and openspec; install missing plugins on yes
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

## Start a client

```sh
factotum acme
factotum acme fresh
```

In order, a launch:

1. stops with exit 1 and `No client 'acme'. Create it with: factotum client --new acme`
   if the folder `~/.factotum/clients/acme/` does not exist; nothing is started;
2. checks the harness: for Claude Code it runs `claude --version`, refuses a
   version older than 2.1.295, and only warns if it cannot read the version;
3. builds the lead's command from the client's settings, role files, notes and
   threads, and writes `state/claude-settings.json` in the client folder;
4. creates the workspace folder if it is missing, changes into it and replaces
   itself with the harness.

The last chat continues unless you pass `fresh`, or the workspace has no saved
chat yet. Edits to `lead.md`, `notes.md` or `threads.md` reach the lead after
`fresh`.

## `config`

```sh
factotum config acme
factotum --harness claude config acme
```

Prints one row per setting: the key, the value and its source (a client name,
`global`, `built-in` or `--harness`). It works for any name; a client without a
folder shows the defaults. See [Settings](settings.md) for sample output.

## `client`

```sh
factotum client --new acme
factotum client --edit acme            # settings is the default file
factotum client --edit acme notes
factotum client --delete acme
factotum client --list
```

| Form | What it does |
|---|---|
| `--new <name>` | Four skippable questions (workspace folder, a one-line note, copy personality and style, add an empty MCP file). Writes only what you asked for plus `factotum.settings.json`. Stops with exit 1 if the client already exists. Ends with how to start and switch clients and a reminder to keep secrets out. |
| `--edit <name> [file]` | Opens one file in `$VISUAL`, else `$EDITOR`, else `vi`. `file` is one of `settings` (the default), `notes`, `threads`, `lead`, `personality`, `style` or `mcp`. A missing file is created first: `lead`, `personality` and `style` from the global or built-in copy, the others empty. The exit code is the editor's. |
| `--delete <name>` | Needs a terminal and the exact client name typed back; there is no option to skip it, so it will not run from a pipe. Removes the whole client folder. |
| `--list` | The same list as bare `factotum`: one client name per line. With no clients it prints a hint to stderr. |

!!! danger "`--delete` is permanent"
    Deleting a client removes its folder, including `notes.md`, `threads.md`
    and any settings or connectors in it. There is no undo. It does not touch
    the client's workspace.

Names match `[A-Za-z0-9][A-Za-z0-9._-]*` and cannot be `client`, `config`,
`fresh`, `hook`, `hook-auto`, `help`, `setup` or `version`. A client folder that is a
symbolic link, or outside `~/.factotum/clients/`, is refused. A wrong
`client` form prints `usage: factotum client --new <name> | --edit <name> [file]
| --delete <name> | --list` and exits 2.

## `setup`

```sh
factotum setup
```

Checks the two plugins the groups rely on and the `openspec` CLI, and prints
what it finds. With everything present it prints one line per plugin and runs
nothing:

```text
superpowers: missing, used by design, build, review
sharp-edges: missing, used by security
openspec 2.4.1
```

When a plugin is missing, `setup` prints the exact commands it would run and
asks:

```text
Setup would run:
  claude plugin marketplace add trailofbits/skills
  claude plugin install sharp-edges@trailofbits
...
Install now (this also enables the plugins for plain claude)? [y/N]
```

- Only `y` or `yes` installs. Anything else prints `Nothing was installed.` and exits 0.
- A marketplace already known to Claude is not added again.
- Each command runs as a plain argument list, with no shell. A command that runs
  and fails stops `setup`, names it and exits with its code. A command that cannot
  start (for example `claude` is not on PATH) prints the command and the error,
  asks whether `claude` is on your PATH, and exits 1.
- `claude plugin install` enables a plugin at user scope, so plain `claude`
  sessions load it too. Factotum sessions keep the relied-on plugins off by
  default, and the groups read them from disk. The you-should-know builtin
  (`cc-plugin-you-should-know@builtin`) is on by default in Factotum sessions and needs no install.
- `setup` never runs `npm`. A missing `openspec` gets the command
  `npm install -g @fission-ai/openspec@latest` printed for you to run; it does
  not change the exit code.
- Without a terminal it prints the plan, `Setup needs a terminal; nothing was
  installed.`, and exits 1.
- The `sharp-edges` copy is checked against the reviewed bytes. It prints
  `sharp-edges: verified (sha256 <12 hex>)`, or `installed copy is not the reviewed
  version` with the command to remove it, and exits 1. See
  [Security](../security.md#security-review-skills).

Exit codes: 0 for a clean check or a declined install; 1 for a missing terminal
with something to install, an install command that cannot start or a plugin copy
that is not the reviewed version; the command's own code for an install command
that runs and fails; 2 when extra arguments follow `setup`.

`setup` is a reserved word, so `factotum client --new setup` exits 1 and creates
nothing. Use another name.

## `--harness`

```sh
factotum --harness claude acme
```

Overrides the `harness` setting for that one run. It may appear anywhere in the
arguments. Without a name it prints `--harness needs a name` and exits 2.
`claude` is the only accepted value; anything else stops with
`invalid harness <value> from --harness: expected claude`. See
[Harnesses](../harness.md).

## `--version` and `--help`

```sh
factotum --version      # Factotum <version>
factotum --help         # usage; also -h and help
```

`version` works as a word too: `factotum version`.

## `hook` and `hook-auto`

Internal commands that the harness runs before each tool call. They read one
JSON payload on standard input and print a deny decision when the call reaches a
blocked owner. `hook <client>` also applies the
[outward guard](../concepts/outward-guard.md): deny for a sub-agent, ask for the
lead. Otherwise they print nothing.

| Command | Reads |
|---|---|
| `factotum hook <client>` | The global and that client's `blocked_owners` and `guard_allow`. Written into each launch's settings for you. |
| `factotum hook-auto` | The global `blocked_owners` only. Used by the plugin. |

You can run them by hand to test a list; see
[Block GitHub owners](../guides/blocked-owners.md). Details of the check are in
[Blocked owners](../concepts/blocked-owners.md).

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success, including a hook that allows or denies the call (a deny is a printed decision, not a failure). |
| 1 | A client, settings or version error: no such client, an unreadable settings file, an invalid harness, a harness that is not installed or is too old, or a `client` action that failed. |
| 2 | A usage error (an unrecognized command line or a missing `--harness` name), or a hook that denied but could not print its decision, in which case the reason goes to stderr. |

When a launch succeeds, `factotum` is replaced by the harness, so the exit code
you see is the harness's own.
