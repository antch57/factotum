# the outward guard

nothing leaves your machine without your yes. on every tool call in a launched
client, factotum's hook looks for actions that change something outside the
machine or are hard to undo:

- **a sub-agent is refused.** it puts the exact action in its report to the lead
  and ends with `RESULT: blocked`.
- **the lead makes the harness ask you.** you see a permission prompt for that
  one call, even when the session would otherwise have allowed it.

it is on by default for every client. there is no switch to turn it off, and the
agent cannot edit the settings that loosen it.

## what it catches

| kind | examples |
|---|---|
| git and code hosts | `git push`, `gh pr create`, `gh pr merge`, `gh api -X POST`, `glab mr create` |
| connector tools | creating or editing a jira issue, sending a slack message: any tool whose name says it writes, or does not clearly say it only reads |
| cloud and infrastructure | any `aws` operation that is not a read, `kubectl apply`, `terraform apply`, `helm upgrade`, `docker push` |
| HTTP writes | `curl` or `wget` sending a POST, PUT, PATCH, DELETE or data, except to `localhost` |
| installs and migrations | `npm install`, `pip install`, `brew upgrade`, `fct upgrade`, `prisma migrate`, `alembic upgrade` |
| lost work | `git reset --hard`, `git clean -f`, `git branch -D`, `git worktree remove` |

reads pass without a word: `gh pr view`, `aws ... describe-*`, a connector's
`get`, `list` and `search` tools, a plain `curl`.

the hook reads the command the way a shell does, so `cd x && git push`,
`sudo git push`, `bash -c "git push"` and `echo "$(git push)"` are caught, while a
commit message or a file that only mentions `git push` is not.

## let a connector tool through

some connector writes are harmless, such as saving to a memory server. list those
tools in `guard_allow`, globally or per client, and the guard ignores them for the
lead and the sub-agents:

```json
{ "guard_allow": ["mcp__memory__save", "mcp__notes__*"] }
```

entries are tool names, `*` matches anything, and each must start with `mcp__`.
shell commands cannot be listed. both files add up; check the result with
`factotum config <client>`.

## what it does not protect

!!! warning "know the limits"
    - **it is a seatbelt, not a sandbox.** it cannot see what a script, a
      `make` target, a git alias or a program does once it runs.
    - **it trusts names.** a connector tool called `get_report` that writes
      something passes, and so does a `query` tool that accepts writes.
    - **programs it does not know pass.** add your own rules for them in the
      harness's settings; see [security](../security.md).
    - **it runs only in factotum launches.** the guard is written into the
      settings of each `factotum <client>` launch. a plain `claude` session
      does not have it, so it checks nothing there.
    - **credentials are the real control.** give each client tokens that can do
      only what that client needs.
