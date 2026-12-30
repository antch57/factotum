# Tasks

Read `brief.md` first. Tests first: change the test, run it, see it fail for the right reason, then make it pass. One commit per task, message as given.

## 1. Groundwork

- [x] 1.1 Branch `feat/no-connectors-row` from a freshly pulled `beta` (it must hold `openspec/specs/status-line-theme/spec.md`) and record the baseline in a git checkout with `python3 -m unittest discover -s tests` (261 tests, OK on `bdaea19`; `b96ef95` only archives an OpenSpec change). No commit.

## 2. Plain look: a `no connectors` row

- [x] 2.1 Tests first, in `BarTests` of `tests/test_core.py` (spec client-status-line "The connectors row lists names, states or none", "A client without connectors says so"):
  - In `test_bar_lines_format_the_rows` (~1541) change the "no connectors" case: `bar_lines("acme", [], {}, None)` gives `factotum: acme\nno connectors\n`; add cases for COLUMNS 80 (`no connectors` right-aligned to 76 characters), COLUMNS 10 and a width wider than the row fits (unpadded); add a case that `names=None` gives `factotum: acme\n` alone.
  - Run `python3 -m unittest tests.test_core.BarTests`; the new cases fail because no row is written. Then, in `bar_lines()` in `factotum.py`, on the plain path write `no connectors` when `names == []` (right-aligned exactly like the `connectors:` row), and nothing when `names is None`. Keep the `connectors:` row and the plan row byte-for-byte.
  - Verify: `python3 -m unittest tests.test_core.BarTests` passes for the cases above. Commit `feat(status-line): show no connectors in the plain look`.

## 3. Themed look: a muted `no connectors` row

- [x] 3.1 Tests first, in `BarTests` (spec status-line-theme "The themed look says when there are no connectors", "The client badge"):
  - In `test_themed_bar_lines_badge_dots_and_layout` (~1561) change the "badge only" case and the `out == badge` assertion: with `[]` the output is the badge row, then `\x1b[38;2;169;159;201mno connectors\x1b[0m` on its own row; with COLUMNS 80 that row is 63 spaces plus the muted text; with COLUMNS 15 it is cut by `fit()` to `no connect…` plus `\x1b[0m`. With `None` the output is the badge alone.
  - Update `test_themed_rows_treat_a_tiny_columns_as_unknown_width` (~1607) and the themed plan cases in `test_themed_plan_row_carries_a_progress_bar` (~1616) that pass `[]`: the muted row sits between the badge and the plan row.
  - Run `python3 -m unittest tests.test_core.BarTests`; they fail. Then, in `themed_rows()`, return the badge plus `paint("no connectors", THEME_MUTED)` padded to `usable_width(columns)` and cut with `fit()` when `names == []`, and the badge alone when `names is None`. No glyph; never on the badge row. Keep the badge bytes and `themed_plan_row()` as they are.
  - Verify: `python3 -m unittest tests.test_core.BarTests` passes. Commit `feat(status-line): show a muted no connectors row in the themed look`.

## 4. Only a known client gets the row

- [x] 4.1 Tests first, in `LaunchTests` and `BarTests` (spec client-status-line "Launch settings show the client in the status line", "The status_line setting turns the feature off", "A stale cache starts one detached check", the plan-row requirements, "A client without connectors says so"; spec status-line-theme "The look is themed or plain", "The switch takes effect at the next refresh", "The themed look never breaks the status line"):
  - Insert `no connectors\n` after `factotum: <client>\n` in the asserts for clients with no connector files: `test_status_line_names_the_client` (~1176), `test_each_client_sees_its_own_name`, `test_unreadable_user_settings_do_not_stop_the_launch`, `test_status_line_is_plain_with_visuals_false` (~1312), `test_empty_user_status_line_does_not_step_aside` (~1323), `test_empty_client_status_line_does_not_hide_ours` (~1331), `test_client_file_turns_status_line_back_on` (~1361), `test_plan_row_formats_progress_and_the_next_task` (~1637), `test_status_line_shows_the_active_change_plan` (~1685), `test_status_line_chooses_themed_or_plain_look` (~1736, including the unreadable-settings subtest) and the "no connectors" subtest of `test_status_line_reads_the_cache_and_refreshes_when_stale` (~1776).
  - Leave `test_status_line_command_needs_nothing_from_factotum` (~1190) at `factotum: acme\n`: the sh fallback stays one row. Add an assertion there if it is not already explicit.
  - Add one table test `test_status_line_shows_no_connectors_only_for_a_known_client`: an invalid name (`bad name`) and a valid name with no client folder (`ghost`) print `factotum: <client>\n` alone; `mock.patch.object(module, "bar_names", side_effect=OSError)` prints the row alone (plain) and the badge alone (themed); an empty connector file, a broken one and one with no servers each print the `no connectors` row; a global connector prints the `connectors:` row and no `no connectors`.
  - Run `python3 -m unittest tests.test_core.LaunchTests tests.test_core.BarTests`; the unknown-client and error cases fail. Then, in `status_line()`, start `names = None`, set `names = bar_names(client)` only for a valid name with a client folder, and leave it `None` when `bar_names()` raises. Keep `read_states` and the background check skipped unless names is a non-empty list.
  - Verify: `grep -n 'factotum: acme\\n"' tests/test_core.py` lists only asserts that are meant to stay one row; `python3 -m unittest discover -s tests` passes. Commit `feat(status-line): show the no connectors row only for a known client`.

## 5. Verification

- [x] 5.1 Run `python3 -m unittest discover -s tests`, `python3 scripts/package.py --check` and `python3 scripts/lowercase_docs.py --check`; all pass (261 tests plus the one added in 4.1).
- [ ] 5.2 Manual check: run `fct <client>` for a client with no connector files, once with visuals on and once with `NO_COLOR=1`; the status line shows the badge (or `factotum: <client>`), then `no connectors`, then the plan row if a change is active. Record what you saw in the PR summary (no commit).

## 6. Docs

- [x] 6.1 Describe the row in `docs/supported-harnesses.md` ("the status line": row 2 is no longer "left out when there are no connectors"; "the themed look": the badge is no longer "the whole first row" with no connectors, the one-row-or-two and width bullets), `docs/reference/files.md` (~43-56), `docs/reference/settings.md` (the `status_line` row ~30), `docs/reference/commands.md` (~185-190) and `docs/guides/connectors.md` (~63-90). Say that a client Factotum does not know, or the sh fallback, still shows one row. Run `python3 scripts/lowercase_docs.py`, then `--check`. Leave `CHANGELOG.md` alone. Commit `docs(status-line): describe the no connectors row`.

## Workflow follow-up

- Push and open the PR into `beta` only after the user's yes.
- The lead will run the local code review (`review` group) and security review (`security` group) in parallel, once, before the pull request opens; fix Critical and Important findings.
- After merge, with every box ticked, archive on its own `chore/archive-no-connectors-row` branch and PR as one `chore(openspec): archive no-connectors-row` commit.
