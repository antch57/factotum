# Brief: thread-reminders

Checked against `beta` at `838a5b1`, the branch the pull request targets.

## Test

- Full suite: `make check`. One module: `python3 -m unittest tests.test_core`. The class this change touches: `python3 -m unittest tests.test_core.LeadPromptTests`.
- Baseline: `make check` passes, 326 tests, about 32 seconds. The runner does not count assertions; `tests/*.py` has 1194 lines with a `self.assert` call.
- Take the baseline from a git checkout; on an exported tree `test_build_contains_installable_source_files` errors.

## House style

- Branch `feat/thread-reminders` from `beta`. Conventional Commits, `type(scope): subject`, imperative. Keep the harness's co-author trailer. Never amend a commit.
- `feat` cuts a minor release. Never edit `VERSION`, the plugin manifests or `CHANGELOG.md` by hand.
- Python: standard library only, 4 spaces, `%` formatting, double quotes, like the code around it. `make check` is the gate.
- Tests: `unittest`, one per behavior, no near-duplicates (rule in `sub_agents/build.md`).
- `docs/` and `README.md` prose is lowercase: run `python3 scripts/lowercase_docs.py`, check with `--check`. `lead.md` keeps normal case.
- `lead.md` calls the user "he"; the docs say "you". Plain sentences, no em dashes.

## Key files

- `factotum.py`: `lead_prompt` builds the prompt; `NOTE_LINES` is the 40-line cap.
- `lead.md`: `## You are a dispatcher` (four bullets), `## Go mode` (one sentence) and `## Open threads`. The exact new text is in `design.md`.
- `sub_agents/RULES.md`: the rules every sub-agent gets; one new bullet, text in `design.md`.
- `tests/test_core.py`: `LeadPromptTests`, with the helpers `write_md` and `build`.
- `docs/concepts/notes-and-threads.md`, `docs/concepts/lead-and-roles.md`, `docs/concepts/workflow.md`: what the lead does with threads.

## Gotchas

- `test_rules_kept_cut_features_gone` bans these strings anywhere in `lead.md` and `sub_agents/RULES.md`, in any case: `card`, `pane`, `board`, `settle`, `feedback-reply`, `ledger`, `review session`. So no "discard" and no "onboard".
- `test_lead_roster_matches_the_roles` keeps sub-agent names out of `lead.md`.
- `lead.md` wraps some lines: collapse whitespace before matching a phrase, as other tests in the class do.
- `test_threads_with_their_path` asserts a missing `notes.md` is not named. Only `threads.md` changes.
- Do not create `threads.md` in `lead_prompt` or `new_client`.
- Tests keep `HOME` in the temporary folder; never touch the real home.
- macOS `sed -i` fails here; edit with the edit tool or Python.
- Tick tasks in the main checkout. The pull request carries `openspec/changes/thread-reminders/`, but only through tasks 8.1, 9, 10 and 11; keep it out of every other commit.
- Factotum's guard refuses a shell call that lists real settings files; read the code, not the files.
