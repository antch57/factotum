# settings

factotum reads two settings files and no other settings source: no other
locations, and no environment variable sets a value. the environment is read for
display and for editing only: the status line reads `COLUMNS` for the width and
`NO_COLOR` for the plain look (see `visuals`), and `client --edit` reads `VISUAL`
or `EDITOR` for the editor. none of these is a setting.

| scope | file |
|---|---|
| global | `~/.factotum/factotum.settings.json` |
| one client | `~/.factotum/clients/<client>/factotum.settings.json` |

a missing file counts as `{}`. for a plain value the client file wins over the
global file, which wins over the built-in default. there is no `home` key:
client folders always live in `~/.factotum/clients/`.

## the ten keys

"global" means only the global file may set the key; "client" means only the
client file; "both" means either, with the client overriding the global.

| key | where | default | what it does | example |
|---|---|---|---|---|
| `harness` | both, plus `--harness` for one run | `claude` | which agent harness to launch. `claude` is the only supported value. | `"claude"` |
| `workspaces` | global | `~/factotum` | parent folder of the client workspaces. | `"~/code/clients"` |
| `workspace` | client | `<workspaces>/<client>` | this client's work folder, where the lead starts. a folder that does not exist is created at launch. | `"~/code/acme"` |
| `model` | both | `sonnet` | the lead's model. | `"opus"` |
| `models` | both, merged per role | see below | model per role group. | `{"security": "opus"}` |
| `plugins` | both, merged per plugin | `{"*": false, "superpowers@claude-plugins-official": false, "sharp-edges@trailofbits": false, "cc-plugin-you-should-know@builtin": true}` | which installed plugins are on or off in the lead's session. the two plugins the groups rely on are off by default. the built-in you-should-know plugin is on by default. | `{"some-plugin@market": true}` |
| `status_line` | both | `true` | show factotum's status line at the bottom of claude code: a client row, then a row with the client's connectors and their states (`ok`, `reauth`, `not connected`) or `no connectors` when a known client has none, then a plan row for the active change's progress when there is one. the rows are themed by default (see `visuals`). `false` turns off all rows and factotum's note; a client's own `statusLine` is still passed through. | `false` |
| `visuals` | both | `true` | the one switch for factotum's look: the status line (a purple badge, state dots in teal, amber and red, short connector names and a plan progress bar), and in claude code the purple and black theme, extra spinner verbs and `Factotum`-labelled tips. `false` gives the plain rows as text only and none of the claude code pieces. `NO_COLOR` set to a non-empty value does the same, whatever this says. the status line reads it at each refresh; the theme, verbs and tips are read at launch, so a change there shows at the next launch. | `false` |
| `blocked_owners` | both, union | `[]` | github owners nobody may touch. | `["blockedco"]` |
| `guard_allow` | both, union | `[]` | connector tools the [outward guard](../concepts/outward-guard.md) lets through without asking. each starts with `mcp__`; `*` matches anything. | `["mcp__memory__save"]` |

built-in role models: `design` `opus`; `planner`, `build`, `review`, `security` and
`research` `sonnet`; `docs` and `triage` `haiku`.

