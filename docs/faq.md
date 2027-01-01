# FAQ and troubleshooting

quick answers first, then the errors you may see and what to do about them.
when a setting looks ignored, start with `factotum config <client>`: it shows
every value and where it came from.

## questions

**what is a client?**
a folder under `~/.factotum/clients/` with that body of work's settings,
connectors, voice, notes and workspace. see [clients](concepts/clients.md).

**do clients share anything?**
only the global files in `~/.factotum/`. one launch reads one client's folder
and the global files, never another client. see
[switching clients](switching.md).

**which harnesses work?**
factotum launches claude code. see [harnesses](supported-harnesses.md).

**what is `fct`?**
a link to `factotum`, installed by homebrew. it takes the same arguments.

**why did my edit to `notes.md`, `threads.md` or `lead.md` not show up?**
a continued chat may keep the prompt it started with. run
`factotum <client> fresh`. see [notes and threads](concepts/notes-and-threads.md).
`flow.md` is different: the lead reads it from disk when it needs it, so an edit
applies without a fresh chat.

**can i move the client folders?**
no. they always live in `~/.factotum/clients/`. move a workspace instead with the
`workspace` setting.

**does `factotum` update itself or run in the background?**
no. update with homebrew or `git pull`, and nothing runs when the session ends.

**is it safe to point the lead at a client's repositories?**
the [blocked owners](concepts/blocked-owners.md) list helps, and the lead asks
before pushing, merging or deploying. it is a seatbelt, not a sandbox; read
[security](security.md).

## errors

### `factotum: command not found`

the folder holding the link is not on your `PATH`. homebrew installs usually are.
for a source clone the link is in `~/bin`:

```sh
export PATH="$HOME/bin:$PATH"
```

add it to `~/.zprofile`, then start a new shell. `./install.sh --check` reports
what is missing.

### `No client 'acme'. Create it with: factotum client --new acme`

there is no folder `~/.factotum/clients/acme/`. check the spelling with
`factotum`, which lists your clients, or create it:

```sh
factotum client --new acme
```

### `claude was not found on PATH`

the harness CLI is not installed or not on your `PATH`. install claude code
2.1.295 or later and open a new shell.

### `Claude Code ... is too old`

upgrade to 2.1.295 or later. if the version cannot be read at all, factotum warns
and continues.

### `invalid client name`

names use letters, digits, `.`, `_` and `-`, and must start with a letter or
digit. `client`, `config`, `connector-state`, `fresh`, `help`, `hook`, `list`, `setup`,
`status-line`, `switch`, `upgrade`, `use` and `version` are reserved.

### `cannot read settings` or `settings must be a JSON object`

a settings file is not valid JSON, or is not an object. the line names the file;
open it with `factotum client --edit <client> settings` and fix it. exit code 1.

### `warning: ... ignoring unknown key` or `ignoring workspaces`

a key is outside the [nine keys](reference/settings.md), or is in the wrong file
(`workspaces` is global only; `workspace` is client only). it is ignored; move or
remove it.

### a tool call was denied for a blocked owner

the deny names the owner. if you did not expect it, check the list with
`factotum config <client>` and remember that matching is by substring, so a short
name may catch more than you meant. a shell call can also be denied because the
repository it runs in has a remote naming a blocked owner. see
[block github owners](guides/blocked-owners.md).

### a push, install or connector call was denied or needs my yes

that is [the outward guard](concepts/outward-guard.md). sub-agents are refused and
the lead has to ask you. to let a harmless connector tool through, add it to
`guard_allow`.

a lead `git push` can also be denied with "has no review marker". the lead must
record one after both reviews are clear, with
`git config branch.<branch>.fct-reviewed "$(git rev-parse HEAD) <base>"`. the
marker must name a commit on the branch. see [the push gate](concepts/outward-guard.md#the-push-gate).

an agent launch can be denied too. a call with an agent `name` is refused (leave
the name out), and a role brief must start with the `subagent:` header line. see
[agent calls](concepts/outward-guard.md#agent-calls).

### every tool call is denied

the hook fails closed. if a settings file cannot be read, `blocked_owners` is
the wrong type, or `git` fails, it denies everything and says why in the
reason. fix the file it names.

### a connector does not show up

check that the JSON in `.mcp.json` is valid, that any `${VAR}` it uses is set in
the environment you launched from, and that the file is in the right client's
folder. see [add a connector](guides/connectors.md).

### `factotum client --delete` does nothing

it needs a terminal and the exact client name typed back; it refuses to run from
a script or a pipe, on purpose.

### the lead does not use my new role

the built-in lead names the eight standard groups. mention the new role in the
client's `notes.md`. see [roles and models](guides/roles-and-models.md).

## still stuck?

open an issue with what you ran, what you expected, what happened, and the
output of `factotum --version`. leave out tokens and private paths. see
[contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md).
