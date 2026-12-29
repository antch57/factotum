# Harnesses

A **harness** is the agent program Factotum launches: the thing that talks to a
model, runs tools and hosts sub-agents. Factotum is harness agnostic by design.
It owns clients, settings, the lead's prompt, role files and the blocked-owners
check, and asks the harness only to run.

!!! info "Status"
    **Claude Code is the only supported harness today.** Every other harness is
    planned. None works yet, and Factotum rejects any `harness` value other than
    `claude`.

## What a harness entry provides

Each harness is one entry in a lookup table in `factotum.py`. An entry is two
functions:

| Part | Job |
|---|---|
| **The command** | Given a client, build the argument list that starts the lead, and the workspace folder to start it in. This is where the settings, connectors, role files, notes, threads, personality and style are turned into the harness's own flags. |
| **A version check** | Run before every launch. It refuses a harness that is too old to honor what Factotum relies on, and only warns when the version cannot be read. |

A harness also needs a way to run the **deny hook** before each tool call, because
that is how [blocked owners](concepts/blocked-owners.md) are enforced. The hook
command is `factotum hook <client>`: it reads a JSON payload (`tool_name`,
`tool_input` and `cwd`) on standard input and prints a deny decision.

Launch settings for the harness are written under the client's `state/` folder
at each launch, so the client's own files are never rewritten.

## Claude Code

Claude Code is the supported harness, with a minimum version of **2.1.295**.
The hook relies on its support for blocking a tool call when the hook itself
fails.

Factotum starts it as:

```text
claude [--continue] --model <model> --agents <json> --settings <state/claude-settings.json>
       [--mcp-config <global .mcp.json> <client .mcp.json>] --append-system-prompt <lead prompt>
```

| Part | How Factotum uses it |
|---|---|
| `--continue` | Added unless you pass `fresh`, and only when Claude Code already has a saved chat for the workspace. |
| `--model` | The lead's `model` setting (default `sonnet`). |
| `--agents` | One agent per role file, built from the built-in, global and client layers, with `models` applied. |
| `--settings` | The client's `.claude/settings.json` plus the deny hook, the `plugins` setting and a status line naming the client, written to `state/claude-settings.json`. |
| `--mcp-config` | The global `.mcp.json` and the client's, when they exist. |
| `--append-system-prompt` | The lead, the technical style, the personality, then `notes.md` and `threads.md`. |

Before launching, `claude --version` is checked. A missing `claude` stops with
`claude was not found on PATH`; an older version stops with `Claude Code <x> is
too old: Factotum needs 2.1.295 or later`; an unreadable version warns and
continues.

You can also install the repository as a Claude Code plugin; see
[Use as a plugin](guides/plugin.md).

## Add a harness

Adding one is a small, contained change in `factotum.py`:

1. Write a launch function that returns the harness's argument list and the
   workspace folder, using `resolve(client)` for settings and the same lead
   prompt and role files.
2. Write a version check that raises a settings error when the harness is too
   old or missing.
3. Add one line to the `HARNESSES` table, keyed by the harness name.
4. Make the harness run `factotum hook <client>` before tool calls, so blocked
   owners are enforced.
5. Add tests in `tests/` (they use a stub program on `PATH`, never the real
   harness), and update this page. See [Development](development.md) and
   [Contributing](https://github.com/OWNER/REPO/blob/main/CONTRIBUTING.md).

Until a second harness is added and tested, this page is the only place that
says what "supported" means: **Claude Code only**.

## Planned

Other harnesses are planned. The names are not listed here on purpose: nothing
listed is promised, and none of them works today.
