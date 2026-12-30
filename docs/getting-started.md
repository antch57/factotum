# getting started

from nothing to a running lead in a few minutes.

## what you need

| need | detail |
|---|---|
| macos | the homebrew formula and `install.sh` are macos only. |
| python 3 | factotum uses only the standard library. |
| git | used by the blocked-owners check and by the agents. |
| a harness CLI | the supported one, at its minimum version; see [harnesses](supported-harnesses.md). factotum checks the version at launch. |
| an editor | `client --edit` opens `$VISUAL`, else `$EDITOR`, else `vi`. |

## 1. install

=== "homebrew"

    ```sh
    brew install antch57/tap/factotum
    ```

    this installs `factotum` and its short alias `fct`.

=== "from a checkout"

    ```sh
    git clone https://github.com/antch57/factotum.git ~/code/factotum
    cd ~/code/factotum
    ./install.sh
    ```

    this links `factotum` only; there is no `fct` alias.

see [install and update](install.md) for both routes, updating and removal.

check it:

```sh
factotum --version
```

then run the setup check once. it reports the two plugins factotum relies on and the
`openspec` CLI, and offers to install what is missing:

```sh
factotum setup
```

see [commands](reference/commands.md#setup) for what it runs.

## 2. make your first client

```sh
factotum client --new acme
```

you are asked four questions. press enter to skip any of them.

| question | what it does |
|---|---|
| workspace folder | where the lead works. default `~/factotum/acme`. |
| a few facts about this client | becomes `notes.md`, which the lead reads at every start. |
| copy the default personality and style to edit? | copies `personality.md` and `style.md` so you can change them. |
| add an empty MCP file? | creates a `.mcp.json` ready for this client's connectors. |

it prints how to start the client and a reminder to keep secrets out of the
files. it never overwrites an existing client.

## 3. launch

```sh
factotum acme
fct acme          # the same command, shorter
```

the lead starts in the client's workspace, continuing your last chat there when one exists.
use `factotum acme fresh` for a brand-new chat.

!!! note "quitting and switching"
    quit the session the way you normally quit the harness, then run
    `factotum <other client>`. see [switching clients](switching.md).

## 4. ask for something

talk to the lead in plain words. you only ever talk to the lead; it chooses the
group and keeps you posted.

> look at the open issues in the acme-api repo and tell me which one to do first.

> add a `--json` flag to the export command in the acme-api repo.

the first is research work and comes back as a readout. the second is a change,
so the lead asks the design group for a plan and stops for your approval. see
[how work flows](concepts/workflow.md).

## see what is in effect

```sh
factotum config acme
```

prints every setting, its value and where it came from. it is the first thing
to run when something looks ignored.

## next steps

- [clients](concepts/clients.md): what lives in a client folder.
- [add a connector](guides/connectors.md) for the services you use.
- [block github owners](guides/blocked-owners.md) you must stay away from.
