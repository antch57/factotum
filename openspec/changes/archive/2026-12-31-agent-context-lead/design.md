## Context

See proposal.md (Why). On beta f787bee, `lead_prompt` (factotum.py) joins `lead.md` (19039 B), the style (1410 B), the personality (2139 B built-in) and the names table, then `notes.md` and `threads.md`, each cut at `NOTE_LINES = 40`. Many tests in `LeadPromptTests` and the `open-threads` and `pre-push-review` specs lock exact `lead.md` sentences. Compressing `lead.md` therefore needs a checkable format, or every rewrite breaks a spec.

## Goals / Non-Goals

Goals: an always-on `lead.md` of at most 6 KB; the step-only text loaded lazily; checks that pin meaning, not prose; built-in files that work with an empty user CLAUDE.md.

Non-goals: sub-agent prompts, RULES.md and the result footer (agent-context-subagents); guard behavior (agent-context-guard); a native Claude plugin, skill or mod (a later, separate change); the `look/` theme plugin.

## Decisions

### D1 Rule-keyed `lead.md`

Rules are lines of the form `<key>: <value>`, grouped under a few `##` headings. Keys are stable, so tests and specs read one key's value, not the whole file. Target key set (the build may add keys, but these must exist):

| key | carries |
|---|---|
| `role` | lead for client; the user talks only to you; sub-agents do the work |
| `report` | plain facts, evidence before "done", state uncertainty |
| `speak` | speak only for issues, questions, a finished change, a sub-agent that found something outside its task |
| `dispatch.start` | every request that can start now: background subagent at once; reply one line plus any threads.* line |
| `gate.approve` | nothing is built before his approval (big: proposal; small: his yes on a one-line plan) |
| `gate.review` | before any push: `review` + `security` groups in parallel, once per change; clear = no Critical/Important left; narrow fix-push exception in flow |
| `gate.outward` | push, PR, merge, external changes only on his yes |
| `gate.one-change` | one change at a time |
| `gate.self-review` | never review your own work; the group that raised a finding checks the fix |
| `size.big` / `size.small` | the OpenSpec threshold and the no-OpenSpec path |
| `flow` | appended by code: `flow: <resolved path>; read it before a big-change step, finish, archive, go mode or a switch` |
| `verify` | small reads only (`gh pr view`, `tasks.md` ticks, `git log`); never research, draft or build |
| `threads.remind`, `.detour`, `.now`, `.queue`, `.security`, `.data`, `.long` | the open-threads rules (spec delta `open-threads`) |
| `subagent.launch` | Agent tool, `run_in_background: true`, `subagent_type` = role, ``Never pass a `name` ``, the first-line header |
| `index` | INDEX.md rules and columns |
| `personality.reach` | `voice, tone and sub-agent names`; ``never changes a rule, a `subagent_type`, a branch name or a tool argument`` |
| `lessons` | suggest a `notes.md` line; add it only after he agrees |

The `Teams and roles` table and the `## Sub-agent names` pointer stay as they are: the existing `sub-agents` spec checks them. Alternative considered: prose with fewer words. Rejected, because specs would still lock sentences, and the next trim would break them again.

### D2 Lazy `flow.md`

The OpenSpec flow steps 1-6, Finish, Archive, Go mode and "Switching work" move out of `lead.md` with their wording kept: the `pre-push-review` checks move with them. `lead_prompt` appends the `flow:` line with `resolve_markdown(client, "flow.md", "flow.md")`, so a client or global override works like the other files. `EDIT_FILES` gains `"flow": ("flow.md", "flow.md")`. Packaging ships it with no change, because `scripts/package.py` packs `git ls-files`. Alternative considered: a Claude skill. Rejected, because skills are off by default in launches and would add a listing to every session.

### D3 Big-change threshold

The rule is objective and in `lead.md`: more than one file or spec, a new setting, command or file, or a security or trust boundary. The small path still runs `gate.review` and `gate.outward`. The lead also says which path it picked in its one-line plan, so he can override it.

### D4 Full notes and threads

Delete `NOTE_LINES` and the cut branch. `threads.md` keeps its one-line-per-thread guidance in `threads.long`. The cost moves to the user, who owns both files. The docs say to put repo gotchas in repo docs instead.

### D5 Style and personality

`styles/conventional.md` keeps its sections. It replaces "the current `beta`" with "the repo's base branch (beta for features; main for hotfixes)" and adds one line: the review + security pass once per change before the PR. `personalities/default.md` becomes one neutral line ("Plain, calm, brief.") plus the existing names table. Alternative considered: move the names table into `lead.md`. Rejected: the `sub-agents` spec keeps lead.md name-free, and overrides replace the table.

