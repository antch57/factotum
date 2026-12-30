# what is factotum

**one command starts your AI lead agent, set up for the client you are working for.**

factotum loads one client's settings and starts an agent harness in that
client's workspace, in your own terminal. the agent it starts is a lead: it
plans the work, hands each piece to a focused sub-agent group (design, planner,
build, review, research, security, docs and triage), and brings you one short readout
instead of a pile of raw agent chatter.

## the problem

if you work for more than one client, one project or one employer, a single
agent setup does not fit. each of them has:

- its own **connectors** (a jira here, a datadog there) and tokens that must not mix;
- its own **rules and voice**: how formal the agent should be, which commit style to use;
- its own **github owners to keep away from**, so an agent working for one client
  never reads or pushes to another client's repositories;
- its own **standing facts and open threads**, which you keep re-explaining.

editing one global config every time you change hats is slow, and one slip
puts the wrong token or the wrong repository in front of an agent.

## the answer

a **client** is a folder. everything that differs for that client lives in
`~/.factotum/clients/<client>/`, layered over one global folder,
`~/.factotum/`. one command loads the right folder:

```sh
factotum acme        # or the short form: fct acme
```

each launch reads only that client's folder plus the global files, so
switching clients is quit and relaunch. nothing leaks from one to the next.

## try it in 60 seconds

```sh
brew install antch57/tap/factotum      # also installs the short alias fct
factotum client --new acme             # four quick questions, all skippable
fct acme                               # the lead starts in acme's workspace
```

then ask for something in plain words:

> add a `--json` flag to the export command in the acme-api repo.

the lead sends the design group to plan it, asks you to approve the proposal,
and only then lets the build group start. nothing is pushed until you say yes.

!!! tip "what you need"
    macos, python 3, git, and a supported harness CLI. [harnesses](supported-harnesses.md)
    says claude code is the only supported harness. the full list is in
    [getting started](getting-started.md).

## next steps

- [getting started](getting-started.md): install it and make your first client.
- [concepts](concepts/clients.md): how the pieces fit.
- [switching clients](switching.md): two clients side by side.
- [guides](guides/connectors.md): add a connector, a role or a voice.
- [reference](reference/commands.md): look up a command, a setting or a file.
- [FAQ](faq.md): fix something that is not working.
