# the outward guard

nothing leaves your machine without your yes. on every tool call in a launched
client, factotum's hook looks for actions that change something outside the
machine or are hard to undo:

- **a sub-agent is refused.** it puts the exact action in its report to the lead
  and ends with `RESULT: blocked`.
- **the lead makes the harness ask you.** you see a permission prompt for that
  one call. a `git push` by the lead also needs a review marker first; see
  [the push gate](#the-push-gate).

the hook also keeps factotum's settings files out of the agent's reach, and checks
how agents are launched. see [settings files](#settings-files-are-checked-by-path)
and [agent calls](#agent-calls).

the agent cannot edit the settings that control the guard.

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

## settings files are checked by path

the hook denies a call that reaches one of factotum's settings files, or a
client's connector file or claude code settings file. it checks where a file is,
not what it is called in the text of the call. the protected files are:

- the factotum settings file in the factotum home folder, and the one in each
  client folder;
- in each client folder, the connector file (`.mcp.json`) and claude code's
  settings file (`.claude/settings.json`);
- the connector file in the factotum home folder.

a file tool (read, write, edit and the like) is checked by its path. the path is
resolved against the call's working folder, `~` and `$HOME` are expanded, and
symbolic links are followed. a shell command is checked word by word: each word
and each redirect target is resolved the same way, so `cat` of one of these files,
`> file` into one, and `cp` from one are all denied.

names and folders are compared without regard to case, since the usual mac
filesystem ignores it. two more rules cover what a path check cannot see:

- **any file with the settings name is protected**, in any folder, and so is any
  single word that ends in one of the protected names, wherever it sits.
- **the hook follows `cd`, `pushd` and simple variables.** a later word is resolved
  against the folder the command has moved to, and `d=...` or `export d=...` is
  substituted into later words, so `cd <client>/.claude && cat <file>` is denied by path. `popd` and `cd -` are followed too, and a recursive search
  (`grep -r`, `rg`, `find`, `du`, `ls -R`) is denied when its start folder, or the current
  folder when none is given, is or holds the factotum home, as in `cd ~ && grep -r x .`.
- **code is checked by name on its text.** that is the code given to an interpreter
  (`sh`, `bash`, `zsh`, `python3`, `node`, `perl`, `ruby`, `eval` and similar) in a flag
  (`-c`, `-e`, `-E`, `-p`, including attached forms like `-c"..."`, and `--eval`), text
  piped into one, and a heredoc fed to one. the call is denied when that text names a
  protected file. a `cd`, a variable or a heredoc alone does not trigger a name check.
- **a script that is written and then run is denied.** when one command names a
  protected file outside the exempt text below and also runs a script (an interpreter
  with a file argument, `source`, `.` or `./x`), it is denied.

`ln`, `mount`, `tar`, and `cp` or `rsync` with a recursive flag are denied when
they name the factotum home folder, something inside it, or a folder that holds it.

a word with a glob character such as `*`, `?` or `[` is expanded, also ignoring letter
case, and denied when any match is a protected file or inside the factotum home. a
glob whose fixed start is already inside the home is denied even when nothing matches.
a word with a backtick or an unknown variable gets a name check on that word. a file
named by `-F` or `--body-file` gets the same glob expansion. `grep -r`, `rg`, `find`, `du`,
`ls -R` and `xargs` are denied when a word, or the folder the command has moved to when it
names no path, is the factotum home or inside its `clients` folder. `Grep` and `Glob` are
denied when their `path` is the factotum home, inside its `clients` folder or a folder that
holds the home (`~`, `/`), or when a `Glob` pattern starts in one of those. tool calls to connector tools are
checked by name on the whole call, and so are the `glob` and `pattern` of the
search tools.

text that only mentions one of these files does not trip the check. the text of
`git commit -m` or `-F`, `git tag -m`, and `gh pr` or `gh issue` `create`, `edit` and
`comment` (`--body`, `--title`, `--body-file`), including a heredoc fed to them, is
never matched by name, though a file named by `-F` or `--body-file` is still checked by path.
a commit message, the content of a file you write, an agent's prompt and an `echo` of
the name are all allowed. so the lead can write about the settings without being
denied for it.

## agent calls

the hook checks how an agent is launched, in the `Agent` and `Task` tools:

- **a named agent is denied.** a call with a `name` stays alive after its job, so
  launch helpers without one. leave the `name` field out. this applies to the lead
  and to sub-agents.
- **a role brief needs its header.** when `subagent_type` is a role (the eight
  built-in roles, or a role you add or override for the client or globally, but not
  `RULES`), the first line of the prompt must be:

  ```text
  subagent: <name> / repo: <repo or -> / change: <change or -> / task: <text>
  ```

  `task` may also carry an id of letters, digits, underscores and dots, as in
  `task 4: <text>` or `task 4.1: <text>`. other agent types, such as `Explore`, are
  not checked for the header.

a denied call says why and tells the agent not to retry it.

## the push gate

before the lead pushes a change branch, the branch needs a **review marker**: a
git config key that the lead records after both reviews come back clean. the
gate is what makes the lead ask for your yes only after review.

after the `review` and `security` groups both end with no critical or important
finding left, the lead records the marker at the commit it reviewed:

```sh
git config branch.<branch>.fct-reviewed "$(git rev-parse HEAD) <base>"
```

`<base>` is the branch the change merges into, such as `beta`. the hook reads
only the commit id before the space; the base is there for whoever reads the
config.

with the marker in place, a lead push is asked of you, as usual. the gate then
works like this:

| the lead's push | result |
|---|---|
| no marker on the branch | denied, with the command above to record one |
| the marker's commit is not on the branch | denied, with the same command |
| the marker's commit is on the branch (the commit itself, or an earlier one) | asked, the usual push ask |

a marker is a commit id of 7 to 64 hex digits. the check is that the marker's
commit is an ancestor of the branch, so commits made after the marker are not
reviewed again by this check. after a re-review, the lead records the marker again
at the new commit.

every refspec is checked, not only the first, and options that take a value
(`-o`, `--push-option`, `--repo`, `--receive-pack`) do not shift the arguments.
`git send-pack` is checked like `git push`. `--all`, `--mirror` and `--branches`
need the marker on every local branch.

these are exempt from the marker check, and only get the usual ask:

- `git push --tags` with no refspec, a refspec that names a full `refs/tags/...`
  path, and a `tag <name>` pair;
- `git push --delete` or `-d`, and any refspec that starts with `:`;
- a push from a branch named `chore/archive-...`.

a bare tag name, such as `git push origin v1`, is not one of these. it is checked
for a marker on the current branch like any other push.

a push with no branch to check, such as from a detached HEAD, is denied.

the checks that the gate cannot make:

- **only the lead records the marker.** a sub-agent's `git config` on a marker key
  (any case), with `-e`, `--edit`, `-f`, `--file` or `--worktree`, or on an `include` key, is
  denied. a sub-agent's edit, write, redirect, `tee`, `sed -i` or copy onto a
  repository's `.git/config` or a `config.worktree` is denied too, also when the path is
  built with `cd`, a simple variable, a glob or split quotes, so sub-agents
  cannot mark their own work as reviewed. a sub-agent's shell text that contains
  `.fct-reviewed`, `.git/config` or `config.worktree` in any form, or that runs
  `git config` inside `-c` or `eval` code, is denied as well.
- **a push inside `bash -c` is not checked for a marker.** it gets the
  plain ask, `git push needs your yes`, with no marker check. the lead should write
  the push as a plain `git push`.
- **the marker is a reminder, not a gate on its own.** the lead writes it. the real
  stop is your yes on the ask.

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
    - **settings paths have gaps.** a path built at run time by a script, a git
      alias or a program is not followed, and neither is a route through the
      environment. a `cd` target or variable that comes from a command
      substitution cannot be resolved and is not followed. a script written by one
      command and run by another is not read.
    - **it runs only where the client's settings are read.** factotum writes the
      guard's hook into each client's claude settings. a `claude` session that
      does not read those settings does not run the hook, so it checks nothing there.
    - **credentials are the real control.** give each client tokens that can do
      only what that client needs.
