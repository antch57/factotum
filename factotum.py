#!/usr/bin/env python3
"""Factotum: coordinate Claude Code and focused sub-agent groups.

Usage:
  factotum.py                                      List clients
  factotum.py [--harness <name>] <client> [fresh]  Start the lead in the client's workspace
  factotum.py [--harness <name>] config <client>   Every setting, its value and source
  factotum.py setup                                Check the relied-on plugins and openspec; install plugins (asks)
  factotum.py client --new <name> | --edit <name> [file] | --delete <name> | --list
  factotum.py hook <client> | hook-auto           PreToolUse owner deny (reads the payload on stdin)
  factotum.py --help | --version

Settings live in two files, the only locations:
  ~/.factotum/factotum.settings.json                  global
  ~/.factotum/clients/<client>/factotum.settings.json one client (wins over global)
"""
import hashlib
import json
import os
import re
import shlex
import select
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from urllib.parse import unquote

NAME = "factotum"
SETTINGS_FILE = NAME + ".settings.json"
NOTE_LINES = 40
MIN_CLAUDE = (2, 1, 295)
PROBE_WAIT = 20
PROBE_POLL = 2
PROBE_LIMIT = 25
CONNECTOR_NAME_MAX = 24
STATE_WORDS = {"connected": "ok", "needs-auth": "reauth", "failed": "not connected"}
RESERVED = {"client", "config", "connector-state", "fresh", "hook", "hook-auto", "help", "setup", "version"}
CLIENT_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
BAR_MOD = Path(__file__).resolve().parent / "mods" / "factotum-bar"
KEYS = ("harness", "workspaces", "workspace", "model", "models", "plugins", "blocked_owners", "status_line", "bar")
STRING_KEYS = ("harness", "workspaces", "workspace", "model")
MODEL_NAME = re.compile(r"^[A-Za-z0-9._:\[\]-]+$")
PROTECTED = "Factotum settings are changed by the user in their own terminal (factotum client --edit), not by the agent"
WARNED = set()
GLOBAL_ONLY = {"workspaces"}
CLIENT_ONLY = {"workspace"}
RELIED_PLUGINS = {
    "superpowers@claude-plugins-official": ("anthropics/claude-plugins-official", ("design", "build", "review")),
    "sharp-edges@trailofbits": ("trailofbits/skills", ("security",))}
OPENSPEC_INSTALL = "npm install -g @fission-ai/openspec@latest"
DEFAULT_MODELS = {"design": "opus", "build": "sonnet", "review": "sonnet", "security": "sonnet",
                  "docs": "haiku", "triage": "haiku", "research": "sonnet"}
COMPACT_WINDOW = "150k"


class SettingsError(Exception):
    """A settings problem that stops the command with one stderr line."""


def package_version():
    """Return the version from the root VERSION file (the Homebrew copy keeps it)."""
    return Path(__file__).with_name("VERSION").read_text().strip()


def home_dir():
    """The folder holding global settings and client folders."""
    return Path.home() / ("." + NAME)


def warn_once(message):
    """Print a warning to stderr once per run."""
    if message not in WARNED:
        WARNED.add(message)
        print(message, file=sys.stderr)


