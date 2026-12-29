# Design

## Context

See proposal.md for the why. How it works today, on `origin/beta` (4cae46f):

- Each group is one role file, `sub_agents/<role>.md`. `agents_json()` turns each one into a `--agents` entry, reading only `description`, `model`, `tools` and `disallowedTools` from the header, and appends the shared `RULES.md`, technical style and personality. The security role is read-only and names no skill. Its default model is `sonnet`; the user may run it on `opus` through `models`.
- A role reaches a skill only through `{skill:<plugin>:<skill>}`. `render_skill_refs()` swaps it for "read `<path>/SKILL.md` and follow it" when `plugin_install_path()` finds the plugin in `~/.claude/plugins`, or for a not-available note otherwise. The plugin only has to be installed, not enabled.
- **Plugin defaults ship in code.** `resolve()` merges a built-in `plugins` default of `{"*": False}` under the global and client settings, entry by entry. `write_launch_settings()` then sets every installed plugin to the `"*"` value, overlays the client's own Claude `enabledPlugins`, then overlays the named `plugins` entries, and writes `enabledPlugins` into the launch settings. So a named entry beats `"*"`. The `personal` client resolves today to `plugins.* false built-in` only.
- **Install paths.** Homebrew's `install` only copies files into `libexec` and links `factotum`/`fct`. The tap copies a formula from this repo only when the tap is missing it (`release.yml`, "Seed missing formulas"); after that, only `url`, `sha256` and `homepage` are rewritten. `./install.sh` is run by the user from a clone, checks prerequisites (including `claude`) and ends with hints. The plugin install of Factotum has no launcher.
- `RESERVED` words can't be client names (`client_folder()`) and route commands in `main()`. `delete_client()` is the model for terminal-only confirmation.
- **Superpowers** (`superpowers@claude-plugins-official`, MIT, Jesse Vincent, 7.0.2 installed here) is referenced unpinned by the design (`brainstorming`), build (`test-driven-development`, `verification-before-completion`) and review (`requesting-code-review`) roles. `lead.md` says it is off in the lead's own session on purpose, because the groups read its skills from disk. It ships hooks (`session-start`). Anthropic's official marketplace entry pins its source to `obra/superpowers` at commit `22f0b463e7a5e579904dd6211a520321035526f7`, which matches the installed `gitCommitSha`.
- **OpenSpec** is a CLI, not a Claude plugin: npm package `@fission-ai/openspec` (2.4.1 installed here, 2.5.0 the latest on npm, `engines.node >=22.20.0`). The design role and the lead call `openspec new change`, `instructions`, `validate`, `status`, `list --specs` and `archive`. Only `docs/concepts/workflow.md` says "Install the `openspec` CLI separately". README, `docs/install.md` and `install.sh` don't mention it.

## Goals / Non-Goals

**Goals:**
- The security group, and only it, is told about a small number of popular, security-specific skills, with their source written down.
- A measured, test-enforced context budget: short text and paths at launch, and at most two skill bodies read on demand per task.
- No third-party skill text reaches an agent unless it matches bytes a maintainer reviewed.
- Every plugin the groups rely on (Superpowers and `sharp-edges`) ships with a default, and one `factotum setup` checks them and the OpenSpec CLI, so nobody has to assemble their own groups or edit a settings file.
- OpenSpec is a documented, checked prerequisite.
- Nothing is fetched or run at launch, and no install ever happens silently.

**Non-Goals:**
- Stopping other agents from calling the built-in `security-review` skill themselves.
- Installing scanners for the user, or changing the user's settings files.
- Changing the Homebrew formulas (the tap's copies wouldn't pick it up anyway, see Context).
- Content-pinning Superpowers (see D10).
- Installing the OpenSpec CLI or Node for the user.
- Changing the size of the design, build or review prompts. Their Superpowers references are unchanged.

## Measurements

Sizes are from the real files. The Trail of Bits files come from a scratch fetch of `trailofbits/skills` at the pinned commit `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5` (2026-12-10). The `security-review` figures come from the upstream prompt `.claude/commands/security-review.md` in `anthropics/claude-code-security-review` (`main`). Role figures come from `origin/beta`. Tokens are estimated as bytes / 4.

