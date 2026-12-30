# Proposal: visual-theme

> **Revised.** The status line look (five items and the off switch) is built and reviewed on
> `feat/visual-theme`. This revision adds the Claude look: a custom theme, spinner verbs and tips,
> and a session name, all behind the same switch. Open forks are in design.md, "Open questions".

## Why

Factotum's status line is plain text (`factotum: acme`, `connectors: jira ok`, `plan: ...`), so a
Factotum session looks like any other Claude Code session. The user wants Factotum to feel like its
own product, the way AgentDeck's status line did, and also wants one switch that takes every visual
change back to today's plain output. The status line is only the bottom of the screen; Claude Code
also accepts custom themes from plugins (an experimental feature the user is happy to use), spinner
verbs and tips, and a session name, so the rest of the screen can carry the same purple and black.

## What Changes

- **Themed look (default on):** the status line gains a small fixed 24-bit palette in the purple and
  black of the Factotum docs site (`docs/stylesheets/extra.css`), with teal, amber and red kept for
  connector states only; ANSI SGR only:
  1. a colored state dot before each connector (`●` ok teal, reauth amber, not connected red;
     `○` muted when no recent state), with the state word colored to match;
  2. a client badge: ` factotum ` in bold white on purple, then the client name in lavender;
  3. the badge and the connectors on one row when both fit the width, else today's two rows;
  4. short connector names: lowercase, a leading `plugin-` or `claude.ai-` dropped, `_` as `-`;
  5. a 10-cell progress bar on the plan row (`█` filled purple, `░` empty in dark
     gray-violet).
- **Off switch:** a new boolean setting `visuals` (global or client, client wins, default `true`).
  `false` gives today's exact plain output, byte for byte. A non-empty `NO_COLOR` environment
  variable gives the same plain output. The setting is read at each refresh, so a change shows
  within about 10 seconds with no relaunch. `visuals` is defined as the one switch for every
  Factotum visual flourish, this one and any added later.
- **Claude look (default on, read at launch):**
  1. a purple and black custom theme, `Factotum`, shipped as a small theme-only plugin in a new
     `look/` folder (`factotum-look`, `experimental.themes`), loaded with `--plugin-dir` and picked
     with `theme: "custom:factotum-look:factotum"` in the launch settings;
  2. `spinnerVerbs` in append mode with five Factotum verbs, and `spinnerTipsOverride` with label
     `Factotum` and three Factotum tips, Claude's default tips kept;
  3. `--name factotum:<client>`, so the tab title and `/resume` show the client.
  Each settings key is skipped when the client's or the user's Claude settings already set it (the
  theme skip also drops `--plugin-dir`). The first build task is a spike that proves the plugin
  theme loads at launch; if it cannot, the theme is dropped and the rest ships.
- **One switch:** `visuals: false` or a non-empty `NO_COLOR` turns off every piece above and the
  status line look. No per-piece switches.
- Unchanged: `status_line: false` still removes Factotum's status line entirely; the `printf`
  fallback still prints plain `factotum: <client>`; no hyperlinks, no emojis, nothing spawned for
  the look, the line still never raises and exits 0. Widths are measured on visible characters.
- Left out on purpose: an "N waiting" counter, `companyAnnouncements`, output styles, hook banners,
  terminal escape codes (iTerm2 and others), tmux, Terminal.app scripting, user-picked colors, and
  writing into `~/.claude/themes/`.

## Capabilities

### New Capabilities

- `status-line-theme`: how the status line looks when visuals are on (palette, badge, dots, short
  names, one-row layout, plan bar, visible-width fitting) and when it falls back to the plain look
  (`visuals` false, `NO_COLOR`, unreadable settings).
- `claude-look`: what a launch adds to Claude Code when visuals are on (theme plugin and theme
  selection, spinner verbs and tips, session name), the guard that leaves a client's or user's own
  key alone, and the one switch that turns it all off.

### Modified Capabilities

- `settings`: a tenth key, `visuals` (true or false), shown by `factotum config` and type-checked.

## Impact

- Code: `factotum.py` (`KEYS`, `load_settings()`, `resolve()`, `bar_lines()`, `plan_row()`,
  `status_line()`, `write_launch_settings()`, `claude_launch()`, new small helpers and constants)
  and a new `look/` folder (`look/.claude-plugin/plugin.json`, `look/themes/factotum.json`). The
  root plugin manifests are not touched. No new dependency.
- Depended on `plan-role` (merged to `beta` before the status line build started).
- Tests: `tests/test_core.py`; existing exact-output status line tests are pinned to the plain look.
- Docs: `docs/reference/settings.md` (new key, `NO_COLOR` note), `docs/supported-harnesses.md`,
  `docs/guides/connectors.md`, `docs/reference/commands.md`, `docs/reference/files.md` and
  `DESIGN.md`, wherever they describe the status line or list the keys; for the Claude look also
  `docs/guides/plugin.md` (the `look/` plugin is separate from the Factotum plugin), and the same
  settings, harness, commands and files pages.
- Release: a `feat`, so a minor bump. Existing users see the new look after upgrading, except where
  their own Claude settings already pick a theme, verbs or tips; the off switch is the way back.
- Risk: `experimental.themes` may change; the spike gates it and Claude Code ignores unknown tokens.
