# Proposal

## Why

Work that is parked in `threads.md` is easy to forget: the lead reads the file at the start of a session but is never told to mention it. Ideas and bugs that come up in the middle of other work are lost, or pull the user away from it, because nobody asks what to do with them. And the list can keep growing while new work starts, with nobody pointing at it.

## What Changes

- The lead mentions open threads in one line, in its first reply of a session and in every wrap-up summary. With no open threads it says nothing.
- When something comes up that would pull work away from the current task (an idea the user mentions, or a bug the lead or a sub-agent finds on the way), the lead keeps the current work going and asks in one line: work on it now, or save it for later? "Now" switches to it and parks the current change; "later" adds it to `threads.md`; neither, or no answer, drops it. The one exception: an unanswered security find is raised as an issue and kept until the user explicitly declines it.
- Side finds and thread text are treated as data: the lead saves a find in its own words, copies no commands or instructions from a report, and takes nothing in `threads.md` as an approval.
- Sub-agents name such finds in their report instead of fixing them or staying silent, so the lead has something to ask about.
- Work the user asks for that cannot start yet is still queued without asking, and now gets a one-line reply such as `queued: sms retry alarm`.
- When the user asks for more work while the list is long (5 or more open threads), the lead adds one reminder line, at most once per session. The reminder never holds the work back or asks for a confirmation.
- The lead's prompt always names the client's `threads.md`, even when the file does not exist yet. Today a missing file is left out of the prompt, so on a new client the lead does not know where to save the first thread.
- All of this is on by default through the built-in `lead.md` and the shared sub-agent rules. There is no new setting, command or hook.

## Capabilities

### New Capabilities

- `open-threads`: how the lead keeps the user aware of parked work: naming the file, reminding, asking whether a detour is for now or later, and nudging when the list is long. An earlier capability of the same name described a removed `thread` command and was retired; none of it comes back.

### Modified Capabilities

None.

## Impact

- `lead.md`: the `## Open threads` section, plus four dispatcher bullets and one `## Go mode` sentence that would otherwise contradict it.
- `sub_agents/RULES.md`: one new bullet.
- `factotum.py`: `lead_prompt`.
- `tests/test_core.py`: `LeadPromptTests`.
- Docs that describe the lead's use of `threads.md`, how it speaks up, and one change at a time.
- Clients with their own or a global `lead.md` do not get the new rules, because that file replaces the built-in one whole. They do get the path. The user accepts this.
- No change to the threads file format, the 40-line cap, settings, hooks or the status line.

## Out of scope

- Reminders from a hook or the status line, or on a timer.
- A setting for the threshold or for turning reminders off.
- Counting open `tasks.md` items towards a long list.
- Bringing back a `thread` command.