| What | Words | Bytes | ~Tokens |
|---|---:|---:|---:|
| **Security prompt at launch today** (`security.md` 234 w + `RULES.md` 363 + style 184 + personality 104) | 885 | 5,762 | 1.4k |
| New `## Skills and scans` section (cap) | ≤ 150 | ≤ ~1,100 | ≤ 0.3k |
| Rendered `SKILL.md` path line or not-available note, one pinned skill | ~25–40 | ~200–300 | 0.05–0.08k |
| **Security prompt at launch after this change** | ≤ ~1,075 | ≤ ~7,200 | ≤ 1.8k |
| `security-review` (built-in) prompt | 1,630 | 10,837 | 2.7k |
| `differential-review` `SKILL.md` | 1,087 | 7,439 | 1.9k |
| … plus `methodology.md`, `adversarial.md`, `reporting.md`, `patterns.md` | 3,481 | 25,805 | 6.5k |
| … all of it | 4,568 | 33,244 | 8.3k |
| `sharp-edges` `SKILL.md` | 1,526 | 11,814 | 3.0k |
| … 4 topic references (auth, case studies, config, crypto) | 3,983 | 30,146 | 7.5k |
| … 11 per-language references + `language-specific.md` | 12,393 | 85,244 | 21.3k |
| … all of it | 17,902 | 127,204 | 31.8k |
| … typical on-request read: `SKILL.md` + `config-patterns.md` + one language file (Python) | 3,787 | 28,159 | 7.0k |
| Plugin agents, never started under this design (`adversarial-modeler`, `sharp-edges-analyzer`) | 790 / 1,040 | 5,746 / 8,185 | 1.4k / 2.0k |

What the numbers say:
- Reading every candidate in full would add about 43k tokens to a run (2.7k + 8.3k + 31.8k). The cap and the pick-from-the-brief rule prevent that.
- `differential-review` and `security-review` review the same diff. Running both costs about 1.9k to 8.3k tokens more for overlapping findings, and `differential-review` expects Write and Bash, which the read-only group would have to work around. Dropped.
- `sharp-edges` is the largest folder, but it is built to be read in part: its `SKILL.md` links each reference by topic and language, it is read-only (`allowed-tools: Read Grep Glob`), and it answers a different question (is this API or configuration easy to misuse?). It is kept as an on-request skill.

## Approaches considered

1. **Role-file references plus a content pin, a capped list read on demand, shipped plugin defaults from one table, and an explicit `factotum setup` for every relied-on plugin and the OpenSpec check (chosen).** Trade-off: one command and a yes from the user, and a reviewed pin bump for each `sharp-edges` update.
2. **Claude Code's `skills` preload field.** Rejected: it puts each skill's full body into every security run (about 5.7k tokens for the two kept skills), it only draws from skills enabled in the session (which exposes them to every agent), and it pins nothing.
3. **Vendor the skill text into this repo, so nothing needs installing.** Rejected: ShareAlike terms (CC-BY-SA-4.0) inside an MIT repo, and drift from upstream. It would have removed the install step, but a reviewed pin on the installed copy gives the same "reviewed bytes only" guarantee.
4. **Install during `brew install` (`post_install`).** Rejected: Homebrew runs `install` and `post_install` without asking the user anything (and may sandbox them), so there's no way to get consent. Writing to `~/.claude` from a formula surprises users, and the tap's existing formulas wouldn't pick up the change anyway.

## Decisions

### D1. Final shortlist: two skills plus scanner commands

| Item | Source and maintainer | License | Runs | Network or secrets | When the group uses it |
|---|---|---|---|---|---|
| `security-review` (built-in) | Ships with Claude Code (minimum 2.1.295). Upstream prompt by Anthropic in `anthropics/claude-code-security-review` | MIT (upstream) | Reads the branch diff | None extra | Default for pending changes on a branch |
| `sharp-edges` | `trailofbits/skills`, `plugins/sharp-edges/skills/sharp-edges/`, Trail of Bits, commit `c8b8821…` (plugin 1.1.3) | CC-BY-SA-4.0 | Read, Grep, Glob | None | Only when the brief is about defaults, configuration, permissions or API design |
| `gitleaks` (command) | Gitleaks project | MIT | Local scan with `--redact`, if on `PATH` | None | When the brief touches secrets or credentials |
| `osv-scanner` (command) | Google | Apache-2.0 | Dependency scan, if on `PATH` | Sends package names and versions to the OSV service | Only when the brief allows network access |

