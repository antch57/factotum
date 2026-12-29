# Tasks

Branch `feat/security-review-skills` from current `origin/beta`; the pull request targets `beta`. One commit per numbered group that changes code, with the title given.

## 1. Content-pinned skill references (`feat(roles): pin third-party skill references by content digest`)

- [x] 1.1 Write the failing tests first in `tests/test_core.py` `AgentsJsonTests`:
  - a matching digest gives the `SKILL.md` path and no `{skill:`;
  - the prompt does not contain the fake `SKILL.md` body marker (`BODY-MARKER-7f3a`);
  - one changed byte refuses the skill (no folder path, `not the reviewed version`, first 12 hex of the pin);
  - an added file refuses it;
  - a pinned reference with no plugins folder gives `not available here`;
  - `test_superpowers_skill_reference` stays as the unpinned case.

  Fake skill folders go under the temp `~/.claude/plugins/cache/market/sharp-edges/1.0/skills/sharp-edges/`, with the pinned reference in a client role file. See them fail for the right reason.
- [x] 1.2 In `factotum.py`, add `skill_digest(folder)` (design D3), widen `SKILL_REF` with the optional `@sha256-<64 hex>` group, and extend `render_skill_refs()` with the match and refusal texts. The unpinned path is unchanged. Run the full suite and commit.

## 2. Shipped plugin defaults and `factotum setup` (`feat(setup): ship relied-on plugin defaults and add factotum setup`)

- [x] 2.1 Write the failing tests first:
  - `ClientConfigTests`: `config acme` shows `plugins.superpowers@claude-plugins-official` and `plugins.sharp-edges@trailofbits` as `false built-in`.
  - `LaunchTests`: with both plugins in the temp `installed_plugins.json`, a global `"*": true` still writes both `false`, and a client `sharp-edges@trailofbits: true` writes that one `true` and Superpowers `false`.
  - `AgentsJsonTests`: with no plugins folder, the `design` prompt has `not available here` and `factotum setup`, and so does a pinned `sharp-edges` reference.
  - `ClientManageTests`: `client --new setup` exits 1 and creates nothing.
  - A new `SetupTests(CoreTestCase)`, which imports the module with `HOME` patched and mocks `sys.stdin.isatty`, `builtins.input`, `subprocess.run` and `builtin_pins()`:
    - everything present prints one line per plugin (Superpowers with version and the 7-character commit, no `verified`) plus `openspec 2.4.1`, and runs and asks nothing;
    - `openspec` missing prints `openspec: not found` and `npm install -g @fission-ai/openspec@latest`;
    - no terminal prints the install commands, runs nothing and exits 1;
    - `n` runs nothing and exits 0;
    - `y` runs exactly the missing commands, marketplace adds first (`["claude", "plugin", "marketplace", "add", "trailofbits/skills"]`, then the `install` lists), never `npm`;
    - a known marketplace isn't added again;
    - `verified` with exit 0 on a matching `sharp-edges` digest, and `not the reviewed version` with exit 1 on a differing one.

  See them fail.
- [x] 2.2 In `factotum.py`, add `RELIED_PLUGINS`, derive the built-in `plugins` default from it in `resolve()`, add the setup hint to the not-available note for relied-on plugins in `render_skill_refs()`, add `setup` to `RESERVED`, add `builtin_pins()` (the `@sha256-` pins in the built-in `sub_agents/*.md`) and `setup_command()` (design D6), route `factotum setup` in `main()`, and add it to the module docstring/usage. Run the full suite and `python3 scripts/package.py --check`, then commit.

## 3. OpenSpec as a checked prerequisite (`feat(install): check openspec and offer factotum setup`, commit `a38a47b`)

Scope cut by the user after this group was built: the install path is Homebrew plus `factotum setup`, and `install.sh` stays as it was. Only the design-role stop line and its test remain from this group.

- [x] 3.1 Write the failing tests first. Built in `a38a47b`: one role-text test in `tests/test_core.py` (`test_design_role_stops_when_openspec_is_missing`, kept) and four `install.sh` tests in `tests/test_package.py` (dropped, see 3.3).
- [x] 3.2 Add the one-line OpenSpec stop rule to `sub_agents/design.md` (design D8, kept). The `install.sh` parts of this task (the `openspec` report and the `factotum setup` offer) are dropped, see 3.3.
- [ ] 3.3 (box left open at archive time; install.sh on beta carries no openspec check) Revert the `install.sh` parts of `a38a47b`: the `install.sh` changes and the four `install.sh` tests in `tests/test_package.py` (`test_check_lists_a_missing_openspec_and_runs_no_npm`, `test_check_reports_the_path_of_an_installed_openspec`, `test_install_without_a_terminal_prints_the_setup_hint`, `test_check_does_not_point_at_setup`). Keep `sub_agents/design.md` and its test. One commit: `revert(install): drop the openspec check and setup offer from install.sh`. (Another agent is doing this in code.)

## 4. The security group's skills and scans (`feat(security): give the security group a capped set of pinned review skills`)