def write_private(path, text):
    """Write a file only its owner can read (mode 0600)."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as handle:
        handle.write(text)
    os.chmod(path, 0o600)


def private_dir(path):
    """Create a folder and any missing parents under the Factotum home with mode 0700."""
    base = home_dir()
    for folder in reversed([path, *path.parents]):
        if (folder == base or base in folder.parents) and not folder.exists():
            folder.mkdir(mode=0o700)


def load_settings(path, scope):
    """Read one settings file ({} when missing), warning about keys it may not set."""
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as err:
        raise SettingsError("%s: cannot read settings: %s" % (path, err))
    if not isinstance(data, dict):
        raise SettingsError("%s: settings must be a JSON object" % path)
    for key in list(data):
        if key not in KEYS:
            warn_once("warning: %s: ignoring unknown key %s" % (path, key))
        elif (scope == "client" and key in GLOBAL_ONLY) or (scope == "global" and key in CLIENT_ONLY):
            warn_once("warning: %s: ignoring %s, it is read from the %s file only"
                      % (path, key, "global" if key in GLOBAL_ONLY else "client"))
        else:
            continue
        del data[key]
    for key in ("models", "plugins"):
        if key in data and not isinstance(data[key], dict):
            raise SettingsError("%s: %s must be a JSON object" % (path, key))
    for key in STRING_KEYS:
        if key in data and not isinstance(data[key], str):
            raise SettingsError("%s: %s must be a string" % (path, key))
    for key in ("status_line", "bar"):
        if key in data and not isinstance(data[key], bool):
            raise SettingsError("%s: %s must be true or false" % (path, key))
    owners = data.get("blocked_owners", [])
    if not isinstance(owners, str) and not (isinstance(owners, list) and all(isinstance(o, str) for o in owners)):
        raise SettingsError("%s: blocked_owners must be a string or a list of strings" % path)
    return data


def resolve(client, harness_flag=None):
    """Merge built-in, global and client settings into rows of (key, value, source)."""
    base = home_dir()
    layers = [("global", load_settings(base / SETTINGS_FILE, "global")),
              (client, load_settings(base / "clients" / client / SETTINGS_FILE, "client"))]

    def nearest(key, default):
        value, source = default, "built-in"
        for name, data in layers:
            if key in data:
                value, source = data[key], name
        return value, source

    harness, source = nearest("harness", "claude")
    if harness_flag is not None:
        harness, source = harness_flag, "--harness"
    if harness not in HARNESSES:
        raise SettingsError("invalid harness %s from %s: expected claude" % (harness, source))
    rows = [("harness", harness, source)]
    workspaces, source = nearest("workspaces", "~/" + NAME)
    rows.append(("workspaces", workspaces, source))
    default = str(Path(workspaces) / client)
    rows.append(("workspace",) + nearest("workspace", default))
    rows.append(("model",) + nearest("model", "sonnet"))
    rows.append(("status_line",) + nearest("status_line", True))
    rows.append(("bar",) + nearest("bar", True))
    plugin_defaults = dict({"*": False}, **{key: False for key in RELIED_PLUGINS})
    for key, builtin in (("models", DEFAULT_MODELS), ("plugins", plugin_defaults)):
        merged = {name: (value, "built-in") for name, value in builtin.items()}
        for name, data in layers:
            merged.update({entry: (value, name) for entry, value in data.get(key, {}).items()})
        rows += [("%s.%s" % (key, entry), value, source) for entry, (value, source) in merged.items()]
    owners, sources = [], []
    for name, data in layers:
        listed = data.get("blocked_owners", [])
        listed = [listed] if isinstance(listed, str) else list(listed)
        owners += [o for o in listed if o not in owners]
        if listed:
            sources.append(name)
    rows.append(("blocked_owners", owners, ", ".join(sources) or "built-in"))
    return rows


def resolve_markdown(client, name, builtin):
    """Return the client's copy of a markdown file, else the global one, else the built-in (or None)."""
    base = home_dir()
    for path in (base / "clients" / client / name, base / name, Path(__file__).parent / builtin):
        if path.is_file():
            return path
    return None


def lead_prompt(client):
    """Build the lead prompt: lead, style, personality, then notes and threads when present."""
    parts = []
    for name, builtin in (("lead.md", "lead.md"), ("style.md", "styles/conventional.md"),
                          ("personality.md", "personalities/default.md")):
        path = resolve_markdown(client, name, builtin)
        if path:
            parts.append(path.read_text().rstrip())
    for name in ("notes.md", "threads.md"):
        path = home_dir() / "clients" / client / name
        if not path.is_file():
            continue
        lines = path.read_text().splitlines()
        text = "\n".join(lines[:NOTE_LINES])
        if len(lines) > NOTE_LINES:
            text += "\n(%s was cut at %d lines; trim it.)" % (name, NOTE_LINES)
        parts.append("## %s\n%s" % (path, text))
    return "\n\n".join(parts) + "\n"


def read_frontmatter(text):
    """Split a role file into ({key: value} from its --- header, body)."""
    meta, body = {}, text
    if text.startswith("---\n") and "\n---\n" in text[4:]:
        head, body = text[4:].split("\n---\n", 1)
        for line in head.splitlines():
            key, _, value = line.partition(":")
            if key.strip():
                meta[key.strip()] = value.strip()
    return meta, body


def plugin_install_path(plugin):
    """Where an installed plugin lives under ~/.claude/plugins, or None."""
    claude = Path.home() / ".claude" / "plugins"
    try:
        entries = json.loads((claude / "installed_plugins.json").read_text()).get("plugins", {})
    except (OSError, ValueError, AttributeError):
        entries = {}
    for key, versions in sorted(entries.items()):
        if key.partition("@")[0] == plugin:
            for entry in versions if isinstance(versions, list) else []:
                if isinstance(entry, dict) and entry.get("installPath") and Path(entry["installPath"]).is_dir():
                    return Path(entry["installPath"])
    found = sorted(claude.glob("cache/*/%s/*/" % plugin))
    return found[-1] if found else None


SKILL_REF = re.compile(r"\{skill:(\w[\w.-]*):(\w[\w.-]*)(?:@sha256-([0-9a-f]{64}))?\}")


def skill_digest(folder):
    """SHA-256 over every file under a skill folder (path, length, bytes); None if it holds a non-regular entry."""
    folder = Path(folder)
    digest = hashlib.sha256()
    try:
        entries = sorted(folder.rglob("*"), key=lambda p: p.relative_to(folder).as_posix())
        for entry in entries:
            if entry.is_symlink() or not (entry.is_file() or entry.is_dir()):
                return None
            if entry.is_dir():
                continue
            data = entry.read_bytes()
            digest.update(b"%s\0%d\0" % (entry.relative_to(folder).as_posix().encode("utf-8", "surrogateescape"), len(data)))
            digest.update(data)
    except (OSError, ValueError):
        return None
    return digest.hexdigest()


