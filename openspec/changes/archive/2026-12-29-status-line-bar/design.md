# Design

## Context

See proposal.md for the why. Decided by the user: no tmux, keep it slim, the bar must stay fixed at the bottom of the terminal, and the mod placements (which scroll with the chat) are rejected.

**On `beta` today (7ea8e31):**
- `write_launch_settings()` adds `statusLine: {"type": "command", "command": "printf '%s\n' 'factotum: <client>'"}` when `status_line` resolves true, no client `statusLine` object exists, and `user_status_line()` is false; otherwise it steps aside with one `warn_once` note.
- `mcp_files()`, `clean_connector()`, `bar_names()` give the cleaned connector names. `probe_states()` runs the quiet `claude -p` control-protocol check (`PROBE_WAIT` 20, `PROBE_POLL` 2, `PROBE_LIMIT` 25) and maps `STATE_WORDS`. `connector_state()` prints the JSON and always exits 0. `main()` routes the hidden `connector-state <client>` path.
- The mod: `BAR_MOD`, `--plugin-dir` in `claude_launch()`, `FACTOTUM_BAR` in `launch()`, `bar` in `KEYS`, `load_settings()` and `resolve()`, `mods/factotum-bar/`, two `.gitignore` lines, `BarTests` (8 tests, 3 of them mod-only), 2 `WrongTypeTests` rows, 1 package test plus 2 archive assertions.
- The mod never reached `main` (no `mods/` on `origin/main`); it shipped only in beta prereleases.

**What Claude Code's status line offers** (code.claude.com/docs/en/statusline, read 2026-12-29):
- "each `echo` or `print` statement displays as a separate row" (multi-line output).
- "Claude Code puts the width in the `COLUMNS` environment variable"; "make it at least four columns narrower than the terminal" to avoid the `…` cut.
- `refreshInterval` "re-runs your command every N seconds in addition to the event-driven updates. The minimum is `1`." Event triggers "can go quiet when the main session is idle".
- "Claude Code debounces updates at 300ms"; "If a new update triggers while your script is still running, Claude Code cancels the in-flight script"; "Slow scripts block the status line from updating until they complete."
- The docs' own advice for slow work is a cache file.
- Outside fullscreen, notifications share the status-line row on its right, and move to a row below when they don't fit.
- `disableAllHooks` (non-managed) disables the status line; Factotum already drops it from the launch settings.

**Measured:** `python3 factotum.py --version` takes about 0.03 s on this machine, so a Python status-line command is cheap enough to run every 10 s.

## Goals / Non-Goals

**Goals:**
- Two rows at the bottom: `factotum: <client>`, then the connectors with their states.
- The status line command returns in tens of milliseconds and never runs `claude`.
- At most one state check per client at a time, about once a minute, only while a session renders the status line.
- Less code and fewer tests than the mod.

**Non-Goals:**
- Showing the bar when the user or client has their own `statusLine`. The step-aside rule stays; composing with someone else's status line is a later slice.
- Colors, links or a model/cost segment. Plain text keeps width math exact.
- claude.ai account connectors, plugin MCP servers, user or project MCP scopes (unchanged from the mod).
- Reading the running session's own connection state (no API offers it; the check opens fresh connections with the same files, as the mod did).

## Decisions

**D1: The command.** `write_launch_settings()` writes:

```
{"type": "command", "refreshInterval": 10,
 "command": "<sys.executable> <factotum_script()> status-line <client> 2>/dev/null || printf '%s\n' 'factotum: <client>'"}
```

with each part `shlex.quote`d. `sys.executable` (absolute) avoids depending on `PATH`; the settings are rewritten at every launch, so a Python upgrade only affects sessions already running, and those fall back to row 1. `factotum_script()` gives Homebrew's version-free path, as the hook does. *Alternative:* bare `python3` like the hook; rejected because the status line runs often and a missing or shim `python3` would cost the bar, not just a guard.

