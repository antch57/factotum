# Use as a plugin

!!! note "Claude Code"
    This page is about Claude Code's plugin system. It is the one harness with a
    plugin format that Factotum supports today.

The repository carries plugin metadata under `.claude-plugin/` (`plugin.json` and
`marketplace.json`), a shared skill under `skills/factotum/`, and a hook entry in
`hooks/hooks.json`. You can install it through the harness's plugin and
marketplace flow, using this repository as the plugin source.

## What the plugin gives you

| Included | What it does |
|---|---|
| The `factotum` skill | Tells a session that a head agent coordinates focused sub-agent groups, that the user talks only to the head, and that external or irreversible actions need the user's approval. |
| The blocked-owners hook | Runs `hook-auto` before each tool call and denies calls that name a blocked owner or run in a repository whose remote names one. |

## What it does not load

The plugin is not a replacement for the launcher. It does **not** give you:

- clients, `notes.md`, `threads.md` or per-client settings;
- the lead's `lead.md`, your personality or style, or the role groups;
- per-client connectors or models;
- the [outward guard](../concepts/outward-guard.md);
- the `factotum` command.

The hook runs `hook-auto`, which reads **only the global list** in
`~/.factotum/factotum.settings.json`. A client's own `blocked_owners` are not
applied, because no client is named. Its hook entry sets a five second
timeout but not the block-on-failure flag that a launched client gets.

To use the plugin's hook, set the global list as in
[Block GitHub owners](blocked-owners.md).

## Install notes

A plugin directory may refuse plugins that ship hooks unless the publisher is
verified, so a directory submission can be declined for that reason. Installing
straight from this repository is not affected.

For the full experience (clients, the lead and the role groups) install
Factotum with [Homebrew or `install.sh`](../install.md) and launch with
`factotum <client>`.
