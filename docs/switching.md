# switching clients

each launch reads only that client's folder plus the global files, so switching
is quit and relaunch. this page walks through two clients that differ in every
way that matters: connectors, blocked owners, models and voice.

## the setup

```sh
factotum client --new acme        # workspace ~/code/acme, note "Uses Jira", MCP file: y
factotum client --new personal    # workspace ~/code/personal, copy personality: y
```

then shape each one:

```sh
factotum client --edit acme mcp       # add acme's connectors, tokens as ${ACME_JIRA_TOKEN}
factotum client --edit acme settings  # {"blocked_owners": ["othercorp"], "models": {"security": "opus"}}
factotum client --edit personal personality   # a more casual voice
```

## launch one, then the other

```sh
factotum acme       # Jira connector, othercorp blocked, security on opus, default voice, in ~/code/acme
# quit, then:
factotum personal   # no Jira, global blocked list only, default models, casual voice, in ~/code/personal
# the short alias does the same:
fct acme
```

## what each launch loads

| | `acme` | `personal` |
|---|---|---|
| workspace | `~/code/acme` | `~/code/personal` |
| connectors | global `.mcp.json` plus acme's (jira) | global `.mcp.json` only |
| blocked owners | global list plus `othercorp` | global list only |
| `security` model | `opus` | `sonnet` (built-in default) |
| voice | built-in default | the casual `personality.md` you wrote |
| notes and threads | acme's `notes.md` and `threads.md` | personal's |
| chat history | the last chat in `~/code/acme` | the last chat in `~/code/personal` |

nothing from `acme` is visible while `personal` runs, and the reverse is true.

## check before you start

```sh
factotum config acme
factotum config personal
```

each prints every setting and where it came from, so you can confirm the merge
before you launch. a fresh start for either client is `factotum <client> fresh`.

## tips

- name clients for the body of work, not the person: `acme`, `personal`,
  `side-project`.
- put what every client shares (the global blocked list, shared connectors,
  your preferred models) in `~/.factotum/` once, and keep clients thin.
- `fct` is a link to `factotum` that homebrew installs; a checkout install links
  only `factotum`. see [install and update](install.md).