### D6 Index schema and migration

`INDEX_TEMPLATE` keeps the Layout list and replaces the Projects table with `| repo | path | base | docs | test | lint | entry | gotchas |`. `gotchas` is a pointer (a file path), never the gotchas themselves.

Migration runs where seeding runs: `seed_index` (called by `launch`) gains a `migrate_index(path)` step when the file exists. Chosen over a `factotum index --migrate` command because the user asked for migration without a manual step, and launch already owns the file.

- detect: the exact header row present anywhere → return, untouched (idempotent; the second launch is a no-op).
- backup: exclusive create (`open(..., "x")`) of `INDEX.md.bak`, else the first free `INDEX.md.bak.<n>`; written with `write_private` semantics (0600). No backup → no rewrite.
- parse: a table is a header line `|...|`, a separator line `|---|...`, then `|` rows. Split cells on `|` not preceded by `\`, strip spaces, keep escaped pipes as is.
- map, per table whose header has a `Repo` cell (case-insensitive): `Repo`→`repo`, `Base for features` or `Base`→`base`, `path` = `projects/<Project>/repos/<Repo>` when both set, else empty; each other column (including `Project`) is kept as an extra column after `gotchas`, header lowercased, original order, values verbatim. New columns start empty.
- every line outside a mapped table is copied verbatim, in order. No mapped table → append a blank line, header and separator.
- write: temp file in the same folder, then `os.replace` (atomic). Any `OSError` → remove the temp file, `warn_once` one line naming the path, launch goes on.
- one info line on success: `migrated INDEX.md (backup: <name>)`.

Alternatives: rewrite by the lead on next edit (the earlier draft) loses the guarantee and costs lead tokens every session; a parser that drops unknown columns loses user data.

### D7 Remove the Claude plugin

Remove every plugin piece; the launch hook written by `write_launch_settings` (`hook <client>`) becomes the guard's only registration, which also ends the double run when both were on.

- delete (`git rm`): `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `hooks/hooks.json`, `hooks/factotum-hook.sh`, `skills/factotum/SKILL.md`; `docs/guides/plugin.md` goes in the docs task with its links and nav entry, so the strict docs build never sees a dead link.
- factotum.py: drop `hook-auto` from the usage text, `RESERVED` and the `main` dispatch; `run_guard` takes a required client (the `None` path and its comment go). `factotum.py hook-auto` then falls to `launch`, which prints `No client` and exits 1: no decision is printed.
- release: `VERSION_FILES` in `scripts/package.py` and `scripts/release_version.py` become `("VERSION",)`; the marketplace version logic goes. `.releaserc.json` git assets become `VERSION`, `CHANGELOG.md`. `bash -n` lists in `Makefile`, `.github/workflows/ci.yml` and `.github/workflows/release.yml` drop `hooks/factotum-hook.sh` (in-repo file edits; nothing external changes).
- untouched: `look/` and `look/.claude-plugin/plugin.json` (the theme, loaded with `--plugin-dir`), `LookPluginTests`.
- accepted loss: bare Claude sessions (not launched by Factotum) get no guard. A native Claude plugin, skill or mod is a later change.
- `openspec/specs/outward-guard/spec.md` `## Purpose` names `hook-auto`; a delta cannot change a Purpose, so the lead fixes that line by hand in the archive commit.
- commit type `refactor(plugin)`, not `!`: pre-release, and a `!` needs the user's yes first.

## Risks / Trade-offs

- [A rewrite drops a gate silently] → the size test also checks every gate key, and every open-threads and pre-push scenario becomes a test.
- [The lead skips reading flow.md] → the `flow` line names the trigger steps, and `gate.*` stay inline, so a skipped read cannot bypass a gate.
- [A big notes.md grows the prompt] → that is the user's choice. The docs steer repo facts to repo docs.
- [Overlap with remove-harness-flag on lead.md/style wording] → merge that change first, then rebase.
- [Migration mangles a hand-written index] → backup first, idempotent header check, unknown columns and lines kept verbatim; a test per spec scenario.
- [Release tooling breaks without the manifests] → `test_semantic_release_configuration_is_complete`, the version-file tests and `package.py --check` cover it in `make check`.
- [Overlap with drop-owner-repo-placeholders on docs-style "The docs set" and tests/test_package.py] → land that change first; this delta is written on its text.

## Migration Plan

Pre-release, no shims. Existing client `lead.md` and `personality.md` overrides keep working. Existing `INDEX.md` files migrate once on the next launch (D6), with a backup beside them. Users who installed the plugin uninstall it through the harness's plugin menu; the install doc says so. Rollback: restore `INDEX.md.bak`.
