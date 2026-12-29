# notes and threads

two small files give the lead a memory that survives between chats. both live
in the client folder and are read when the lead starts.

| file | who writes it | holds |
|---|---|---|
| `notes.md` | you | standing facts and lessons about this client |
| `threads.md` | the lead | open threads: work queued or waiting, one line each |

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
thread when it closes. you can read or edit it too:

```sh
factotum client --edit acme threads
```

## the 40-line cap

only the first **40 lines** of each file are loaded. if a file is longer, the
lead is told it was cut and asked to trim it. keep both files short and
current.

## getting edits into the lead

the lead's prompt is built when a chat starts. a continued chat may keep the
prompt it was first given, so **edits to `notes.md`, `threads.md` or `lead.md`
reach the lead after `factotum <client> fresh`**.

```sh
factotum acme fresh
```

a fresh chat is the only way to be certain it picks the edits up. the lead's own
`threads.md` file is the place to carry work across fresh chats.
