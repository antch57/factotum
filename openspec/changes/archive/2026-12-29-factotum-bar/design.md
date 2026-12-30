# Design

## Context

See proposal.md for the why. Decided by the user:
- names plus state (`ok`, `reauth`, `not connected`) and the `connectors:` label
- connectors from Factotum's own files only
- **yes** to a once-a-minute check, and **yes** to relying on the SDK control protocol with a quiet fallback
- the list must be "always displayed", in a custom, Factotum-owned part of the bottom of the terminal, "our first UI portion"; not sharing Claude Code's status line
- keep it slim, and keep tests lean
- **decided after review** (the user: "do what you think is best... I liked the idea of on bottom right like a status bar"):
  - the bar is its own row in the band, with the client on the left and the connectors right-aligned on the same row, so it reads like a status bar
  - collapsing with Ctrl+X Ctrl+A is accepted
  - the `factotum: <client>` status line stays unchanged as the fallback, with no composing; `bar: false` turns off only the mod

**Today.** `bin/factotum` runs `exec python3 factotum.py "$@"`. `launch()` builds the argv in `claude_launch()`, `chdir`s to the workspace and calls `os.execv("claude", ...)`, so Factotum hands the whole terminal to Claude Code and is gone. The launch settings add the status line `factotum: <client>` (beta 70896fa).

**What owns screen space next to Claude Code.** Checked on 2026-12-29 against code.claude.com docs (statusline, plugins/mods/{overview, interface, api, create}, settings, agent-sdk/mcp) and with spikes on this machine: Claude Code 2.1.352, tmux 3.8a from Homebrew, Apple Terminal.

- **Claude Code mods** (on by default since 2.1.287) are plugins whose JavaScript hooks module runs inside Claude Code.
  - A mod can draw a row in **the band, "a strip directly above the prompt input. Each mod that draws there gets its own row"**. That works in the terminal (classic and fullscreen), the Desktop app and the VS Code extension.
  - A mod can also draw a `BesidePrompt` cell "at the bottom right of the terminal", but only in fullscreen rendering and from 2.1.331.
  - The user can collapse the band to one row (Ctrl+X Ctrl+A). It expands again at the next start.
  - Mods have timers (`$.clock.every`; "Timers stop after the module reloads"), `$.process.run` (no shell; resolves `{ exitCode, stdout, stderr }`; "rejects if the program can't start or is still running at the timeout, which is 30 seconds by default"), `$.process.open` (needs 2.1.336), `$.env`, `$.fs`, and a test runner (`claude plugin test`: "no session, sign-in, or network").
  - `--plugin-dir <path>` loads a plugin "for this session only".
  - `disableAllHooks`, `--safe-mode`, `--bare` and managed `allowManagedModsOnly` stop mods.
- **The mods API has no MCP status call** (`$.mcp` only calls tools), so state still needs the print-mode control-protocol check spiked earlier. That check answered `connected`, `failed` and `needs-auth` against real servers, with no model request.
- **Mod spike** (scratch `factotum-bar` with a `register.js` and one test):
  - `claude plugin validate` passed and listed `hooks: session.start, ui.render{component=AbovePrompt}`, `calls: $.env.get, $.fs.read, $.ui.invalidate, $.ui.resolve`, `env reads: FACTOTUM_BAR`.
  - `claude plugin test` passed in 0.11 s: the band drew `factotum: acme` and `connectors: jira, datadog` in a `Box` with `justifyContent: 'space-between'`.
  - Two lessons: `$.env.get` is async, and a test must answer `session.start` with an event that has `cwd`.
- **pty spike:** Claude Code ran in a pty (100x30, untrusted scratch folder, trust dialog only) for 6 s, then was resized to 60x20. Even that dialog wrote a scroll-region set/reset (`ESC[...r`), a cursor save (`ESC7`), cursor homes, 20 line erases, mouse mode and bracketed paste.

## Goals / Non-Goals

**Goals:**
- A Factotum-owned row at the bottom of Claude Code: client left, connectors with state right.
- Ships with `brew install` and `install.sh`, with no new dependency.
- Small enough to extend later (it is the first UI portion).
- No secrets on screen, on disk or in the environment. Bounded background work. Lean tests.

