# blocked owners

blocked owners are a hard deny: a tool call that reaches a github owner on your
list is refused before it runs. it is a seatbelt for mistakes, not a sandbox.

## why

working for one client means your agent must never read, search or push to
another client's repositories, or to your employer's. relying on the agent to
remember that is not enough. a blocked owner turns the rule into a check that
runs on every tool call.

## what it protects

before each tool call the harness runs factotum's deny hook, which checks, in
order. the hook is written only into the settings of a `factotum <client>`
launch, so it runs only in factotum sessions, not in a plain `claude` session:

1. **the call itself.** the tool name plus the JSON of its input. if either
   contains a blocked name, the call is denied. the match ignores case and also
   looks at the percent-decoded text, so `BlockedCo` and `blocked%63o` are both
   caught. this covers github commands, URLs, file edits and anything else that
   names the owner.
2. **the repository the shell is in.** for shell commands, the remote URLs of
   the git repository holding the working folder (`git remote -v`). this step runs
   for shell (`Bash`) calls only. if a remote names a blocked owner, the call is
   denied even when the command text does not. a folder outside a git repository
   adds nothing.

a denied call tells the agent which owner matched and not to retry or work
around it. with no match, the hook prints nothing and the call goes on. an empty
list allows everything and never runs git.

## it fails closed

if the hook cannot do its job, it denies and says why. that includes a settings
file that cannot be read, a `blocked_owners` value of the wrong type, an input
that is not valid JSON, and, for shell calls, `git` failing or taking longer than two seconds. the
launch also writes the hook with a five second timeout and a block-on-failure
flag, so a hook process that dies or hangs blocks the call too.

## settings are not editable by the agent

the same hook denies a tool call that reaches a factotum settings file, or a
client's claude settings and connector files, by where the path resolves, so the
agent cannot loosen its own list. the details are in
[the outward guard](outward-guard.md#settings-files-are-checked-by-path).
change settings yourself in your own terminal with `factotum client --edit <client>`.
notes and threads stay editable. if `git` fails for any reason other than "not a
git repository" (an unsafe-ownership warning, a missing folder, a broken config),
the call is denied.

## what it does not protect

!!! warning "know the limits"
    - **substring match.** `blockedco` also matches `blockedco-sandbox`, and
      an edit that merely *mentions* a blocked name is denied too. pick names
      that are specific enough.
    - **calls that never name the owner.** the check reads text. it cannot see:
        - split or encoded names (`block""edco`, base64, a variable);
        - numeric IDs instead of names;
        - broad queries such as `gh search`, `gh status` or `gh repo list`;
        - results that never name the owner;
        - git commands aimed at another directory with `-C`, `--git-dir` or
          `cd`, since only the repository the shell is *in* is checked;
        - files inside a local clone of a blocked repository.
    - **credentials are the real control.** give each client a fine-grained
      token, or its own `GH_CONFIG_DIR`, limited to the owners it may touch.
      see [scope credentials per client](../guides/blocked-owners.md#scope-credentials-per-client).
    - **anything outside the harness.** your own terminal, other tools and
      scripts the agent launches that make their own network calls are not
      checked.
    - **other kinds of risk.** it is not a permission system; use the
      harness's own permission prompts for command-level control. see
      [security](../security.md).

to set it up, see [block github owners](../guides/blocked-owners.md).
