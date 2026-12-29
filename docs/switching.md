# Switching clients

Each launch reads only that client's folder plus the global files, so switching
is quit and relaunch. This page walks through two clients that differ in every
way that matters: connectors, blocked owners, models and voice.

## The setup

```sh
factotum client --new acme        # workspace ~/code/acme, note "Uses Jira", MCP file: y
factotum client --new personal    # workspace ~/code/personal, copy personality: y
```

Then shape each one:

```sh
factotum client --edit acme mcp       # add acme's connectors, tokens as ${ACME_JIRA_TOKEN}
factotum client --edit acme settings  # {"blocked_owners": ["othercorp"], "models": {"security": "opus"}}
factotum client --edit personal personality   # a more casual voice
```

## Launch one, then the other

```sh
factotum acme       # Jira connector, othercorp blocked, security on opus, default voice, in ~/code/acme
# quit, then:
factotum personal   # no Jira, global blocked list only, default models, casual voice, in ~/code/personal
# the short alias does the same:
fct acme
```

## What each launch loads

| | `acme` | `personal` |
|---|---|---|
| Workspace | `~/code/acme` | `~/code/personal` |
| Connectors | Global `.mcp.json` plus acme's (Jira) | Global `.mcp.json` only |
| Blocked owners | Global list plus `othercorp` | Global list only |
| `security` model | `opus` | `sonnet` (built-in default) |
| Voice | Built-in default | The casual `personality.md` you wrote |
| Notes and threads | acme's `notes.md` and `threads.md` | personal's |
| Chat history | The last chat in `~/code/acme` | The last chat in `~/code/personal` |

Nothing from `acme` is visible while `personal` runs, and the reverse is true.

## Check before you start

```sh
factotum config acme
factotum config personal
```

Each prints every setting and where it came from, so you can confirm the merge
before you launch. A fresh start for either client is `factotum <client> fresh`.

## Tips

- Name clients for the body of work, not the person: `acme`, `personal`,
  `side-project`.
- Put what every client shares (the global blocked list, shared connectors,
  your preferred models) in `~/.factotum/` once, and keep clients thin.
- `fct` is a link to `factotum` that Homebrew installs; a checkout install links
  only `factotum`. See [Install and update](install.md).