def render_skill_refs(text):
    """Turn {skill:<plugin>:<skill>[@sha256-<digest>]} into an instruction to read that skill's SKILL.md from disk."""
    relied = {key.partition("@")[0] for key in RELIED_PLUGINS}

    def one(match):
        plugin, skill, pin = match.groups()
        root = plugin_install_path(plugin)
        path = root / "skills" / skill / "SKILL.md" if root else None
        if path and path.is_file():
            if pin and skill_digest(path.parent) != pin:
                return ("the %s `%s` skill (installed copy is not the reviewed version, expected sha256 `%s`: "
                        "do not read or use it; say so in your report and follow the rest of this brief)"
                        % (plugin, skill, pin[:12]))
            return ("the %s `%s` skill: read `%s` and follow it "
                    "(files it mentions sit next to it)" % (plugin, skill, path))
        hint = "the user can install it with `factotum setup`; " if plugin in relied else ""
        return ("the %s `%s` skill (not available here: %ssay so in your report and "
                "follow the rest of this brief)" % (plugin, skill, hint))
    return SKILL_REF.sub(one, text)


def builtin_pins():
    """Every {skill:<plugin>:<skill>@sha256-<pin>} in the built-in roles, as {(plugin, skill): pin}."""
    pins = {}
    for path in sorted((Path(__file__).parent / "sub_agents").glob("*.md")):
        for plugin, skill, pin in SKILL_REF.findall(path.read_text()):
            if pin:
                pins[(plugin, skill)] = pin
    return pins


def agents_json(client):
    """Build the --agents JSON: one agent per role file (client, global, built-in layers)."""
    base = home_dir()
    names = {p.stem for d in (Path(__file__).parent / "sub_agents", base / "roles",
                              base / "clients" / client / "roles") if d.is_dir()
             for p in d.glob("*.md")} - {"RULES"}
    models = {key[len("models."):]: value for key, value, source in resolve(client)
              if key.startswith("models.") and source != "built-in"}
    shared = []
    for name, builtin in (("RULES.md", "sub_agents/RULES.md"), ("style.md", "styles/conventional.md"),
                          ("personality.md", "personalities/default.md")):
        path = resolve_markdown(client, name, builtin)
        if path:
            shared.append(path.read_text().rstrip().replace("{client}", client))
    agents = {}
    for role in sorted(names):
        path = resolve_markdown(client, "roles/%s.md" % role, "sub_agents/%s.md" % role)
        meta, body = read_frontmatter(path.read_text())
        agent = {"description": meta.get("description", role),
                 "prompt": render_skill_refs("\n\n".join([body.strip()] + shared)) + "\n"}
        model = models.get(role) or meta.get("model") or DEFAULT_MODELS.get(role)
        if model:
            agent["model"] = model
        for key in ("tools", "disallowedTools"):
            if meta.get(key):
                agent[key] = [t.strip() for t in meta[key].split(",") if t.strip()]
        agents[role] = agent
    return json.dumps(agents)


def factotum_script(path=None):
    """The factotum.py path to write into hooks: Homebrew's version-free opt path (any formula) when it resolves to the same file."""
    resolved = Path(path or __file__).resolve()
    parts = resolved.parts
    for i in range(len(parts) - 3):
        if parts[i] == "Cellar":
            stable = Path(*parts[:i]) / "opt" / parts[i + 1] / Path(*parts[i + 3:])
            try:
                if stable.resolve() == resolved and stable.exists():
                    return stable
            except OSError:
                pass
            break
    return resolved


def installed_plugins():
    """Every plugin key this machine knows about, as name@marketplace."""
    root = Path.home() / ".claude" / "plugins"
    keys = set()
    try:
        data = json.loads((root / "installed_plugins.json").read_text())
        keys |= set(data.get("plugins", data))
    except (OSError, ValueError, AttributeError):
        pass
    for folder in root.glob("cache/*/*"):
        if folder.is_dir():
            keys.add("%s@%s" % (folder.name, folder.parent.name))
    return keys


def user_status_line():
    """Does the user's own Claude settings file set a statusLine object?"""
    try:
        data = json.loads((Path.home() / ".claude" / "settings.json").read_text())
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and isinstance(data.get("statusLine"), dict)


