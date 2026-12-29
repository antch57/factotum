# use as a plugin

!!! note "claude code"
    this page is about claude code's plugin system. it is the one harness with a
    plugin format that factotum supports today.

the repository carries plugin metadata under `.claude-plugin/` (`plugin.json` and
`marketplace.json`), a shared skill under `skills/factotum/`, and a hook entry in
`hooks/hooks.json`. you can install it through the harness's plugin and
marketplace flow, using this repository as the plugin source.

## what the plugin gives you

| included | what it does |
|---|---|
| the `factotum` skill | tells a session that a head agent coordinates focused sub-agent groups, that the user talks only to the head, and that external or irreversible actions need the user's approval. |
| the blocked-owners hook | runs `hook-auto` before each tool call and denies calls that name a blocked owner or run in a repository whose remote names one. |

## what it does not load

the plugin is not a replacement for the launcher. it does **not** give you:

- clients, `notes.md`, `threads.md` or per-client settings;
- the lead's `lead.md`, your personality or style, or the role groups;
- per-client connectors or models;
- the [outward guard](../concepts/outward-guard.md);
- the `factotum` command.

the hook runs `hook-auto`, which reads **only the global list** in
`~/.factotum/factotum.settings.json`. a client's own `blocked_owners` are not
applied, because no client is named. its hook entry sets a five second
timeout but not the block-on-failure flag that a launched client gets.

to use the plugin's hook, set the global list as in
[block github owners](blocked-owners.md).

## install notes

a plugin directory may refuse plugins that ship hooks unless the publisher is
verified, so a directory submission can be declined for that reason. installing
straight from this repository is not affected.

for the full experience (clients, the lead and the role groups) install
factotum with [homebrew or `install.sh`](../install.md) and launch with
`factotum <client>`.
