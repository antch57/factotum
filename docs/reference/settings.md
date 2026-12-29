# Settings

Factotum reads two settings files and nothing else: no environment variables,
no other locations.

| Scope | File |
|---|---|
| Global | `~/.factotum/factotum.settings.json` |
| One client | `~/.factotum/clients/<client>/factotum.settings.json` |

A missing file counts as `{}`. For a plain value the client file wins over the
global file, which wins over the built-in default. There is no `home` key:
client folders always live in `~/.factotum/clients/`.

## The ten keys

"Global" means only the global file may set the key; "client" means only the
client file; "both" means either, with the client overriding the global.

| Key | Where | Default | What it does | Example |
|---|---|---|---|---|
| `harness` | both, plus `--harness` for one run | `claude` | Which agent harness to launch. `claude` is the only supported value. | `"claude"` |
| `workspaces` | global | `~/factotum` | Parent folder of the client workspaces. | `"~/code/clients"` |
| `workspace` | client | `<workspaces>/<client>` | This client's work folder, where the lead starts. A folder that does not exist is created at launch. | `"~/code/acme"` |
| `model` | both | `sonnet` | The lead's model. | `"opus"` |
| `models` | both, merged per role | see below | Model per role group. | `{"security": "opus"}` |
| `plugins` | both, merged per plugin | `{"*": false, "superpowers@claude-plugins-official": false, "sharp-edges@trailofbits": false, "cc-plugin-you-should-know@builtin": true}` | Which installed plugins are on or off in the lead's session. The two plugins the groups rely on are off by default. The built-in you-should-know plugin is on by default. | `{"some-plugin@market": true}` |
| `status_line` | both | `true` | Show `factotum: <client>` in the Claude Code status line; `false` turns off Factotum's line and its note; a client's own `statusLine` is still passed through. | `false` |
| `bar` | both | `true` | Show the Factotum bar in Claude Code: the bottom-right corner beside the prompt in fullscreen, otherwise a row above the prompt with `factotum: <client>` at the left and the connectors with their state (`ok`, `reauth`, `not connected`) at the right. `false` loads neither the bar nor its `FACTOTUM_BAR` variable. | `false` |
| `blocked_owners` | both, union | `[]` | GitHub owners nobody may touch. | `["blockedco"]` |
| `guard_allow` | both, union | `[]` | Connector tools the [outward guard](../concepts/outward-guard.md) lets through without asking. Each starts with `mcp__`; `*` matches anything. | `["mcp__memory__save"]` |

Built-in role models: `design` `opus`; `build`, `review`, `security` and
`research` `sonnet`; `docs` and `triage` `haiku`.

!!! note "Claude Code"
    `model` and `models` take the harness's model names and aliases (`opus`,
    `sonnet`, `haiku`); Factotum does not check them. `plugins` maps plugin keys
    such as `name@marketplace` to `true` or `false`. The built-in `"*": false`
    turns every installed plugin off in the lead's session unless you name it.
    Superpowers and sharp-edges stay `false` by default even if you set
    `"*": true`. To turn one on, set its entry to `true` in `plugins`. A client's
    own Claude `enabledPlugins` choice for it wins over the built-in default,
    and a `plugins` entry in these settings wins over both.
    `cc-plugin-you-should-know@builtin` is `true` by default, so it is on in the
    lead's session with no install. A named entry beats `"*"`, so `"*": false`
    leaves it on. To turn it off, set `"cc-plugin-you-should-know@builtin": false`
    in `plugins`. `/plugin disable` inside a Factotum session lasts only that
    session, because the next launch writes the setting again. Factotum writes
    this only into the launch settings it generates for each session; it never
    writes `~/.claude/settings.json` or the client's `.claude/settings.json`.

    `status_line` sets a status line only when neither the client's own Claude
    settings nor your own (`~/.claude/settings.json`) have a `statusLine`
    object; a `null` or other non-object value in either file is ignored. A
    `statusLine` in the workspace's own `.claude/settings*.json` is hidden by
    Factotum's line, because `--settings` outranks project settings. Set
    `statusLine` in the client's own Claude settings instead, or set
    `status_line: false`.

    `bar` adds `--plugin-dir` for the bar's mod and sets `FACTOTUM_BAR` for the
    session. The bar needs Claude Code mods (2.1.287 or later; Factotum already
    requires 2.1.295). The corner needs Claude Code 2.1.331 or later. On 2.1.295
    to 2.1.330 the bar stays the row above the prompt. Claude Code's own
    switches that turn off hooks or mods, such as `disableAllHooks` or a managed
    policy that allows only managed mods, also stop the bar. The status line still names the client. See
    [Harnesses](../harness.md).

    To turn the bar off for one client, set `bar` to `false` in that client's
    settings; to turn it off everywhere, set it in the global settings. The bar
    is gone at the next launch.

## How values merge

- `harness`, `workspaces`, `workspace`, `model`, `status_line` and `bar` take the nearest value.
- `models` and `plugins` merge entry by entry, the nearest value winning per
  entry.
- `blocked_owners` and `guard_allow` are the union of both lists. A client file
  can add entries but never remove one. A lone string counts as a one-name list.

## Mistakes and what happens

| Mistake | Result |
|---|---|
| A key in the wrong file (`workspaces` in a client file, `workspace` in the global file) | Ignored, with one warning on stderr. |
| A key outside the ten | Ignored, with one warning on stderr. |
| A file that is not valid JSON, or not a JSON object | The command stops with exit 1 and a line naming the file. |
| `models` or `plugins` that is not an object | The command stops with exit 1. |
| `--harness <name>` or `harness` other than `claude` | Stops with `invalid harness <value> from <source>: expected claude`. |
| `status_line` that is not `true` or `false` | The command stops with exit 1. |
| `bar` that is not `true` or `false` | The command stops with exit 1 and one line ending `bar must be true or false`. |
| `blocked_owners` that is not a string or a list of strings | The deny hook denies every call and says why; fix the file. |
| `guard_allow` with an entry that does not start with `mcp__` | The command stops with exit 1, and the hook denies every call until the file is fixed. |

## Example files

Global, `~/.factotum/factotum.settings.json`:

```json
{
  "workspaces": "~/code/clients",
  "model": "sonnet",
  "blocked_owners": ["blockedco", "blockedco-sandbox"]
}
```

Client, `~/.factotum/clients/acme/factotum.settings.json`:

```json
{
  "workspace": "~/code/acme",
  "models": { "security": "opus" },
  "blocked_owners": ["othercorp"]
}
```

## See what is in effect

```sh
factotum config acme
```

prints one row per setting (one per `models` and `plugins` entry) with its value
and its source: the client name, `global`, `built-in`, or `--harness` for that
run's override. With the two files above:

```text
harness                          claude                   built-in
workspaces                       ~/code/clients           global
workspace                        ~/code/acme              acme
model                            sonnet                   global
status_line                      true                     built-in
bar                              true                     built-in
models.design                    opus                     built-in
models.build                     sonnet                   built-in
models.review                    sonnet                   built-in
models.security                  opus                     acme
models.docs                      haiku                    built-in
models.triage                    haiku                    built-in
models.research                  sonnet                   built-in
plugins.*                        false                    built-in
plugins.superpowers@claude-plugins-official false         built-in
plugins.sharp-edges@trailofbits  false                    built-in
plugins.cc-plugin-you-should-know@builtin true                     built-in
blocked_owners                   blockedco, blockedco-sandbox, othercorp   global, acme
guard_allow                                               built-in
```

Next: [guides for blocked owners](../guides/blocked-owners.md) and
[roles and models](../guides/roles-and-models.md).
