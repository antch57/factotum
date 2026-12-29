# Install and update

Ways to install Factotum, keep it current, and remove it.

## Choose an installation mode

| Mode | Install with | You get |
|---|---|---|
| Homebrew (recommended) | `brew install <owner>/tap/factotum` | `factotum` and the short alias `fct`, from the latest release |
| Source clone | Clone the repository and run `./install.sh` | `factotum` linked into `~/bin` (no `fct`) |
| Plugin | Through the harness's plugin system (see [the plugin guide](guides/plugin.md)) | The skill and the blocked-owners hook only; no launcher |

## Homebrew

```sh
brew install <owner>/tap/factotum
brew upgrade <owner>/tap/factotum     # later, to move to a new release
```

The formula installs the released archive and links `factotum` and `fct` onto
your `PATH`. It depends on `gh`, `git` and `python`, and on macOS. Once the tap
is tapped, `brew install fct` also works, because the tap carries an alias.

The harness CLI is a separate install. After an upgrade, relaunch your sessions.

## Source clone

Install your harness CLI first, then:

```sh
git clone https://github.com/<owner>/<repo>.git ~/code/factotum
cd ~/code/factotum
./install.sh
```

The installer:

- checks for Python 3, Git and the GitHub CLI (`gh`) and installs any missing
  one with Homebrew (it needs Homebrew itself);
- notes whether the harness CLI is on your `PATH`;
- links the `factotum` launcher into `~/bin`, refusing to replace a different
  file already there;
- never touches client folders, workspaces or credentials.

It is safe to run again. Options:

| Option | Effect |
|---|---|
| `--check` | Report what is missing without changing anything. |
| `--prefix DIR` | Put the link in `DIR` instead of `~/bin`. |
| `-h`, `--help` | Show usage. |

If your shell cannot find `factotum`, add the link's folder to your `PATH`:

```sh
export PATH="$HOME/bin:$PATH"
```

Add that line to `~/.zprofile` to keep it.

!!! note "A checkout has no `fct`"
    `fct` is created by the Homebrew formula only. On a checkout install,
    add your own alias if you want it: `alias fct=factotum`.

## Update

| Installed with | Update with |
|---|---|
| Homebrew | `brew upgrade <owner>/tap/factotum` |
| Source clone | `git pull` in the checkout |

Nothing updates itself, and nothing runs in the background.

## Uninstall

```sh
brew uninstall factotum        # Homebrew
bash uninstall.sh              # source clone: removes only the launcher link
```

Neither removes `~/.factotum/`, your client folders or your workspaces. Delete
those yourself when you are sure; they hold your notes and settings.

## Check your install

```sh
factotum --version      # prints "Factotum <version>"
factotum --help
factotum                # lists your clients
```

## Plugin install

The repository can also be used as a plugin. See [Use as a plugin](guides/plugin.md)
for what that does and does not load. The Homebrew or source install is the
recommended way to run Factotum, because only it gives you the launcher and
client folders.