def compact_window_chosen(client):
    """Does the client's or the user's own Claude settings file choose an auto-compact window?"""
    for folder in (home_dir() / "clients" / client, Path.home()):
        try:
            data = json.loads((folder / ".claude" / "settings.json").read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        models = data.get("modelSettings")  # /autocompact saves its size here, per model
        entries = [data] + (list(models.values()) if isinstance(models, dict) else [])
        if any(isinstance(entry, dict) and entry.get("autoCompactWindow") is not None for entry in entries):
            return True
    return False


def chat_dir_name(path):
    """How Claude Code names a folder's chat history: every non-alphanumeric becomes '-'."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def has_chat(workspace):
    """Does Claude have a saved chat for this workspace folder?"""
    folder = Path.home() / ".claude" / "projects" / chat_dir_name(Path(workspace).resolve())
    return any(folder.glob("*.jsonl"))


def is_factotum_hook_group(group):
    """Is this hook group one that runs factotum.py (or the older agentdeck.py) hook?"""
    return isinstance(group, dict) and any(
        isinstance(h, dict) and re.search(r"(?:factotum|agentdeck)\.py'?\s(?:.*\s)?hook\b", str(h.get("command", "")))
        for h in group.get("hooks") or [])


def write_launch_settings(client):
    """Write state/claude-settings.json: the client's Claude settings plus Factotum's hook, plugins and status line."""
    folder = home_dir() / "clients" / client
    base = folder / ".claude" / "settings.json"
    try:
        data = json.loads(base.read_text()) if base.is_file() else {}
    except (OSError, ValueError) as err:
        raise SettingsError("%s: cannot read Claude settings: %s" % (base, err))
    if not isinstance(data, dict):
        raise SettingsError("%s: Claude settings must be a JSON object" % base)
    existing = data.get("hooks", {})
    if not isinstance(existing, dict) or not all(isinstance(g, list) for g in existing.values()):
        raise SettingsError("%s: hooks must map each event to a list" % base)
    hooks = {event: [g for g in groups if not is_factotum_hook_group(g)] for event, groups in existing.items()}
    command = "python3 %s hook %s" % (shlex.quote(str(factotum_script())), client)
    hooks["PreToolUse"] = hooks.get("PreToolUse", []) + [{"matcher": "*", "hooks": [
        {"type": "command", "command": command, "timeout": 5, "onFailure": "block"}]}]
    data["hooks"] = {event: groups for event, groups in hooks.items() if groups}
    own = data.get("enabledPlugins")
    own = own if isinstance(own, dict) else {}
    plugins = {key[len("plugins."):]: value for key, value, source in resolve(client)
               if key.startswith("plugins.") and not (source == "built-in" and key[len("plugins."):] in own)}
    star = plugins.pop("*", None)
    enabled = {key: star for key in installed_plugins()} if star is not None else {}
    enabled.update(own)
    enabled.update(plugins)
    if enabled:
        data["enabledPlugins"] = dict(sorted(enabled.items()))
    data.pop("disableAllHooks", None)
    if not isinstance(data.get("statusLine"), dict) and next(v for k, v, _ in resolve(client) if k == "status_line"):
        if user_status_line():
            warn_once("note: keeping your Claude Code status line; factotum: %s is not shown" % client)
        else:
            data["statusLine"] = {"type": "command", "command": "printf '%s\\n' " + shlex.quote("factotum: " + client)}
    permissions = data.get("permissions") or {}
    if not isinstance(permissions, dict) or not isinstance(permissions.get("deny") or [], list):
        raise SettingsError("%s: permissions must be an object with a deny list" % base)
    if permissions.get("defaultMode") == "bypassPermissions":
        del permissions["defaultMode"]
    pattern = "/%s/**/%s" % (home_dir(), SETTINGS_FILE)
    deny = list(permissions.get("deny") or [])
    deny += [rule for rule in ("Edit(%s)" % pattern, "Write(%s)" % pattern) if rule not in deny]
    data["permissions"] = dict(permissions, deny=deny)
    out = folder / "state" / "claude-settings.json"
    private_dir(out.parent)
    write_private(out, json.dumps(data, indent=2) + "\n")
    return out


def check_claude_version():
    """Refuse a Claude Code older than MIN_CLAUDE; an unreadable version only warns."""
    minimum = ".".join(map(str, MIN_CLAUDE))
    try:
        done = subprocess.run(["claude", "--version"], capture_output=True, text=True, timeout=30)
    except FileNotFoundError:
        raise SettingsError("claude was not found on PATH: install Claude Code %s or later" % minimum)
    except (OSError, subprocess.SubprocessError):
        done = None
    found = re.search(r"(\d+)\.(\d+)\.(\d+)", done.stdout) if done and done.returncode == 0 else None
    if not found:
        print("warning: could not read the Claude Code version; Factotum needs %s or later" % minimum,
              file=sys.stderr)
    elif tuple(map(int, found.groups())) < MIN_CLAUDE:
        raise SettingsError("Claude Code %s is too old: Factotum needs %s or later (the hook's onFailure block)"
                            % (found.group(0), minimum))


def mcp_files(client):
    """The connector files that exist: the global one, then the client's."""
    paths = (home_dir() / ".mcp.json", home_dir() / "clients" / client / ".mcp.json")
    return [p for p in paths if p.is_file()]


def clean_connector(name):
    """A connector name that is safe to show: odd runs become one dash, cut short."""
    return re.sub(r"[^A-Za-z0-9._-]+", "-", str(name)).strip("-")[:CONNECTOR_NAME_MAX]


def bar_names(client):
    """The cleaned connector names for the client, in file order, without repeats; bad files add none."""
    names = []
    for path in mcp_files(client):
        try:
            servers = json.loads(path.read_text()).get("mcpServers")
        except (OSError, ValueError, AttributeError):
            continue
        if not isinstance(servers, dict):
            continue
        for key in servers:
            name = clean_connector(key)
            if name and name not in names:
                names.append(name)
    return names


def probe_states(client):
    """Ask a quiet claude for the connectors' status; return {cleaned name: word}."""
    files = mcp_files(client)
    if not files:
        return {}
    argv = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
            "--strict-mcp-config", "--no-session-persistence", "--settings", '{"disableAllHooks": true}',
            "--mcp-config"] + [str(p) for p in files]
    proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    cutoff = threading.Timer(PROBE_LIMIT, proc.kill)
    cutoff.start()
    servers = []
    try:
        def send(request_id, subtype):
            line = {"type": "control_request", "request_id": request_id, "request": {"subtype": subtype}}
            proc.stdin.write((json.dumps(line) + "\n").encode())
            proc.stdin.flush()

        send("r0", "initialize")
        fd, pending, end = proc.stdout.fileno(), b"", time.monotonic() + min(PROBE_WAIT, PROBE_LIMIT)
        turn = 0
        while time.monotonic() < end:
            turn += 1
            send("r%d" % turn, "mcp_status")
            answered, until = False, min(end, time.monotonic() + PROBE_POLL)
            while not answered and time.monotonic() < until:
                if not select.select([fd], [], [], max(0, until - time.monotonic()))[0]:
                    break
                chunk = os.read(fd, 65536)
                if not chunk:
                    return {}
                pending += chunk
                while b"\n" in pending:
                    raw, pending = pending.split(b"\n", 1)
                    try:
                        reply = json.loads(raw).get("response", {})
                    except (ValueError, AttributeError):
                        continue
                    found = (reply.get("response") or {}).get("mcpServers") if isinstance(reply, dict) else None
                    if isinstance(found, list):
                        servers, answered = found, True
            if answered and not any(s.get("status") == "pending" for s in servers):
                break
            if answered:
                time.sleep(max(0, min(until, end) - time.monotonic()))
    finally:
        cutoff.cancel()
        proc.kill()
        proc.wait()
        proc.stdin.close()
        proc.stdout.close()
    states = {}
    for server in servers:
        word = STATE_WORDS.get(server.get("status"))
        name = clean_connector(server.get("name", ""))
        if word and name:
            states[name] = word
    return states


