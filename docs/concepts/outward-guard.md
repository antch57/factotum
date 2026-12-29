# The outward guard

Nothing leaves your machine without your yes. On every tool call in a launched
client, Factotum's hook looks for actions that change something outside the
machine or are hard to undo:

- **A sub-agent is refused.** It puts the exact action in its report to the lead.
- **The lead makes the harness ask you.** You see a permission prompt for that
  one call, even when the session would otherwise have allowed it.

It is on by default for every client. There is no switch to turn it off, and the
agent cannot edit the settings that loosen it.

## What it catches

| Kind | Examples |
|---|---|
| Git and code hosts | `git push`, `gh pr create`, `gh pr merge`, `gh api -X POST`, `glab mr create` |
| Connector tools | Creating or editing a Jira issue, sending a Slack message: any tool whose name says it writes, or does not clearly say it only reads |
| Cloud and infrastructure | Any `aws` operation that is not a read, `kubectl apply`, `terraform apply`, `helm upgrade`, `docker push` |
| HTTP writes | `curl` or `wget` sending a POST, PUT, PATCH, DELETE or data, except to `localhost` |
| Installs and migrations | `npm install`, `pip install`, `brew upgrade`, `prisma migrate`, `alembic upgrade` |
| Lost work | `git reset --hard`, `git clean -f`, `git branch -D`, `git worktree remove` |

Reads pass without a word: `gh pr view`, `aws ... describe-*`, a connector's
`get`, `list` and `search` tools, a plain `curl`.

The hook reads the command the way a shell does, so `cd x && git push`,
`sudo git push`, `bash -c "git push"` and `echo "$(git push)"` are caught, while a
commit message or a file that only mentions `git push` is not.

## Let a connector tool through

Some connector writes are harmless, such as saving to a memory server. List those
tools in `guard_allow`, globally or per client, and the guard ignores them for the
lead and the sub-agents:

```json
{ "guard_allow": ["mcp__memory__save", "mcp__notes__*"] }
```

Entries are tool names, `*` matches anything, and each must start with `mcp__`.
Shell commands cannot be listed. Both files add up; check the result with
`factotum config <client>`.

## What it does not protect

!!! warning "Know the limits"
    - **It is a seatbelt, not a sandbox.** It cannot see what a script, a
      `make` target, a git alias or a program does once it runs.
    - **It trusts names.** A connector tool called `get_report` that writes
      something passes, and so does a `query` tool that accepts writes.
    - **Programs it does not know pass.** Add your own rules for them in the
      harness's settings; see [Security](../security.md).
    - **The plugin does not have it.** The plugin's hook runs in ordinary
      sessions too, so it checks [blocked owners](blocked-owners.md) only.
    - **Credentials are the real control.** Give each client tokens that can do
      only what that client needs.
