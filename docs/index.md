# Factotum

**One command starts your AI lead agent, set up for the client you are working for.**

Factotum loads one client's settings and starts an agent harness in that
client's workspace, in your own terminal. The agent it starts is a lead: it
plans the work, hands each piece to a focused sub-agent group (design, build,
review, research, security, docs and triage), and brings you one short readout
instead of a pile of raw agent chatter.

## The problem

If you work for more than one client, one project or one employer, a single
agent setup does not fit. Each of them has:

- its own **connectors** (a Jira here, a Datadog there) and tokens that must not mix;
- its own **rules and voice**: how formal the agent should be, which commit style to use;
- its own **GitHub owners to keep away from**, so an agent working for one client
  never reads or pushes to another client's repositories;
- its own **standing facts and open threads**, which you keep re-explaining.

Editing one global config every time you change hats is slow, and one slip
puts the wrong token or the wrong repository in front of an agent.

## The answer

A **client** is a folder. Everything that differs for that client lives in
`~/.factotum/clients/<client>/`, layered over one global folder,
`~/.factotum/`. One command loads the right folder:

```sh
factotum acme        # or the short form: fct acme
```

Each launch reads only that client's folder plus the global files, so
switching clients is quit and relaunch. Nothing leaks from one to the next.

## Try it in 60 seconds

```sh
brew install antch57/tap/factotum      # also installs the short alias fct
factotum client --new acme             # four quick questions, all skippable
fct acme                               # the lead starts in acme's workspace
```

Then ask for something in plain words:

> Add a `--json` flag to the export command in the acme-api repo.

The lead sends the design group to plan it, asks you to approve the proposal,
and only then lets the build group start. Nothing is pushed until you say yes.

!!! tip "What you need"
    macOS, Python 3, Git, and a supported harness CLI. [Harnesses](harness.md)
    says which one is supported today. The full list is in
    [Getting started](getting-started.md).

## What you get

<div class="grid cards" markdown>

-   :material-folder:{ .lg .middle } **A client per folder**

    Settings, connectors, voice, notes and workspace for each client, with
    global defaults underneath. [Clients](concepts/clients.md)

-   :material-account-group:{ .lg .middle } **A lead and seven role groups**

    A chief-of-staff agent that delegates to design, build, review, research,
    security, docs and triage, each with its own default model.
    [Lead and roles](concepts/lead-and-roles.md)

-   :material-shield-lock:{ .lg .middle } **A hard deny for blocked owners**

    List the GitHub owners an agent must stay away from. Calls that name them
    are denied before they run. [Blocked owners](concepts/blocked-owners.md)

-   :material-hand-back-right:{ .lg .middle } **Nothing leaves without your yes**

    Pushes, Jira or Slack changes and cloud writes are refused to sub-agents,
    and the lead has to ask you. [The outward guard](concepts/outward-guard.md)

-   :material-clipboard-check:{ .lg .middle } **Plan first, ship on your yes**

    Changes are planned with OpenSpec and approved before any code is
    written. Pushes, pull requests and merges wait for you.
    [How work flows](concepts/workflow.md)

-   :material-notebook:{ .lg .middle } **Memory that stays put**

    `notes.md` holds the facts you want the lead to know. `threads.md` holds
    the open threads it keeps for you. [Notes and threads](concepts/notes-and-threads.md)

-   :material-puzzle:{ .lg .middle } **Harness agnostic by design**

    Factotum talks to the harness through one small entry. One harness works
    today; others are planned. [Harnesses](harness.md)

</div>

## Where to go next

| I want to... | Read |
|---|---|
| Install it and make my first client | [Getting started](getting-started.md) |
| Understand how the pieces fit | [Concepts](concepts/clients.md) |
| See two clients side by side | [Switching clients](switching.md) |
| Add a connector, a role or a voice | [Guides](guides/connectors.md) |
| Look up a command, a setting or a file | [Reference](reference/commands.md) |
| Fix something that is not working | [FAQ](faq.md) |