Test budget for this group: at most **3** new tests. No test asserts role wording or docs text.

- [x] 4.1 (User, not an agent) From the branch checkout, run `bin/factotum setup`. Read what it prints, answer `y`, and report the output (`sharp-edges` will show "no pin" at this point) and the install paths.
- [x] 4.2 (Security group, read-only) Review every file in the installed `skills/sharp-edges/` folder for instructions that run code, fetch from the network, write files or reach other agents. Compare it with upstream commit `c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5` using the local marketplace clone under `~/.claude/plugins/marketplaces/` (git log and diff only, no fetch). Report the commit actually installed, any differences, and a go or no-go. Stop here on a no-go.
- [x] 4.3 Write the failing tests first, three at most (design D9):
  1. In the built agents JSON, only the `security` prompt names `security-review` and `sharp-edges`.
  2. The cap: the `## Skills and scans` section of `sub_agents/security.md`, up to the next `## `, has at most 150 words, and its `{skill:` references plus one for `security-review` number at most 3.
  3. Every `{skill:` reference in that file carries a `@sha256-<64 lowercase hex>` pin, and `sharp-edges` is among them.

  See them fail. The usage rules (selection, read-only, scans) are not unit-tested; they are checked in 5.2 and 5.3.
- [x] 4.4 Compute the `sharp-edges` digest from the reviewed installed folder with `skill_digest()` (command in `brief.md`), and add the `## Skills and scans` section to `sub_agents/security.md` (design D4), keeping the rest of the role unchanged. Run the full suite, then commit. `bin/factotum setup` now prints `sharp-edges: verified`.

## 5. Verification

Test budget: **0** new tests.

- [x] 5.1 The full suite passes (`python3 -m unittest discover -s tests -p 'test_*.py'`), with no failures. `python3 scripts/package.py --check` passes too. State and justify the final count: 168 baseline, plus 26 from groups 1 to 3 (including the 4 install tests added then reverted), plus 3 from group 4, plus 2 from the review-fix commit (196 now). Any test over budget needs a one-line reason in its commit body.
- [ ] 5.2 (Lead, live) (deferred by the user at archive time; not run)
  - Launch `factotum personal fresh` and send the security group to review this branch's diff. Confirm:
    - the prompt holds the `sharp-edges` path and no skill body;
    - it starts `security-review` or says it can't;
    - it doesn't open `sharp-edges` for a plain diff review, and opens at most two reference files when asked about configuration;
    - it writes no file;
    - a missing `gitleaks` is reported as not run.
  - Check that `factotum config personal` shows both `plugins.` defaults as `built-in`.
  - Put a pin with one changed hex character in a client role override, confirm the refusal note, and remove the override.
- [ ] 5.3 (box left open at archive time) Run the `superpowers:requesting-code-review` skill (read from disk) on the branch and fix the Critical and Important findings before any pull request. The reviewer also checks the security section against the usage-rules requirement in the `security-review-skills` spec.

## 6. Docs (`docs(setup): document factotum setup, the OpenSpec prerequisite and the security skills`)

Test budget: **0** tests. Nothing asserts docs text.

- [x] 6.1 Prerequisites (Homebrew-first):
  - `README.md` "Quick start": list OpenSpec (Node 22.20+, `npm install -g @fission-ai/openspec@latest`) with Claude Code, Python 3 and Git. Make the steps `brew install <owner>/tap/factotum` then `factotum setup`. Add `setup` to "Commands".
  - `docs/install.md`: a short "Prerequisites" section with the same, and `factotum setup` as the step after `brew install`. In "Source clone", one line telling source users to install the same prerequisites and run `factotum setup` after `./install.sh`. Note that the Factotum plugin install has no setup. Describe no `install.sh` changes.
  - `docs/concepts/workflow.md`: point "Install the `openspec` CLI separately" at the install page and the design group's stop rule.
- [x] 6.2 Reference docs:
  - `docs/reference/commands.md`: `factotum setup` in "At a glance" and its own short section (what it reports, what it runs, that it asks first, that it never runs `npm`, exit codes, the reserved word).
  - `docs/reference/settings.md`: the `plugins` default now includes both relied-on plugins as `false`, the example `config` output, and a note for `"*": true` users.
  - `docs/guides/roles-and-models.md`: the `@sha256-` pin form, the refusal note and the setup hint.
- [x] 6.3 Security docs:
  - `docs/security.md`: a "Security review skills" section with the provenance table (design D1), the context budget (D2 and the Measurements), why Superpowers isn't content-pinned (D10), what the not-available and "not the reviewed version" notes mean, and how a maintainer reviews and bumps the `sharp-edges` pin.
  - `docs/concepts/lead-and-roles.md`: the security row notes its capped, pinned review skills and local scans.
- [x] 6.4 Check every changed doc against the code (exact messages, setting keys, commands, versions, cap numbers), then commit as the last commit.

After the build:

- Push and open the pull request against `beta` only after the user says yes.
- Archive the change after merge.
- Later, outside this change: a `test(core): ...` trimming pass that follows the merge-and-drop list in design D9.
