# Block GitHub owners

Keep agents away from GitHub accounts and organizations you must not touch. Read
[Blocked owners](../concepts/blocked-owners.md) first for what this does and
does not protect.

## Set the list

`blocked_owners` takes a name or a list of names. Set it globally, per client, or
both; the two lists add up, and a client can add names but never remove one.

For every client, edit `~/.factotum/factotum.settings.json`:

```json
{
  "blocked_owners": ["blockedco", "blockedco-sandbox"]
}
```

For one client:

```sh
factotum client --edit acme settings
```

```json
{ "blocked_owners": ["othercorp"] }
```

A lone string such as `"blocked_owners": "othercorp"` counts as a one-name list.
Names are matched case-insensitively as substrings, so choose specific ones.

## Check what is in effect

```sh
factotum config acme
```

The `blocked_owners` row shows the merged list and which files contributed:

```text
blocked_owners                   blockedco, othercorp     global, acme
```

## Test the deny directly

You can feed the deny hook a made-up tool call and see its answer. It reads one
JSON payload on standard input:

```sh
echo '{"tool_name":"Bash","tool_input":{"command":"gh repo view blockedco/x"}}' \
  | factotum hook acme
```

A blocked call prints a deny decision whose reason names the owner and says
not to retry. A call that is fine prints nothing:

```sh
echo '{"tool_name":"Bash","tool_input":{"command":"ls"}}' | factotum hook acme
```

`factotum hook-auto` does the same using only the global list; it is what the
plugin uses.

## Test it live

Launch the client and ask the lead to run `gh repo view <blocked owner>/x`. The
call should be denied with a message naming the owner. To confirm it holds for
role groups too, ask for the same lookup through the research group. In a git
repository whose remote names a blocked owner, a shell command should be denied
even if the command text does not name it.

## Scope credentials per client

The text match is a seatbelt. What actually keeps a client away from an owner is
a credential that cannot reach it:

- Create a fine-grained GitHub token limited to the owners and repositories
  that client may use, and export it as `GH_TOKEN` only in the environment you
  launch that client from.
- Or give the client its own GitHub CLI login: set `GH_CONFIG_DIR` to a
  folder just for it (for example `~/.config/gh-acme`), run `gh auth login`
  there, and launch with that variable set.

With either, a call the text match misses still fails at GitHub.

## When it blocks too much

A match on a short or common name denies harmless calls. Use the full owner
name, and remember that a file edit that only mentions the name is denied too.
If the list is wrong, fix it and relaunch; the files are read on every tool
call, so a change to a settings file applies from the next call.
