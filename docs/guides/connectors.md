# Add a connector

A connector is an MCP server the lead and its sub-agents can use: Jira, a
database, a monitoring tool. You configure connectors in `.mcp.json` files.

## Where the files go

| Scope | File |
|---|---|
| Every client | `~/.factotum/.mcp.json` |
| One client | `~/.factotum/clients/<client>/.mcp.json` |

Both files load when they exist, global first. There is no override between
them. Create a client's file with `factotum client --new` (answer `y` to the MCP
question) or open it with:

```sh
factotum client --edit acme mcp
```

A missing file is created first with an empty server list.

!!! note "Claude Code"
    The format below is the harness's own `.mcp.json`. Factotum passes both
    files to the harness at launch and does not interpret them. Check the
    harness's documentation for the exact fields your server needs.

## Example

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

Use your server's real address. The point is the `${ACME_JIRA_TOKEN}` form.

## Keep tokens out of the file

Never paste a token into `.mcp.json`. Write `${VAR}` and set the variable in
your environment before you launch, for example from your shell profile or a
secrets manager:

```sh
export ACME_JIRA_TOKEN="..."     # set it where you keep secrets, not in a repo
factotum acme
```

Do not commit or sync `~/.factotum`. See [Security](../security.md).

## Check it

Start the client and ask the harness to list its connectors. In Claude Code the
`/mcp` command does this. A connector that does not appear usually has a typo in
the JSON, a missing environment variable, or sits in the wrong client's folder.

The status line at the bottom of Claude Code (its second row) also shows each connector's state.
Its words come from Claude Code's own MCP status:

| Word in the bar | Meaning |
|---|---|
| `●` `ok` | The connector is connected. |
| `◐` `reauth` | The connector needs sign-in again. Open `/mcp` to see its status. |
| `○` `not connected` | Claude Code could not start or connect to the connector. Check its command, URL and environment variables above. |
| no word | The state is not known yet, or the check failed. The status line shows the name alone. |

The glyphs in the first column are only this table's legend. The status line prints the words alone.

The status line starts a check about 45 seconds after the last one was saved, so a
word can take about a minute to appear or change. The words are kept for three
minutes after a check, and checks run only while a session of the client is open.
To turn the status line off, set `status_line` to `false` in the
[settings](../reference/settings.md). See also [Harnesses](../harness.md).
