# Security

What Factotum does to keep your clients apart, what it cannot do, and how to
report a problem. Factotum is a launcher and a set of prompts. It is not a
sandbox.

## Secrets

- **Use `${VAR}` in `.mcp.json`.** Put a variable in the file and set its value
  in your environment before you launch. Never paste a token into a file under
  `~/.factotum`.
- **Do not commit or sync `~/.factotum`.** It holds your client names, notes and
  connector layout. Keep it out of dotfile repositories and cloud-synced
  folders, or exclude it explicitly.
- **Keep command-level denies in the harness.** Rules like "never run
  `terraform apply`" belong in the client's own harness settings, not in
  Factotum's. For Claude Code that is `permissions.deny` in
  `~/.factotum/clients/<client>/.claude/settings.json`.

## Blocked owners

[Blocked owners](concepts/blocked-owners.md) deny tool calls that name a listed
GitHub owner, and shell calls run in a repository whose remote names one. The
check fails closed. It covers what the harness runs. It does not cover a call
that never names the owner, anything outside the harness, or other kinds of
risk. Treat it as a seatbelt that catches mistakes, not a boundary that stops a
determined actor.

## The harness's permission prompts

Factotum does not replace the harness's own permission prompts. They are your
second line of defense: they ask before commands run or files change, and you
can tighten or loosen them per client in the harness's settings. The lead is
also instructed to stop and ask before anything outside the machine or hard to
undo: pushing, merging, deploying, migrations, deleting data or touching a real
external system. That rule is in a prompt, so treat it as a strong default and
not as a guarantee.

## What `client --delete` protects

`factotum client --delete` needs a terminal and the exact client name typed
back, with no way to skip it. That stops a stray script or an accidental call.
It is a guard against mistakes, not a lock: anything running as your user can
still remove the folder with `rm`.

## Settings are changed by you

Edit settings in your own terminal with `factotum client --edit <client>`, not
through the agent. The deny hook refuses tool calls that name
`factotum.settings.json`, or a client's `.claude/settings.json` or `.mcp.json`
under `~/.factotum`, and the launch settings deny the harness's edit and write
tools on the Factotum settings files. The launch also drops `disableAllHooks`
and a `bypassPermissions` default mode from the client's copied settings, so a
settings file cannot switch the guard off. Notes and threads stay editable by
the lead.

## What stops a determined actor

A text match cannot see everything an agent can do, as
[Blocked owners](concepts/blocked-owners.md) lists. The control that holds is
scoping credentials: give each client a fine-grained token, or its own
`GH_CONFIG_DIR`, limited to the owners that client may touch. See
[Scope credentials per client](guides/blocked-owners.md#scope-credentials-per-client).

Files Factotum writes (settings, notes, launch settings) are created readable by
you only (mode 0600, folders 0700).

## Reporting a vulnerability

Please report it privately instead of opening a public issue. Use the
repository's **Security** tab on GitHub (Report a vulnerability) if it is
enabled, or contact the maintainers through the address on their GitHub
profile. Include what you ran, what you expected, what happened and the output
of `factotum --version`, and leave out tokens and private paths. If no private
channel is available, open an issue that asks for one, without technical
details.
