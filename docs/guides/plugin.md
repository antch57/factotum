# use as a plugin

!!! note "claude code"
    this page is about claude code's plugin system, the only harness plugin format
    factotum supports.

the repository carries plugin metadata under `.claude-plugin/` (`plugin.json` and
`marketplace.json`), a shared skill under `skills/factotum/`, and a hook entry in
`hooks/hooks.json`. you can install it through the harness's plugin and
marketplace flow, using this repository as the plugin source.

## what the plugin gives you

| included | what it does |
|---|---|
| the `factotum` skill | tells a session that a head agent coordinates focused sub-agent groups, that the user talks only to the head, and that external or irreversible actions need the user's approval. |
| the blocked-owners hook | runs `hook-auto` before each tool call and denies calls that name a blocked owner or run in a repository whose remote names one. |

## the look plugin

the `look/` folder is a second, separate plugin that holds only the purple and
black `Factotum` theme. it is not part of the plugin above: it has no skill or
hook, and it is not listed in the marketplace. factotum passes it to claude code
with `--plugin-dir` in its own launches only, and not when `visuals` is `false`
or `NO_COLOR` is set. a `theme` of yours or the client's does not stop it. see
[settings](../reference/settings.md).

## what it does not load

the plugin is not a replacement for the launcher. it does **not** give you:

- clients, `notes.md`, `threads.md` or per-client settings;
- the lead's `lead.md`, your personality or style, or the role groups;
- per-client connectors or models;
- the [outward guard](../concepts/outward-guard.md);
- the `factotum` command.

the hook runs `hook-auto`, which reads **only the global list** in
`~/.factotum/factotum.settings.json`. a client's own `blocked_owners` are not
applied, because no client is named. its hook entry uses the same five second
timeout and block-on-failure flag as a launched client.

to use the plugin's hook, set the global list as in
[block github owners](blocked-owners.md).

## install notes

a plugin directory may refuse plugins that ship hooks unless the publisher is
verified, so a directory submission can be declined for that reason. installing
straight from this repository is not affected.

for the full experience (clients, the lead and the role groups) install
factotum with [homebrew or `install.sh`](../install.md) and launch with
`factotum <client>`.