**Non-Goals:**
- Below-the-prompt placement, panes, buttons or commands. Later slices.
- A `BesidePrompt` cell. It is the true bottom-right spot, but the docs say it needs fullscreen rendering (`/tui fullscreen`) in the terminal and Claude Code 2.1.331. Most sessions don't run fullscreen, so it is left out of this slice; right-aligned connectors in the band row give the same status-bar look everywhere.
- claude.ai, plugin, user or project MCP servers.
- Changing the status line, or loading the bar in the user's non-Factotum sessions.
- Making the band uncollapsible. Collapsing is Claude Code's choice for users and cannot be overridden.

## Approaches

| | 1. Claude Code mod in the band (chosen) | 2. tmux status bar | 3. pty wrapper with a reserved row | 4. Status line only (today) |
|---|---|---|---|---|
| How | `--plugin-dir mods/factotum-bar` at launch; the mod draws an `AbovePrompt` row | Factotum starts a tmux session running `claude` and sets `status-left`/`status-right`, as AgentDeck's `bin/agentdeck` did | Factotum runs `claude` in a pty sized one row short, sets a scroll region, and paints the last row | `statusLine` command |
| Owns its space | Yes: its own row in the band; no status line or other mod replaces it | Yes: tmux's bar | Only if it rewrites Claude Code's output (see spike) | No: a user's own status line replaces it |
| Resize, redraws | Claude Code lays it out | tmux handles it | Must handle SIGWINCH and re-paint after every scroll-region reset, clear and cursor save Claude Code sends; that needs a VT parser, and no stdlib one exists | Claude Code handles it |
| Inside an existing tmux | Works | Nested tmux, or editing the user's own tmux bar | Works, but the same fragility | Works |
| Keys, mouse, copy, scrollback | Unchanged | tmux prefix and mouse mode get in the way; OSC links and notifications need passthrough; scrollback becomes tmux's | Every key, paste and mouse report passes through Factotum; scrollback inside a scroll region varies by terminal | Unchanged |
| Desktop, VS Code | Yes | No | No | Yes |
| `brew install` | Yes: `libexec.install Dir["*"]` ships `mods/` | Needs `depends_on "tmux"` and a check in `install.sh` | Yes, but much more code | Yes |
| Size | 1 JS file (~80 lines), ~70 lines Python | ~60 lines plus a tmux config, plus the tmux dependency | Hundreds of lines and hard tests | Exists |
| Degrades | Mods off or older Claude Code: no row; the status line still names the client | No tmux: nothing | Not a tty or a small terminal: must fall back | n/a |
| Opt-out | `bar: false` | A setting | A setting | `status_line: false` |

Recommendation: **1**. It is the only option that gives Factotum its own space without wrapping or fighting Claude Code's renderer. It adds no dependency, works in all three Claude Code apps, and keeps Factotum a launcher. tmux was AgentDeck's road, and AgentDeck is archived. The pty spike shows option 3 would need a terminal emulator. Option 4 stays as the fallback.

## Decisions

- **D1: Placement and text.** One band row: a `Box` with `flexDirection: 'row'` and `justifyContent: 'space-between'`. The left `Text` is `factotum: <client>`. The right `Text` (dim, `wrap: 'truncate-end'`) is the connector part: `connectors: jira ok, datadog reauth, github not connected`. Up to 4 names, then ` +N more`. No connectors: the left text only. A narrow band truncates the connector text at its end; the client stays.
- **D2: Hand-off from Python** (`factotum.py`):
  - `mcp_files(client)` returns the list `claude_launch()` builds today (moved into a helper).
  - `bar_names(client)` reads the keys of `mcpServers` from those files. It cleans each key with `re.sub(r"[^A-Za-z0-9._-]+", "-", k).strip("-")[:24]`, drops empty names and repeats, and skips bad files quietly.
  - When `bar` resolves true, `claude_launch()` appends `--plugin-dir <Path(__file__).resolve().parent / "mods" / "factotum-bar">`.
  - `launch()` sets `os.environ["FACTOTUM_BAR"] = json.dumps({"client", "connectors", "check": [sys.executable, str(Path(__file__).resolve()), "connector-state", client]})` before `os.execv`.
  - The variable is visible to processes the session starts, so it holds only names and that command, never values from inside a server entry.
