# Proposal

## Why

The `security` group today works from a short checklist in `sub_agents/security.md` and nothing else, so its depth depends on the model's memory. The user wants it to use a few well-known, security-specific review skills and scans, wired into that one group only. The user also wants everything Factotum's groups rely on (the Superpowers plugin, the security skill and the OpenSpec CLI) shipped as defaults or checked as prerequisites, so nobody has to set up their own groups. Two limits apply: no unreviewed third-party code that can change under the groups, and no overloading, since the security group often runs on Opus and every skill body it reads costs context and money.

## What Changes

- **Security group skills.** `sub_agents/security.md` gains a "Skills and scans" section that only it carries, capped at 150 words and at most 3 named skills (enforced by a test). It names:
  - Claude Code's built-in `security-review`: the default for a branch's changes.
  - Trail of Bits' `sharp-edges` (CC-BY-SA-4.0): only for briefs about defaults, configuration or API design.

  The group picks from the brief the one skill a task needs (two at most), never all, and opens reference files only for the topic at hand. Only short role text and file paths enter its context at launch. `gitleaks --redact` and `osv-scanner` (only when the brief allows network access) are commands that report a summary only, not skills.
- **Content pin** for third-party skills: `{skill:<plugin>:<skill>@sha256-<64 hex>}`. At launch Factotum hashes the installed folder. A match gives the agent the path; anything else gives a refusal note. This fails closed. Unpinned references (Superpowers) are unchanged, and Superpowers stays unpinned because its marketplace already pins its commit (design D10).
- **Shipped plugin defaults from one table.** A `RELIED_PLUGINS` table lists `superpowers@claude-plugins-official` (design, build, review) and `sharp-edges@trailofbits` (security). The built-in `plugins` default sets both to `false` next to `"*": false`, so they stay off in the lead's session and every group reads them from disk, even if a user turns `"*"` on. No settings file is written.
- **`factotum setup`** (new):
  - It reports each relied-on plugin (installed with version and commit, or missing) and the `openspec` CLI (version, or missing with its install command).
  - It prints the exact `claude plugin marketplace add` and `claude plugin install` commands for anything missing, and runs them only after a typed yes on a terminal.
  - It verifies pinned plugins (`verified` or `not the reviewed version`).
  - It never runs `npm`, never edits settings, and never runs at launch.
- **OpenSpec as a prerequisite.** It is documented (Node 22.20 or newer, `npm install -g @fission-ai/openspec@latest`, tested with 2.x) in the README, `docs/install.md` and the workflow docs, and checked by `factotum setup`. The design role stops and reports when the CLI is missing, instead of hand-writing a change.
- **Install path stays slim.** The documented path is `brew install` followed by `factotum setup`, and source installs are told the same two lines. `install.sh` is not changed.
- **Missing pieces degrade clearly.** Notes for missing relied-on plugins name `factotum setup`. The security group works without `sharp-edges`.
- **Docs:** `docs/security.md`, `docs/reference/commands.md`, `docs/reference/settings.md`, `docs/install.md`, `docs/concepts/workflow.md`, `docs/guides/roles-and-models.md`, `docs/concepts/lead-and-roles.md`, `README.md`.
- **Considered and left out** (see design.md): `differential-review`, `supply-chain-risk-auditor`, `insecure-defaults` and `security-guidance`, and a content pin for Superpowers.

## Capabilities

### New Capabilities
- `security-review-skills`: the security group's capped, on-demand review skills and scans, the context budget, and the content pin.
- `plugin-setup`: the shipped defaults for the plugins Factotum's groups rely on, `factotum setup` (checks, consent-gated installs, verification), OpenSpec as a checked prerequisite, and what groups do when a piece is missing.

### Modified Capabilities
- None. `claude-harness` "Plugins resolve from Claude's plugin folder" still holds unchanged.

## Impact

- Code: `factotum.py` (`SKILL_REF`, `render_skill_refs()`, new `skill_digest()`, `RELIED_PLUGINS`, the built-in `plugins` default in `resolve()`, `RESERVED`, new `builtin_pins()` and `setup_command()`, `main()` routing, the usage text); `sub_agents/security.md`; `sub_agents/design.md` (one line); `tests/test_core.py`.
- `setup` becomes a reserved word, so a client can't be named `setup`. A user with `"*": true` will find Superpowers off in the lead's session, as `lead.md` already intends.
- The security prompt at launch grows from about 1.4k tokens to at most about 1.8k. The other groups' prompts gain at most one short hint line when a plugin is missing. No new dependencies. Nothing is fetched or run at launch. No version fields, Homebrew formulas or `install.sh` change. The test plan is lean and budgeted (design D9).
