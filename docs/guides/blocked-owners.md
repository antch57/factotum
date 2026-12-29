# block github owners

keep agents away from github accounts and organizations you must not touch. read
[blocked owners](../concepts/blocked-owners.md) first for what this does and
does not protect.

## set the list

`blocked_owners` takes a name or a list of names. set it globally, per client, or
both; the two lists add up, and a client can add names but never remove one.

for every client, edit `~/.factotum/factotum.settings.json`:

```json
{
  "blocked_owners": ["blockedco", "blockedco-sandbox"]
}
```

for one client:

```sh
factotum client --edit acme settings
```

```json
{ "blocked_owners": ["othercorp"] }
```

a lone string such as `"blocked_owners": "othercorp"` counts as a one-name list.
names are matched case-insensitively as substrings, so choose specific ones.

## check what is in effect

```sh
factotum config acme
```

the `blocked_owners` row shows the merged list and which files contributed:

```text
blocked_owners                   blockedco, othercorp     global, acme
```

## test the deny directly

you can feed the deny hook a made-up tool call and see its answer. it reads one
JSON payload on standard input:

```sh
echo '{"tool_name":"Bash","tool_input":{"command":"gh repo view blockedco/x"}}' \
  | factotum hook acme
```

a blocked call prints a deny decision whose reason names the owner and says
not to retry. a call that is fine prints nothing:

```sh
echo '{"tool_name":"Bash","tool_input":{"command":"ls"}}' | factotum hook acme
```

`factotum hook-auto` does the same using only the global list; it is what the
plugin uses.

## test it live

launch the client and ask the lead to run `gh repo view <blocked owner>/x`. the
call should be denied with a message naming the owner. to confirm it holds for
role groups too, ask for the same lookup through the research group. in a git
repository whose remote names a blocked owner, a shell command should be denied
even if the command text does not name it.

## scope credentials per client

the text match is a seatbelt. what actually keeps a client away from an owner is
a credential that cannot reach it:

- create a fine-grained github token limited to the owners and repositories
  that client may use, and export it as `GH_TOKEN` only in the environment you
  launch that client from.
- or give the client its own github CLI login: set `GH_CONFIG_DIR` to a
  folder just for it (for example `~/.config/gh-acme`), run `gh auth login`
  there, and launch with that variable set.

with either, a call the text match misses still fails at github.

## when it blocks too much

a match on a short or common name denies harmless calls. use the full owner
name, and remember that a file edit that only mentions the name is denied too.
if the list is wrong, fix it and relaunch; the files are read on every tool
call, so a change to a settings file applies from the next call.
