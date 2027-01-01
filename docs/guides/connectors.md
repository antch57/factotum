# add a connector

a connector is an MCP server the lead and its sub-agents can use: jira, a
database, a monitoring tool. you configure connectors in `.mcp.json` files.

## where the files go

| scope | file |
|---|---|
| every client | `~/.factotum/.mcp.json` |
| one client | `~/.factotum/clients/<client>/.mcp.json` |

both files load when they exist, global first. there is no override between
them. create a client's file with `factotum client --new` (answer `y` to the MCP
question) or open it with:

```sh
factotum client --edit acme mcp
```

a missing file is created first with an empty server list.

!!! note "claude code"
    the format below is the harness's own `.mcp.json`. factotum passes both
    files to the harness at launch and does not interpret them. check the
    harness's documentation for the exact fields your server needs.

## example

```json
{
  "mcpServers": {
    "jira": {
      "type": "http",
      "url": "https://mcp.example.com/jira",
      "headers": { "Authorization": "Bearer ${ACME_JIRA_TOKEN}" }
    }
  }
}
```

use your server's real address. the point is the `${ACME_JIRA_TOKEN}` form.

## keep tokens out of the file

never paste a token into `.mcp.json`. write `${VAR}` and set the variable in
your environment before you launch, for example from your shell profile or a
secrets manager:

```sh
export ACME_JIRA_TOKEN="..."     # set it where you keep secrets, not in a repo
factotum acme
```

do not commit or sync `~/.factotum`. see [security](../security.md).

## check it

start the client and ask the harness to list its connectors. in claude code the
`/mcp` command does this. a connector that does not appear usually has a typo in
the JSON, a missing environment variable, or sits in the wrong client's folder.

the status line at the bottom of claude code also shows each connector's state. the
connectors sit on the second row, or beside the badge when the width allows, and the
plan progress is on the row after them. a client with no connectors gets a
`no connectors` row in that place, so an empty bar is not mistaken for a broken
one. the row only reflects connectors factotum configures for the client, not
claude.ai or plugin connectors. a client factotum does not know shows one row. see
[harnesses](../supported-harnesses.md#the-status-line).
its words come from claude code's own MCP status:

| word in the bar | meaning |
|---|---|
| `ok` | the connector is connected. |
| `reauth` | the connector needs sign-in again. open `/mcp` to see its status. |
| `not connected` | claude code could not start or connect to the connector. check its command, URL and environment variables above. |
| no word | the state is not known yet, or the check failed. the status line shows the name alone. |

the plain look (`visuals` set to `false`) starts the connectors row with `connectors:`
and shows each connector as `name word`, for example `connectors: jira ok`, separated
by ` · `; a connector with no known state shows its name alone. the themed look (the
default) shows a colored dot, the short name and the word, for example `● jira ok`,
separated by two spaces; a connector with no known state gets a muted `○`. the short name is the connector's name in lowercase, without a
leading `plugin-` or `claude.ai-`, with each `_` as `-`, so `plugin:Linear` shows as
`linear`. at most four connectors are shown, then `+N more`.

the status line starts a check about 45 seconds after the last one was saved, so a
word can take about a minute to appear or change. the words are kept for three
minutes after a check, and checks run only while a session of the client is open.
to turn the status line off, set `status_line` to `false` in the
[settings](../reference/settings.md); the connector states are then not shown. to see the plain text rows instead of the themed
look, set `visuals` to `false` there. see also [harnesses](../supported-harnesses.md).