**D2: `status-line <client>` (hidden, in `RESERVED`, routed in `main()` before the parser like `connector-state`).** It reads no Factotum settings (that was decided at launch), so it cannot raise `SettingsError`. It:
1. validates the name with `CLIENT_NAME` (otherwise prints row 1 only),
2. gets `names = bar_names(client)`,
3. reads the cache (D4),
4. prints `bar_lines(client, names, states, os.environ.get("COLUMNS"))`, flushes,
5. then, when D5 says so, starts the refresh, and exits 0.

Everything after the first print is inside `try/except Exception: pass`, so the `||` fallback never doubles row 1. Printing before spawning means a cancel by Claude Code still leaves the rows shown.

**D3: Row text** is a pure function `bar_lines(client, names, states, columns)` returning the text. Row 2 is `"connectors: " + " · ".join(entries[:4]) + (" +%d more" % extra if extra else "")`, where an entry is `name` or `name + " " + word`. `STATE_WORDS.values()` filters words, and cache names are cleaned again with `clean_connector()` (defence in depth; names not in `bar_names()` are never shown). Right-align: `width = int(columns) - 4` when `columns` is all digits and positive; pad with `rjust(width)` when `len(row) <= width`. The middle dot is one column. *Alternative:* truncate entries to fit; rejected, since Claude Code already cuts with `…` and the cap of 4 keeps rows short.

**D4: The cache.** `home_dir()/clients/<client>/state/connectors.json`:

```
{"checked": 1767000000.0, "states": {"jira": "ok"}}
```

- Written by `connector_state()` with a temp file in the same folder (`write_private()`, 0600) and then `os.replace`, so a reader never sees half a file. `private_dir()` makes sure `state/` exists at 0700.
- Read leniently. Not JSON, not an object, `checked` not a number, or `states` not an object means "no cache".
- `STATE_SHOW = 180`: states are shown while `now - checked < 180` (and not negative).
- *Alternative:* a temp path keyed by `session_id`, as the docs' example does. Rejected because states belong to the client's connector files, so two sessions of one client share one cache and one check, and `state/` is already Factotum's private per-client folder.

**D5: When to refresh, and one at a time.**
- `STATE_TTL = 45`: the status line starts a check when the client has names and the cache is missing, unreadable, or `now - checked >= 45`, and the lock (below) is not fresh.
- The lock is `state/connectors.lock`, made by the check with `os.open(O_CREAT | O_EXCL | O_WRONLY, 0o600)`. A lock whose mtime is `LOCK_STALE = PROBE_LIMIT + 5` (30 s) or more is abandoned: the check removes it and tries once more. The status line reads only its mtime, to skip spawning a process every 10 s while a check runs. The check removes its lock in `finally`.
- Spawn: `subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "connector-state", client], stdin/stdout/stderr=DEVNULL, start_new_session=True, close_fds=True)`, with no wait. A new session keeps Claude Code's cancel of the status-line script from killing the check. Two status lines racing both spawn, and `O_EXCL` lets one of them probe.
- Timing: `refreshInterval` 10 + TTL 45 + a check of a few seconds (25 s at worst) gives a new state about 50 to 70 s after a break, and under about 90 s at worst. A check runs at most every 45 s per client while some session of that client renders its status line.
- *Alternatives:* a long-running watcher per session (needs a pid file and cleanup when Claude Code exits; rejected); probing inside the status line (blocks it for seconds; rejected by the docs and the user); `refreshInterval` 60 (a break could take two minutes to show).

**D6: `connector_state()` keeps its contract** (prints JSON, exits 0, `{}` on failure) and adds: take the lock or print `{}` and return; run `probe_states()`; write the cache with `{"checked": time.time(), "states": states}` (an empty object on failure); release the lock. `probe_states()` is unchanged.

**D7: The `bar` key.** It is dropped from `KEYS`, the bool check and `resolve()`. `load_settings()` already prints `warning: <file>: ignoring unknown key bar` once per run and deletes it. That is the one-line note for free. *Alternative:* accept it silently; rejected because the user would think `bar: false` still does something. `status_line: false` now turns off both rows.

