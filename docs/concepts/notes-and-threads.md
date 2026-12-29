# Notes and threads

Two small files give the lead a memory that survives between chats. Both live
in the client folder and are read when the lead starts.

| File | Who writes it | Holds |
|---|---|---|
| `notes.md` | You | Standing facts and lessons about this client |
| `threads.md` | The lead | Open threads: work queued or waiting, one line each |

## `notes.md`

Write down what you would otherwise repeat every session.

```md
# acme notes

- Uses Jira; tickets are ACME-123. Ask before creating or closing one.
- The main repo is acme-api; deploys are manual and always need my yes.
- Prefer small pull requests; one change at a time.
```

`factotum client --new acme` seeds it from the "few facts" question. Edit it
any time:

```sh
factotum client --edit acme notes
```

The lead may suggest a line to add when something should stick; it adds it only
after you agree.

## `threads.md`

The lead keeps this file. It reads it at the start of every session and
parks the changes it is not working on right now, one line per thread, deleting a
thread when it closes. You can read or edit it too:

```sh
factotum client --edit acme threads
```

## The 40-line cap

Only the first **40 lines** of each file are loaded. If a file is longer, the
lead is told it was cut and asked to trim it. Keep both files short and
current.

## Getting edits into the lead

The lead's prompt is built when a chat starts. A continued chat may keep the
prompt it was first given, so **edits to `notes.md`, `threads.md` or `lead.md`
reach the lead after `factotum <client> fresh`**.

```sh
factotum acme fresh
```

A fresh chat is the only way to be certain it picks the edits up. The lead's own
`threads.md` file is the place to carry work across fresh chats.