Left out: `differential-review` (overlap and cost, see Measurements), `supply-chain-risk-auditor` (runs `uv` scripts with network access and an optional `gh` token; the user chose to leave it out), `insecure-defaults` (a JS workflow, no `SKILL.md`), and `security-guidance` (edit-time hooks for every agent).

### D2. Context budget: what loads when

- **At launch** the security prompt holds only its role text (with the new section, at most 150 words), the shared rules, style and personality, and one rendered line per pinned skill: a `SKILL.md` path, a not-available note, or a refusal note. No skill body, reference file or scanner output is in it. A test checks this with a marker string in a fake `SKILL.md`.
- **On demand**: the one skill the brief calls for, two at most. `security-review` is started with the Skill tool; `sharp-edges` is read from its path. Reference files are opened only for the topic or language at hand. A scanner prints a summary, and only that summary goes into the report (counts and file:line locations, no secret values).
- **Cap**: at most 3 named skills (the built-in counts) and at most 150 words in the section, enforced by a test.

### D3. Content pin format and check

- Syntax: `{skill:<plugin>:<skill>@sha256-<64 lowercase hex>}`. The regex gains an optional group; the unpinned form matches as before.
- Digest (`skill_digest(folder)`): SHA-256 over every regular file under `<install>/skills/<skill>/`, in sorted POSIX relative-path order. For each file, feed `relpath`, `\0`, the decimal byte length, `\0`, then the bytes. A symlink or non-regular entry gives `None`, which counts as a mismatch.
- Lookup is unchanged (`plugin_install_path()`). Then:
  - No `SKILL.md`: the existing not-available note. When the plugin's name (the part before `@`) is in `RELIED_PLUGINS`, pinned or not, it adds "the user can install it with `factotum setup`".
  - Digest equal to the pin: the existing "read `<path>` and follow it" text.
  - Anything else: "the `<plugin>` `<skill>` skill (installed copy is not the reviewed version, expected sha256 `<first 12 hex>`: do not read or use it; say so in your report and follow the rest of this brief)".
- A content digest rather than `gitCommitSha`: it checks the exact bytes the agent reads, works with the cache fallback, and doesn't depend on how Claude Code records an install.

### D4. Security role text

A new `## Skills and scans` section in `sub_agents/security.md`, at most 150 words:
- Pick from the brief the one skill the task needs, two at most, never all. Open reference files only for the topic or language at hand.
- Pending changes on a branch: the built-in `security-review` skill through the Skill tool. If it can't be started, say so and apply its checks by hand.
- Defaults, configuration or API design: the pinned `{skill:sharp-edges:sharp-edges@sha256-…}`, without its plugin agent. If the line above says it is not available, say so in the report and carry on without it.
- For any skill: file output goes into the report, and a skill's plugin sub-agents are not started.
- Scans: `gitleaks` with `--redact`, and `osv-scanner` only when the brief allows network access, each only if already on `PATH`. Never install a scanner. A missing scanner is reported as not run. Report the summary only.

### D5. Shipped plugin defaults: one table

- A new table in `factotum.py`, `RELIED_PLUGINS`, maps each plugin key to its marketplace source and the groups that use it:
  - `superpowers@claude-plugins-official` → `anthropics/claude-plugins-official` (design, build, review)
  - `sharp-edges@trailofbits` → `trailofbits/skills` (security)

  The built-in `plugins` default and `factotum setup` both read it.
