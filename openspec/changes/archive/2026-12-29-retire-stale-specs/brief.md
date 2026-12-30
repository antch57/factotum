# brief: retire-stale-specs

Changes specs only. No code, tests, docs or formulas are touched.

**Test** (from a git checkout of beta + #43 + #44)
- Full suite: `python3 -m unittest discover -s tests` → baseline: 236 tests OK, about 20s.
- One file: `python3 -m unittest tests.test_core` (113 OK) or `tests.test_package` (123 OK).
- Metadata: `python3 scripts/package.py --check` → "metadata is consistent".
- Specs: `openspec validate --specs --strict` → 18 pass before archive, 12 after.
- Change: `openspec validate retire-stale-specs --strict`.

**House style**
- Conventional Commits: `chore(openspec)` for retiring and archiving, `docs(openspec)` for rewrites. No `feat`/`fix`, because nothing releases. Never amend. Trailer: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Branch from `beta`, PR into `beta`, squash merge. Push and PR only after the user says yes.
- Spec deltas: `## ADDED|MODIFIED|REMOVED Requirements`. A MODIFIED header must match the base spec exactly and carry the full block. REMOVED needs `**Reason**:` and `**Migration**:`.
- Scenarios use `- **WHEN**` / `- **THEN**` / `- **AND**` and must be checkable on their own.

**Key files**
- `openspec/changes/retire-stale-specs/`: this change. `.openspec.yaml` sets `retire_capabilities: true`.
- `openspec/specs/<name>/spec.md`: base specs. The six retired ones are deleted by archive.
- `factotum.py`: `load_settings`, `resolve`, `show_config`, `main` (settings and config); `launch`, `claude_launch`, `write_launch_settings`, `is_factotum_hook_group`, `factotum_script`, `new_client` (Claude launch).
- `tests/test_core.py`: settings, launch and hook tests. `tests/test_package.py`: `DocsSiteTest` (landing page, nav) and the old-release-flow test.
- `zensical.toml`, `docs/index.md`, `docs/stylesheets/extra.css`, `docs/overview.md`, `docs/development.md`: what the docs-site delta describes.

**Gotchas**
- The main checkout is behind beta and has no `docs-site` spec. Archive only in the beta worktree after #43 and #44 are merged, or archive refuses the docs-site delta. `validate` only prints an INFO line.
- A MODIFIED block may not drop base scenarios; use REMOVED + ADDED under a new name.
- Without `retire_capabilities: true`, archive aborts on specs whose requirements are all removed.
- A delta cannot change `## Purpose`. Fix the docs-site Purpose by hand after archiving (task 4.2).
- `openspec new change` leaves a stray untracked `openspec/config.yaml`. Delete it.
- Under Factotum, the guard blocks tool calls that name the user's settings file or write one. Say "global/client settings file" instead.
- macOS BSD sed: `sed -i` fails. Edit with Python or the edit tool.
- On an exported (non-git) tree, two package tests error. Take the baseline from git.
- Probe the CLI only with `HOME=$(mktemp -d)`. Never against the real home.