def connector_state(client):
    """Print the connector states as one JSON object ({} on any failure); always exit 0."""
    try:
        states = probe_states(client)
    except Exception:
        states = {}
    print(json.dumps(states))
    return 0


def claude_launch(client, fresh=False):
    """Write the launch settings and return (argv, workspace folder) for the lead."""
    settings = {key: value for key, value, _ in resolve(client)}
    workspace = Path(str(settings["workspace"])).expanduser()
    argv = ["claude"]
    model = settings.get("model")
    if model and not MODEL_NAME.match(model):
        raise SettingsError("invalid model %r: use letters, digits and . _ : [ ] - only" % model)
    if not fresh and has_chat(workspace):
        argv.append("--continue")
    if model:
        argv.append("--model=" + model)
    if not compact_window_chosen(client):  # the flag would beat the user's saved size
        argv += ["--autocompact", COMPACT_WINDOW]
    argv += ["--agents", agents_json(client), "--settings", str(write_launch_settings(client))]
    mcp = mcp_files(client)
    if mcp:
        argv += ["--mcp-config"] + [str(p) for p in mcp]
    if settings.get("bar") is True and BAR_MOD.is_dir():
        argv += ["--plugin-dir", str(BAR_MOD)]
    argv += ["--append-system-prompt", lead_prompt(client)]
    return argv, str(workspace)


HARNESSES = {"claude": (claude_launch, check_claude_version)}


def lead_command(client, fresh=False, harness=None):
    """Build the lead's command for the client's harness; return (argv, workspace folder)."""
    name = {key: value for key, value, _ in resolve(client, harness)}["harness"]
    return HARNESSES[name][0](client, fresh)


def list_clients():
    """Print every client folder, one per line."""
    root = home_dir() / "clients"
    names = sorted(p.name for p in root.iterdir() if p.is_dir()) if root.is_dir() else []
    for name in names:
        print(name)
    if not names:
        print("No clients yet. Create one with: %s client --new <client>" % NAME, file=sys.stderr)
    return 0


EDIT_FILES = {"settings": (SETTINGS_FILE, None), "notes": ("notes.md", None), "threads": ("threads.md", None),
              "lead": ("lead.md", "lead.md"), "personality": ("personality.md", "personalities/default.md"),
              "style": ("style.md", "styles/conventional.md"), "mcp": (".mcp.json", None)}
EMPTY_FILES = {SETTINGS_FILE: "{}\n", ".mcp.json": '{"mcpServers": {}}\n'}


