# Blocked owners

Blocked owners are a hard deny: a tool call that reaches a GitHub owner on your
list is refused before it runs. It is a seatbelt for mistakes, not a sandbox.

## Why

Working for one client means your agent must never read, search or push to
another client's repositories, or to your employer's. Relying on the agent to
remember that is not enough. A blocked owner turns the rule into a check that
runs on every tool call.

## What it protects

Before each tool call the harness runs Factotum's deny hook, which checks, in
order:

1. **The call itself.** The tool name plus the JSON of its input. If either
   contains a blocked name, the call is denied. The match ignores case and also
   looks at the percent-decoded text, so `BlockedCo` and `blocked%63o` are both
   caught. This covers GitHub commands, URLs, file edits and anything else that
   names the owner.
2. **The repository the shell is in.** For shell commands, the remote URLs of
   the git repository holding the working folder (`git remote -v`). If a remote
   names a blocked owner, the call is denied even when the command text does
   not. A folder outside a git repository adds nothing.

A denied call tells the agent which owner matched and not to retry or work
around it. With no match, the hook prints nothing and the call goes on. An empty
list allows everything and never runs git.

## It fails closed

If the hook cannot do its job, it denies and says why. That includes a settings
file that cannot be read, a `blocked_owners` value of the wrong type, an input
that is not valid JSON, and `git` failing or taking longer than two seconds. The
launch also writes the hook with a five second timeout and a block-on-failure
flag, so a hook process that dies or hangs blocks the call too.

## Settings are not editable by the agent

The same hook denies a tool call that names `factotum.settings.json`, or a
client's `.claude/settings.json` or `.mcp.json` under `~/.factotum`, so the
agent cannot loosen its own list. Change settings yourself in your own
terminal with `factotum client --edit <client>`. Notes and threads stay
editable. If `git` fails for any reason other than "not a git repository"
(an unsafe-ownership warning, a missing folder, a broken config), the call is
denied.

## What it does not protect

!!! warning "Know the limits"
    - **Substring match.** `blockedco` also matches `blockedco-sandbox`, and
      an edit that merely *mentions* a blocked name is denied too. Pick names
      that are specific enough.
    - **Calls that never name the owner.** The check reads text. It cannot see:
        - split or encoded names (`block""edco`, base64, a variable);
        - numeric IDs instead of names;
        - broad queries such as `gh search`, `gh status` or `gh repo list`;
        - results that never name the owner;
        - git commands aimed at another directory with `-C`, `--git-dir` or
          `cd`, since only the repository the shell is *in* is checked;
        - files inside a local clone of a blocked repository.
    - **Credentials are the real control.** Give each client a fine-grained
      token, or its own `GH_CONFIG_DIR`, limited to the owners it may touch.
      See [Scope credentials per client](../guides/blocked-owners.md#scope-credentials-per-client).
    - **Anything outside the harness.** Your own terminal, other tools and
      scripts the agent launches that make their own network calls are not
      checked.
    - **Other kinds of risk.** It is not a permission system; use the
      harness's own permission prompts for command-level control. See
      [Security](../security.md).

To set it up, see [Block GitHub owners](../guides/blocked-owners.md).
