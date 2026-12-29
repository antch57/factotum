# Getting started

From nothing to a running lead in a few minutes.

## What you need

| Need | Detail |
|---|---|
| macOS | The Homebrew formula and `install.sh` are macOS only. |
| Python 3 | Factotum uses only the standard library. |
| Git | Used by the blocked-owners check and by the agents. |
| A harness CLI | The supported one, at its minimum version; see [Harnesses](harness.md). Factotum checks the version at launch. |
| An editor | `client --edit` opens `$VISUAL`, else `$EDITOR`, else `vi`. |

## 1. Install

=== "Homebrew"

    ```sh
    brew install antch57/tap/factotum
    ```

    This installs `factotum` and its short alias `fct`.

=== "From a checkout"

    ```sh
    git clone https://github.com/antch57/factotum.git ~/code/factotum
    cd ~/code/factotum
    ./install.sh
    ```

    This links `factotum` only; there is no `fct` alias.

See [Install and update](install.md) for both routes, updating and removal.

Check it:

```sh
factotum --version
```

## 2. Make your first client

```sh
factotum client --new acme
```

You are asked four questions. Press Enter to skip any of them.

| Question | What it does |
|---|---|
| Workspace folder | Where the lead works. Default `~/factotum/acme`. |
| A few facts about this client | Becomes `notes.md`, which the lead reads at every start. |
| Copy the default personality and style to edit? | Copies `personality.md` and `style.md` so you can change them. |
| Add an empty MCP file? | Creates a `.mcp.json` ready for this client's connectors. |

It prints how to start the client and a reminder to keep secrets out of the
files. It never overwrites an existing client.

## 3. Launch

```sh
factotum acme
fct acme          # the same command, shorter
```

The lead starts in the client's workspace, continuing your last chat there when one exists.
Use `factotum acme fresh` for a brand-new chat.

!!! note "Quitting and switching"
    Quit the session the way you normally quit the harness, then run
    `factotum <other client>`. See [Switching clients](switching.md).

## 4. Ask for something

Talk to the lead in plain words. You only ever talk to the lead; it chooses the
group and keeps you posted.

> Look at the open issues in the acme-api repo and tell me which one to do first.

> Add a `--json` flag to the export command in the acme-api repo.

The first is research work and comes back as a readout. The second is a change,
so the lead asks the design group for a plan and stops for your approval. See
[How work flows](concepts/workflow.md).

## See what is in effect

```sh
factotum config acme
```

prints every setting, its value and where it came from. It is the first thing
to run when something looks ignored.

## Next steps

- [Clients](concepts/clients.md): what lives in a client folder.
- [Add a connector](guides/connectors.md) for the services you use.
- [Block GitHub owners](guides/blocked-owners.md) you must stay away from.