- **D3: The state check** is `factotum.py connector-state <client>`. It is hidden: handled in `main()` before the parser, like the existing internal paths, and not listed in `--help`.
  - It starts `claude -p --input-format stream-json --output-format stream-json --verbose --strict-mcp-config --no-session-persistence --settings '{"disableAllHooks": true}' --mcp-config <mcp_files...>` with `subprocess.Popen`. It writes the `initialize` control request, then `mcp_status` every 2 s, reading lines with `select` until no server is `pending` or `PROBE_WAIT` (20 s) has passed.
  - Then it kills the child, waits for it, and prints `json.dumps({cleaned name: word})`, keeping only `connected`, `needs-auth` and `failed`.
  - Every error prints `{}`. Exit 0 always. `PROBE_LIMIT` is 25 s, under `$.process.run`'s 30 s default.
  - `disableAllHooks` in the child also keeps mods, including this one, from loading there, so it cannot recurse.
  - These exact flags and messages were spiked earlier: local stdio `connected` in about 1 s, a missing command `failed` at once, OAuth with no sign-in `needs-auth` at once, a hung server `pending` for about 6 s then `failed`.
- **D4: The mod** (`mods/factotum-bar/hooks/register.js`, plain ES module, `$` passed only to top-level functions as validation requires):
  - `session.start`: `JSON.parse(await $.env.get('FACTOTUM_BAR'))`, or no bar on any error. Start `check($)` without awaiting it, and `$.clock.every(60_000, ...)`. Return `next(e)` at once.
  - `check($)`: skip if `running`. Otherwise `$.process.run(bar.check)` in `try`/`catch`; parse stdout as an object, or `{}`. Then `$.ui.invalidate('ui.render')`.
  - `ui.render` on `{ component: 'AbovePrompt' }`: draw D1, or `return next(e)` with no bar.
  - `connectorText(connectors, words)` is exported and pure.
- **D5: Bounded.**
  - One check at a time, each finished within 25 s, about once a minute, only while a Factotum session runs.
  - No watcher, lock, pid file or cache.
  - If Claude Code dies mid-check, the helper still kills its child at its own 25 s limit and exits.
- **D6: Setting.** `bar` joins `KEYS`, with a type check in `load_settings()` (`"%s: bar must be true or false"`) and `resolve()` (`("bar",) + nearest("bar", True)`), like `status_line`.
- **D7: Status line kept (decided).** No change to `write_launch_settings()`. The line stays as the fallback for hosts or sessions without mods (`disableAllHooks`, `--safe-mode`, managed policy). With the bar on, the client shows in both places; `status_line: false` hides the line, and `bar: false` turns off only the mod.
- **D8: Tests, lean.**
  - Python, in `tests/test_core.py`, CI-run, about 8: launch flag and variable, `bar: false`, config default, wrong type, names (one table test plus broken files), no secrets, `connector-state` mapping and quiet command (one stub `claude` script), stuck stub.
  - Mod, in `mods/factotum-bar/tests/bar.test.ts`, about 4, run locally with `claude plugin test` before the PR (CI has no `claude`): row with connectors and words, cap, no connectors or no variable, failed check and no overlap.

## Risks / Trade-offs

- [Claude Code changes the mods API] → `claude plugin validate` and `claude plugin test` catch it locally. If the mod fails to load, the status line still names the client.
- [The control protocol changes] → The helper prints `{}`, so names show alone (accepted by the user).
- [`claude` not on `PATH` for the helper] → It inherits the session's environment, which started `claude`; otherwise `{}`.
- [Users collapse the band] → Accepted by the user; it expands at the next start.
- [Claude Code writes generated files into the mod folder] → When it loads a `--plugin-dir` mod in an interactive session, it writes `.claude-plugin/types/` and, with no `tsconfig.json` of the mod's own, a root `tsconfig.json`. In a brew install that lands under `libexec` and is harmless. In a source clone they show as untracked, so add both to `.gitignore`.
- [Org policy blocks mods, or `disableAllHooks`] → No bar; the docs say so.
- [JavaScript in a Python repo] → One small file, no build or Node.js. The repo's linters do not cover it; `claude plugin validate` does.

## Migration Plan

None. The bar appears at the next launch. Roll back by reverting, or set `bar: false`. Branch from `origin/beta`, PR into `beta`. The merge publishes a beta prerelease, so it waits for the user.
