# Proposal

## Why

A new chat starts with no map of the client's workspace, so the lead looks around again to find
projects, repos and docs. Some workspaces have a hand-made `INDEX.md`; nothing creates or keeps one.

## What Changes

- A launch creates a starter `INDEX.md` in the workspace when there is none. An existing file is never
  changed.
- The lead reads it at the start of a session, fills it in and keeps it current.

## Capabilities

### New Capabilities

- `workspace-index`: how the workspace map is created and used.