- `resolve()`'s built-in `plugins` default becomes `{"*": False}` plus `False` for every table key. `factotum config` shows each with source `built-in`, and the launch settings carry both as `false` even under a user's `"*": true`. A user who names one `true` in their own settings still wins.
- This matches what `lead.md` already says for Superpowers (off in the lead's session on purpose), and makes it hold even if `"*"` is turned on.
- No settings file is written. The defaults live in code, like `DEFAULT_MODELS`.

### D6. `factotum setup`

- `setup` joins `RESERVED`. `main()` routes `factotum setup` (no other arguments) to `setup_command()`. The usage text and `--help` list it.
- Steps:
  1. **Report.** For each `RELIED_PLUGINS` entry, print one line: `superpowers: installed 7.0.2 (22f0b46), used by design, build, review`, or `sharp-edges: missing, used by security`. Read version and commit from `~/.claude/plugins/installed_plugins.json`. Then print the `openspec` line: `openspec: 2.4.1` from `openspec --version` (with a 5-second timeout), `openspec: 3.0.0 (Factotum is tested with 2.x)` for another major, or `openspec: not found; install Node 22.20+ and run: npm install -g @fission-ai/openspec@latest`.
  2. **Nothing missing:** go to step 5. Run nothing and ask nothing.
  3. **Show the plan.** Print the exact commands: a `claude plugin marketplace add <source>` for each marketplace not in `known_marketplaces.json`, then `claude plugin install <key>` for each missing plugin. Then say: they write to `~/.claude/plugins` and fetch from GitHub; the plugins stay off in sessions by Factotum's default; the groups read them from disk.
  4. **Consent.** Without a terminal on stdin, stop with exit 1 and "Setup needs a terminal; nothing was installed." On a terminal, ask `Install now? [y/N]`; anything but `y` or `yes` gives "Nothing was installed." and exit 0. On yes, run each command as an argument list (no shell). A failing command stops with its exit code and names it.
  5. **Verify.** For each plugin with a pin in a built-in role (`builtin_pins()`), compute `skill_digest()` and print `sharp-edges: verified (sha256 <12 hex>)` or `sharp-edges: installed copy is not the reviewed version; the security group will not use it` (exit 1). Plugins without a pin keep their step-1 line.
- `setup` never edits a settings file, never runs at launch, never runs `npm`, and is the only Factotum code path that runs `claude plugin`.
- Why `setup` and not a separate `doctor`: one command does both the check and the optional install, and a check with nothing missing asks nothing. That keeps one thing to learn.

### D7. At install time: Homebrew, then one command

- The supported path is `brew install <owner>/tap/factotum` followed by `factotum setup`. Homebrew runs nothing in the user's home, and the formulas aren't changed (the tap's copies aren't re-seeded anyway).
- Source installs: `install.sh` is not changed. The docs tell source users the same two lines, prerequisites then `factotum setup`, to keep the change slim. Commit `a38a47b` had added an `openspec` report and a setup offer to `install.sh`, with tests; those parts are reverted, and only its design-role stop line stays.
- Plugin install of Factotum: no launcher, so no setup. The docs say so.

### D8. When a relied-on plugin or OpenSpec is missing

- `sharp-edges` missing or not verified: the security prompt carries the not-available note (with `factotum setup`) or the refusal note. The role tells the group to say so in its report and carry on with `security-review`, the scanners and its checklist.
- Superpowers missing: the existing not-available note, plus "the user can install it with `factotum setup`". The design, build and review roles already tell the agent to say so and follow the rest of the brief. Unchanged.
- OpenSpec missing: a new line in `sub_agents/design.md` says that if `openspec` is not on `PATH`, the group stops, writes no change folder by hand, and reports `npm install -g @fission-ai/openspec@latest` and `factotum setup`. The build group needs no CLI (it reads and ticks `tasks.md`). The lead's `openspec archive` step simply fails visibly.

### D9. Tests: lean and budgeted

Tests check behavior that would break quietly: the pin, the plugin defaults, setup's consent gate, and the role cap. They don't check docs prose or the exact wording of role text. Wording is checked in review (task 5.3) and in the live run (task 5.2).

**Already built.** Groups 1 to 3 added tests before this direction landed:
- group 1 (`836e11e`): 4 tests;
- group 2 (`9d63ea7`): 18 tests;
- group 3 (`a38a47b`): 1 test for the design-role stop line, which stays, and 4 `install.sh` tests in `tests/test_package.py`, which are reverted with the `install.sh` code.

That is 23 kept tests for groups 1 to 3, more than the behavior needs. They are not rewritten now. For a later trimming pass (its own `test(...)` commit, outside this change), I recommend going from 22 to 11 for groups 1 and 2:
- `test_pinned_skill_with_a_changed_byte_is_refused` + `test_pinned_skill_with_an_added_file_is_refused` → one refusal test (2 → 1).
- `test_missing_superpowers_names_setup` + `test_missing_pinned_relied_on_skill_names_setup` + `test_missing_unrelated_skill_does_not_name_setup` → one test (3 → 1).
- `test_config_shows_relied_on_plugins_off_by_default` → drop; the launch-settings test covers the behavior that matters (1 → 0).
- `test_relied_on_plugins_stay_off_under_a_global_star` + `test_a_client_can_name_one_relied_on_plugin_on` → one test (2 → 1).
- `test_no_terminal_prints_commands_and_installs_nothing` + `test_declined_prompt_installs_nothing` → one "no consent, no install" test (2 → 1).
- `test_yes_runs_exactly_the_missing_commands_marketplace_first` + `test_a_known_marketplace_is_not_added_again` + `test_yes_with_openspec_missing_never_runs_npm` → one test that also asserts no `npm` (3 → 1).
- `test_matching_digest_is_verified` + `test_differing_digest_is_refused` → one test (2 → 1).
- `test_openspec_other_major_is_flagged` and `test_a_failing_command_stops_with_its_exit_code` → drop (2 → 0).
- Keep as they are: `test_pinned_skill_with_matching_digest`, `test_pinned_skill_that_is_not_installed`, `test_everything_present_prints_status_and_runs_nothing`, `test_openspec_missing_prints_the_npm_command_and_runs_no_npm`, `test_setup_command_line_routes_and_help_lists_it`, and `test_design_role_stops_when_openspec_is_missing`.

**Budget for the remaining groups:**
- Group 4 (security role): at most **3** tests, all reading the rendered agents JSON or the role file:
  1. Only the security prompt names `security-review` and `sharp-edges`.
  2. The cap: section words ≤ 150 and named skills ≤ 3.
  3. Every `{skill:` reference in the security role is pinned, and `sharp-edges` is among them.
- Group 5 (verification): **0** new tests.
- Group 6 (docs): **0** tests. No test asserts docs text.

Any test beyond the budget needs a one-line reason in the commit body. The final report states the count (165 baseline + 23 from groups 1 to 3 + at most 3), or the lower number after the trimming pass.

### D10. Pinning Superpowers: not worth it

- Superpowers' supply chain is already pinned upstream: Anthropic's curated `claude-plugins-official` marketplace fixes its source to one `obra/superpowers` commit, and a change reaches users only when that marketplace entry is updated. `setup` shows the installed version and commit, so drift is visible.
- A Factotum content pin would turn off the design, build and review flows ("No skill, no review") on every marketplace update until a Factotum release bumped four pins. That trades a small gain for frequent breakage of the core workflow.
- `sharp-edges` is different: it comes from a third-party marketplace with no commit pin in its entry, so it keeps its content pin.

### D11. OpenSpec as a prerequisite

- Documented as required for the planning flow in the README quick start, `docs/install.md` ("Prerequisites") and `docs/concepts/workflow.md`: Node 22.20 or newer, then `npm install -g @fission-ai/openspec@latest`. Factotum is tested with OpenSpec 2.x (2.4.1).
- Checked, not installed: `setup` reports it and prints the command. Factotum never runs `npm`. Global npm installs depend on the user's Node manager (nvm, Homebrew, system) and change their toolchain, so a printed command is the least surprising option.
- Not a launch blocker. Factotum starts without it; only the design group stops (D8).

## Risks / Trade-offs

- [Upstream fixes are not picked up until a pin bump] → Intended. `setup` and the refusal note say why the skill went quiet, and the docs give the bump steps.
- [`setup` installs the marketplace's current head, which may be newer than the pin] → `setup` verifies right after installing and says "not the reviewed version"; the group then won't use it. A maintainer reviews and bumps the pin.
- [`claude plugin` command names or output change] → `setup` uses only the documented `marketplace add` and `install` subcommands, passes their exit code through, and reads only the two JSON files `plugin_install_path()` already reads.
- [The built-in `security-review` may not be startable from a sub-agent's Skill tool] → The role says to apply its checks by hand and say so. Task 4.2 checks this live.
- [A model ignores "never all"] → The 32k-token `sharp-edges` folder is the worst case. Task 4.2 watches a live run. If it happens, make `sharp-edges` lead-requested only.
- [A user who set `"*": true` relied on Superpowers being on in the lead's session] → The new explicit default turns it off, as `lead.md` intends. They can name it `true` in their own settings. The settings docs note the change.
- [OpenSpec 3.x changes commands] → `setup` flags a major other than 2. The design group's own `openspec validate` errors surface the rest.
- [The test suite keeps growing] → The budget in D9 and a justified final count; a separate trimming pass is recommended.
- [A user already has a client named `setup`] → It can no longer be launched by name. That is unlikely, and the docs note the reserved word.
- [Token estimates are approximate] → The word cap is exact and tested.

## Migration Plan

Additive. Existing users get the new built-in defaults on upgrade and can run `factotum setup` once to check and fill gaps. Rollback is reverting the commits.