**D8: Removal.** Delete `mods/factotum-bar/` (4 tracked files), `BAR_MOD`, the `--plugin-dir` branch, the `FACTOTUM_BAR` block, and the two `.gitignore` lines. `bar_names()` keeps its name (it names the bar's connectors and is cited by tests). The `connector-state` path stays hidden.

**D9: Superseded change folders.** `factotum-bar` and `bar-corner-cell` are merged on `beta` (#15, #18) but untracked and unarchived in the main checkout, and their `factotum-bar` capability was never synced to `openspec/specs/`. Syncing it only to remove it would add noise. After this change merges, archive both with `openspec archive <name> --skip-specs --yes`, and archive this change normally (it syncs `client-status-line`), in one `chore(openspec)` commit, following `AGENTS.md`.

**D10: Commits and tests.**
- Commits, on `feat/status-line-bar` from `origin/beta`:
  1. `feat(status-line): show connector states under the client in the status line`
  2. `refactor(bar): remove the factotum-bar mod and the bar setting`
  3. `docs(bar): describe the two-row status line bar`
  The PR is squash-merged with title `feat(status-line): grow the status line into the Factotum bar`, which cuts a beta minor prerelease. No `!`: the mod and `bar` never reached a stable release, and `!` would bump the next stable to a new major.
- Test budget, Python (CI): baseline 205.
  - Added 3: `test_bar_lines_format_the_rows` (table), `test_status_line_reads_the_cache_and_refreshes_when_stale` (table), `test_one_check_at_a_time` (with the abandoned-lock case as a subTest).
  - Changed, not added: `test_launch_loads_the_bar_without_secrets` becomes `test_launch_loads_no_mod` (no `--plugin-dir`, no `FACTOTUM_BAR`; `launched()` no longer copies an install), `test_status_line_names_the_client` (adds `refreshInterval`), `test_status_line_command_needs_nothing_from_factotum` (becomes the fallback check), `test_states_map_to_words_and_hide_error_text` (asserts the cache too), `test_a_stuck_or_missing_claude_gives_an_empty_answer` (asserts the empty cache), `test_build_contains_installable_source_files` (asserts no `mods/`), `WrongTypeTests` (drops the `bar` rows), `test_unknown_key_warns_once` (gains a `bar` subTest).
  - Removed 3: `test_bar_off_adds_neither_flag_nor_variable`, `test_config_shows_bar_default`, `test_shipped_mod_folder_is_a_valid_plugin`.
  - Net: 205 + 3 − 3 = 205 (flat). The 6 local-only mod tests go with the mod, so the whole count drops by 6.

## Risks / Trade-offs

- [Claude Code trims leading spaces in status-line rows, so right-align does nothing] → The row still reads correctly left-aligned. The manual check looks for it; if trimmed, the follow-up is a one-line change to drop the padding.
- [`refreshInterval` unknown to an older Claude Code] → Factotum requires 2.1.295. The manual check confirms "no settings error" on the user's version; if a version rejects it, the fallback is to drop the key and accept updates on events only.
- [A check every 45 s starts the client's stdio MCP servers in a throwaway `claude -p`] → Same cost as the mod's once-a-minute check; bounded by the lock and the 25 s cutoff, and stops when no session renders the status line.
- [A detached check outlives a closed session] → It ends by itself within 25 s (`PROBE_LIMIT` kills its `claude`).
- [Right-aligned row 2 pushes notifications to a row below] → Claude Code's documented behaviour; row 1 stays short so notifications still fit beside it.
- [The user has their own `statusLine`] → No bar at all, as today, with the one-line note. Accepted by the brief.
- [A cache from a renamed connector] → Names come from the files; cache entries for names not in the files are ignored.

## Migration Plan

None for users. The new bar shows at the next launch; a `bar` key in settings only warns. Roll back by reverting the PR. Branch from `origin/beta`, PR into `beta`; the merge waits for the user.

## Open Questions

- Whether Claude Code keeps leading spaces in a status-line row (see Risks). The manual check answers it; it does not change the specs' fallback.