def client_folder(name):
    """Return the client's folder path after checking the name; raise ValueError when it is unsafe."""
    if not CLIENT_NAME.match(name) or name in RESERVED:
        raise ValueError("invalid client name '%s'" % name)
    root = home_dir() / "clients"
    folder = root / name
    if folder.is_symlink() or (folder.exists() and folder.resolve().parent != root.resolve()):
        raise ValueError("%s is a symlink or outside %s" % (folder, root))
    return folder


def ask(question, default=""):
    """Prompt on stdout and return the stripped answer (default on Enter or end of input)."""
    try:
        answer = input("%s%s: " % (question, " [%s]" % default if default else "")).strip()
    except EOFError:
        answer = ""
    return answer or default


def new_client(name):
    """Create a client folder from four skippable questions, never overwriting."""
    folder = client_folder(name)
    if folder.exists():
        print("Client '%s' already exists: %s" % (name, folder), file=sys.stderr)
        return 1
    default = {key: value for key, value, _ in resolve(name)}["workspace"]
    workspace = ask("Workspace folder", default)
    note = ask("A few facts about this client (one line, Enter to skip)")
    personality = ask("Copy the default personality and style to edit? [y/N]").lower().startswith("y")
    mcp = ask("Add an empty MCP file? [y/N]").lower().startswith("y")
    private_dir(folder)
    write_private(folder / SETTINGS_FILE, json.dumps({} if workspace == default else {"workspace": workspace}) + "\n")
    if note:
        write_private(folder / "notes.md", "# %s notes\n\n%s\n" % (name, note))
    if personality:
        for file, builtin in (("personality.md", "personalities/default.md"), ("style.md", "styles/conventional.md")):
            source = resolve_markdown(name, file, builtin)
            if source:
                write_private(folder / file, source.read_text())
    if mcp:
        write_private(folder / ".mcp.json", EMPTY_FILES[".mcp.json"])
    print("\nCreated %s" % folder)
    print("Start it with: %s %s" % (NAME, name))
    print("To switch clients, quit the session and run: %s <other client>" % NAME)
    print("Keep secrets out of the files: use ${VAR} expansion in .mcp.json and never paste tokens.")
    print("Do not commit or sync ~/.%s." % NAME)
    return 0


def edit_client(name, which="settings"):
    """Open one client file in $VISUAL, $EDITOR or vi, creating it first when missing."""
    folder = client_folder(name)
    if which not in EDIT_FILES:
        raise ValueError("unknown file '%s': choose %s" % (which, ", ".join(EDIT_FILES)))
    if not folder.is_dir():
        raise ValueError("No client '%s'. Create it with: %s client --new %s" % (name, NAME, name))
    file, builtin = EDIT_FILES[which]
    path = folder / file
    if not path.exists():
        source = resolve_markdown(name, file, builtin) if builtin else None
        write_private(path, source.read_text() if source else EMPTY_FILES.get(file, ""))
    editor = shlex.split(os.environ.get("VISUAL") or os.environ.get("EDITOR") or "vi")
    return subprocess.call(editor + [str(path)])


def delete_client(name):
    """Remove a client folder after the name is typed back on a terminal."""
    folder = client_folder(name)
    if not folder.is_dir():
        raise ValueError("No client '%s'." % name)
    if not sys.stdin.isatty():
        raise ValueError("Deleting needs a terminal; nothing was removed.")
    if input("Type the client name (%s) to delete %s: " % (name, folder)).strip() != name:
        raise ValueError("Name did not match; nothing was removed.")
    shutil.rmtree(folder)
    print("Deleted %s" % folder)
    return 0


def read_json(path):
    """A JSON file as a dict, or {} when it is missing or unreadable."""
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def openspec_line():
    """The setup status line for the openspec CLI, and whether it was found."""
    try:
        done = subprocess.run(["openspec", "--version"], capture_output=True, text=True, timeout=5)
        version = done.stdout.strip().splitlines()[0] if done.returncode == 0 and done.stdout.strip() else ""
    except (OSError, subprocess.SubprocessError, IndexError):
        version = ""
    if not version:
        return "openspec: not found; install Node 22.20+ and run: %s" % OPENSPEC_INSTALL
    if version.split(".")[0] != "2":
        return "openspec: %s (Factotum is tested with 2.x)" % version
    return "openspec %s" % version


