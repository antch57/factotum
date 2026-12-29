# FAQ and troubleshooting

Quick answers first, then the errors you may see and what to do about them.
When a setting looks ignored, start with `factotum config <client>`: it shows
every value and where it came from.

## Questions

**What is a client?**
A folder under `~/.factotum/clients/` with that body of work's settings,
connectors, voice, notes and workspace. See [Clients](concepts/clients.md).

**Do clients share anything?**
Only the global files in `~/.factotum/`. One launch reads one client's folder
and the global files, never another client. See
[Switching clients](switching.md).

**Which harnesses work?**
One is supported today and the rest are planned. See [Harnesses](harness.md).

**What is `fct`?**
A link to `factotum`, installed by Homebrew. It takes the same arguments.

**Why did my edit to `notes.md` or `lead.md` not show up?**
A continued chat may keep the prompt it started with. Run
`factotum <client> fresh`. See [Notes and threads](concepts/notes-and-threads.md).

**Can I move the client folders?**
No. They always live in `~/.factotum/clients/`. Move a workspace instead with the
`workspace` setting.

**Does `factotum` update itself or run in the background?**
No. Update with Homebrew or `git pull`, and nothing runs when the session ends.

**Is it safe to point the lead at a client's repositories?**
The [blocked owners](concepts/blocked-owners.md) list helps, and the lead asks
before pushing, merging or deploying. It is a seatbelt, not a sandbox; read
[Security](security.md).

## Errors

### `factotum: command not found`

The folder holding the link is not on your `PATH`. Homebrew installs usually are.
For a source clone the link is in `~/bin`:

```sh
export PATH="$HOME/bin:$PATH"
```

Add it to `~/.zprofile`, then start a new shell. `./install.sh --check` reports
what is missing.

### `No client 'acme'. Create it with: factotum client --new acme`

There is no folder `~/.factotum/clients/acme/`. Check the spelling with
`factotum`, which lists your clients, or create it:

```sh
factotum client --new acme
```

### `claude was not found on PATH`

The harness CLI is not installed or not on your `PATH`. Install Claude Code
2.1.295 or later and open a new shell.

### `Claude Code ... is too old`

Upgrade to 2.1.295 or later. If the version cannot be read at all, Factotum warns
and continues.

### `invalid harness <value> from <source>: expected claude`

`claude` is the only accepted `harness`. The message names where the value came
from: a settings file, the client name, or `--harness`. Remove the key or the
flag and run again.

### `invalid client name`

Names use letters, digits, `.`, `_` and `-`, and must start with a letter or
digit. `client`, `config`, `fresh`, `hook`, `hook-auto`, `help` and `version`
are reserved.

### `cannot read settings` or `settings must be a JSON object`

A settings file is not valid JSON, or is not an object. The line names the file;
open it with `factotum client --edit <client> settings` and fix it. Exit code 1.

### `warning: ... ignoring unknown key` or `ignoring workspaces`

A key is outside the [ten](reference/settings.md), or is in the wrong file
(`workspaces` is global only; `workspace` is client only). It is ignored; move or
remove it.

### A tool call was denied for a blocked owner

The deny names the owner. If you did not expect it, check the list with
`factotum config <client>` and remember that matching is by substring, so a short
name may catch more than you meant. A shell call can also be denied because the
repository it runs in has a remote naming a blocked owner. See
[Block GitHub owners](guides/blocked-owners.md).

### A push, install or connector call was denied or needs my yes

That is [the outward guard](concepts/outward-guard.md). Sub-agents are refused and
the lead has to ask you. To let a harmless connector tool through, add it to
`guard_allow`.

### Every tool call is denied

The hook fails closed. If a settings file cannot be read, `blocked_owners` is
the wrong type, or `git` fails, it denies everything and says why in the
reason. Fix the file it names.

### A connector does not show up

Check that the JSON in `.mcp.json` is valid, that any `${VAR}` it uses is set in
the environment you launched from, and that the file is in the right client's
folder. See [Add a connector](guides/connectors.md).

### `factotum client --delete` does nothing

It needs a terminal and the exact client name typed back; it refuses to run from
a script or a pipe, on purpose.

### The lead does not use my new role

The built-in lead names the seven standard groups. Mention the new role in the
client's `notes.md`. See [Roles and models](guides/roles-and-models.md).

## Still stuck?

Open an issue with what you ran, what you expected, what happened, and the
output of `factotum --version`. Leave out tokens and private paths. See
[Contributing](https://github.com/antch57/factotum/blob/main/CONTRIBUTING.md).
