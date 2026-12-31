# Tasks

Base branch: `beta` at `838a5b1`. File and test names below exist there unless marked new. The exact `lead.md` text is in `design.md`, "The exact text for `lead.md`". No existing test is expected to break. Each numbered group is one build job and one commit; its boxes are the steps, so a box that ends in a failing test is followed by the one that makes it pass. All new tests go in `LeadPromptTests` in `tests/test_core.py`; run them with `python3 -m unittest tests.test_core.LeadPromptTests`.

## 1. Always name the threads file (`feat(lead): always give the lead the threads path`)

- [x] 1.1 Add the new test `test_missing_or_empty_threads_file_is_still_named`: for a missing and for an empty `threads.md`, the prompt has the full path and `No open threads yet`, and the missing file is not created. Verify: it fails for both cases, because the text is absent.
- [x] 1.2 In `test_threads_with_their_path`, also assert that `No open threads yet` is absent. Verify: this is a guard and passes at once.
- [x] 1.3 In `factotum.py`, change `lead_prompt` to always add the `threads.md` section, with the one-line body from `design.md` when the file is missing or empty, and correct its docstring. Leave `notes.md` as it is. Verify: the class passes, including the guard `test_a_long_threads_file_is_cut`.

## 2. Remind about open threads (`feat(lead): remind the user about open threads`)

- [x] 2.1 Add the new test `test_lead_reminds_about_open_threads` with the phrases of the scenarios "When the reminder appears" and "Reminders ride along". For "The one-line reply allows a reminder", look only inside the `Hand work out at once` bullet. Verify: it fails on the first phrase.
- [x] 2.2 In `lead.md`, add to `## Open threads` the create-if-missing sentence, the "Do not let him forget" paragraph and the **Open threads.** bullet, and change the `Hand work out at once`, `Speak only for issues` (the reminders sentence only) and `Summarize when something wraps up` bullets. Verify: the class passes, including the guards `test_rules_kept_cut_features_gone`, `test_finish_runs_review_and_security_in_parallel` and `test_lead_always_archives_a_merged_change`.

## 3. Ask about detours (`feat(lead): ask whether a detour is for now or later`)

- [x] 3.1 Add the new test `test_lead_asks_whether_a_detour_is_for_now_or_later` with the phrases of "Ask now or later", "What is not a detour", "The quiet rules allow the question" and "Now parks the current change", each looked up only in the bullet or section its scenario names. Verify: it fails on the first phrase.
- [x] 3.2 Add the new test `test_sub_agents_report_side_finds` with the phrase of "A side find reaches the lead". Verify: it fails, because `sub_agents/RULES.md` lacks the phrase.
- [x] 3.3 In `lead.md`, add the **Detours.** bullet, the switch sentence in `One change at a time`, the new last item in `Speak only for issues` and the `## Go mode` exception. In `sub_agents/RULES.md`, add the new bullet. Verify: the class passes, including the guard `test_rules_kept_cut_features_gone`, which reads both files.

## 4. Confirm queued work (`feat(lead): confirm queued work in one line`)

- [x] 4.1 Add the new test `test_queued_work_gets_one_line` with the phrases of "Queued work gets one line", looked up only in the `One change at a time` bullet. Verify: it fails on the first phrase.
- [x] 4.2 In `lead.md`, change the queue sentence in `One change at a time`. Verify: the class passes.

## 5. Point at a long list (`feat(lead): point at a long thread list when asked for more work`)

- [x] 5.1 Add the new test `test_long_thread_list_is_a_reminder_not_a_gate` with the phrases of "Threshold, count and frequency" and "A reminder, not a gate". Verify: it fails on the first phrase.
- [x] 5.2 In `lead.md`, add the **A long list.** bullet. Verify: the class passes, and every changed part of `lead.md` matches `design.md` word for word.

## 6. Docs (`docs(lead): describe thread reminders and detours`)

- [x] 6.1 In `docs/concepts/notes-and-threads.md`, update the `threads.md` table row and section: it also holds detours you chose to save, when the lead reminds you, the 5-thread nudge that never blocks, and that a client or global `lead.md` replaces these rules. Verify: each statement matches `lead.md`.
- [x] 6.2 In `docs/concepts/lead-and-roles.md`, under "the lead", add the `queued:` reply, the reminder line and the now-or-later question to what the lead says; under "the roles", add to the `RULES.md` sentence that sub-agents name side issues they notice; under "how a request is handled", add the open threads line to step 4. Verify: "speaks up only for issues" and step 4 no longer contradict `lead.md`.
- [x] 6.3 In `docs/concepts/workflow.md`, under "why one change at a time", describe the switch when you choose "now" and the `queued:` reply; in the go mode step, say that a side find is raised without stopping the build. Verify: each statement matches `lead.md`.
- [x] 6.4 Run `python3 scripts/lowercase_docs.py`. Verify: `python3 scripts/lowercase_docs.py --check` exits 0.