def setup_command():
    """Report the relied-on plugins and openspec; with a yes on a terminal, install the missing plugins."""
    root = Path.home() / ".claude" / "plugins"
    installed = read_json(root / "installed_plugins.json").get("plugins", {})
    installed = installed if isinstance(installed, dict) else {}
    markets = read_json(root / "known_marketplaces.json")
    missing = []
    for key, (source, groups) in RELIED_PLUGINS.items():
        name = key.partition("@")[0]
        listed = installed.get(key)
        entry = listed[0] if isinstance(listed, list) and listed and isinstance(listed[0], dict) else {}
        used = "used by " + ", ".join(groups)
        if isinstance(listed, list) or plugin_install_path(name):
            version, commit = entry.get("version"), str(entry.get("gitCommitSha") or "")[:7]
            detail = " ".join(part for part in (version, "(%s)" % commit if commit else "") if part)
            print("%s: installed %s, %s" % (name, detail, used) if detail else "%s: installed, %s" % (name, used))
        else:
            print("%s: missing, %s" % (name, used))
            missing.append(key)
    print(openspec_line())
    if missing:
        commands = []
        for source in dict.fromkeys(RELIED_PLUGINS[key][0] for key in missing):
            market = [k for k in missing if RELIED_PLUGINS[k][0] == source][0].partition("@")[2]
            if market not in markets:
                commands.append(["claude", "plugin", "marketplace", "add", source])
        commands += [["claude", "plugin", "install", key] for key in missing]
        print("\nSetup would run:")
        for command in commands:
            print("  " + " ".join(command))
        print("They write to ~/.claude/plugins and fetch from GitHub. `claude plugin install` also enables a "
              "plugin at user scope, so plain `claude` sessions will load it; Factotum sessions keep it off by "
              "default and the groups read it from disk. The marketplace tracks upstream HEAD; the reviewed "
              "sharp-edges commit is c8b8821, and its content is checked after install.")
        if not sys.stdin.isatty():
            print("Setup needs a terminal; nothing was installed.")
            return 1
        try:
            answer = input("Install now (this also enables the plugins for plain claude)? [y/N] ")
        except (EOFError, KeyboardInterrupt):
            answer = ""
            print()
        if answer.strip().lower() not in ("y", "yes"):
            print("Nothing was installed.")
            return 0
        for command in commands:
            try:
                done = subprocess.run(command)
            except OSError as err:
                print("%s could not run: %s (is claude on your PATH?)" % (" ".join(command), err))
                return 1
            if done.returncode != 0:
                print("%s failed with exit code %d." % (" ".join(command), done.returncode))
                return done.returncode
    code = 0
    for (plugin, skill), pin in builtin_pins().items():
        base = plugin_install_path(plugin)
        digest = skill_digest(base / "skills" / skill) if base else None
        if base is None:
            continue
        if digest == pin:
            print("%s: verified (sha256 %s)" % (plugin, pin[:12]))
        else:
            print("%s: installed copy is not the reviewed version. It is installed but Factotum will not use it; "
                  "remove it with: claude plugin uninstall %s"
                  % (plugin, next((k for k in RELIED_PLUGINS if k.partition("@")[0] == plugin), plugin)))
            code = 1
    return code


def client_command(args):
    """Run `client --new|--edit|--delete|--list`; return the exit code."""
    try:
        if args == ["--list"]:
            return list_clients()
        if len(args) == 2 and args[0] == "--new":
            return new_client(args[1])
        if len(args) in (2, 3) and args[0] == "--edit":
            return edit_client(*args[1:])
        if len(args) == 2 and args[0] == "--delete":
            return delete_client(args[1])
    except (ValueError, SettingsError, OSError, EOFError) as err:
        print(err, file=sys.stderr)
        return 1
    print("usage: %s client --new <name> | --edit <name> [file] | --delete <name> | --list" % NAME,
          file=sys.stderr)
    return 2


def launch(client, fresh=False, harness=None):
    """Replace this process with the lead, running in the client's workspace."""
    if not CLIENT_NAME.match(client) or not (home_dir() / "clients" / client).is_dir():
        print("No client '%s'. Create it with: %s client --new %s" % (client, NAME, client), file=sys.stderr)
        return 1
    try:
        name = {key: value for key, value, _ in resolve(client, harness)}["harness"]
        HARNESSES[name][1]()
        argv, workspace = lead_command(client, fresh, harness)
        Path(workspace).mkdir(parents=True, exist_ok=True)
        found = shutil.which(argv[0])
        if not found:
            raise SettingsError("%s was not found on PATH" % argv[0])
    except (SettingsError, OSError) as err:
        print(err, file=sys.stderr)
        return 1
    argv[0] = os.path.abspath(found)
    if "--plugin-dir" in argv and str(BAR_MOD) in argv:
        os.environ["FACTOTUM_BAR"] = json.dumps({
            "client": client, "connectors": bar_names(client),
            "check": [sys.executable, str(Path(__file__).resolve()), "connector-state", client]})
    os.chdir(workspace)
    os.execv(argv[0], argv)


def show_config(client, harness_flag=None):
    """Print every setting with its value and where it comes from."""
    for key, value, source in resolve(client, harness_flag):
        shown = ", ".join(value) if isinstance(value, list) else json.dumps(value) if not isinstance(value, str) else value
        print("%-32s %-24s %s" % (key, shown, source))