!!! note "claude code"
    `model` and `models` take the harness's model names and aliases (`opus`,
    `sonnet`, `haiku`); factotum does not check them. `plugins` maps plugin keys
    such as `name@marketplace` to `true` or `false`. the built-in `"*": false`
    turns every installed plugin off in the lead's session unless you name it.
    superpowers and sharp-edges stay `false` by default even if you set
    `"*": true`. to turn one on, set its entry to `true` in `plugins`. a client's
    own claude `enabledPlugins` choice for it wins over the built-in default,
    and a `plugins` entry in these settings wins over both.
    `cc-plugin-you-should-know@builtin` is `true` by default, so it is on in the
    lead's session with no install. a named entry beats `"*"`, so `"*": false`
    leaves it on. to turn it off, set `"cc-plugin-you-should-know@builtin": false`
    in `plugins`. `/plugin disable` inside a factotum session lasts only that
    session, because the next launch writes the setting again. factotum writes
    this only into the launch settings it generates for each session; it never
    writes `~/.claude/settings.json` or the client's `.claude/settings.json`.

    `status_line` sets a status line only when neither the client's own claude
    settings nor your own (`~/.claude/settings.json`) have a `statusLine`
    object; a `null` or other non-object value in either file is ignored. a
    `statusLine` in the workspace's own `.claude/settings*.json` is hidden by
    factotum's line, because `--settings` outranks project settings. set
    `statusLine` in the client's own claude settings instead, or set
    `status_line: false`.

    the connectors row and the plan row are under this same switch. the plan row
    follows the change in focus (`factotum switch`), or else reads the newest
    `tasks.md` in the client's workspace, and needs no setting of its own. in the plain look the plan row reads `plan: <change> <done>/<total> ·
    next <number> <title>`. see [harnesses](../supported-harnesses.md).

    to turn the status line off for one client, set `status_line` to `false` in
    that client's settings; to turn it off everywhere, set it in the global
    settings. to go back to the plain rows, set `visuals` to `false` the same way,
    or set `NO_COLOR` in the environment that starts claude code. an old `bar` key
    is ignored and prints the unknown-key warning once.

    with `visuals` on, the claude code look is always set in factotum's launches:
    `theme`, `spinnerVerbs` and `spinnerTipsOverride` win over any of those keys in
    the client's own claude settings or in yours (`~/.claude/settings.json`), and
    the theme plugin is always loaded. those files are read, never written. to keep
    your own theme, verbs and tips in factotum sessions, set `visuals` to `false`
    (globally or for one client) or set `NO_COLOR`; either one also turns off the
    verbs, the tips and the themed status line. a `/theme` pick made inside a
    factotum session does not stick there; the next factotum launch sets the look
    again. a `theme` in the workspace's own project settings is overridden by
    factotum's, because `--settings` outranks it.

## how values merge

- `harness`, `workspaces`, `workspace`, `model`, `status_line` and `visuals` take the nearest value.
- `models` and `plugins` merge entry by entry, the nearest value winning per
  entry.
- `blocked_owners` and `guard_allow` are the union of both lists. a client file
  can add entries but never remove one. a lone string counts as a one-name list.

## mistakes and what happens

| mistake | result |
|---|---|
| a key in the wrong file (`workspaces` in a client file, `workspace` in the global file) | ignored, with one warning on stderr. |
| a key outside the ten | ignored, with one warning on stderr. |
| a file that is not valid JSON, or not a JSON object | the command stops with exit 1 and a line naming the file. |
| `models` or `plugins` that is not an object | the command stops with exit 1. |
| `--harness <name>` or `harness` other than `claude` | stops with `invalid harness <value> from <source>: expected claude`. |
| `status_line` that is not `true` or `false` | the command stops with exit 1. |
| `visuals` that is not `true` or `false` | the command stops with exit 1 and one line ending `visuals must be true or false`. |
| `harness`, `workspaces`, `workspace` or `model` that is not a string | the command stops with exit 1 and a line `<file>: <key> must be a string`. |
| `model` with characters other than letters, digits and `. _ : [ ] -` | a launch stops with exit 1 and `invalid model '<value>': use letters, digits and . _ : [ ] - only`. `config` still prints it. |
| `blocked_owners` that is not a string or a list of strings | the deny hook denies every call and says why; fix the file. |
| `guard_allow` with an entry that does not start with `mcp__` | the command stops with exit 1, and the hook denies every call until the file is fixed. |

## example files

global, `~/.factotum/factotum.settings.json`:

```json
{
  "workspaces": "~/code/clients",
  "model": "sonnet",
  "blocked_owners": ["blockedco", "blockedco-sandbox"]
}
```

client, `~/.factotum/clients/acme/factotum.settings.json`:

```json
{
  "workspace": "~/code/acme",
  "models": { "security": "opus" },
  "blocked_owners": ["othercorp"]
}
```

## see what is in effect

```sh
factotum config acme
```

prints one row per setting (one per `models` and `plugins` entry) with its value
and its source: the client name, `global`, `built-in`, or `--harness` for that
run's override. with the two files above:

```text
harness                          claude                   built-in
workspaces                       ~/code/clients           global
workspace                        ~/code/acme              acme
model                            sonnet                   global
status_line                      true                     built-in
visuals                          true                     built-in
models.design                    opus                     built-in
models.build                     sonnet                   built-in
models.review                    sonnet                   built-in
models.security                  opus                     acme
models.docs                      haiku                    built-in
models.triage                    haiku                    built-in
models.research                  sonnet                   built-in
models.planner                   sonnet                   built-in
plugins.*                        false                    built-in
plugins.superpowers@claude-plugins-official false         built-in
plugins.sharp-edges@trailofbits  false                    built-in
plugins.cc-plugin-you-should-know@builtin true                     built-in
blocked_owners                   blockedco, blockedco-sandbox, othercorp   global, acme
guard_allow                                               built-in
```

next: [guides for blocked owners](../guides/blocked-owners.md) and
[roles and models](../guides/roles-and-models.md).
