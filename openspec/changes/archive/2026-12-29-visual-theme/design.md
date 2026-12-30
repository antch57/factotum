# Design: visual-theme

## Context

See proposal.md for the why. Today (with `plan-role`, branch `feat/plan-role`, merged) the status
line is built in `factotum.py`:

- `status_line(client)` runs every 10 s from the launch settings' `statusLine` command. It reads
  connector names (`bar_names()`), the cached states (`read_states()`), the active change
  (`active_tasks()` via `resolve()`'s `workspace`), prints `bar_lines(...)`, and maybe starts one
  detached `connector-state` check. It never raises and exits 0, or the `printf` fallback in the
  command doubles the first row.
- `bar_lines(client, names, states, columns, plan=None)` makes the plain rows; `plan_row(change,
  text, columns)` makes the plan row and cuts it to `COLUMNS - 5` plus `…`.
- Names are cleaned by `clean_connector()` (`A-Z a-z 0-9 . _ -`, ends stripped of `-`, 24 max);
  plan titles are stripped of escapes (`PLAN_ESCAPE`) and non-printables. Only Factotum ever adds
  an escape to the output.
- Settings: `KEYS`, `load_settings()` (type checks), `resolve()` (nearest value wins).
  `status_line` is a boolean that decides at launch whether the `statusLine` is written at all.

AgentDeck (antch57/agentdeck) is the model for the mechanics: a 24-bit palette, colored connector
state words, plain symbols and no emojis, and a `fit()` that measures visible width. The colors,
by the user's direction, are the purple and black of the Factotum docs site (decision 10).

## Goals / Non-Goals

**Goals:**

- A recognisable Factotum look in the status line, built from the five scoped items.
- The same look carried into Claude Code itself (decisions 11-18): a purple and black custom theme,
  Factotum spinner verbs and tips, and a `factotum:<client>` session name for the tab title.
- One documented switch, `visuals`, that restores today's output byte for byte, plus `NO_COLOR`.
- Zero risk to the line's contract: nothing spawned, nothing written, never raises, exits 0.

**Non-Goals:**

- An "N waiting" counter, hyperlinks (OSC 8), emojis, user-chosen palettes or several themes.
- Coloring any other Factotum output (`factotum config`, the client list, hook messages). The
  switch is defined to cover them if they are ever added (decision 4), but none is added here.
- `companyAnnouncements`, output styles, hook banners, iTerm2 or other terminal escape codes, tmux,
  Terminal.app scripting, user-picked colors, and writing a theme into `~/.claude/themes/`.
- Per-piece switches: `visuals` is the only switch for the whole look (decision 18).
- Detecting terminal color support (`COLORTERM`, 256-color fallback). See Risks.

## Decisions

### 1. The off switch is a new boolean setting, `visuals`

Options considered:

| option | for | against |
|---|---|---|
| **A. `visuals`: `true` / `false`** (recommended) | matches the user's words ("an off switch for visual changes"); same shape as `status_line`; one line in the settings table; easy to grep for in the docs | not extensible to several themes (not wanted now; a later change could accept strings too) |
| B. `theme`: `"factotum"` / `"plain"` | room for more themes | Claude Code's own settings already have a `theme` key (dark/light), and our specs use it as an example; two `theme` keys in two files invites confusion; more themes are a non-goal |
| C. `status_line`: `true` / `false` / `"plain"` | no new key | mixed types; breaks today's `status_line must be true or false` message and spec; cannot cover future visuals outside the status line |
| D. an environment variable such as `FACTOTUM_PLAIN` | quick to flip | breaks the rule that settings come only from the two files (settings spec, "Two settings files are the only sources") |

`visuals` sits in both files, client wins, default `true`, checked as a boolean, shown by
`factotum config` right after `status_line`.

### 2. Default on

The user's goal is that Factotum not feel like plain Claude, so the look is on unless turned off.
Existing users see it after upgrading; the release note and the settings docs name the switch.
Alternative: default off (opt in). Safer for anyone on a terminal without 24-bit color, but it
hides the feature the user asked for. **Fork for the user** (question 2).

### 3. `NO_COLOR` gives the whole plain look, not "themed without color"

no-color.org asks programs not to add ANSI color when `NO_COLOR` is non-empty. Two readings:

- **Plain look** (recommended): `NO_COLOR` behaves exactly like `visuals: false`. The plain rows
  were designed to read without color (labels, state words, `·` separators), they are already
  fully specified and tested, and it keeps two outputs instead of three.
- Strip color only: keep the badge spacing, dots, short names, one-row layout and bar, uncolored.
  Without color the dots carry no meaning and the badge becomes ` factotum ` with odd spaces,
  so this is a worse plain mode and a third output to test.

`NO_COLOR` is a display convention read by the status line only; it is not a setting, so the
settings rule "no environment variable is read as a setting" stands (the docs sentence that says
factotum reads no environment variables gets a line about `NO_COLOR`, next to `COLUMNS`).

### 4. What "off" covers

- `visuals: false` (or `NO_COLOR`): every Factotum visual flourish is off: the status line's look,
  the custom theme and its `--plugin-dir`, the spinner verbs and tips, and the session name
  (decision 18). There is no per-piece switch. Any later visual addition (a colored launch banner, colored `factotum config`, a
  themed client list) MUST check the same switch and `NO_COLOR`; the settings docs say so.
- `status_line: false`: no Factotum status line at all, so the bottom of the screen is normal
  Claude Code. This already exists and is unchanged.

The user said "go back to normal claude". That could mean either level. Both exist after this
change, and the docs will show them side by side under one heading. **Fork for the user**
(question 1): whether that is enough, or whether `visuals: false` should mean something else.

### 5. The status line reads the switch at runtime; the Claude look reads it at launch

`status_line()` resolves `visuals` on every run, so flipping it shows within one refresh (10 s)
without a relaunch, and the `statusLine` entry of the launch settings does not change with it (spec
"The switch takes effect at the next refresh"). The Claude look (theme, `--plugin-dir`, verbs, tips,
`--name`) is part of the launch settings and argv, so it follows the switch at the next launch; the
docs say so. The look is plain when the settings cannot be resolved or the client folder is
missing: the safe output is the one with nothing to go wrong.

### 6. Code shape

- `bar_lines(client, names, states, columns, plan=None, look="plain")`. The plain path stays
  exactly as it is, so the existing pure tests of `bar_lines()` and `plan_row()` keep passing.
- New helpers next to it, each with a one-line docstring: `visible(text)` (strip SGR, count
  characters), `fit(text, width)` (walk SGR tokens and characters; keep `width - 1` visible
  characters, add `…` and `\x1b[0m`; never split an escape), `paint(text, rgb, bold=False,
  bg=None)`, `short_name(name)`, and `themed_rows(...)` for the badge, connectors and plan rows.
  `plan_progress()` is reused for the bar; the plan row is not re-parsed.
- Palette as constants at the top of `factotum.py` (`THEME_OK = (20, 184, 166)`, `THEME_WARN`,
  `THEME_BAD`, `THEME_BRAND`, `THEME_HEADING`, `THEME_ACTIVE`, `THEME_MUTED`, `THEME_DIM`; values
  in decision 10), plus `BAR_CELLS = 10`.
- `status_line()` decides the look (`visuals` resolved true, `NO_COLOR` empty or unset, valid
  existing client) inside its own `try`; it may reuse the `resolve()` rows it already reads for the
  workspace. The themed call is wrapped so any exception prints the plain rows instead.
- Short names are display-only. Joining states to names stays on the cleaned name. Two
  connectors with the same short name are both shown (rare; dropping one would hide a connector).

### 7. Layout choices in the themed look (my calls)

- No `connectors:` label; the dots mark the entries, joined by two spaces. `+N more` muted.
- The badge and the connectors share one row only when `COLUMNS` is known and both fit with a gap of
  at least two spaces; otherwise two rows as today. Unknown width means two rows, unpadded.
- Every themed row is cut to `COLUMNS - 4` visible characters (the plain look leaves a long
  connectors row uncut; the themed one cuts it, since a wrapped colored row looks broken).
- The plan row drops the `:` after `plan` (the muted label separates it) and puts the bar before
  the count.

### 8. Spec layering instead of rewriting `client-status-line`

The themed look is a new capability, `status-line-theme`, with one rule that the exact-row
requirements of `client-status-line` describe the plain look. Rewriting those requirements as
MODIFIED would touch about twenty scenarios, and the plan-row requirements are still in the
unarchived `plan-role` change, so they cannot be MODIFIED from here yet. When both changes are
archived, folding the layering rule into `client-status-line` is a small follow-up.

### 9. Build order

The build MUST wait until `plan-role` is merged to `beta`; this change edits `plan_row()`,
`bar_lines()`'s `plan` argument and `status_line()`'s plan path, which exist only on
`feat/plan-role` today. Branch `feat/visual-theme` from `beta` after that merge.


### 10. Purple and black, taken from the docs site

The user asked for "purple and black themed color like the site". The source is
`docs/stylesheets/extra.css` (the only `extra_css` in `zensical.toml`, whose two palettes are
`primary = "custom"`, `accent = "custom"`). The status line reuses its values as 24-bit codes,
choosing the dark (`slate`) values since a terminal is usually dark, and one darker value for
cells that should recede:

| role | constant | hex | rgb | from `extra.css` |
|---|---|---|---|---|
| badge background | `THEME_BRAND` | `#6d28d9` | `109;40;217` | `--fct-primary`, slate scheme |
| client and change name | `THEME_HEADING` | `#c4b5fd` | `196;181;253` | slate link color `--md-typeset-a-color`, `--fct-hero-b` |
| plan bar fill | `THEME_ACTIVE` | `#8b5cf6` | `139;92;246` | `--fct-accent`, slate scheme |
| `plan` label, `○`, `+N more` | `THEME_MUTED` | `#a99fc9` | `169;159;201` | `--fct-dim`, slate `.fct-land` |
| empty bar cells, `·` separators | `THEME_DIM` | `#5b4b80` | `91;75;128` | `--fct-dim`, light `.fct-land` |
| badge text | (white) | `#ffffff` | `255;255;255` | - |

State colors stay off the purple scale so ok, reauth and not connected remain distinct at a glance,
including for color-blind readers who rely on the state word: ok teal `20;184;166`, reauth amber
`245;158;11`, not connected red `239;68;68` (AgentDeck's, close to the site's own teal `#0f766e`
and warn `#d97706`). Teal also marks an all-done plan bar. Purple is never used for a state.

Why not the site's background `#0a0612` for "black": as a foreground it is invisible on a dark
terminal, and painting a background behind whole rows would fight the user's terminal theme.
"Black" is carried by the dim `#5b4b80` cells and separators, which read as dark gray-violet on
both dark and light terminals. The badge is the only background color.

### 11. The theme ships as a theme-only plugin, loaded with `--plugin-dir`

Claude Code reads custom themes from `~/.claude/themes/` or from plugins (`themes/<slug>.json`,
listed by the manifest's `experimental.themes`), and selects one with `theme` =
`custom:<plugin>:<slug>`. Writing into the user's themes folder is out of scope, so a plugin it is.

The Factotum plugin in the repo root (`.claude-plugin/plugin.json`) is not installed or enabled in a
Factotum launch: the lead runs from `--agents` and `--append-system-prompt`, and
`installed_plugins.json` on the user's machine has no `factotum` entry. Loading the repo root with
`--plugin-dir` would also load its `hook-auto` PreToolUse hook (a second guard next to the launch
hook) and its skill. So:

- a new folder `look/` holds a plugin with only a theme: `look/.claude-plugin/plugin.json`
  (`name` `factotum-look`, a description, `experimental.themes: "./themes/"`, **no `version`**, so
  release tooling, whose `VERSION_FILES` in `scripts/package.py` lists only the two root manifests,
  never needs to touch it) and `look/themes/factotum.json`;
- `claude_launch()` adds `--plugin-dir <dir of factotum.py>/look` and `write_launch_settings()`
  adds `"theme": "custom:factotum-look:factotum"`;
- the package ships it unchanged: `scripts/package.py` archives every tracked file and
  `factotum.rb` installs the whole tree into `libexec`.

Alternatives: (a) add `experimental.themes` to the root manifest and `--plugin-dir` the repo root:
rejected, duplicate hook and skill; (b) copy the theme into `~/.claude/themes/`: out of scope (it
writes into the user's Claude folder and outlives Factotum). Pointing the root manifest's
`experimental.themes` at `./look/themes/` too, so plugin-route users see the theme in `/theme`, is a
small optional extra left out here (open question 6).

### 12. The spike comes first, and its fallback

`experimental.themes` is experimental, so task 6.1 is a no-commit spike in a real session with a
hand-written launch (no code change) that answers:

1. Does a `--plugin-dir` plugin load when the launch settings set `enabledPlugins` with every
   installed plugin `false` (Factotum's `"*": false` default)?
2. Does `theme: "custom:factotum-look:factotum"` from `--settings` apply at start?
3. Does a missing or unknown custom theme fall back quietly (no settings error dialog)?
4. Does `claude plugin validate look` (or the nearest command the CLI has) accept the folder?
5. Where do `/theme` and first-run setup save the picked theme (`~/.claude/settings.json` or
   elsewhere)? This tells how often the guard (decision 16) will step aside.
6. Does `--name factotum:<client>` set the terminal tab title, including with `--continue`?

**Fallback:** if 1 or 2 fails, or 3 shows an error dialog, the theme piece is dropped: no `theme`
key, no `--plugin-dir`, no `look/` folder, and the requirements "A theme-only plugin ships the
Factotum theme" and "Visuals on selects the Factotum theme" plus the theme scenarios are removed from
the spec before the build goes on. Verbs, tips and the name still ship. The builder stops and
reports to the lead with what the spike saw; nothing is written into `~/.claude/themes/`. If 6
fails, the name piece is dropped the same way.

### 13. Theme tokens

`base` is `dark` (a terminal is usually dark, matching decision 10's `slate` choice); only the
tokens below change, everything else falls through to Claude's dark preset. Status tokens
(`success`, `error`, `warning`, diff colors) are left alone so states stay readable and distinct.

| token | hex | palette role |
|---|---|---|
| `claude` | `#8b5cf6` | `THEME_ACTIVE` (spinner, assistant label) |
| `claudeShimmer` | `#c4b5fd` | `THEME_HEADING` |
| `promptBorder` | `#6d28d9` | `THEME_BRAND` |
| `promptBorderShimmer` | `#8b5cf6` | `THEME_ACTIVE` |
| `planMode` | `#c4b5fd` | `THEME_HEADING` |
| `permission` | `#8b5cf6` | `THEME_ACTIVE` |
| `permissionShimmer` | `#c4b5fd` | `THEME_HEADING` |
| `suggestion` | `#c4b5fd` | `THEME_HEADING` |
| `remember` | `#a99fc9` | `THEME_MUTED` |
| `inactive` | `#a99fc9` | `THEME_MUTED` |
| `inactiveShimmer` | `#c4b5fd` | `THEME_HEADING` |
| `subtle` | `#5b4b80` | `THEME_DIM` |
| `briefLabelClaude` | `#c4b5fd` | `THEME_HEADING` |
| `rate_limit_fill` | `#8b5cf6` | `THEME_ACTIVE` |
| `rate_limit_empty` | `#5b4b80` | `THEME_DIM` |
| `userMessageBackground` | `#1c1230` | site slate `--md-default-bg-color--lighter` ("black") |
| `purple_FOR_SUBAGENTS_ONLY` | `#8b5cf6` | `THEME_ACTIVE` |

The theme `name` is `Factotum`. All values are lowercase `#rrggbb`. Claude Code ignores unknown
tokens, so a token renamed upstream degrades to the dark preset, never to an error.

### 14. Spinner verbs and tips

- `spinnerVerbs`: `{"mode": "append", "verbs": ["Delegating", "Briefing the crew", "Lining it up",
  "Checking the spec", "Rounding up the group"]}`. Append keeps Claude's own verbs, so the
  Factotum ones show now and then rather than every time.
- `spinnerTipsOverride`: `{"label": "Factotum", "tips": [...]}` with these three tips, `<client>`
  replaced by the client name:
  1. `Ask "where do we stand?" for the plan's progress`
  2. `factotum config <client> shows every setting and where it comes from`
  3. `Set visuals to false in your Factotum settings for the plain look`
  No `excludeDefault`, so Claude's default tips stay on; `spinnerTipsEnabled` is not touched. The
  `label` and tips read from `--settings` need Claude Code 2.1.247 or later; Factotum already
  requires 2.1.295 (`MIN_CLAUDE`), so no version check is added.
- Both are constants at the top of `factotum.py` (`SPINNER_VERBS`, `FACTOTUM_TIPS`).

### 15. The session name

`claude --help` (2.1.352) has `-n, --name <name>`: "Set a display name for this session (shown in
the prompt box, /resume picker, and terminal title)". `claude_launch()` appends `--name`,
`factotum:<client>` when the look is on. `fct` passes no user arguments to `claude` (`main()` only
accepts `<client>` and `<client> fresh`), so there is no user-supplied name to respect; the name is
added on `--continue` launches too (open question 7). `CLAUDE_CODE_DISABLE_TERMINAL_TITLE` is left
to Claude Code: it stops the title, while `--name` still names the session in the prompt box and
`/resume` (open question 8).

### 16. The guard: a key the client or the user set is theirs

Same pattern as `compact_window_chosen()`: for each of `theme`, `spinnerVerbs` and
`spinnerTipsOverride`, Factotum adds its value only when neither the client's Claude settings
(`<client folder>/.claude/settings.json`, already loaded as `data` in `write_launch_settings()`)
nor the user's `~/.claude/settings.json` holds the key with a non-null value. One small helper,
`user_claude_setting(key)`, reads the user file (unreadable or non-object counts as unset), next to
`user_status_line()`. When `theme` is left alone, `--plugin-dir` is left out too, so
`claude_launch()` asks the same question (the helper plus the written `theme` value) rather than
duplicating it.

Consequences, documented in `docs/reference/settings.md`:

- Claude Code ranks `--settings` above user and project settings, so without the guard Factotum
  would override a user's theme. With it, a user who has `theme` saved keeps their own theme, which
  may be most users if first-run setup saves it there (spike item 5); `visuals` does not change that.
- A `/theme` pick made inside a Factotum session is saved to the user file but overridden by
  `--settings` until the next launch, when the guard sees it and steps aside.
- Workspace project settings (`<workspace>/.claude/settings.json`) are not checked; a theme there
  is overridden by Factotum's. Deferrable (open questions).

### 17. Where the code goes

- `write_launch_settings(client)`: after the `statusLine` block, when the look is on, add
  `theme`, `spinnerVerbs` and `spinnerTipsOverride`, each guarded (decision 16).
- `claude_launch(client, fresh)`: when the look is on, append `--name`, `factotum:<client>`, and,
  when the written settings hold Factotum's theme value, `--plugin-dir`, `<root>/look`, where
  `<root>` is `Path(__file__).resolve().parent` (the Homebrew `opt` path is not needed: the argv is
  per launch, and the settings name the theme, not a path).
- One helper `visuals_on(client)` returns `resolve()`'s `visuals` and an empty or unset
  `NO_COLOR`; `status_line()` reuses it (its existing try and plain fallback stay).

### 18. One switch for the whole look

`visuals` false, or a non-empty `NO_COLOR` when `fct` starts, turns off every piece: the status line
look (at its next refresh), and the theme, `--plugin-dir`, verbs, tips and `--name` (at the next
launch). The user asked for one switch; no per-piece key is added, and `status_line: false` stays the
separate "no Factotum status line at all" switch. Hooks, plugins, the `statusLine` entry and the
deny rules are written exactly as today whatever the switch says.

## Risks / Trade-offs

- [Terminals without 24-bit color (for example older Apple Terminal) show wrong or no colors] →
  `visuals: false` or `NO_COLOR=1`; a `COLORTERM`-based 256-color fallback is a possible follow-up.
- [`●`, `○`, `█`, `░` are East Asian "ambiguous width"; a terminal set to treat them as wide makes
  rows 1-2 cells longer than counted] → the 4-cell margin (`COLUMNS - 4`) absorbs small overruns;
  the off switch covers the rest.
- [A user's shell exports `NO_COLOR`, so the test run flips looks] → every test that checks a look
  sets or removes `NO_COLOR` itself; the shared `run_status()` env pins the plain look.
- [Existing exact-output tests change meaning when the default becomes themed] → task 1 pins them
  to the plain look before any themed code lands.
- [Upgrade surprise for current users] → docs and the release note name `visuals: false`.
- [Claude Code changes how it renders status line colors] → plain fallback via the switch; the
  manual check in tasks.md catches it.
- [`experimental.themes` changes or goes away] → the spike (decision 12) gates the theme piece;
  unknown tokens are ignored by Claude Code; `visuals: false` removes the theme and `--plugin-dir`.
- [A custom theme Claude cannot find raises a settings error at start] → spike item 3; if it does,
  the theme piece is dropped (decision 12 fallback).
- [The guard keeps a saved `theme`, so many users never see the purple theme] → documented; their
  own choice wins by design. Spike item 5 says how common this is.
- [`--settings` overrides a workspace project theme or a mid-session `/theme` pick] → documented
  (decision 16); the next launch respects a user-file pick.
- [`--plugin-dir` path moves after a Homebrew upgrade] → the path is computed at each launch.

## Migration Plan

No data migration. Rollback for a user is `visuals: false`; rollback for the project is reverting
the squash commit. The status line follows the switch within one refresh; the Claude look (theme,
verbs, tips, name) is in the launch settings and argv, so it follows at the next `fct` launch.

## Open Questions

Questions 1-4 were asked for the status line and are settled by what the user asked for and the
reviewed build (on by default, one `visuals` switch for all visuals, the five items as built); they
keep their numbers here for reference. Questions 5-9 are new for the Claude look.

Forks for the user (each changes specs or tasks, so they are asked, not deferred):

1. Does "go back to normal claude" mean Factotum's plain rows (`visuals: false`) or no Factotum
   status line at all (the existing `status_line: false`)? Both will exist and be documented.
2. Should the new look be on by default (recommended) or opt in?
3. Is the name `visuals` right (recommended over `theme`, which clashes with Claude Code's own key)?
4. The five visual items are still a draft scope: confirm them, or drop any.
5. Is a separate theme-only plugin folder `look/` (plugin `factotum-look`, loaded with
   `--plugin-dir`) acceptable, rather than the root Factotum plugin (decision 11)?
6. Should the root plugin manifest also list `./look/themes/` under `experimental.themes`, so
   plugin-route users can pick the theme in `/theme`? Recommended no for now (it touches a
   release-managed manifest).
7. The session name on `--continue` launches: always set it (recommended), or leave a resumed
   chat's name alone?
8. Should `CLAUDE_CODE_DISABLE_TERMINAL_TITLE` also stop `--name` (recommended no: Claude already
   honours it for the title)?
9. The spinner verbs and tips (decision 14): keep, or replace with your own wording?

Deferrable (do not change the specs): exact badge wording if the user later prefers `fct`; whether
to add a 256-color fallback later; whether the guard should also read the workspace's project
settings.