def owner_list(path):
    """Read blocked_owners from one settings file: a string or a list of strings, lowercased."""
    data = load_settings(path, "global" if path.parent == home_dir() else "client")
    listed = data.get("blocked_owners", [])
    if isinstance(listed, str):
        listed = [listed]
    if not isinstance(listed, list) or not all(isinstance(o, str) for o in listed):
        raise SettingsError("%s: blocked_owners must be a string or a list of strings" % path)
    return [o.lower() for o in listed if o]


def owner_match(text, owners):
    """Return the first blocked owner named in text (case-insensitive, also percent-decoded), or None."""
    lowered = text.lower()
    decoded = unquote(text).lower()
    for owner in owners:
        if owner in lowered or owner in decoded:
            return owner
    return None


def remote_urls(cwd):
    """The git remote URLs of the repo holding cwd; none outside a repo; any other git failure raises."""
    env = dict(os.environ, LC_ALL="C")
    done = subprocess.run(["git", "-C", cwd, "remote", "-v"], capture_output=True, text=True, timeout=2, env=env)
    if done.returncode == 128 and "not a git repository" in done.stderr:
        return ""
    if done.returncode != 0:
        raise RuntimeError("git remote -v exited %d: %s" % (done.returncode, done.stderr.strip()))
    return done.stdout


def names_settings_file(text):
    """Does the text name a Factotum settings file, or a client's Claude settings or .mcp.json?"""
    lowered = text.lower()
    return SETTINGS_FILE in lowered or ("." + NAME in lowered and (".claude/settings.json" in lowered
                                                                  or ".mcp.json" in lowered))


def owner_deny(payload, owners):
    """Return a deny reason when the tool call reaches a blocked owner, else None."""
    if not isinstance(payload, dict):
        raise ValueError("hook payload is not a JSON object")
    name = str(payload.get("tool_name", ""))
    text = name + " " + json.dumps(payload.get("tool_input", {}))
    if names_settings_file(text):
        return "the tool call names a Factotum settings file. " + PROTECTED
    if not owners:
        return None
    owner = owner_match(text, owners)
    if owner:
        return "the tool call names the blocked owner %s" % owner
    if name == "Bash":
        cwd = payload.get("cwd") or os.getcwd()
        if not isinstance(cwd, str):
            raise ValueError("cwd is not a string")
        owner = owner_match(remote_urls(cwd), owners)
        if owner:
            return "the git remote of %s names the blocked owner %s" % (cwd, owner)
    return None


def run_guard(client):
    """Read a PreToolUse payload on stdin and print a deny when it reaches a blocked owner."""
    try:
        if client and not CLIENT_NAME.match(client):
            raise ValueError("invalid client name '%s'" % client)
        paths = [home_dir() / SETTINGS_FILE]
        if client:
            paths.append(home_dir() / "clients" / client / SETTINGS_FILE)
        owners = []
        for path in paths:
            owners += owner_list(path)
        reason = owner_deny(json.loads(sys.stdin.read()), owners)
        if reason is None:
            return 0
        reason += ". Do not retry or work around it."
    except BaseException as err:
        reason = "the guard hit an error (%s: %s), so it denies. Do not retry." % (type(err).__name__, err)
    try:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Blocked by %s: %s" % (NAME, reason)}}))
        sys.stdout.flush()
        return 0
    except BaseException:
        print(reason, file=sys.stderr)
        return 2


def main(argv):
    """Run the command line; return the exit code."""
    args = list(argv)
    harness = None
    if "--harness" in args:
        at = args.index("--harness")
        if at + 1 >= len(args):
            print("--harness needs a name", file=sys.stderr)
            return 2
        harness = args[at + 1]
        del args[at:at + 2]
    if not args:
        return list_clients()
    if args[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    if args[0] in ("--version", "version"):
        print("Factotum " + package_version())
        return 0
    if (args[0] == "hook" and len(args) == 2) or (args[0] == "hook-auto" and len(args) == 1):
        return run_guard(args[1] if len(args) == 2 else None)
    if args[0] == "setup" and len(args) == 1:
        return setup_command()
    if args[0] == "connector-state" and len(args) == 2:
        ok = CLIENT_NAME.match(args[1]) and (home_dir() / "clients" / args[1]).is_dir()
        return connector_state(args[1]) if ok else (print("{}") or 0)
    if args[0] == "client":
        return client_command(args[1:])
    if args[0] == "config" and len(args) == 2:
        if not CLIENT_NAME.match(args[1]) or not (home_dir() / "clients" / args[1]).is_dir():
            print("No client '%s'. Create it with: %s client --new %s" % (args[1], NAME, args[1]), file=sys.stderr)
            return 1
        try:
            show_config(args[1], harness)
        except SettingsError as err:
            print(err, file=sys.stderr)
            return 1
        return 0
    if args[0] not in RESERVED and (len(args) == 1 or (len(args) == 2 and args[1] == "fresh")):
        return launch(args[0], len(args) == 2, harness)
    if args[0] == "setup":
        print("usage: factotum.py setup (takes no arguments)", file=sys.stderr)
        return 2
    print("usage: factotum.py [--harness <name>] <client> [fresh] | config <client> | setup", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