## 7. Verify (no commit)

- [x] 7.1 Run `make check` in the worktree. Verify: it passes with 332 tests (326 plus 6 new).
- [x] 7.2 Run `openspec validate thread-reminders --strict` in the main checkout. Verify: it reports the change as valid.

## 8. Add the change folder to the branch (`chore(openspec): add thread-reminders change`)

The user decided that the pull request carries this folder. This task is the one exception to the build rule "never `openspec/`"; the commits of groups 1 to 6 still hold code and docs only.

- [x] 8.1 Tick this box in the main checkout, then copy `openspec/changes/thread-reminders/` from there to the same path in the worktree and commit only that folder. Verify: `diff -r` between the two folders prints nothing, every box is ticked, and `make check` still passes.

## 9. Hold go mode during a detour (`fix(lead): hold go mode while a detour is active`)

A review finding: `## Go mode` still started the next task after a switch to a detour. This commit also carries the change folder.

- [x] 9.1 Add the new test `test_go_mode_holds_the_parked_change_during_a_detour` with the phrases of "Go mode holds the parked change", looked up only in the `## Go mode` section. Verify: it fails on the first phrase.
- [x] 9.2 In `lead.md`, add the sentence from `design.md` to the first paragraph of `## Go mode`. Verify: the class passes.
- [x] 9.3 Run `make check` and `openspec validate thread-reminders --strict`, then copy the change folder to the main checkout. Verify: both pass and `diff -r` prints nothing.

## 10. Fix the minor review findings (`fix(lead): treat finds as data and keep security finds`)

Minor review findings. This commit also carries the change folder.

- [x] 10.1 Add the new table-driven test `test_minor_review_findings` with the phrases of "A find is saved as data", "An unanswered security find is kept", "The first reply carries one reminder" and "Only work that can start now is sent at once", each looked up only in the section or bullet its scenario names. Verify: all four rows fail, because the phrases are absent.
- [x] 10.2 In `lead.md`, make the changes from `design.md` to `## Open threads` and `Hand work out at once`, and rewrap that bullet's long line. Verify: the class passes.
- [x] 10.3 In `docs/concepts/workflow.md`, say that go mode holds the parked change during a detour; in `docs/concepts/notes-and-threads.md`, correct what the new data rule and the security exception make wrong. Verify: each statement matches `lead.md` and `python3 scripts/lowercase_docs.py --check` exits 0.
- [x] 10.4 Run `make check` and `openspec validate thread-reminders --strict`, then copy the change folder to the main checkout. Verify: both pass and `diff -r` prints nothing.

## 11. Fix the remaining minor findings (`fix(lead): never save secrets and re-raise a security find once`)

Minor findings from the second review. This commit also carries the change folder.

- [x] 11.1 Rename `test_minor_review_findings` to `test_lead_rules_for_finds_reminders_and_ready_work` and add two rows to its table, with the phrases of "A secret value is never saved" and the new phrase of "An unanswered security find is kept". Verify: exactly the two new rows fail, because the phrases are absent.
- [x] 11.2 In `lead.md`, add the two sentences from `design.md` to `## Open threads`. Verify: the class passes.
- [x] 11.3 In `docs/concepts/lead-and-roles.md`, say that every request that can start now goes out right away and the rest is queued. Verify: it matches `lead.md` and `python3 scripts/lowercase_docs.py --check` exits 0.
- [x] 11.4 Run `make check` and `openspec validate thread-reminders --strict`, then copy the change folder to the main checkout. Verify: both pass and `diff -r` prints nothing.

## Workflow follow-up

- The lead will run review and security review in parallel once, before the pull request opens.
- After the user's yes, the lead pushes `feat/thread-reminders` and opens the pull request into `beta`, titled `feat(lead): remind users about open threads and ask about detours`.
- After the merge, the main checkout still has its untracked copy of the folder, which blocks pulling `beta`. The lead checks that it matches the merged copy, then removes it with the user's yes and pulls.
- Then, with every task ticked, archive on `chore/archive-thread-reminders` as one `chore(openspec): archive thread-reminders` commit.
