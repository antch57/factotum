## Context

The guard (`run_guard` in `factotum.py`) runs as a PreToolUse hook, `hook <client>`, from the launch settings. After `agent-context-lead` it is the only registration: that change removes the plugin and its `hook-auto`, which also ends the double run when the plugin was on. Today `owner_deny` calls `names_settings_file`, a substring match on the tool name plus the JSON of `tool_input`. That blocks harmless calls (the planner in this change's own design pass was denied for a read-only prompt that mentioned the file) and pushes agents to write around the name. Nothing enforces the lead-prompt rules about unnamed helpers, the brief header or review before push; they cost prompt text and still slip.

## Goals / Non-Goals

**Goals:**
- Protect settings by the path a call touches, not the words in it.
- Enforce three lead rules in the hook so their prompt text can shrink: no named agents, the role brief header, review before push.

**Non-Goals:**
- A security boundary against a hostile lead: the marker is a reminder the lead writes itself.
- Parsing every shell form: unresolvable words fall back to the name match.
- Changing owner blocking, outward detection or `guard_allow`.
- Plugin work: removed in `agent-context-lead`; a native Claude plugin is a later change. Bare Claude sessions have no guard.

## Decisions

### D1: Path resolver for protected files

`protected_path(path)` is structural under `home_dir()`: the root Factotum settings file and root MCP file, and for any `clients/<c>/` its Factotum settings file, `.claude/settings.json` and MCP file. Any client's files match, not only the running client's. Inputs:
- File tools: `file_path`, `notebook_path`, `path` in `tool_input`. Reads are denied too (today's behavior).
- `Bash`: every word and redirect target from `shell_calls`, with `~`, `$HOME` and `${HOME}` expanded, joined to the payload `cwd`, then `os.path.realpath` (so symlinks count). A word whose basename is the Factotum settings file is denied wherever it sits.
- Fallback to `names_settings_file` for a word holding any other `$`, a glob character or backquotes, and for inline interpreter code (`python3 -c`, `node -e`, `sh -c` and the like).
- `mcp__` tools: the name match on their input, since their paths are not known.
- Not scanned: `Write`/`Edit` content, `Agent` prompts, commit messages.
The claude-settings deny rules for Edit and Write stay as a second layer. Errors fail closed.
Alternative: keep the substring match and add allow-cases. Rejected: it keeps growing and still misfires on prose.

### D2: Agent calls

For `Agent` or `Task` in the client hook: a non-empty `name` is denied. When `subagent_type` is one of the client's role names (built-in plus client role files), the prompt's first line must match `^subagent: \S+ / repo: (\S+|-) / change: (\S+|-) / task( \d+)?: .+`. Other types (Explore, general-purpose, a fork) pass. Alternative: check every agent type. Rejected: built-in Claude agents have no brief header.

### D3: Push gate

Scope: the lead (no `agent_id`) in the client hook, for a shell call whose `git_reason` is `git push`.
1. Branch: the source of the first refspec, else `git symbolic-ref --short HEAD`, in the `-C` path or `cwd`.
2. Skip: `--tags`, a `refs/tags/` refspec, `--delete`/`-d`, a refspec starting with `:`, a `chore/archive-*` branch. Those get today's `ask`.
3. Marker: `git config --get branch.<branch>.fct-reviewed` → `<sha> <base>`.
4. `git merge-base --is-ancestor <sha> <branch>` exit 0 → `ask`. Missing marker, exit 1 or a bad sha → `deny` with the command to run after review.
5. Each git call has `timeout=2`; any other error denies.
Sub-agents never push (already denied); a sub-agent shell call running `git config` on a key ending `.fct-reviewed` is denied.
A fix pushed after review keeps the marker as an ancestor, so it is asked without a new review, matching the rule that later pushes to an open PR skip re-review. Alternative: a file-subset rule (only files touched by the review). Rejected as complex; ancestor-only was confirmed.

### D4: Lead text

`gate.review` in `lead.md` names the marker command; the sentences about unnamed helpers and the brief header shrink to one key each that points at the guard's deny message.

## Risks / Trade-offs

- [A shell form the resolver misses writes a settings file] → Fallback name match for anything it cannot resolve, plus the claude-settings deny rules.
- [Existing open branches have no marker] → The deny message gives the one command; the lead runs it after the review it owes anyway.
- [The lead writes the marker without reviewing] → Accepted: the gate is a reminder. The user still answers the `ask`.
- [Git slow on a big repo] → 2 s timeout, fail closed; hook timeout is 5 s.

## Migration Plan

Pre-release, no shims. After merge, in-flight change branches need the marker once before their next push.

## Decisions Confirmed

- Fix pushes after review: ancestor-only (no file-subset rule).
- A missing marker denies, with the one command in the message (also for branches made before this change).
