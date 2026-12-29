---
hide:
  - navigation
  - toc
---

<div class="fct-hero" markdown>

![Factotum logo](assets/logo.svg){ .fct-logo }

# Factotum

One command starts your AI lead agent, set up for the client you are working for.

[Get started](getting-started.md){ .md-button .md-button--primary }
[Install](install.md){ .md-button }

</div>

<div class="grid cards fct-features" markdown>

-   :material-folder:{ .lg .middle } **A client per folder**

    Settings, connectors, voice, notes and workspace for each client, over
    global defaults.

    [Clients](concepts/clients.md)

-   :material-account-group:{ .lg .middle } **A lead and seven role groups**

    A chief-of-staff agent that delegates to design, build, review, research,
    security, docs and triage.

    [Lead and roles](concepts/lead-and-roles.md)

-   :material-shield-lock:{ .lg .middle } **Nothing leaves without your yes**

    Pushes and cloud writes are refused to sub-agents, and calls that name a
    blocked owner are denied.

    [The outward guard](concepts/outward-guard.md)

-   :material-clipboard-check:{ .lg .middle } **Plan first, ship on your yes**

    Changes are planned and approved before any code is written.

    [How work flows](concepts/workflow.md)

</div>

## How it works

<div class="fct-steps" markdown>

1. **Create a client.** `factotum client --new acme` asks four quick questions, all skippable.
2. **Launch it.** `fct acme` starts the lead in that client's workspace.
3. **Ask in plain words.** The lead delegates to the role groups and asks before anything leaves.

</div>

```sh
brew install antch57/tap/factotum      # also installs the short alias fct
factotum client --new acme             # four quick questions, all skippable
fct acme                               # the lead starts in acme's workspace
```
