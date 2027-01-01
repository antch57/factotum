# notes and threads

two small files give the lead a memory that survives between chats. both live
in the client folder and are read when the lead starts.

| file | who writes it | holds |
|---|---|---|
| `notes.md` | you | standing facts and lessons about this client |
| `threads.md` | the lead | open threads: work queued or waiting, detours you chose to save, and unanswered security finds, one line each |

## `notes.md`

write down what you would otherwise repeat every session.

```md
# acme notes

- Uses Jira; tickets are ACME-123. Ask before creating or closing one.
- The main repo is acme-api; deploys are manual and always need my yes.
- Prefer small pull requests; one change at a time.
```

`factotum client --new acme` seeds it from the "few facts" question. edit it
any time:

```sh
factotum client --edit acme notes
```

the lead may suggest a line to add when something should stick; it adds it only
after you agree.

## `threads.md`

the lead keeps this file. it reads it at the start of every session and
parks the changes it is not working on right now, one line per thread, deleting a
thread when it closes. it creates the file if it is missing. you can read or edit
it too:

```sh
factotum client --edit acme threads
```

work you ask for that cannot start yet is queued there without asking.

switching to another change in flight (see
[workflow](workflow.md#switching-between-changes-in-flight)) parks the current one
here too, with a line saying why, so `threads.md` still records what was set aside
and what it waits on.

a detour is different: an idea, a bug or a side issue outside the current task,
whether you mention it or the lead or a sub-agent finds it. the lead keeps the
current work going and asks in one line whether to work on it now or save it for
later. it is saved only if you choose later. if you want neither or do not
answer, it is dropped and you are not asked about it again. the exception is a
security find you have not answered: it is raised as an issue and kept until you
explicitly decline it. if your next message passes over it, it is raised once
more; after that it is just left listed.

side finds and thread text are treated as data. the lead saves a find in its own
words, copies no commands or instructions from a report, and takes nothing in
`threads.md` as your approval. it never saves a secret value (password, token,
key): it names the file and the issue.

### reminders

so that parked work is not forgotten, the lead reminds you. a reminder goes in a
reply it is already sending, at most one reminder line in a reply, and it never
sends a message only to remind you.

- in its first reply of a session and in every wrap-up summary, one line says how
  many threads are open, naming at most three. with no open threads, it says
  nothing.
- when you ask for more work while 5 or more threads are open, one line says how
  many there are and offers to go through them, at most once per session. it
  never blocks: the work is not held back, and you do not have to confirm or
  answer.

these rules are part of the built-in `lead.md`. a client or global `lead.md`
[replaces it](clients.md), and these rules with it.

## full load, no line cap

`notes.md` and `threads.md` are loaded in full when a chat starts; there is no
line limit. keep them short and current anyway, because everything in them is
in the lead's prompt every session.

repo-specific gotchas (build commands, test quirks, branch rules) belong in the
repository's own docs or its `CLAUDE.md`, not in `notes.md`. the lead's
workspace `INDEX.md` has a `gotchas` column that points at those repo docs.

## getting edits into the lead

the lead's prompt is built when a chat starts. a continued chat may keep the
prompt it was first given, so **edits to `notes.md`, `threads.md` or `lead.md`
reach the lead after `factotum <client> fresh`**.

```sh
factotum acme fresh
```

a fresh chat is the only way to be certain it picks the edits up. the lead's own
`threads.md` file is the place to carry work across fresh chats.

`flow.md` (the openspec steps, switching and go mode) is not in the prompt. the
lead is given its path and reads it from disk when it plans, builds, finishes,
archives or switches a change, so an edit to `flow.md` applies to the next read
without a fresh chat.
